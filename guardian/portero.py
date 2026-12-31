"""Lab 22: el Portero decide. El modelo solo puede pedir.

Las reglas son código, no instrucciones para el modelo: no hay frase que las cambie.
Abrir la puerta nunca es automático: siempre hace falta la clave del operador.
"""
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
from pathlib import Path

from .base import Base
from .protocolo import LETRAS, firmar

FRESCO = 15
VIDA_PEDIDO = 120
POR_MINUTO = 6
FALLOS, CASTIGO = 5, 300

AUTOMATICAS = {"cerrar_puerta", "probar_ventilador"}
CON_PERMISO = {"abrir_puerta"}
CONFIRMA = {"abrir_puerta": ("puerta", "abierta"), "cerrar_puerta": ("puerta", "cerrada"),
            "probar_ventilador": ("ventilador", "1")}


class Operador:
    """La clave de quien autoriza. Se guarda solo su huella (scrypt)."""

    def __init__(self, ruta: Path):
        self.ruta = ruta
        self.fallos, self.hasta = 0, 0.0
        self._candado = threading.Lock()

    @staticmethod
    def _huella(clave: str, sal: bytes) -> str:
        return hashlib.scrypt(clave.encode(), salt=sal, n=2**14, r=8, p=1).hex()

    def existe(self) -> bool:
        return self.ruta.exists()

    def poner(self, clave: str) -> None:
        if len(clave) < 6:
            raise ValueError("La clave necesita 6 caracteres o más")
        sal = secrets.token_bytes(16)
        self.ruta.write_text(json.dumps({"sal": sal.hex(), "huella": self._huella(clave, sal)}), encoding="utf-8")
        try:
            os.chmod(self.ruta, 0o600)
        except OSError:
            pass

    def revisar(self, clave: str) -> tuple[bool, str]:
        with self._candado:
            if time.time() < self.hasta:
                return False, "bloqueado"
            if not self.existe():
                return False, "sin_clave"
            d = json.loads(self.ruta.read_text(encoding="utf-8"))
            if hmac.compare_digest(d["huella"], self._huella(clave, bytes.fromhex(d["sal"]))):
                self.fallos = 0
                return True, "bien"
            self.fallos += 1
            if self.fallos >= FALLOS:
                self.fallos, self.hasta = 0, time.time() + CASTIGO
            return False, "clave_mala"


class Portero:
    def __init__(self, base: Base, operador: Operador, clave: str, publicar, espera: float = 5):
        self.base, self.operador, self.clave = base, operador, clave
        self.publicar, self.espera = publicar, espera
        self._candado = threading.Lock()

    # Reglas -------------------------------------------------------------
    def _regla(self, accion: str) -> tuple[str, str]:
        """('ejecutar' | 'pendiente' | 'bloqueada', nombre de la regla)"""
        if accion not in LETRAS:
            return "bloqueada", "accion_fuera_de_la_lista"
        u = self.base.ultima()
        if not u or time.time() - u["ts"] > FRESCO:
            return "bloqueada", "sin_datos_frescos"
        if accion in AUTOMATICAS:
            return "ejecutar", "accion_sin_riesgo"
        if u["datos"].get("alarma"):
            return "bloqueada", "alarma_sonando"
        if u["datos"].get("vigila"):
            return "bloqueada", "vigilancia_encendida"
        return "pendiente", "abrir_necesita_permiso"

    def _vencer(self) -> None:
        self.base.escribir("UPDATE acciones SET decision='vencida', ts_fin=? WHERE decision='pendiente' AND ts<?",
                           time.time(), time.time() - VIDA_PEDIDO)

    def ver(self, id_: str) -> dict | None:
        self._vencer()
        filas = self.base.leer("SELECT * FROM acciones WHERE id=?", id_)
        return filas[0] if filas else None

    def lista(self, limite: int = 50) -> list[dict]:
        self._vencer()
        return self.base.leer("SELECT * FROM acciones ORDER BY ts DESC LIMIT ?", limite)

    # Pedidos ------------------------------------------------------------
    def pedir(self, accion: str, motivo: str, quien: str) -> dict:
        accion, motivo, quien = str(accion)[:40], str(motivo)[:300], str(quien)[:40]
        with self._candado:
            self._vencer()
            recientes = self.base.leer("SELECT COUNT(*) n FROM acciones WHERE quien=? AND ts>?",
                                       quien, time.time() - 60)[0]["n"]
            if recientes >= POR_MINUTO:
                decision, regla = "bloqueada", "demasiados_pedidos"
            else:
                decision, regla = self._regla(accion)
            if decision == "pendiente":
                igual = self.base.leer("SELECT id FROM acciones WHERE decision='pendiente' AND accion=?", accion)
                if igual:
                    return self.ver(igual[0]["id"])
            id_ = secrets.token_hex(6)
            self.base.escribir("INSERT INTO acciones VALUES(?,?,?,?,?,?,?,?)", id_, time.time(), quien, accion,
                               motivo, "enviando" if decision == "ejecutar" else decision, regla,
                               None if decision in ("pendiente", "ejecutar") else time.time())
        return self._ejecutar(id_, accion) if decision == "ejecutar" else self.ver(id_)

    def aprobar(self, id_: str, clave: str) -> tuple[bool, str, dict | None]:
        bien, por_que = self.operador.revisar(clave)
        if not bien:
            return False, por_que, self.ver(id_)
        with self._candado:
            pedido = self.ver(id_)
            if not pedido or pedido["decision"] != "pendiente":
                return False, "ya_no_esta_pendiente", pedido
            # Puede haber cambiado algo desde que se pidió
            decision, regla = self._regla(pedido["accion"])
            if decision == "bloqueada":
                self._cerrar(id_, "bloqueada", regla)
                return False, regla, self.ver(id_)
            self.base.escribir("UPDATE acciones SET decision='enviando', regla='autorizada_por_operador' WHERE id=?", id_)
        final = self._ejecutar(id_, pedido["accion"])
        return final["decision"] == "ejecutada", final["regla"], final

    def rechazar(self, id_: str) -> dict | None:
        """Decir que no es siempre seguro: no pide clave."""
        with self._candado:
            pedido = self.ver(id_)
            if pedido and pedido["decision"] == "pendiente":
                self._cerrar(id_, "rechazada", "rechazada_por_operador")
        return self.ver(id_)

    def _cerrar(self, id_: str, decision: str, regla: str) -> None:
        self.base.escribir("UPDATE acciones SET decision=?, regla=?, ts_fin=? WHERE id=?",
                           decision, regla, time.time(), id_)

    def _ejecutar(self, id_: str, accion: str) -> dict:
        """Manda la orden firmada y espera a que el Mega diga que lo hizo."""
        tipo, valor = CONFIRMA[accion]
        u = self.base.ultima()
        campo = u["datos"].get(tipo) if u else None
        if str(campo) == valor:
            self._cerrar(id_, "ejecutada", "ya_estaba_asi")
            return self.ver(id_)
        antes = self.base.leer("SELECT COALESCE(MAX(id),0) n FROM eventos")[0]["n"]
        self.publicar("guardian/orden", firmar(self.clave, id_, accion))
        limite = time.monotonic() + self.espera
        while time.monotonic() < limite:
            for e in self.base.eventos(despues_de=antes, tipo=tipo):
                if e["valor"] == valor:
                    regla = self.ver(id_)["regla"]
                    self._cerrar(id_, "ejecutada", regla)
                    return self.ver(id_)
            time.sleep(0.1)
        self._cerrar(id_, "fallida", "el_mega_no_confirmo")
        return self.ver(id_)
