"""Broker MQTT en Python (amqtt), para no instalar nada aparte. Cada usuario tiene su clave y sus temas."""
import asyncio
import logging

from amqtt.broker import Broker
from amqtt.contexts import Action
from amqtt.plugins.base import BaseAuthPlugin, BaseTopicPlugin

from .config import Config

PUBLICA = {"puente": ["guardian/estado", "guardian/evento", "guardian/puente", "guardian/accion"],
           "panel": ["guardian/orden"], "nodo": ["guardian/nodo/"], "escucha": []}
ESCUCHA = {"puente": ["guardian/orden", "guardian/nodo/"], "panel": ["guardian/"], "nodo": [],
           "escucha": ["guardian/"]}
_claves: dict[str, str] = {}


def permitido(usuario: str | None, tema: str | None, accion) -> bool:
    reglas = (PUBLICA if accion == Action.PUBLISH else ESCUCHA).get(usuario or "", [])
    tema = (tema or "").replace("#", "")
    return any(tema.startswith(r) if r.endswith("/") else tema == r for r in reglas)


class ClavesPlugin(BaseAuthPlugin):
    async def authenticate(self, *, session) -> bool | None:
        import hmac
        esperada = _claves.get(session.username or "")
        return bool(esperada) and hmac.compare_digest(esperada, session.password or "")


class PermisosPlugin(BaseTopicPlugin):
    async def topic_filtering(self, *, session=None, topic=None, action=None) -> bool | None:
        return permitido(session.username if session else None, topic, action)


async def correr(cfg: Config, listo=None, parar: asyncio.Event | None = None) -> None:
    if not all(cfg.mqtt_claves.values()):
        raise SystemExit("Faltan las claves de MQTT. Corre primero: python -m guardian preparar")
    _claves.clear()
    _claves.update(cfg.mqtt_claves)
    for nombre in ("amqtt", "transitions"):
        logging.getLogger(nombre).setLevel(logging.ERROR)
    broker = Broker({
        "listeners": {"default": {"type": "tcp", "bind": f"{cfg.mqtt_host}:{cfg.mqtt_puerto}"}},
        "plugins": {"guardian.broker.ClavesPlugin": {}, "guardian.broker.PermisosPlugin": {}},
    })
    await broker.start()
    print(f"Broker MQTT en {cfg.mqtt_host}:{cfg.mqtt_puerto}")
    if listo:
        listo.set()
    try:
        await (parar or asyncio.Event()).wait()
    finally:
        await broker.shutdown()
