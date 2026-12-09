# Gemara Onboarding Self-Modeling Sample

[![Gemara Artifact Validation](https://github.com/littlecrowy/gemara-onboarding-sample/actions/workflows/ci.yml/badge.svg)](https://github.com/littlecrowy/gemara-onboarding-sample/actions/workflows/ci.yml)

A **Gemara v1.6.0** 7-layer self-modeling sample scoped to **cross-platform onboarding usability** of `/tutorials/first-control-catalog/`, paired with a cross-file reference integrity checker, a Go SDK consistency test suite (`github.com/gemaraproj/go-gemara@v0.13.0`), an onboarding friction log ([`FRICTION_LOG.md`](FRICTION_LOG.md)), and CI verification across Ubuntu and Windows.

## Observed Facts vs. Proposed Artifacts

- **Observed friction ([gemaraproj/website#86](https://github.com/gemaraproj/website/issues/86)):** Captured in `FRICTION_LOG.md`, `threat-catalog.yaml`, and `evaluation-log-baseline.yaml` from running `/tutorials/first-control-catalog/` verbatim on **Windows 11 (PowerShell 5.1)** using standalone **`cue v0.18.0`** with **no Go toolchain installed**.
- **Proposed fix ([gemaraproj/website#87](https://github.com/gemaraproj/website/pull/87)):** Verified in `evaluation-log-verified.yaml`.
- **Observed Go SDK vs. Schema behavior ([`go-sdk-check/`](go-sdk-check/)):** Captured in `evaluation-log-sdk.yaml` using `go1.26.12` and `github.com/gemaraproj/go-gemara@v0.13.0`.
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
         evaluation-log-sdk.yaml      (Needs Review — go-gemara@v0.13.0 vs v1.6.0)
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
| `evaluation-log-sdk.yaml` | Layer 5 · `EvaluationLog` | Observed `go-gemara@v0.13.0` vs. `gemara@v1.6.0` consistency results (`result: Needs Review`) |
| `enforcement-log.yaml` | Layer 6 · `EnforcementLog` | Draft model exploring how filing `#86` and opening `#87` map to Layer 6 enforcement actions |
| `audit-log.yaml` | Layer 7 · `AuditLog` | Audits baseline findings vs. PR `#87` verification evidence against `policy.yaml` |

## Go SDK (`go-gemara@v0.13.0`) Consistency Check

[`go-sdk-check/sdk_consistency_test.go`](go-sdk-check/sdk_consistency_test.go) exercises `github.com/gemaraproj/go-gemara@v0.13.0` against the repo's Gemara `v1.6.0` artifacts and intentional failure cases:

| Capability | `cue vet -c` (`v1.6.0`) | `go-gemara@v0.13.0` (`Load`/`Decode`) | `scripts/check_refs.py` |
| :--- | :--- | :--- | :--- |
| Single-file field shape & types | Enforced | Unmarshals known fields | Parses metadata & refs |
| Rejects unknown top-level fields | Enforced (`-c` closed structs) | Silently ignored/dropped by design | Not checked |
| Rejects CUE rules (`_groupValidation` typo `EXAMPLE.WEB.ACESS`) | **Caught** | **Accepted (`err == nil`)** | Not checked |
| Cross-file `entry-id` / `version` / URL alignment | Not checked | Not checked | **Caught** |
| Schema version alignment | `v1.6.0` | `SchemaVersion = v1.5.0` | Version-agnostic |

```powershell
cd go-sdk-check
go test -v ./...
```

## Minimal Counterexample (`examples/broken-ref/`) & Checker Limitations

`examples/broken-ref/` contains a minimal two-file pair (`control-catalog.yaml` declaring only `MINIMAL.CTL01` and `evaluation-log-broken.yaml` referencing `MINIMAL.CTL99`):

- Both files **pass** `cue vet -c` (exit `0`) and **load cleanly** via `gemara.Load[...]` (`err == nil`).
- `python scripts/check_refs.py examples/broken-ref` **fails** (exit `1`), catching both missing `entry-id` references (`MINIMAL.CTL99` and `MINIMAL.CTL99.AR01`).

### Scope, Limitations, and Potential False Positives of `scripts/check_refs.py`

- **Single-directory assumption:** Loads `*.yaml` only from the target directory root; it does not resolve remote HTTPS URLs or parent/sibling directories, so external upstream catalogs not co-located locally trigger `"points to unknown artifact"` even if reachable over HTTPS (false positive when referencing remote catalogs).
- **Schema-shape vs. semantic coupling:** Covers the fields used in this 7-layer sample (Layers 1–7); new Layer fields added in future Gemara versions are not indexed until explicitly added to `_collect_entry_ids` and `validate_cross_references`.
- **URL convention opinion:** Enforces `https://.../v<version>/<artifact>.yaml` in `mapping-references` to align with this sample's `v0.1.0` tagging convention, which would flag valid non-version-suffixed endpoints elsewhere.
- **Open architectural question:** Should cross-artifact `reference-id` / `entry-id` validation live in multi-file CUE evaluation, inside `go-gemara` (e.g., via `bundle` / resolver helpers), or in a standalone linter?

## Published Artifact References (`v0.1.0`)

Per Gemara's spec design, published artifacts cross-reference immutable published versions rather than local development paths. Every `metadata.mapping-references` entry in the root artifacts targets `v0.1.0` (`https://raw.githubusercontent.com/littlecrowy/gemara-onboarding-sample/v0.1.0/<artifact>.yaml`).

## Cross-File Reference Integrity Checker

```powershell
pip install pyyaml pytest
python scripts/check_refs.py .
python scripts/check_refs.py examples/broken-ref   # expected exit 1
python -m pytest -v
```

## Validate All 11 Root Artifacts with `cue vet`

Tested on **Windows 11 (PowerShell 5.1)** using standalone **`cue v0.18.0`** against **`github.com/gemaraproj/gemara@v1.6.0`** (and CI validates the original 10 root artifacts + Python checks on Ubuntu and Windows; `.github/workflows/ci.yml` was kept unchanged because the local `gh` token for `littlecrowy` does not include the `workflow` OAuth scope):

```powershell
cue vet -c -d '#GuidanceCatalog'   github.com/gemaraproj/gemara@v1.6.0 guidance-catalog.yaml
cue vet -c -d '#CapabilityCatalog' github.com/gemaraproj/gemara@v1.6.0 capability-catalog.yaml
cue vet -c -d '#ThreatCatalog'     github.com/gemaraproj/gemara@v1.6.0 threat-catalog.yaml
cue vet -c -d '#ControlCatalog'    github.com/gemaraproj/gemara@v1.6.0 control-catalog.yaml
cue vet -c -d '#Policy'            github.com/gemaraproj/gemara@v1.6.0 policy.yaml
cue vet -c -d '#MappingDocument'   github.com/gemaraproj/gemara@v1.6.0 mapping-document.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-baseline.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-verified.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-sdk.yaml
cue vet -c -d '#EnforcementLog'    github.com/gemaraproj/gemara@v1.6.0 enforcement-log.yaml
cue vet -c -d '#AuditLog'          github.com/gemaraproj/gemara@v1.6.0 audit-log.yaml
```

## Reflections

### What I learned
- Treating documentation friction as structured Gemara artifacts forced precision: distinguishing **observed baseline evidence** (`evaluation-log-baseline.yaml`), **remediation evidence** (`evaluation-log-verified.yaml`), and **draft governance controls** (`control-catalog.yaml`, `policy.yaml`) kept facts and proposals cleanly separated.
- Testing both `cue vet` and `go-gemara@v0.13.0` side-by-side clarified the division of responsibilities between CUE schemas (strict shape + `_groupValidation` constraints) and Go SDK loading (permissive struct unmarshaling where unknown keys are dropped and cross-file IDs remain unchecked).

### Where the model felt unnatural
- Modeling a single onboarding tutorial fix across **all 7 layers** is intentionally exhaustive to explore the specification rather than proportional to a small docs PR.
- In particular, `enforcement-log.yaml` records filing GitHub issue `#86` and opening PR `#87` as a Layer 6 `EnforcementLog`. In production GRC workflows, Layer 6 normally represents blocking CI gates, runtime policy enforcement, or automated quarantine rather than a voluntary documentation remediation PR—so using Layer 6 for a human docs contribution likely stretches its intended semantics.
- Layer 4 (`MappingDocument`) maps tutorial controls back to a single `GuidanceCatalog` (`GUI01`) that I also authored, which demonstrates the `MappingDocument` schema mechanics well but is tautological compared to mapping across independent standards (e.g., NIST/OSPS Baseline).

### What I am still unsure about
- Whether recording voluntary remediation (issue/PR filing) in `EnforcementLog` stretches Layer 6 beyond its intended meaning, or whether non-blocking human workflow actions belong purely in `EvaluationLog` recommendations.
- Whether Gemara maintainers view cross-file reference validation (`entry-id` and `mapping-references` checks) as a responsibility of multi-file CUE validation, `go-gemara` / `bundle`, or external lint tooling.
- How `go-gemara` releases track `gemara` CUE schema bumps (`v1.5.0` vs. `v1.6.0`) and whether `go-gemara` callers are expected to run `cue vet` prior to `gemara.Load`.

### How I would extend this to `go-gemara`
- Pair [`go-sdk-check/`](go-sdk-check/) with Go-native schema parity tests against `go-gemara`'s own `test-data/` and `bundle` APIs—verifying round-trip fidelity (YAML -> Go struct -> YAML/OSCAL -> `cue vet`) across `gemaraconv` and checking whether `gemara@v1.6.0` additions are dropped during Go re-serialization.
