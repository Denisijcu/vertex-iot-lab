"""Lab 18: lee el Mega, bota la basura, guarda en SQLite y se reconecta solo.
Lab 19: además publica por MQTT y obedece las órdenes firmadas por el Portero."""
import json
import queue
import threading
import time

import serial

from .base import Base
from .config import Config
from .mqtt import cliente
from .protocolo import LETRAS, Verificador, limpiar
from .simulador import MegaSimulado

CALLADO = 10


def abrir(cfg: Config):
    if cfg.puerto.upper().startswith("SIMULADOR"):
        return MegaSimulado(cfg.puerto.partition(":")[2])
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = cfg.puerto, cfg.baudios, 1
    # Con DTR abajo, abrir el puerto no debería reiniciar el Mega
    s.dtr = False
    s.open()
    return s


class Puente:
    def __init__(self, cfg: Config, base: Base, con_mqtt: bool = True, abrir=abrir, callado: bool = False):
        self.cfg, self.base, self.abrir, self.callado = cfg, base, abrir, callado
        self.verificador = Verificador(cfg.clave_portero)
        self.ordenes: queue.Queue = queue.Queue()
        self.parar = threading.Event()
        # La pantalla va en otro hilo: en Windows, un clic en la ventana negra congela los print,
        # y el puente no puede dejar de leer el Mega por eso
        self.pantalla: queue.Queue = queue.Queue(maxsize=200)
        if not callado:
            threading.Thread(target=self._pintar, daemon=True).start()
        self.buenas = self.malas = 0
        self.mqtt = cliente(cfg, "puente", temas=("guardian/orden", "guardian/nodo/#"), al_llegar=self._llega,
                            testamento=("guardian/puente", json.dumps({"valor": "desconectado"}))) if con_mqtt else None

    def _di(self, *texto) -> None:
        if not self.callado:
            try:
                self.pantalla.put_nowait(" ".join((time.strftime("%H:%M:%S"), *texto)))
            except queue.Full:
                pass

    def _pintar(self) -> None:
        while True:
            print(self.pantalla.get(), flush=True)

    def _publicar(self, tema: str, dato: dict) -> None:
        if self.mqtt:
            self.mqtt.publish(tema, json.dumps(dato, ensure_ascii=False), qos=1)

    def _evento(self, dato: dict) -> None:
        ts = time.time()
        _, id_ = self.base.guardar(dato, ts)
        self._publicar("guardian/evento", {"id": id_, "ts": ts, **dato})
        self._di(json.dumps(dato, ensure_ascii=False))

    def _llega(self, tema: str, dato: dict) -> None:
        if tema == "guardian/orden":
            self.ordenes.put(dato)
        elif tema.startswith("guardian/nodo/"):
            nodo = tema.rsplit("/", 1)[1][:40]
            if nodo and all(not isinstance(v, (dict, list)) for v in dato.values()):
                self.base.guardar_nodo(nodo, dato)

    def _obedecer(self, puerto) -> None:
        while not self.ordenes.empty():
            orden = self.ordenes.get()
            bien, por_que = self.verificador.revisar(orden)
            if bien:
                puerto.write(LETRAS[orden["accion"]])
                por_que = "enviada"
            else:
                self._evento({"evento": "orden_rechazada", "valor": por_que})
            self._publicar("guardian/accion", {"id": str(orden.get("id"))[:40], "valor": por_que})

    def _descartar(self) -> None:
        """Sin placa no se guardan órdenes para después: una puerta no se abre tarde."""
        while not self.ordenes.empty():
            orden = self.ordenes.get()
            self._publicar("guardian/accion", {"id": str(orden.get("id"))[:40], "valor": "sin_placa"})

    def correr(self) -> None:
        espera, avisado = 1, False
        self.base.limpiar()
        while not self.parar.is_set():
            try:
                puerto = self.abrir(self.cfg)
            except (serial.SerialException, OSError) as e:
                if not avisado:
                    self._di(f"No puedo abrir {self.cfg.puerto}: {e}")
                    self._di("Sigo probando. Cierra el Serial Monitor si lo tienes abierto.")
                    avisado = True
                self._descartar()
                self.parar.wait(espera)
                espera = min(espera * 2, 10)
                continue
            espera, avisado = 1, False
            self._evento({"evento": "puente", "valor": "conectado"})
            try:
                self._leer(puerto)
            except (serial.SerialException, OSError):
                self._evento({"evento": "puente", "valor": "se_perdio_el_puerto"})
            finally:
                try:
                    puerto.close()
                except (serial.SerialException, OSError):
                    pass
        if self.mqtt:
            self._publicar("guardian/puente", {"valor": "desconectado"})
            self.mqtt.disconnect()
            self.mqtt.loop_stop()

    def _leer(self, puerto) -> None:
        ultima, callado, resumen = time.monotonic(), False, time.monotonic()
        while not self.parar.is_set():
            linea = puerto.readline()
            self._obedecer(puerto)
            if time.monotonic() - ultima > CALLADO and not callado:
                callado = True
                self._evento({"evento": "puente", "valor": "mega_callado"})
            if time.monotonic() - resumen > 60:
                resumen = time.monotonic()
                self._di(f"{self.buenas} líneas buenas, {self.malas} botadas")
            if not linea.strip():
                continue
            dato = limpiar(linea)
            if dato is None:
                self.malas += 1
                continue
            self.buenas += 1
            ultima = time.monotonic()
            if callado:
                callado = False
                self._evento({"evento": "puente", "valor": "mega_volvio"})
            if "evento" in dato or "error" in dato:
                self._evento(dato)
            else:
                ts = time.time()
                self.base.guardar(dato, ts)
                self._publicar("guardian/estado", {"ts": ts, **dato})
