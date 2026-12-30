"""Check the public repository identity and Sidecar defaults."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIDECAR = ROOT / ".docxology"


def test_public_manifest_identifies_the_film_repository() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    name = "bond-" + project["project"]["name"]
    manifest = tomllib.loads((SIDECAR / "manifest.toml").read_text(encoding="utf-8"))
    assert manifest == {
        "schema_version": 1,
        "repo_id": name,
        "repo_name": name,
        "owner": "",
        "orcid": "",
        "tags": [],
        "license_note": "",
    }


def test_plain_lock_has_no_recipients_or_sealed_files() -> None:
    lock = tomllib.loads((SIDECAR / ".sidecar-lock.toml").read_text(encoding="utf-8"))
    assert lock == {
        "schema_version": 2,
        "mode": "plain",
        "recipients": [],
        "sealed_files": {},
        "recipient_meta": {},
    }
