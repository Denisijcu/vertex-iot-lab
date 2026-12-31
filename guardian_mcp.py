"""Arranque del servidor MCP para LM Studio, que no deja escoger la carpeta de trabajo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from guardian.servidor_mcp import correr  # noqa: E402

correr()
