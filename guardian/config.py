"""Configuración. Todo sale del archivo .env de la raíz, que no viaja al repositorio."""
import os
import secrets
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
USUARIOS = ("puente", "panel", "nodo", "escucha")


def _leer_env(ruta: Path) -> dict[str, str]:
    datos = {}
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                datos[clave.strip()] = valor.strip()
    return datos


@dataclass
class Config:
    puerto: str
    baudios: int
    datos: Path
    mqtt_host: str
    mqtt_puerto: int
    mqtt_claves: dict[str, str]
    clave_portero: str
    panel_puerto: int
    modelo_url: str
    modelo: str
    modelo_espera: int

    @property
    def base(self) -> Path:
        return self.datos / "guardian.db"

    @property
    def operador(self) -> Path:
        return self.datos / "operador.json"


def cargar(ruta: Path | None = None) -> Config:
    env = {**_leer_env(ruta or RAIZ / ".env"), **os.environ}
    datos = Path(env.get("GUARDIAN_DATOS", str(RAIZ / "data")))
    datos.mkdir(parents=True, exist_ok=True)
    return Config(
        puerto=env.get("GUARDIAN_PUERTO", "COM3"),
        baudios=int(env.get("GUARDIAN_BAUDIOS", "115200")),
        datos=datos,
        mqtt_host=env.get("GUARDIAN_MQTT_HOST", "127.0.0.1"),
        mqtt_puerto=int(env.get("GUARDIAN_MQTT_PUERTO", "1883")),
        mqtt_claves={u: env.get(f"GUARDIAN_MQTT_{u.upper()}", "") for u in USUARIOS},
        clave_portero=env.get("GUARDIAN_CLAVE_PORTERO", ""),
        panel_puerto=int(env.get("GUARDIAN_PANEL_PUERTO", "8095")),
        modelo_url=env.get("GUARDIAN_MODELO_URL", "http://127.0.0.1:1234/v1"),
        modelo=env.get("GUARDIAN_MODELO", "google/gemma-4-12b-qat"),
        modelo_espera=int(env.get("GUARDIAN_MODELO_ESPERA", "300")),
    )


def preparar(ruta: Path | None = None) -> bool:
    """Crea el .env con claves al azar. Si ya existe, no lo toca."""
    ruta = ruta or RAIZ / ".env"
    if ruta.exists():
        return False
    lineas = [
        "# Guardián IoT. Este archivo tiene claves: no lo subas ni lo compartas.",
        "# COM3 es el Mega. SIMULADOR trabaja sin placa. SIMULADOR:incidente repite un robo de prueba.",
        "GUARDIAN_PUERTO=COM3",
        "",
        "# Con 127.0.0.1 el MQTT solo se oye en esta PC. Para el nodo WiFi (Lab 24), la dirección de",
        "# tu zona con cobertura inalámbrica, casi siempre 192.168.137.1. No pongas 0.0.0.0 en un WiFi público.",
        "GUARDIAN_MQTT_HOST=127.0.0.1",
        "GUARDIAN_MQTT_PUERTO=1883",
    ]
    lineas += [f"GUARDIAN_MQTT_{u.upper()}={secrets.token_urlsafe(18)}" for u in USUARIOS]
    lineas += [
        "",
        "# Con esta clave el Portero firma cada orden. El puente no obedece nada sin su firma.",
        f"GUARDIAN_CLAVE_PORTERO={secrets.token_hex(32)}",
        "",
        "GUARDIAN_PANEL_PUERTO=8095",
        "",
        "# LM Studio, o el proxy de V-SRT si quieres pasar por él",
        "GUARDIAN_MODELO_URL=http://127.0.0.1:1234/v1",
        "GUARDIAN_MODELO=google/gemma-4-12b-qat",
    ]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return True
