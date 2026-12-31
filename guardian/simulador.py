"""Un Mega de mentira que habla igual que el Lab 17. Sirve para trabajar sin la placa."""
import json
import random
import time


class MegaSimulado:
    """Imita lo que usa el puente de serial.Serial: readline(), write() y close()."""

    def __init__(self, guion: str = "", velocidad: float = 1.0):
        self.v = velocidad
        self.inicio = time.monotonic()
        self.cola: list[tuple[float, dict]] = []
        self.proxima = 0.0
        self.e = {"mov": 0, "alarma": 0, "puerta": "cerrada", "ventilador": 0, "contacto": "cerrado",
                  "vigila": 0, "sacudida": 0.01, "estado": "verde", "ruido": 14}
        self.temp = 24.0
        self.cerrar_en = 0.0
        self.proximo_mov = 12.0
        self.guion = guion
        self.proximo_guion = 8.0
        for d in ({"evento": "arranque", "lab": 17}, {"evento": "lector", "valor": "bien", "version": 146},
                  {"evento": "gy521", "valor": "bien", "id": 104}, {"evento": "reloj", "valor": "bien"}):
            self._en(0.1, d)

    def _ya(self) -> float:
        return (time.monotonic() - self.inicio) * self.v

    def _en(self, segundos: float, dato: dict, **cambios) -> None:
        self.cola.append((self._ya() + segundos, dato, cambios))
        self.cola.sort(key=lambda x: x[0])

    def _incidente(self) -> None:
        """Alguien entra sin tarjeta, suena la alarma y mueve la caja. Al final entra el dueño."""
        self._en(0, {"evento": "vigilancia", "valor": "empieza_en_10"})
        self._en(5, {"evento": "vigilancia", "valor": "encendida"}, vigila=1)
        self._en(9, {"evento": "movimiento", "valor": 1}, mov=1)
        self._en(11, {"evento": "contacto", "valor": "abierto"}, contacto="abierto")
        self._en(11, {"evento": "intruso", "valor": "puerta"}, estado="rojo")
        self._en(11, {"evento": "alarma", "valor": 1}, alarma=1)
        self._en(14, {"evento": "sonido", "nivel": 612}, ruido=612)
        self._en(17, {"evento": "caja", "valor": "movida"}, sacudida=0.41)
        self._en(21, {"evento": "tarjeta", "valor": "rechazada", "fin": "7C10"}, sacudida=0.01, ruido=15)
        self._en(27, {"evento": "movimiento", "valor": 0}, mov=0)
        self._en(75, {"evento": "tarjeta", "valor": "autorizada", "fin": "ADB2"})
        self._en(75, {"evento": "clave", "valor": "escribela"})
        self._en(82, {"evento": "clave", "valor": "correcta"})
        self._en(82, {"evento": "vigilancia", "valor": "apagada"}, vigila=0)
        self._en(82, {"evento": "alarma", "valor": 0}, alarma=0, estado="verde")
        self._en(90, {"evento": "contacto", "valor": "cerrado"}, contacto="cerrado")

    def _estado(self) -> dict:
        self.temp += random.uniform(-0.15, 0.15) + (24.0 - self.temp) * 0.05
        e = self.e
        return {"hora": time.strftime("%Y-%m-%dT%H:%M:%S"), "hora_segura": 1, "temp_c": round(self.temp, 1),
                "temp_prom": round(self.temp, 1), "hum": 58.0, "mov": e["mov"], "luz": "normal",
                "luz_n": random.randint(780, 800), "ruido": e["ruido"], "agua": random.randint(3, 9),
                "dist_cm": round(random.uniform(95, 97), 1), "alarma": e["alarma"], "puerta": e["puerta"],
                "ventilador": e["ventilador"], "lector": 1, "contacto": e["contacto"], "vigila": e["vigila"],
                "inclina": 0, "sacudida": e["sacudida"], "umbral": 28.0, "estado": e["estado"]}

    def readline(self) -> bytes:
        time.sleep(0.02)
        ya = self._ya()
        if self.guion == "incidente" and ya >= self.proximo_guion:
            self.proximo_guion = ya + 240
            self._incidente()
        elif not self.guion and ya >= self.proximo_mov:
            self.proximo_mov = ya + random.uniform(20, 60)
            self._en(0, {"evento": "movimiento", "valor": 1}, mov=1)
            self._en(3, {"evento": "movimiento", "valor": 0}, mov=0)
        if self.cerrar_en and ya >= self.cerrar_en:
            self.cerrar_en = 0
            self._en(0, {"evento": "puerta", "valor": "cerrada"}, puerta="cerrada")
        if self.cola and self.cola[0][0] <= ya:
            _, dato, cambios = self.cola.pop(0)
            self.e.update(cambios)
            return self._linea(dato)
        if ya >= self.proxima:
            self.proxima = ya + 2
            # De vez en cuando, una línea cortada como las que salen al abrir el puerto
            if random.random() < 0.03:
                return b'{"evento":"arranque","lab":1rto","vigila":0}\r\n'
            return self._linea(self._estado())
        return b""

    @staticmethod
    def _linea(dato: dict) -> bytes:
        return json.dumps(dato, separators=(",", ":")).encode() + b"\r\n"

    def write(self, letra: bytes) -> None:
        if letra == b"a":
            self._en(0.1, {"evento": "puerta", "valor": "abierta"}, puerta="abierta")
            self.cerrar_en = self._ya() + 5
        elif letra == b"c" and self.e["puerta"] == "abierta":
            self.cerrar_en = self._ya()
        elif letra == b"v":
            self._en(0.1, {"evento": "ventilador", "valor": 1}, ventilador=1)
            self._en(5, {"evento": "ventilador", "valor": 0}, ventilador=0)

    def close(self) -> None:
        pass
