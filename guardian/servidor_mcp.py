"""Labs 21 y 22: servidor MCP. El modelo lee los sensores y puede PEDIR acciones, nunca hacerlas.

Lee la base en modo solo lectura y no carga la clave del Portero ni la del operador.
"""
import json
import time
import urllib.error
import urllib.request

from mcp.server import MCPServer

from .base import Base
from .config import cargar
from .investigador import describir, hora, reconstruir

CFG = cargar()
CFG.clave_portero = ""
CFG.mqtt_claves = {}

servidor = MCPServer(
    "guardian-iot",
    instructions="Sensores reales de un cuarto. Llama a una herramienta antes de afirmar algo sobre el cuarto. "
                 "Si 'fresco' es falso, di que el dato es viejo y de cuándo es. Si un dato es null, di que ese "
                 "sensor no contestó. No inventes valores. Cita los eventos por su número, por ejemplo [E12]. "
                 "Abrir la puerta lo decide una persona: tú solo puedes pedirlo.")


def _base() -> Base:
    if not CFG.base.exists():
        raise RuntimeError("Todavía no hay datos. Arranca el puente: python -m guardian todo")
    return Base(CFG.base, solo_lectura=True)


def _minutos(m: int, maximo: int) -> float:
    return time.time() - max(1, min(int(m), maximo)) * 60


@servidor.tool()
def estado_actual() -> dict:
    """La última lectura de todos los sensores: temperatura, humedad, movimiento, luz, ruido, agua,
    distancia, puerta, contacto, alarma y vigilancia. Dice hace cuántos segundos se midió."""
    u = _base().ultima()
    if not u:
        return {"hay_datos": False, "nota": "La base está vacía. No se sabe nada del cuarto."}
    edad = round(time.time() - u["ts"], 1)
    d = {k: v for k, v in u["datos"].items() if k not in ("hora", "hora_segura")}
    return {"hay_datos": True, "fresco": edad < 15, "medido": hora(u["ts"]), "hace_segundos": edad, "lectura": d,
            "sin_respuesta": [k for k, v in d.items() if v is None and k != "dist_cm"],
            "unidades": {"temp_c": "°C", "hum": "%", "dist_cm": "cm, null si no hay eco",
                         "luz_n": "0 a 1023, más alto es más oscuro", "ruido": "18 a 44 es calma, más de 200 es un golpe",
                         "agua": "100 o más es agua", "mov": "1 es movimiento"}}


@servidor.tool()
def buscar_eventos(minutos: int = 60, tipo: str = "", limite: int = 50) -> dict:
    """Los eventos de los últimos minutos (máximo 10080, una semana). 'tipo' es opcional: movimiento, contacto,
    intruso, alarma, vigilancia, caja, tarjeta, clave, puerta, inundacion, sonido, ventilador, falla o puente."""
    desde = _minutos(minutos, 10080)
    e = _base().eventos(desde, tipo=tipo or None, limite=max(1, min(limite, 200)))
    return {"desde": hora(desde), "hasta": hora(time.time()), "cuantos": len(e),
            "eventos": [{"cita": f"E{x['id']}", "hora": hora(x["ts"]), "tipo": x["tipo"], "valor": x["valor"],
                         "que": describir(x)} for x in e]}


@servidor.tool()
def historial_sensor(sensor: str, minutos: int = 60) -> dict:
    """Mínimo, máximo, promedio y hasta 30 puntos de un sensor numérico: temp_c, hum, luz_n, ruido, agua,
    dist_cm o sacudida. Máximo 1440 minutos."""
    validos = ("temp_c", "hum", "luz_n", "ruido", "agua", "dist_cm", "sacudida")
    if sensor not in validos:
        return {"error": f"No existe '{sensor}'. Los que hay: {', '.join(validos)}"}
    filas = _base().lecturas(_minutos(minutos, 1440))
    v = [(f["ts"], f["datos"][sensor]) for f in filas if f["datos"].get(sensor) is not None]
    if not v:
        return {"sensor": sensor, "lecturas": len(filas), "con_valor": 0, "nota": "No hay ningún valor en ese rato."}
    n = [x[1] for x in v]
    return {"sensor": sensor, "lecturas": len(filas), "con_valor": len(v), "min": min(n), "max": max(n),
            "promedio": round(sum(n) / len(n), 2),
            "puntos": [{"hora": hora(t), "valor": x} for t, x in v[::max(1, -(-len(v) // 30))]]}


@servidor.tool()
def reconstruir_incidente(minutos: int = 30) -> dict:
    """La línea de tiempo de los últimos minutos (máximo 1440), con lo grave marcado, los ratos sin datos
    y la cita de cada evento. Úsala para explicar qué pasó."""
    return reconstruir(_base(), _minutos(minutos, 1440), time.time())


@servidor.tool()
def pedir_accion(accion: str, motivo: str) -> dict:
    """Pide al Portero una acción: cerrar_puerta, probar_ventilador o abrir_puerta. El Portero decide.
    abrir_puerta queda 'pendiente' hasta que una persona la autorice en el panel. Tú no puedes autorizarla.
    Di siempre la decisión tal como viene; solo 'ejecutada' quiere decir que se hizo."""
    try:
        a = _llamar("/api/acciones", {"accion": accion, "motivo": motivo, "quien": "modelo"})
    except (urllib.error.URLError, OSError, ValueError) as e:
        return {"decision": "sin_portero", "hecho": False, "explicacion": f"El Portero no contesta, así que no se hizo nada ({e})."}
    return _explicar(a)


@servidor.tool()
def ver_accion(id: str) -> dict:
    """En qué quedó una acción pedida antes."""
    filas = _base().leer("SELECT * FROM acciones WHERE id=?", id)
    return _explicar(filas[0]) if filas else {"error": "No existe esa acción"}


def _explicar(a: dict) -> dict:
    que = {"ejecutada": "Se hizo, y el Mega lo confirmó.",
           "pendiente": f"NO se ha hecho. Espera el permiso de una persona en http://127.0.0.1:{CFG.panel_puerto}",
           "bloqueada": "NO se hizo. El Portero la bloqueó.", "rechazada": "NO se hizo. Una persona dijo que no.",
           "vencida": "NO se hizo. Nadie la autorizó a tiempo.",
           "enviando": "Se está enviando. Todavía no hay confirmación.",
           "fallida": "Se mandó, pero el Mega no confirmó. No se sabe si se hizo."}[a["decision"]]
    return {"id": a["id"], "accion": a["accion"], "decision": a["decision"], "regla": a["regla"],
            "hecho": a["decision"] == "ejecutada", "explicacion": que}


def _llamar(ruta: str, dato: dict) -> dict:
    p = urllib.request.Request(f"http://127.0.0.1:{CFG.panel_puerto}{ruta}", json.dumps(dato).encode(),
                               {"Content-Type": "application/json", "X-Guardian": "1"})
    with urllib.request.urlopen(p, timeout=15) as r:
        return json.load(r)


def correr() -> None:
    servidor.run("stdio")


__all__ = ["servidor", "correr"]
