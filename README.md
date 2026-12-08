# Gemara Onboarding Self-Modeling Sample

An end-to-end **Gemara v1.6.0** modeling sample scoped to **cross-platform onboarding usability** of `/tutorials/first-control-catalog/`.

It walks through the full Gemara artifact chain—from Layer 1 guidance to Layer 5 evaluation logs—grounded in real dogfooding on **Windows 11 (PowerShell 5.1)** with standalone **`cue v0.18.0`** and **no Go toolchain installed**.

## Observed Facts vs. Proposed Artifacts

- **Observed friction ([gemaraproj/website#86](https://github.com/gemaraproj/website/issues/86)):** Recorded in `threat-catalog.yaml` and `evaluation-log-baseline.yaml` from running `/tutorials/first-control-catalog/` verbatim on Windows 11 without Go.
- **Proposed fix ([gemaraproj/website#87](https://github.com/gemaraproj/website/pull/87)):** Verified in `evaluation-log-verified.yaml`.
- **Proposed model (`guidance-catalog.yaml`, `capability-catalog.yaml`, `control-catalog.yaml`, `policy.yaml`):** Draft artifacts demonstrating how Gemara can model and verify its own onboarding quality.

## End-to-End Artifact Chain

```text
Layer 1: guidance-catalog.yaml       (GEMARA.ONBOARDING.GUI)
                ▲
Layer 2: capability-catalog.yaml     (GEMARA.ONBOARDING.CAP)
                ▲
         threat-catalog.yaml         (GEMARA.ONBOARDING.THR)
                ▲
         control-catalog.yaml        (GEMARA.ONBOARDING.CTL)  ──► references GUI + THR
                ▲
Layer 3: policy.yaml                 (GEMARA.ONBOARDING.POL)  ──► imports GUI + CTL
                ▲
Layer 5: evaluation-log-baseline.yaml (Failed — before PR #87)
         evaluation-log-verified.yaml (Passed — after PR #87)
```

| File | Gemara Layer & Type | Summary |
| :--- | :--- | :--- |
| `guidance-catalog.yaml` | Layer 1 · `GuidanceCatalog` | Overarching newcomer accessibility objectives for introductory tutorials |
| `capability-catalog.yaml` | Layer 2 · `CapabilityCatalog` | Expected cross-platform onboarding capabilities (Go-free CUE, PowerShell 5.1, error reading) |
| `threat-catalog.yaml` | Layer 2 · `ThreatCatalog` | Observed Windows/non-Go failure modes (`website#86`) |
| `control-catalog.yaml` | Layer 2 · `ControlCatalog` | Proposed authoring and verification controls mitigating each threat |
| `policy.yaml` | Layer 3 · `Policy` | Draft policy and assessment plans for tutorial pull requests |
| `evaluation-log-baseline.yaml` | Layer 5 · `EvaluationLog` | Actual baseline evaluation on `website@main` (`result: Failed`) |
| `evaluation-log-verified.yaml` | Layer 5 · `EvaluationLog` | Verification evaluation after PR `#87` (`result: Passed`) |

## Reproduce & Validate Locally

Tested on **Windows 11 (PowerShell 5.1)** using standalone **`cue v0.18.0`** against **`github.com/gemaraproj/gemara@v1.6.0`** (no Go installed):

```powershell
cue vet -c -d '#GuidanceCatalog'   github.com/gemaraproj/gemara@v1.6.0 guidance-catalog.yaml
cue vet -c -d '#CapabilityCatalog' github.com/gemaraproj/gemara@v1.6.0 capability-catalog.yaml
cue vet -c -d '#ThreatCatalog'     github.com/gemaraproj/gemara@v1.6.0 threat-catalog.yaml
cue vet -c -d '#ControlCatalog'    github.com/gemaraproj/gemara@v1.6.0 control-catalog.yaml
cue vet -c -d '#Policy'            github.com/gemaraproj/gemara@v1.6.0 policy.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-baseline.yaml
cue vet -c -d '#EvaluationLog'     github.com/gemaraproj/gemara@v1.6.0 evaluation-log-verified.yaml
```

**Expected result:** All 7 commands print no output and exit with code `0`.
