# Gemara Onboarding Self-Modeling Sample

A small, self-contained Gemara v1.6.0 modeling sample scoped to **cross-platform onboarding usability** of `/tutorials/first-control-catalog/`.

## What Is Observed vs. What Is Proposed

- **Observed friction (`threat-catalog.yaml`):** Directly based on dogfooding `/tutorials/first-control-catalog/` on Windows 11 (PowerShell 5.1) with standalone `cue v0.18.0` and no Go toolchain installed (documented in [gemaraproj/website#86](https://github.com/gemaraproj/website/issues/86)).
- **Proposed controls (`control-catalog.yaml`):** Draft controls and assessment requirements showing how Gemara's own Layer 2 catalogs can capture documentation portability standards and verification checks.

## Artifact Chain

```text
capability-catalog.yaml (GEMARA.ONBOARDING.CAP)
        ▲ referenced by
threat-catalog.yaml     (GEMARA.ONBOARDING.THR)
        ▲ referenced by
control-catalog.yaml    (GEMARA.ONBOARDING.CTL)
```

| File | Artifact Type | Purpose |
| :--- | :--- | :--- |
| `capability-catalog.yaml` | `CapabilityCatalog` | Expected newcomer outcomes (Go-free CUE install, PowerShell 5.1 compatibility, cross-platform error reading) |
| `threat-catalog.yaml` | `ThreatCatalog` | Observed failure modes from Windows 11 / non-Go dogfooding (`website#86`) |
| `control-catalog.yaml` | `ControlCatalog` | Proposed authoring and verification controls mitigating each threat |

## Validate Locally with `cue vet`

Tested on Windows 11 (PowerShell 5.1) using standalone `cue v0.18.0` with no Go installed:

```powershell
cue vet -c -d '#CapabilityCatalog' github.com/gemaraproj/gemara@v1.6.0 capability-catalog.yaml
cue vet -c -d '#ThreatCatalog'     github.com/gemaraproj/gemara@v1.6.0 threat-catalog.yaml
cue vet -c -d '#ControlCatalog'    github.com/gemaraproj/gemara@v1.6.0 control-catalog.yaml
```

All three commands exit with status `0` and no output when valid.
