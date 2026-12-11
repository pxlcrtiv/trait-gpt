"""Tests for the shared HF cache completeness helper."""

from trait_gpt.hf_cache import (
    cache_dir_for,
    hub_cache_dir,
    model_cached,
    model_cached_by_id,
)


def test_missing_marker_not_cached(tmp_path) -> None:
    assert not model_cached(tmp_path / "nope", "pytorch_model.bin")


def test_partial_download_not_cached(tmp_path) -> None:
    marker = tmp_path / "hub" / "models--x"
    (marker / "snapshots" / "partial").mkdir(parents=True)
    (marker / "snapshots" / "partial" / "pytorch_model.bin.incomplete").write_text("x")
    assert not model_cached(marker, "pytorch_model.bin")


def test_committed_weights_cached(tmp_path) -> None:
    marker = tmp_path / "hub" / "models--x"
    snap = marker / "snapshots" / "final"
    snap.mkdir(parents=True)
    (snap / "pytorch_model.bin").write_bytes(b"weights")
    assert model_cached(marker, "pytorch_model.bin")



def test_weights_plus_incomplete_rejected(tmp_path) -> None:
    marker = tmp_path / "hub" / "models--x"
    snap = marker / "snapshots" / "final"
    snap.mkdir(parents=True)
    (snap / "pytorch_model.bin").write_bytes(b"weights")
    (snap / "pytorch_model.bin.incomplete").write_text("x")
    assert not model_cached(marker, "pytorch_model.bin")


def test_empty_snapshot_dir_not_cached(tmp_path) -> None:
    marker = tmp_path / "hub" / "models--x"
    (marker / "snapshots" / "empty").mkdir(parents=True)
    assert not model_cached(marker, "pytorch_model.bin")


def test_cache_dir_for_encodes_owner_and_name(tmp_path) -> None:
    hub = tmp_path / "hub"
    assert cache_dir_for("openai/clip-vit-base-patch32", hub_cache=hub) == (
        hub / "models--openai--clip-vit-base-patch32"
    )
    assert cache_dir_for("bert-base-uncased", hub_cache=hub) == (
        hub / "models--bert-base-uncased"
    )


def test_hub_cache_dir_env_precedence(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path / "explicit"))
    monkeypatch.setenv("HF_HOME", str(tmp_path / "home"))
    assert hub_cache_dir() == tmp_path / "explicit"

    monkeypatch.delenv("HF_HUB_CACHE")
    assert hub_cache_dir() == tmp_path / "home" / "hub"


def test_model_cached_by_id_end_to_end(tmp_path) -> None:
    hub = tmp_path / "hub"
    assert not model_cached_by_id("owner/model", hub_cache=hub)

    marker = hub / "models--owner--model"
    snap = marker / "snapshots" / "partial"
    snap.mkdir(parents=True)
    (snap / "pytorch_model.bin.incomplete").write_text("x")
    assert not model_cached_by_id("owner/model", hub_cache=hub)

    (snap / "pytorch_model.bin").write_bytes(b"weights")
    (snap / "pytorch_model.bin.incomplete").unlink()
    assert model_cached_by_id("owner/model", hub_cache=hub)
