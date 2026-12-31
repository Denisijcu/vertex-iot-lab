"""Cliente MQTT común. Temas:

guardian/estado   una lectura cada 2 segundos     guardian/orden   órdenes firmadas por el Portero
guardian/evento   cada evento                     guardian/accion  qué hizo el puente con la orden
guardian/puente   conectado | desconectado        guardian/nodo/<nombre>  nodos WiFi (Lab 24)

No se retiene ningún mensaje: amqtt 0.12 le entrega los retenidos a cualquiera que se conecte,
aunque no tenga permiso para ese tema.
"""
import json

import paho.mqtt.client as paho

from .config import Config


def cliente(cfg: Config, usuario: str, *, temas=(), al_llegar=None, testamento=None) -> paho.Client:
    if not cfg.mqtt_claves.get(usuario):
        raise SystemExit("Faltan las claves de MQTT. Corre primero: python -m guardian preparar")
    c = paho.Client(paho.CallbackAPIVersion.VERSION2, client_id=f"guardian-{usuario}")
    c.username_pw_set(usuario, cfg.mqtt_claves[usuario])
    c.reconnect_delay_set(1, 15)
    if testamento:
        c.will_set(testamento[0], testamento[1], qos=1)

    def conectado(cli, _u, _f, codigo, _p):
        if codigo.is_failure:
            print(f"MQTT: no dejó entrar a '{usuario}' ({codigo})")
            return
        for tema in temas:
            cli.subscribe(tema, qos=1)
        if testamento:
            cli.publish(testamento[0], json.dumps({"valor": "conectado"}), qos=1)

    def mensaje(_c, _u, m):
        try:
            dato = json.loads(m.payload)
        except ValueError:
            return
        if isinstance(dato, dict):
            al_llegar(m.topic, dato)

    c.on_connect = conectado
    if al_llegar:
        c.on_message = mensaje
    host = "127.0.0.1" if cfg.mqtt_host == "0.0.0.0" else cfg.mqtt_host
    c.connect_async(host, cfg.mqtt_puerto, keepalive=20)
    c.loop_start()
    return c
