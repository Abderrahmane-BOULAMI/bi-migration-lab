"""Download the ERP extract (pinned commit, SHA-256 checked) or point to the committed sample."""
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

from .config import MANIFEST, RAW_DIR, SAMPLE_DIR


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest() -> dict:
    return json.loads(MANIFEST.read_text())


def download(force: bool = False) -> Path:
    """Fetch every file of the manifest into data/raw and verify its checksum."""
    m = manifest()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name, meta in m["files"].items():
        dest = RAW_DIR / name
        if dest.exists() and not force and sha256(dest) == meta["sha256"]:
            continue
        url = f"{m['base_url']}/{name}"
        print(f"downloading {name} ({meta['bytes'] / 1e6:.1f} MB)")
        with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
        got = sha256(dest)
        if got != meta["sha256"]:
            dest.unlink()
            raise ValueError(f"checksum mismatch for {name}: {got}")
    return RAW_DIR


def source_dir(sample: bool) -> Path:
    return SAMPLE_DIR if sample else download()
