"""Put the models and the dictionary in models/, from the repository's branch `models` (kept apart
so that the code stays small to download). usage: python packaging/get_models.py FOLDER_OF_PARTS"""
import hashlib
import io
import sys
import zipfile
from pathlib import Path

parts = sorted(Path(sys.argv[1]).glob("models.zip.*"))
data = b"".join(p.read_bytes() for p in parts)
want = (Path(sys.argv[1]) / "SHA256").read_text().split()[0]
if hashlib.sha256(data).hexdigest() != want:
    sys.exit("the parts are damaged or incomplete")
out = Path(__file__).resolve().parent.parent / "models"
zipfile.ZipFile(io.BytesIO(data)).extractall(out)
print("models in", out)
