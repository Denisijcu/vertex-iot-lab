"""python -m guardian <orden>. Con 'ayuda' salen todas."""
import argparse
import asyncio
import getpass
import json
import os
import sys
import threading
import time
import webbrowser

from .config import RAIZ, cargar, preparar

AYUDA = """Se corre desde la raíz del repositorio, con el entorno activado:

  python -m guardian preparar      crea el .env con claves al azar (una sola vez)
  python -m guardian clave         pone la clave del operador, la que autoriza abrir la puerta
  python -m guardian puertos       dice en qué puerto está el Mega

  python -m guardian puente        Lab 18: lee el Mega y guarda en SQLite (--mqtt para publicar también)
  python -m guardian broker        Lab 19: el broker MQTT
  python -m guardian escucha       Lab 19: otro programa que recibe los eventos
  python -m guardian panel         Lab 20: el panel web
  python -m guardian mcp           Labs 21 y 22: servidor MCP, lo arranca LM Studio
  python -m guardian investigar    Lab 23: explica los últimos minutos (--minutos 30)

  python -m guardian todo          broker, puente y panel juntos
  python -m guardian resumen       qué hay guardado

Sin la placa: agrega --puerto SIMULADOR, o --puerto SIMULADOR:incidente"""


def main() -> None:
    for salida in (sys.stdout, sys.stderr):
        if hasattr(salida, "reconfigure"):
            salida.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="python -m guardian", add_help=False)
    p.add_argument("orden", nargs="?", default="ayuda")
    p.add_argument("--puerto")
    p.add_argument("--mqtt", action="store_true")
    p.add_argument("--minutos", type=int, default=30)
    p.add_argument("--idioma", choices=("es", "en"), default="es")
    p.add_argument("--sin-navegador", action="store_true")
    a = p.parse_args()
    ordenes = {"preparar": _preparar, "clave": _clave, "puertos": _puertos, "puente": _puente, "broker": _broker,
               "escucha": _escucha, "panel": _panel, "mcp": _mcp, "investigar": _investigar, "todo": _todo,
               "resumen": _resumen}
    if a.puerto:
        os.environ["GUARDIAN_PUERTO"] = a.puerto
    try:
        ordenes.get(a.orden, lambda _: print(AYUDA))(a)
    except KeyboardInterrupt:
        pass


def _preparar(_a) -> None:
    if preparar():
        print(f"Listo: {RAIZ / '.env'} creado con claves nuevas.")
    else:
        print("El .env ya existe. No lo toqué.")


def _clave(_a) -> None:
    from .portero import Operador
    print("Esta clave autoriza abrir la puerta desde el panel. No es la del teclado.")
    uno = getpass.getpass("Clave nueva (6 caracteres o más, no se ve al escribir): ")
    if uno != getpass.getpass("Otra vez: "):
        raise SystemExit("No coinciden. No cambié nada.")
    try:
        Operador(cargar().operador).poner(uno)
    except ValueError as e:
        raise SystemExit(str(e))
    print("Clave guardada.")


def _puertos(_a) -> None:
    from serial.tools import list_ports
    lista = list(list_ports.comports())
    for x in lista:
        print(x.device, "-", x.description)
    if not lista:
        print("No hay ningún puerto serie. ¿Está conectado el Mega?")


def _puente(a) -> None:
    from .base import Base
    from .puente import Puente
    cfg = cargar()
    print(f"Puente en {cfg.puerto}. Guarda en {cfg.base}. Ctrl+C para parar.")
    p = Puente(cfg, Base(cfg.base), con_mqtt=a.mqtt)
    try:
        p.correr()
    except KeyboardInterrupt:
        print(f"{p.buenas} líneas buenas, {p.malas} botadas")


def _broker(_a) -> None:
    from .broker import correr
    asyncio.run(correr(cargar()))


def _escucha(_a) -> None:
    from .mqtt import cliente

    def llega(tema, dato):
        if tema != "guardian/orden":
            print(time.strftime("%H:%M:%S"), tema, json.dumps(dato, ensure_ascii=False), flush=True)
    c = cliente(cargar(), "escucha", temas=("guardian/#",), al_llegar=llega)
    print("Oyendo guardian/#. Ctrl+C para parar.")
    try:
        while True:
            time.sleep(1)
    finally:
        c.loop_stop()


def _servir(cfg, navegador: bool) -> None:
    import uvicorn

    from .panel import crear
    url = f"http://127.0.0.1:{cfg.panel_puerto}"
    print(f"Panel en {url}")
    if navegador:
        threading.Timer(1.5, webbrowser.open, (url,)).start()
    uvicorn.run(crear(cfg), host="127.0.0.1", port=cfg.panel_puerto, log_level="warning",
                timeout_graceful_shutdown=2)


def _panel(a) -> None:
    _servir(cargar(), not a.sin_navegador)


def _todo(a) -> None:
    from .base import Base
    from .broker import correr
    from .puente import Puente
    cfg = cargar()
    base, listo, falla = Base(cfg.base), threading.Event(), []

    def hilo():
        try:
            asyncio.run(correr(cfg, listo))
        except BaseException as e:  # noqa: BLE001
            falla.append(e)
            listo.set()
    threading.Thread(target=hilo, daemon=True).start()
    if not listo.wait(15) or falla:
        raise SystemExit(f"No arrancó el broker MQTT en el puerto {cfg.mqtt_puerto}: {falla[0] if falla else 'no contestó'}")
    puente = Puente(cfg, base)
    t = threading.Thread(target=puente.correr, daemon=True)
    t.start()
    try:
        _servir(cfg, not a.sin_navegador)
    finally:
        puente.parar.set()
        t.join(3)


def _mcp(_a) -> None:
    from .servidor_mcp import correr
    correr()


def _investigar(a) -> None:
    from .base import Base
    from .investigador import investigar
    cfg = cargar()
    ya = time.time()
    r = investigar(cfg, Base(cfg.base), ya - a.minutos * 60, ya, a.idioma)
    print(r["informe"])
    if r["aviso"]:
        print("\n" + r["aviso"])


def _resumen(_a) -> None:
    from .base import Base
    b = Base(cargar().base)
    n = {t: b.leer(f"SELECT COUNT(*) n FROM {t}")[0]["n"] for t in ("lecturas", "eventos", "acciones")}
    print(", ".join(f"{v} {k}" for k, v in n.items()))
    u = b.ultima()
    if u:
        print(f"Última lectura hace {time.time() - u['ts']:.0f} s:", json.dumps(u["datos"], ensure_ascii=False))
    for e in b.eventos(limite=10):
        print(time.strftime("%H:%M:%S", time.localtime(e["ts"])), f"[E{e['id']}]", e["tipo"], e["valor"])


if __name__ == "__main__":
    main()
