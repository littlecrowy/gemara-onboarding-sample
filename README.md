# Gemara Onboarding Self-Modeling Sample

[![Gemara Artifact Validation](https://github.com/littlecrowy/gemara-onboarding-sample/actions/workflows/ci.yml/badge.svg)](https://github.com/littlecrowy/gemara-onboarding-sample/actions/workflows/ci.yml)

A complete **Gemara v1.6.0** 7-layer self-modeling sample scoped to **cross-platform onboarding usability** of `/tutorials/first-control-catalog/`, paired with a cross-file reference integrity checker and CI verification across Ubuntu and Windows.

## Observed Facts vs. Proposed Artifacts

- **Observed friction ([gemaraproj/website#86](https://github.com/gemaraproj/website/issues/86)):** Captured in `threat-catalog.yaml` and `evaluation-log-baseline.yaml` from running `/tutorials/first-control-catalog/` verbatim on **Windows 11 (PowerShell 5.1)** using standalone **`cue v0.18.0`** with **no Go toolchain installed**.
- **Proposed fix ([gemaraproj/website#87](https://github.com/gemaraproj/website/pull/87)):** Verified in `evaluation-log-verified.yaml`.
- **Proposed governance model (Layers 1–4, 6–7):** Draft artifacts showing how Gemara can model, evaluate, enforce, and audit its own tutorial onboarding quality.

## Full 7-Layer Artifact Chain

```text
Layer 1: guidance-catalog.yaml        (GEMARA.ONBOARDING.GUI)
                ▲
Layer 2: capability-catalog.yaml      (GEMARA.ONBOARDING.CAP)
                ▲
         threat-catalog.yaml          (GEMARA.ONBOARDING.THR)
                ▲
         control-catalog.yaml         (GEMARA.ONBOARDING.CTL)
                ▲
Layer 3: policy.yaml                  (GEMARA.ONBOARDING.POL)
                ▲
Layer 4: mapping-document.yaml        (GEMARA.ONBOARDING.MAP)
                ▲
Layer 5: evaluation-log-baseline.yaml (Failed — before PR #87)
         evaluation-log-verified.yaml (Passed — after PR #87)
                ▲
Layer 6: enforcement-log.yaml         (GEMARA.ONBOARDING.ENF)
                ▲
Layer 7: audit-log.yaml               (GEMARA.ONBOARDING.AUD)
```

| File | Gemara Layer & Type | Purpose |
| :--- | :--- | :--- |
| `guidance-catalog.yaml` | Layer 1 · `GuidanceCatalog` | Overarching newcomer accessibility objectives for introductory tutorials |
| `capability-catalog.yaml` | Layer 2 · `CapabilityCatalog` | Expected cross-platform capabilities (Go-free CUE, PowerShell 5.1, error reading) |
| `threat-catalog.yaml` | Layer 2 · `ThreatCatalog` | Observed Windows / non-Go failure modes (`website#86`) |
| `control-catalog.yaml` | Layer 2 · `ControlCatalog` | Proposed authoring and verification controls mitigating each threat |
| `policy.yaml` | Layer 3 · `Policy` | Draft policy, assessment plans, and review gate for tutorial PRs |
| `mapping-document.yaml` | Layer 4 · `MappingDocument` | Maps Layer 2 controls (`CTL01`–`CTL04`) to Layer 1 guidance (`GUI01`) around the sensitive activity of maintaining `gemara.openssf.org` tutorials |
| `evaluation-log-baseline.yaml` | Layer 5 · `EvaluationLog` | Actual baseline evaluation on `website@main` (`result: Failed`) |
| `evaluation-log-verified.yaml` | Layer 5 · `EvaluationLog` | Verification evaluation after PR `#87` (`result: Passed`) |
| `enforcement-log.yaml` | Layer 6 · `EnforcementLog` | Records filing `#86` and opening `#87` in response to baseline findings |
| `audit-log.yaml` | Layer 7 · `AuditLog` | Audits baseline findings vs. PR `#87` verification evidence against `policy.yaml` |

## Published Artifact References (`v0.1.0`)

Per Gemara's spec design, published artifacts cross-reference immutable published versions rather than local development paths. Every `metadata.mapping-references` entry in this repo targets a version-tagged raw URL under release tag `v0.1.0` (`https://raw.githubusercontent.com/littlecrowy/gemara-onboarding-sample/v0.1.0/<artifact>.yaml`).

## Cross-File Reference Integrity Checker

`cue vet` validates each YAML file individually against the Gemara schema, so broken cross-file `reference-id`, `entry-id`, or version references pass single-file validation silently.

`scripts/check_refs.py` loads all artifacts in this repo, verifies that every `mapping-references` version and `https://.../v<version>/<artifact>.yaml` URL aligns with its target file, and checks every cross-file reference across Layers 1–7. `tests/test_check_refs.py` verifies both the valid repo chain and four negative mutation cases (missing `entry-id`, undeclared `reference-id`, version mismatch, and local/untagged `mapping-references` URL).

```powershell
pip install pyyaml pytest
python scripts/check_refs.py .
python -m pytest -v
```

## Validate All 10 Artifacts with `cue vet`

Tested on **Windows 11 (PowerShell 5.1)** and **Ubuntu** in CI using standalone **`cue v0.18.0`** against **`github.com/gemaraproj/gemara@v1.6.0`** (no Go installed):

```powershell
cue vet -c -d '#GuidanceCatalog'   github.com/gemaraproj/gemara@v1.6.0 guidance-catalog.yaml
cue vet -c -d '#CapabilityCatalog' github.com/gemaraproj/gemara@v1.6.0 capability-catalog.yaml
cue vet -c -d '#ThreatCatalog'     github.com/gemaraproj/gemara@v1.6.0 threat-catalog.yaml
cue vet -c -d '#ControlCatalog'    github.com/gemaraproj/gemara@v1.6.0 control-catalog.yaml
cue vet -c -d '#Policy'            github.com/gemaraproj/gemara@v1.6.0 policy.yaml
cue vet -c -d '#MappingDocument'   github.com/gemaraproj/gemara@v1.6.0 mapping-document.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-baseline.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-verified.yaml
cue vet -c -d '#EnforcementLog'    github.com/gemaraproj/gemara@v1.6.0 enforcement-log.yaml
cue vet -c -d '#AuditLog'          github.com/gemaraproj/gemara@v1.6.0 audit-log.yaml
```
