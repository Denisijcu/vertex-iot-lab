"""SQLite: lecturas cada 2 segundos, eventos cuando pasan y acciones pedidas al Portero.

La hora que manda es la de la PC (ts, segundos UTC). La del Mega se guarda aparte,
porque su reloj se atrasa y se para si la pila está gastada.
"""
import json
import sqlite3
import time
from pathlib import Path

ESQUEMA = """
CREATE TABLE IF NOT EXISTS lecturas(
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, hora_mega TEXT, datos TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS lecturas_ts ON lecturas(ts);
CREATE TABLE IF NOT EXISTS eventos(
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, tipo TEXT NOT NULL, valor TEXT, datos TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS eventos_ts ON eventos(ts);
CREATE INDEX IF NOT EXISTS eventos_tipo ON eventos(tipo, id);
CREATE TABLE IF NOT EXISTS acciones(
  id TEXT PRIMARY KEY, ts REAL NOT NULL, quien TEXT NOT NULL, accion TEXT NOT NULL, motivo TEXT,
  decision TEXT NOT NULL, regla TEXT NOT NULL, ts_fin REAL);
CREATE TABLE IF NOT EXISTS nodos(
  nodo TEXT PRIMARY KEY, ts REAL NOT NULL, datos TEXT NOT NULL);
"""


class Base:
    def __init__(self, ruta: Path, solo_lectura: bool = False):
        self.ruta = Path(ruta)
        self.solo_lectura = solo_lectura
        if not solo_lectura:
            with self._abrir() as c:
                c.execute("PRAGMA journal_mode=WAL")
                c.executescript(ESQUEMA)

    def _abrir(self) -> sqlite3.Connection:
        modo = "?mode=ro" if self.solo_lectura else ""
        c = sqlite3.connect(self.ruta.resolve().as_uri() + modo, uri=True, timeout=10, factory=_Conexion)
        c.row_factory = sqlite3.Row
        return c

    def leer(self, sql: str, *valores) -> list[dict]:
        with self._abrir() as c:
            return [dict(f) for f in c.execute(sql, valores)]

    def escribir(self, sql: str, *valores) -> int:
        with self._abrir() as c:
            return c.execute(sql, valores).lastrowid

    # Lecturas y eventos -------------------------------------------------
    def guardar(self, dato: dict, ts: float | None = None) -> tuple[str, int]:
        """Guarda una línea ya validada. Devuelve ('lectura' | 'evento', id)."""
        ts = ts or time.time()
        texto = json.dumps(dato, ensure_ascii=False)
        if "evento" in dato or "error" in dato:
            if "error" in dato:
                tipo, valor = "falla", dato["error"]
            else:
                tipo = dato["evento"]
                valor = next((dato[k] for k in ("valor", "nivel", "estado", "lab") if k in dato), None)
            valor = None if valor is None else str(valor)
            return "evento", self.escribir(
                "INSERT INTO eventos(ts,tipo,valor,datos) VALUES(?,?,?,?)", ts, tipo, valor, texto)
        return "lectura", self.escribir(
            "INSERT INTO lecturas(ts,hora_mega,datos) VALUES(?,?,?)", ts, dato.get("hora"), texto)

    def ultima(self) -> dict | None:
        filas = self.leer("SELECT * FROM lecturas ORDER BY id DESC LIMIT 1")
        return _con_datos(filas[0]) if filas else None

    def eventos(self, desde: float = 0, hasta: float | None = None, tipo: str | None = None,
                despues_de: int = 0, limite: int = 200) -> list[dict]:
        """Los más recientes del rango, en orden de llegada."""
        sql = "SELECT * FROM eventos WHERE ts>=? AND ts<=? AND id>?"
        valores = [desde, hasta if hasta is not None else 9e12, despues_de]
        if tipo:
            sql += " AND tipo=?"
            valores.append(tipo)
        filas = self.leer(sql + " ORDER BY id DESC LIMIT ?", *valores, limite)
        return [_con_datos(f) for f in reversed(filas)]

    def lecturas(self, desde: float, hasta: float | None = None, limite: int = 50000) -> list[dict]:
        filas = self.leer("SELECT * FROM lecturas WHERE ts>=? AND ts<=? ORDER BY id LIMIT ?",
                          desde, hasta if hasta is not None else 9e12, limite)
        return [_con_datos(f) for f in filas]

    def ultimo_evento(self, tipo: str, valor: str | None = None) -> dict | None:
        sql, valores = "SELECT * FROM eventos WHERE tipo=?", [tipo]
        if valor is not None:
            sql += " AND valor=?"
            valores.append(valor)
        filas = self.leer(sql + " ORDER BY id DESC LIMIT 1", *valores)
        return _con_datos(filas[0]) if filas else None

    def limpiar(self, dias: int = 30) -> int:
        """Borra lecturas viejas. Los eventos y las acciones se quedan."""
        with self._abrir() as c:
            return c.execute("DELETE FROM lecturas WHERE ts<?", (time.time() - dias * 86400,)).rowcount

    def guardar_nodo(self, nodo: str, datos: dict) -> None:
        self.escribir("INSERT INTO nodos VALUES(?,?,?) ON CONFLICT(nodo) DO UPDATE SET ts=excluded.ts,"
                      "datos=excluded.datos", nodo, time.time(), json.dumps(datos, ensure_ascii=False))

    def nodos(self) -> list[dict]:
        return [_con_datos(f) for f in self.leer("SELECT * FROM nodos ORDER BY nodo")]


class _Conexion(sqlite3.Connection):
    """El with de sqlite3 no cierra la conexión, y en Windows eso deja el archivo ocupado."""
    def __exit__(self, *a):
        try:
            return super().__exit__(*a)
        finally:
            self.close()


def _con_datos(fila: dict) -> dict:
    return {**fila, "datos": json.loads(fila["datos"])}
