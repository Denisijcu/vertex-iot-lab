"""Qué se acepta del puerto serie y cómo se firma una orden."""
import hashlib
import hmac
import json
import time

CAMPOS = {"hora", "mov", "agua", "puerta", "estado"}
LARGO_MAXIMO = 1000
VIDA_ORDEN = 15

# Las únicas letras que pueden llegar al Mega desde aquí. Borrar tarjetas, cambiar la clave
# y quitar la vigilancia no están: esas órdenes solo existen con la persona delante de la placa.
LETRAS = {"abrir_puerta": b"a", "cerrar_puerta": b"c", "probar_ventilador": b"v"}


def limpiar(linea: bytes | str) -> dict | None:
    """Devuelve el JSON de la línea, o None si es basura (líneas cortadas, símbolos, otro formato)."""
    if isinstance(linea, bytes):
        try:
            linea = linea.decode("utf-8")
        except UnicodeDecodeError:
            return None
    linea = linea.strip()
    if not linea or len(linea) > LARGO_MAXIMO:
        return None
    try:
        dato = json.loads(linea)
    except ValueError:
        return None
    if not isinstance(dato, dict) or any(isinstance(v, (dict, list)) for v in dato.values()):
        return None
    if isinstance(dato.get("evento"), str) or isinstance(dato.get("error"), str):
        return dato
    return dato if CAMPOS <= dato.keys() else None


def _firma(clave: str, orden: dict) -> str:
    texto = f"{orden['id']}|{orden['accion']}|{orden['ts']}"
    return hmac.new(clave.encode(), texto.encode(), hashlib.sha256).hexdigest()


def firmar(clave: str, id_: str, accion: str) -> dict:
    if not clave:
        raise ValueError("Falta GUARDIAN_CLAVE_PORTERO en el .env")
    orden = {"id": id_, "accion": accion, "ts": round(time.time(), 3)}
    return {**orden, "firma": _firma(clave, orden)}


class Verificador:
    """Acepta una orden una sola vez, solo con la firma del Portero y recién hecha."""

    def __init__(self, clave: str):
        self.clave = clave
        self.vistas: dict[str, float] = {}

    def revisar(self, orden) -> tuple[bool, str]:
        ya = time.time()
        self.vistas = {k: t for k, t in self.vistas.items() if ya - t < VIDA_ORDEN * 4}
        try:
            id_, accion, ts, firma = str(orden["id"]), orden["accion"], float(orden["ts"]), str(orden["firma"])
        except (KeyError, TypeError, ValueError):
            return False, "orden_incompleta"
        if not self.clave or not hmac.compare_digest(firma, _firma(self.clave, orden)):
            return False, "firma_mala"
        if accion not in LETRAS:
            return False, "accion_desconocida"
        if abs(ya - ts) > VIDA_ORDEN:
            return False, "orden_vieja"
        if id_ in self.vistas:
            return False, "orden_repetida"
        self.vistas[id_] = ya
        return True, "bien"
