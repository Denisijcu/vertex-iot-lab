"""Lab 20: el panel web. FastAPI sirve los datos en vivo y la interfaz de Angular ya compilada."""
import asyncio
import json
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .base import Base
from .config import RAIZ, Config
from .investigador import describir, investigar
from .mqtt import cliente
from .portero import Operador, Portero

INTERFAZ = RAIZ / "panel" / "dist" / "browser"


class Pedido(BaseModel):
    accion: str = Field(max_length=40)
    motivo: str = Field("", max_length=300)
    quien: str = Field("panel", max_length=40)


class Permiso(BaseModel):
    clave: str = Field(max_length=100)


class Rango(BaseModel):
    desde: float
    hasta: float
    idioma: str = Field("es", pattern="^(es|en)$")


def crear(cfg: Config, base: Base | None = None, publicar=None) -> FastAPI:
    base = base or Base(cfg.base)
    mqtt = None
    if publicar is None:
        mqtt = cliente(cfg, "panel")
        publicar = lambda tema, dato: mqtt.publish(tema, json.dumps(dato), qos=1)  # noqa: E731
    portero = Portero(base, Operador(cfg.operador), cfg.clave_portero, publicar)

    @asynccontextmanager
    async def vida(_app):
        yield
        if mqtt:
            mqtt.disconnect()
            mqtt.loop_stop()

    app = FastAPI(title="Guardián IoT", lifespan=vida, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.portero = portero
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])

    @app.middleware("http")
    async def solo_de_aqui(pedido: Request, seguir):
        # Una página ajena no puede poner esta cabecera, así que no puede pedir acciones
        if pedido.method != "GET" and pedido.headers.get("x-guardian") != "1":
            return JSONResponse({"detail": "Falta la cabecera X-Guardian"}, 403)
        return await seguir(pedido)

    def estado() -> dict:
        u = base.ultima()
        conexion = base.ultimo_evento("puente")
        return {"ahora": time.time(), "lectura": u and u["datos"], "ts": u and u["ts"],
                "fresco": bool(u and time.time() - u["ts"] < 15),
                "puente": conexion and conexion["valor"], "nodos": base.nodos(),
                "hay_clave_operador": portero.operador.existe()}

    def vestir(eventos: list[dict], idioma: str) -> list[dict]:
        return [{"id": e["id"], "ts": e["ts"], "tipo": e["tipo"], "valor": e["valor"],
                 "texto": describir(e, idioma)} for e in eventos]

    @app.get("/api/estado")
    def ver_estado():
        return estado()

    @app.get("/api/eventos")
    def ver_eventos(tipo: str | None = None, desde: float = 0, hasta: float | None = None,
                    limite: int = 200, idioma: str = "es"):
        return vestir(base.eventos(desde, hasta, tipo, limite=max(1, min(limite, 1000))), idioma)[::-1]

    @app.get("/api/lecturas")
    def ver_lecturas(minutos: int = 30):
        filas = base.lecturas(time.time() - max(1, min(minutos, 1440)) * 60)
        paso = max(1, len(filas) // 300)
        return [{"ts": f["ts"], **{k: f["datos"].get(k) for k in ("temp_c", "hum", "ruido", "luz_n", "agua", "dist_cm")}}
                for f in filas[::paso]]

    @app.get("/api/vivo")
    async def vivo(pedido: Request, idioma: str = "es"):
        async def flujo():
            ultimo = (await run_in_threadpool(base.leer, "SELECT COALESCE(MAX(id),0) n FROM eventos"))[0]["n"]
            lectura, acciones, latido = 0, None, 0.0
            while not await pedido.is_disconnected():
                nuevos = await run_in_threadpool(base.eventos, 0, None, None, ultimo, 200)
                if nuevos:
                    ultimo = nuevos[-1]["id"]
                    yield f"event: eventos\ndata: {json.dumps(vestir(nuevos, idioma), ensure_ascii=False)}\n\n"
                e = await run_in_threadpool(estado)
                if e["ts"] != lectura or time.monotonic() - latido > 5 or nuevos:
                    lectura, latido = e["ts"], time.monotonic()
                    yield f"event: estado\ndata: {json.dumps(e, ensure_ascii=False)}\n\n"
                a = await run_in_threadpool(portero.lista, 50)
                if a != acciones:
                    acciones = a
                    yield f"event: acciones\ndata: {json.dumps(a, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.3)
        return StreamingResponse(flujo(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})

    @app.get("/api/acciones")
    def ver_acciones():
        return portero.lista()

    @app.get("/api/acciones/{id_}")
    def ver_accion(id_: str):
        a = portero.ver(id_)
        if not a:
            raise HTTPException(404, "No existe esa acción")
        return a

    @app.post("/api/acciones")
    def pedir(p: Pedido):
        return portero.pedir(p.accion, p.motivo, p.quien)

    @app.post("/api/acciones/{id_}/aprobar")
    def aprobar(id_: str, p: Permiso):
        bien, por_que, accion = portero.aprobar(id_, p.clave)
        if por_que in ("clave_mala", "bloqueado", "sin_clave"):
            raise HTTPException(403, por_que)
        return {"bien": bien, "por_que": por_que, "accion": accion}

    @app.post("/api/acciones/{id_}/rechazar")
    def rechazar(id_: str):
        return portero.rechazar(id_)

    @app.post("/api/investigar")
    def investiga(r: Rango):
        if not 0 < r.hasta - r.desde <= 7 * 86400:
            raise HTTPException(422, "El rango tiene que ser de una semana o menos")
        return investigar(cfg, base, r.desde, r.hasta, r.idioma)

    if INTERFAZ.exists():
        app.mount("/", StaticFiles(directory=INTERFAZ, html=True))
    return app
