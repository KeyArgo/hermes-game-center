"""The old ID's data folder is copied once into the new one and then left alone."""

from __future__ import annotations

import os
from pathlib import Path

from shelf.legacy_id import MARKER, adopt_legacy, legacy_entry


def _make_old(tmp_path: Path) -> Path:
    old = tmp_path / "hermes-gameshelf"
    (old / "nested" / "deep").mkdir(parents=True)
    (old / "save.json").write_text('{"coins": 7}')
    (old / "nested" / "data.db-wal").write_bytes(b"wal-bytes")
    (old / "nested" / "deep" / "settings.json").write_text('{"sfx": true}')
    return old


def _snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_copies_everything_and_leaves_old_alone(tmp_path: Path) -> None:
    old = _make_old(tmp_path)
    before = _snapshot(old)
    new = tmp_path / "hermes-game-center"

    assert adopt_legacy(old, new) is True
    assert _snapshot(old) == before
    assert (new / "save.json").read_text() == '{"coins": 7}'
    assert (new / "nested" / "data.db-wal").read_bytes() == b"wal-bytes"
    assert (new / "nested" / "deep" / "settings.json").read_text() == '{"sfx": true}'
    assert (new / MARKER).read_text() == f"copied from {old}\n"


def test_second_call_does_not_overwrite_changed_new_data(tmp_path: Path) -> None:
    old = _make_old(tmp_path)
    before = _snapshot(old)
    new = tmp_path / "hermes-game-center"
    assert adopt_legacy(old, new) is True
    (new / "save.json").write_text('{"coins": 99}')

    assert adopt_legacy(old, new) is False
    assert (new / "save.json").read_text() == '{"coins": 99}'
    assert _snapshot(old) == before


def test_empty_new_dir_gets_filled(tmp_path: Path) -> None:
    old = _make_old(tmp_path)
    new = tmp_path / "hermes-game-center"
    new.mkdir()

    assert adopt_legacy(old, new) is True
    assert (new / "save.json").exists() and (new / MARKER).exists()


def test_new_dir_with_content_is_never_touched(tmp_path: Path) -> None:
    old = _make_old(tmp_path)
    new = tmp_path / "hermes-game-center"
    new.mkdir()
    (new / "save.json").write_text("mine")
    before = _snapshot(new)

    assert adopt_legacy(old, new) is False
    assert _snapshot(new) == before
    assert not (new / MARKER).exists()


def test_missing_old_leaves_new_uncreated(tmp_path: Path) -> None:
    new = tmp_path / "hermes-game-center"

    assert adopt_legacy(tmp_path / "hermes-gameshelf", new) is False
    assert not new.exists()


def test_leftover_staging_from_same_pid_is_replaced(tmp_path: Path) -> None:
    old = _make_old(tmp_path)
    new = tmp_path / "hermes-game-center"
    staging = new.parent / f"{new.name}.moving-{os.getpid()}"
    staging.mkdir()
    (staging / "junk.txt").write_text("leftover")

    assert adopt_legacy(old, new) is True
    assert not staging.exists()
    assert not (new / "junk.txt").exists()
    assert (new / "save.json").exists()


def test_legacy_entry_prefers_new_key_then_old_then_empty() -> None:
    assert legacy_entry({"hermes-game-center": {"a": 1}, "hermes-gameshelf": {"b": 2}}) == {"a": 1}
    assert legacy_entry({"hermes-gameshelf": {"b": 2}}) == {"b": 2}
    assert legacy_entry({"hermes-game-center": {}, "hermes-gameshelf": {"b": 2}}) == {"b": 2}
    assert legacy_entry({}) == {}
