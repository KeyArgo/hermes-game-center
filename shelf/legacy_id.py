"""The plugin's ID changed from "hermes-gameshelf" to "hermes-game-center" in 1.0.2; on first
use the old data folder is copied into the new one so saves, coins and settings carry over. The
old folder is never changed or deleted."""

from __future__ import annotations

import logging
import os
import shutil
from pathlib import Path

PLUGIN_ID = "hermes-game-center"
LEGACY_ID = "hermes-gameshelf"
MARKER = ".moved-from-hermes-gameshelf"

log = logging.getLogger(__name__)


def adopt_legacy(old: Path, new: Path) -> bool:
    old, new = Path(old), Path(new)
    if not old.is_dir() or (new / MARKER).exists():
        return False
    if new.exists() and (not new.is_dir() or any(new.iterdir())):
        return False
    new.parent.mkdir(parents=True, exist_ok=True)
    staging = new.parent / f"{new.name}.moving-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging, ignore_errors=True)
    shutil.copytree(old, staging)
    (staging / MARKER).write_text(f"copied from {old}\n")
    if new.exists():
        try:
            new.rmdir()
        except FileNotFoundError:
            pass
    try:
        os.rename(staging, new)
    except OSError:
        if new.exists() and (not new.is_dir() or any(new.iterdir())):
            shutil.rmtree(staging, ignore_errors=True)
            return False
        raise
    log.info("adopted legacy data from %s into %s", old, new)
    return True


def data_dir() -> Path:
    from hermes_constants import get_hermes_home
    from plugins.plugin_storage import plugin_data_dir

    base = Path(get_hermes_home()) / "plugin-data"
    try:
        adopt_legacy(base / LEGACY_ID, base / PLUGIN_ID)
    except OSError:
        log.warning("could not adopt legacy game data", exc_info=True)
    return plugin_data_dir(PLUGIN_ID)


def legacy_entry(entries: dict) -> dict:
    return entries.get(PLUGIN_ID) or entries.get(LEGACY_ID) or {}
