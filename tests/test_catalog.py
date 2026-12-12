import pytest
import yaml

from envgeo.catalog import load_catalog, missing_paths


def _write(tmp_path, entries):
    p = tmp_path / "c.yaml"
    p.write_text(yaml.safe_dump({"datasets": entries}), encoding="utf-8")
    return p


def test_valid_entry_loads(tmp_path):
    cat = load_catalog(_write(tmp_path, [
        {"id": "a", "name": "A", "path": "x", "trust_level": "observed"}]))
    assert cat["a"].crs == "unknown"


def test_bad_trust_level(tmp_path):
    with pytest.raises(ValueError):
        load_catalog(_write(tmp_path, [
            {"id": "a", "name": "A", "path": "x", "trust_level": "trusted"}]))


def test_missing_required_field(tmp_path):
    with pytest.raises(ValueError):
        load_catalog(_write(tmp_path, [{"id": "a", "name": "A", "trust_level": "observed"}]))


def test_duplicate_id(tmp_path):
    e = {"id": "a", "name": "A", "path": "x", "trust_level": "observed"}
    with pytest.raises(ValueError):
        load_catalog(_write(tmp_path, [e, e]))


def test_missing_paths(tmp_path):
    cat = load_catalog(_write(tmp_path, [
        {"id": "a", "name": "A", "path": "nope", "trust_level": "derived"}]))
    assert missing_paths(cat, root=tmp_path) == ["a"]


def test_real_catalog_is_unverified():
    assert load_catalog()["validated_grid_2001_2021"].trust_level == "unverified"