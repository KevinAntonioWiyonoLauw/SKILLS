"""_manifest.py -- catatan pemasangan: sumber mana, versi berapa.

Dipakai oleh install.py dan update.py. Disimpan di sebelah opencode.json
supaya ikut pindah bila pengguna memakai config proyek.

Bentuk:
{
  "version": 1,
  "updated": "2026-12-07T20:00:00+00:00",
  "sources": {
    "G:/Project/SKILLS/skills": {
      "registered": "2026-12-07T20:00:00+00:00",
      "skills": {"nulis-id": "1.0.0+a3f9c2b1d4e5"}
    }
  }
}
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

NAME = "skills-manifest.json"


def path_for(config_path: str | Path) -> Path:
    """Manifest tinggal di folder yang sama dengan opencode.json."""
    p = Path(config_path).expanduser()
    return p.parent / NAME


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalise(source: str) -> str:
    s = str(source).strip()
    if not s.startswith(("http://", "https://")):
        s = s.replace("\\", "/")
    return s.rstrip("/")


def load(path: str | Path) -> dict:
    p = Path(path)
    if not p.exists():
        return {"version": 1, "updated": "", "sources": {}}
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError):
        return {"version": 1, "updated": "", "sources": {}}
    if not isinstance(data, dict):
        return {"version": 1, "updated": "", "sources": {}}
    data.setdefault("version", 1)
    data.setdefault("updated", "")
    data.setdefault("sources", {})
    return data


def save(path: str | Path, data: dict) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data["updated"] = now()
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8")


def record(data: dict, source: str, versions: dict[str, str]) -> dict:
    """Catat/segarkan satu sumber tanpa menyentuh sumber lain."""
    key = normalise(source)
    existing = data["sources"].get(key, {})
    data["sources"][key] = {
        "registered": existing.get("registered") or now(),
        "checked": now(),
        "skills": dict(sorted(versions.items())),
    }
    return data


def forget(data: dict, source: str) -> dict:
    data["sources"].pop(normalise(source), None)
    return data


# --------------------------------------------------------------------------
# Membaca katalog
# --------------------------------------------------------------------------


def index_of(source: str, timeout: int = 15) -> dict | None:
    """Ambil index.json dari sumber lokal atau HTTP. None bila gagal."""
    src = normalise(source)
    if src.startswith(("http://", "https://")):
        url = src + "/index.json"
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, ValueError, OSError):
            return None

    p = Path(src) / "index.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError):
        return None


def versions_of(index: dict | None) -> dict[str, str]:
    """{'nulis-id': '1.0.0+a3f9', ...} dari sebuah index.json."""
    if not isinstance(index, dict):
        return {}
    out: dict[str, str] = {}
    for entry in index.get("skills", []):
        if isinstance(entry, dict) and entry.get("name"):
            out[str(entry["name"])] = str(entry.get("version", ""))
    return out


def semver_of(version: str) -> str:
    return version.split("+", 1)[0] if version else ""


def hash_of(version: str) -> str:
    return version.split("+", 1)[1] if "+" in (version or "") else ""