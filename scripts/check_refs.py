"""Validate cross-file reference and version integrity across local Gemara YAML artifacts."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Artifact:
    """Loaded Gemara YAML artifact and its indexed entry IDs."""

    path: Path
    artifact_id: str
    artifact_type: str
    version: str
    mapping_refs: dict[str, str]
    mapping_ref_urls: dict[str, str]
    entry_ids: set[str]
    data: dict[str, Any]


def _collect_entry_ids(data: dict[str, Any]) -> set[str]:
    """Collect all addressable entry IDs declared or recorded within an artifact."""
    ids: set[str] = set()

    for g in data.get("guidelines") or []:
        if gid := g.get("id"):
            ids.add(gid)
        for st in g.get("statements") or []:
            if sid := st.get("id"):
                ids.add(sid)

    for cap in data.get("capabilities") or []:
        if cid := cap.get("id"):
            ids.add(cid)

    for thr in data.get("threats") or []:
        if tid := thr.get("id"):
            ids.add(tid)

    for ctl in data.get("controls") or []:
        if cid := ctl.get("id"):
            ids.add(cid)
        for ar in ctl.get("assessment-requirements") or []:
            if aid := ar.get("id"):
                ids.add(aid)

    adherence = data.get("adherence") or {}
    for key in ("evaluation-methods", "enforcement-methods", "assessment-plans"):
        for item in adherence.get(key) or []:
            if iid := item.get("id"):
                ids.add(iid)
            for em in item.get("evaluation-methods") or []:
                if eid := em.get("id"):
                    ids.add(eid)

    for m in data.get("mappings") or []:
        if mid := m.get("id"):
            ids.add(mid)

    for ev in data.get("evaluations") or []:
        ctl = ev.get("control") or {}
        if eid := ctl.get("entry-id"):
            ids.add(eid)

    for res in data.get("results") or []:
        if rid := res.get("id"):
            ids.add(rid)

    return ids


def load_artifacts(root: Path) -> tuple[dict[str, Artifact], list[str]]:
    """Load all Gemara artifacts directly under root."""
    artifacts: dict[str, Artifact] = {}
    errors: list[str] = []

    for path in sorted(root.glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            continue
        meta = raw.get("metadata")
        if not isinstance(meta, dict) or "id" not in meta or "type" not in meta:
            continue

        aid = str(meta["id"])
        atype = str(meta["type"])
        version = str(meta.get("version", ""))
        refs: dict[str, str] = {}
        ref_urls: dict[str, str] = {}
        for ref in meta.get("mapping-references") or []:
            if isinstance(ref, dict) and "id" in ref:
                rid = str(ref["id"])
                refs[rid] = str(ref.get("version", ""))
                ref_urls[rid] = str(ref.get("url", ""))

        if aid in artifacts:
            errors.append(f"{path.name}: duplicate metadata.id '{aid}' (also in {artifacts[aid].path.name})")
            continue

        artifacts[aid] = Artifact(
            path=path,
            artifact_id=aid,
            artifact_type=atype,
            version=version,
            mapping_refs=refs,
            mapping_ref_urls=ref_urls,
            entry_ids=_collect_entry_ids(raw),
            data=raw,
        )

    return artifacts, errors


def _check_ref(
    art: Artifact,
    location: str,
    ref_id: str | None,
    entry_id: str | None,
    artifacts: dict[str, Artifact],
    errors: list[str],
) -> None:
    """Verify ref_id is declared in mapping-references, exists locally, and contains entry_id."""
    fname = art.path.name
    if not ref_id:
        errors.append(f"{fname}: {location} is missing reference-id")
        return
    if ref_id not in art.mapping_refs:
        errors.append(f"{fname}: {location} uses undeclared reference-id '{ref_id}'")
        return
    target = artifacts.get(ref_id)
    if target is None:
        errors.append(f"{fname}: {location} points to unknown artifact '{ref_id}'")
        return
    if entry_id is not None and entry_id not in target.entry_ids:
        errors.append(
            f"{fname}: {location} references missing entry-id '{entry_id}' in '{ref_id}' ({target.path.name})"
        )


def _check_multi_entry_list(
    art: Artifact,
    location: str,
    items: list[dict[str, Any]] | None,
    artifacts: dict[str, Artifact],
    errors: list[str],
) -> None:
    """Validate MultiEntryMapping lists (used in threats, controls, audit criteria-reference)."""
    for idx, item in enumerate(items or []):
        ref_id = item.get("reference-id")
        entries = item.get("entries") or []
        if not entries:
            _check_ref(art, f"{location}[{idx}]", ref_id, None, artifacts, errors)
        for e_idx, entry in enumerate(entries):
            _check_ref(
                art,
                f"{location}[{idx}].entries[{e_idx}]",
                ref_id,
                entry.get("reference-id"),
                artifacts,
                errors,
            )


def _check_mapping_document(
    art: Artifact,
    artifacts: dict[str, Artifact],
    errors: list[str],
) -> None:
    """Validate source-reference, target-reference, and mapped entry IDs in a MappingDocument."""
    data = art.data
    src_ref = data.get("source-reference") or {}
    tgt_ref = data.get("target-reference") or {}
    src_id = src_ref.get("reference-id")
    tgt_id = tgt_ref.get("reference-id")

    _check_ref(art, "source-reference", src_id, None, artifacts, errors)
    _check_ref(art, "target-reference", tgt_id, None, artifacts, errors)

    for idx, mapping in enumerate(data.get("mappings") or []):
        _check_ref(art, f"mappings[{idx}].source", src_id, mapping.get("source"), artifacts, errors)
        for t_idx, tgt in enumerate(mapping.get("targets") or []):
            _check_ref(
                art,
                f"mappings[{idx}].targets[{t_idx}]",
                tgt_id,
                tgt.get("entry-id"),
                artifacts,
                errors,
            )


def validate_cross_references(root: Path) -> tuple[int, list[str]]:
    """Validate all cross-file references and versions under root."""
    artifacts, errors = load_artifacts(root)
    if not artifacts:
        return 0, [f"No Gemara YAML artifacts found in {root}"]

    for art in artifacts.values():
        data = art.data

        # 1. Check mapping-references versions and published URLs against loaded artifacts.
        for ref_id, declared_ver in art.mapping_refs.items():
            target = artifacts.get(ref_id)
            if target is None:
                errors.append(f"{art.path.name}: mapping-references declares unknown artifact '{ref_id}'")
                continue
            if declared_ver and target.version and declared_ver != target.version:
                errors.append(
                    f"{art.path.name}: mapping-references version mismatch for '{ref_id}' "
                    f"(declared '{declared_ver}', actual '{target.version}')"
                )
            ref_url = art.mapping_ref_urls.get(ref_id, "")
            expected_suffix = f"/v{target.version}/{target.path.name}"
            if not ref_url.startswith("https://") or not ref_url.endswith(expected_suffix):
                errors.append(
                    f"{art.path.name}: mapping-references url for '{ref_id}' must start with "
                    f"'https://' and end with '{expected_suffix}' (got '{ref_url or '<missing>'}')"
                )

        # 2. Layer 2 threat -> capability and control -> guidance/threat mappings.
        for idx, thr in enumerate(data.get("threats") or []):
            _check_multi_entry_list(
                art, f"threats[{idx}].capabilities", thr.get("capabilities"), artifacts, errors
            )
        for idx, ctl in enumerate(data.get("controls") or []):
            _check_multi_entry_list(
                art, f"controls[{idx}].guidelines", ctl.get("guidelines"), artifacts, errors
            )
            _check_multi_entry_list(
                art, f"controls[{idx}].threats", ctl.get("threats"), artifacts, errors
            )

        # 3. Layer 3 policy imports.
        imports = data.get("imports") or {}
        for section in ("policies", "catalogs", "guidance"):
            for idx, imp in enumerate(imports.get(section) or []):
                _check_ref(art, f"imports.{section}[{idx}]", imp.get("reference-id"), None, artifacts, errors)

        # 4. Layer 4 mapping document.
        if art.artifact_type == "MappingDocument":
            _check_mapping_document(art, artifacts, errors)

        # 5. Layer 5 evaluation log.
        for idx, ev in enumerate(data.get("evaluations") or []):
            ctl = ev.get("control") or {}
            _check_ref(
                art,
                f"evaluations[{idx}].control",
                ctl.get("reference-id"),
                ctl.get("entry-id"),
                artifacts,
                errors,
            )
            for a_idx, alog in enumerate(ev.get("assessment-logs") or []):
                req = alog.get("requirement") or {}
                _check_ref(
                    art,
                    f"evaluations[{idx}].assessment-logs[{a_idx}].requirement",
                    req.get("reference-id"),
                    req.get("entry-id"),
                    artifacts,
                    errors,
                )
                if plan := alog.get("plan"):
                    _check_ref(
                        art,
                        f"evaluations[{idx}].assessment-logs[{a_idx}].plan",
                        plan.get("reference-id"),
                        plan.get("entry-id"),
                        artifacts,
                        errors,
                    )

        # 6. Layer 6 enforcement log.
        for idx, act in enumerate(data.get("actions") or []):
            method = act.get("method") or {}
            _check_ref(
                art,
                f"actions[{idx}].method",
                method.get("reference-id"),
                method.get("entry-id"),
                artifacts,
                errors,
            )
            just = act.get("justification") or {}
            for j_idx, ass in enumerate(just.get("assessments") or []):
                for field in ("requirement", "plan", "log"):
                    if ref_obj := ass.get(field):
                        _check_ref(
                            art,
                            f"actions[{idx}].justification.assessments[{j_idx}].{field}",
                            ref_obj.get("reference-id"),
                            ref_obj.get("entry-id"),
                            artifacts,
                            errors,
                        )

        # 7. Layer 7 audit log.
        for idx, crit in enumerate(data.get("criteria") or []):
            _check_ref(art, f"criteria[{idx}]", crit.get("reference-id"), None, artifacts, errors)
        for idx, res in enumerate(data.get("results") or []):
            if cref := res.get("criteria-reference"):
                _check_multi_entry_list(art, f"results[{idx}].criteria-reference", [cref], artifacts, errors)
            for e_idx, ev in enumerate(res.get("evidence") or []):
                if src := ev.get("source"):
                    _check_ref(
                        art,
                        f"results[{idx}].evidence[{e_idx}].source",
                        src.get("reference-id"),
                        src.get("entry-id"),
                        artifacts,
                        errors,
                    )

    return len(artifacts), errors


def main(argv: list[str]) -> int:
    """CLI entrypoint."""
    root = Path(argv[1]) if len(argv) > 1 else Path(".")
    count, errors = validate_cross_references(root)
    if errors:
        print(f"Cross-file validation FAILED ({len(errors)} error(s) across {count} artifacts):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(f"Cross-file validation PASSED ({count} artifacts checked, 0 errors).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
