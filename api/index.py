"""Entrada de PRPagos (web) en Vercel.

Vercel ejecuta este archivo como función de Python. La app real vive en web/app/ : aquí solo se prepara el entorno y se importa.

La billetera de Oracle no está en Git: llega en la variable ORACLE_WALLET_B64 (tar.gz en base64
con ewallet.pem, tnsnames.ora y sqlnet.ora) y se extrae en /tmp, la única carpeta escribible.
"""
import base64
import io
import os
import sys
import tarfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / "web"

_wallet = os.environ.get("ORACLE_WALLET_B64")
if _wallet:
    destino = Path("/tmp/wallet")
    if not (destino / "ewallet.pem").exists():
        destino.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(base64.b64decode(_wallet)), mode="r:gz") as tar:
            tar.extractall(destino, filter="data")
    os.environ["WALLET_PATH"] = str(destino)

# La app usa rutas relativas a web/ (app/static, app/templates).
os.chdir(WEB)
sys.path.insert(0, str(WEB))

from app.main import app  # noqa: E402,F401
