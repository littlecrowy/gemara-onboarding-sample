"""Regression tests for Gemara cross-file reference integrity checker."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_refs import validate_cross_references  # noqa: E402


def _copy_yaml_artifacts(tmp_path: Path) -> Path:
    for p in ROOT.glob("*.yaml"):
        shutil.copy2(p, tmp_path / p.name)
    return tmp_path


def test_repo_artifacts_pass() -> None:
    count, errors = validate_cross_references(ROOT)
    assert count == 11
    assert errors == []


def test_missing_entry_id_detected(tmp_path: Path) -> None:
    work = _copy_yaml_artifacts(tmp_path)
    threat_file = work / "threat-catalog.yaml"
    threat_file.write_text(
        threat_file.read_text(encoding="utf-8").replace(
            "GEMARA.ONBOARDING.CAP01", "GEMARA.ONBOARDING.CAP99"
        ),
        encoding="utf-8",
    )
    _, errors = validate_cross_references(work)
    assert any("GEMARA.ONBOARDING.CAP99" in e for e in errors)


def test_undeclared_mapping_reference_detected(tmp_path: Path) -> None:
    work = _copy_yaml_artifacts(tmp_path)
    control_file = work / "control-catalog.yaml"
    control_file.write_text(
        control_file.read_text(encoding="utf-8").replace(
            "reference-id: GEMARA.ONBOARDING.GUI", "reference-id: GEMARA.ONBOARDING.MISSING", 1
        ),
        encoding="utf-8",
    )
    _, errors = validate_cross_references(work)
    assert any("GEMARA.ONBOARDING.MISSING" in e for e in errors)


def test_version_mismatch_detected(tmp_path: Path) -> None:
    work = _copy_yaml_artifacts(tmp_path)
    policy_file = work / "policy.yaml"
    policy_file.write_text(
        policy_file.read_text(encoding="utf-8").replace("version: 0.1.0", "version: 9.9.9", 2),
        encoding="utf-8",
    )
    _, errors = validate_cross_references(work)
    assert any("version mismatch" in e for e in errors)


def test_local_or_untagged_mapping_url_detected(tmp_path: Path) -> None:
    work = _copy_yaml_artifacts(tmp_path)
    threat_file = work / "threat-catalog.yaml"
    threat_file.write_text(
        threat_file.read_text(encoding="utf-8").replace(
            "https://raw.githubusercontent.com/littlecrowy/gemara-onboarding-sample/v0.1.0/capability-catalog.yaml",
            "./capability-catalog.yaml",
            1,
        ),
        encoding="utf-8",
    )
    _, errors = validate_cross_references(work)
    assert any("mapping-references url" in e for e in errors)


def test_minimal_broken_ref_example_fails_checker() -> None:
    count, errors = validate_cross_references(ROOT / "examples" / "broken-ref")
    assert count == 2
    assert any("MINIMAL.CTL99" in e for e in errors)
    assert any("MINIMAL.CTL99.AR01" in e for e in errors)
