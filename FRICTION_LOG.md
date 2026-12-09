# Gemara Onboarding Friction Log

A chronological record of friction encountered while onboarding to Gemara from a **Windows 11 / PowerShell 5.1** environment—first following the introductory CUE tutorial with **no Go toolchain installed**, and then testing schema-vs-SDK consistency against **`github.com/gemaraproj/go-gemara@v0.13.0`** with **`go1.26.12`**.

---

## Friction 1: `gemaraproj/gemara` README Go Reference badge returns HTTP 404

- **What I was trying to do:** Follow links from `https://github.com/gemaraproj/gemara` to read the Go API documentation for Gemara types.
- **What the docs led me to expect:** Clicking the `Go Reference` badge at the top of `gemaraproj/gemara/README.md` would open `pkg.go.dev` documentation for the Gemara Go package.
- **What actually happened:** The badge linked to `https://pkg.go.dev/github.com/gemaraproj/gemara`, which returned **HTTP 404**. Lower down on line 13 of the same README, the docs explain that the Go SDK actually lives in `github.com/gemaraproj/go-gemara` (`https://pkg.go.dev/github.com/gemaraproj/go-gemara`, HTTP 200).
- **How to reproduce:** Visit `https://pkg.go.dev/github.com/gemaraproj/gemara`.
- **Impact on newcomers:** High for first-time visitors arriving via GitHub search—makes the Go SDK look unpublished or broken before they read further down.
- **Suggested improvement:** Point the `Go Reference` badge on `gemaraproj/gemara/README.md` to `https://pkg.go.dev/github.com/gemaraproj/go-gemara`.
- **Verification / status:** Documented locally (`onboarding-friction-log.md`); not yet fixed upstream during this review window.

---

## Friction 2: `/tutorials/first-control-catalog/` requires Go 1.25+ despite using zero Go code

- **What I was trying to do:** Complete `/tutorials/first-control-catalog/` to author and validate my first Gemara `ControlCatalog`.
- **What the docs led me to expect:** The *"Before you start"* section states *"You need Go 1.25 or later and a terminal"* and offers only `go install cuelang.org/go/cmd/cue@latest`.
- **What actually happened:** Every step in the tutorial runs `cue vet` and YAML edits—no Go code is compiled or executed. Installing the standalone `cue v0.18.0` binary (`cue_v0.18.0_windows_amd64.zip` from GitHub Releases) completed Steps 1–4 with no Go toolchain installed.
- **How to reproduce:** Download standalone `cue v0.18.0`, run `cue vet -c -d '#ControlCatalog' github.com/gemaraproj/gemara@v1.6.0 my-catalog.yaml` in a terminal without `go` on `PATH`.
- **Impact on newcomers:** High for GRC engineers, Python security researchers, and policy authors who do not write Go and may abandon the tutorial at the prerequisite step.
- **Suggested improvement:** Present CUE's official standalone install methods (Homebrew / GitHub Releases) alongside `go install`, noting Go is optional for CUE-only validation.
- **Verification after fix:** Reported in [gemaraproj/website#86](https://github.com/gemaraproj/website/issues/86) and addressed in [gemaraproj/website#87](https://github.com/gemaraproj/website/pull/87); verified end-to-end on Go-free Windows 11 in `evaluation-log-verified.yaml`.

---

## Friction 3: Setup shell commands fail verbatim in Windows PowerShell 5.1

- **What I was trying to do:** Copy-paste the setup commands in *"Before you start"* into Windows 11's default PowerShell 5.1 terminal.
- **What the docs led me to expect:** Both `export PATH="$PATH:$(go env GOPATH)/bin"` and `mkdir gemara-tutorial && cd gemara-tutorial` would work out of the box.
- **What actually happened:**
  - `mkdir gemara-tutorial && cd gemara-tutorial` fails with a PowerShell 5.1 parser error because `&&` is not a supported statement separator until PowerShell 7+.
  - `export` is not a PowerShell command (`export : The term 'export' is not recognized...`).
- **How to reproduce:** Run `mkdir gemara-tutorial && cd gemara-tutorial` in `powershell.exe` (Windows PowerShell 5.1).
- **Impact on newcomers:** Medium—immediate syntax failure on the very first command block for default Windows users.
- **Suggested improvement:** Put `mkdir gemara-tutorial` and `cd gemara-tutorial` on separate lines and label `export PATH=...` as macOS/Linux.
- **Verification after fix:** Proposed in `gemaraproj/website#87` and verified in Windows PowerShell 5.1 (`evaluation-log-verified.yaml`).

---

## Friction 4: Step 3 CUE diagnostic line position assumption does not hold on Windows `cue v0.18.0`

- **What I was trying to do:** Follow Step 3 (*"Break it and read the error"*) by introducing the intentional `EXAMPLE.WEB.ACESS` typo and locating the failing line.
- **What the docs led me to expect:** The tutorial states *"The last line, `./my-catalog.yaml:27:12`, points at the line and column in your file."*
- **What actually happened:** On Windows `cue v0.18.0`, `.\my-catalog-broken.yaml:27:12` printed on the **middle** line between two `controlcatalog.cue:28:...` locations:
  ```text
  _groupValidation."0": invalid value ["EXAMPLE.WEB.ACCESS"] (does not satisfy list.Contains("EXAMPLE.WEB.ACESS")):
      ...\github.com\gemaraproj\gemara@v1.6.0\controlcatalog.cue:28:47
      .\my-catalog.yaml:27:12
      ...\github.com\gemaraproj\gemara@v1.6.0\controlcatalog.cue:28:30
  ```
- **How to reproduce:** Introduce the Step 3 typo and run `cue vet -c -d '#ControlCatalog' github.com/gemaraproj/gemara@v1.6.0 my-catalog.yaml` with `cue v0.18.0` on Windows.
- **Impact on newcomers:** Low—confusing for first-time CUE users trying to read constraint traces when the last line actually points inside the downloaded CUE module cache.
- **Suggested improvement:** Tell readers to look for the line referencing `./my-catalog.yaml:27:12` rather than assuming it is always the last line.
- **Verification after fix:** Proposed in `gemaraproj/website#87`.

---

## Friction 5: `go-gemara@v0.13.0` lags `gemara@v1.6.0` and silently decodes schema-invalid YAML

- **What I was trying to do:** Migrate from standalone `cue vet` checks to Go code using the official Go SDK (`github.com/gemaraproj/go-gemara@v0.13.0`).
- **What the docs led me to expect:** As an SDK generated from the Gemara CUE schemas, `go-gemara` would either match `v1.6.0` (the version referenced in the website tutorial) or reject invalid documents such as Step 3's undeclared `group` typo (`EXAMPLE.WEB.ACESS`) and unknown top-level keys.
- **What actually happened:**
  1. `gemara.SchemaVersion` in `go-gemara@v0.13.0` is `"v1.5.0"`, while the website tutorial and `gemara` CUE registry are on `v1.6.0`.
  2. `gemara.Decode[gemara.ControlCatalog]` returned `err == nil` on a catalog containing **both** an unknown field (`nonexistent-field: true`) and the undeclared group typo `EXAMPLE.WEB.ACESS`—meaning Go callers get no schema validation error unless they explicitly invoke CUE or an external validator.
- **How to reproduce:** Run `go test -v ./...` in [`go-sdk-check/`](go-sdk-check/) (`TestSchemaVersionLag` and `TestSDKPermissiveDecodeVsCueVet`).
- **Impact on newcomers:** High for developers building tooling on `go-gemara`: it is easy to assume `gemara.Load` / `gemara.Decode` performs full schema validation, when its documented behavior actually drops unknown fields and skips CUE `_groupValidation` expressions.
- **Suggested improvement:** Clarify in `go-gemara/README.md` that `Load`/`Decode` are Go struct decoders (ignoring unknown fields and skipping CUE expression validation), and document recommended `cue vet` or schema-validation pairing alongside `SchemaVersion`.
- **Verification / status:** Observed directly with `go1.26.12` + `go-gemara@v0.13.0` and recorded in `evaluation-log-sdk.yaml`.

---

## Friction 6: Neither `cue vet` nor `go-gemara` checks cross-file `reference-id` / `entry-id` integrity

- **What I was trying to do:** Verify a full 7-layer Gemara chain where Layer 5 (`EvaluationLog`), Layer 6 (`EnforcementLog`), and Layer 7 (`AuditLog`) cross-reference IDs defined in Layer 1–3 artifacts.
- **What the docs led me to expect:** Passing validation across all YAML files means the governance chain is sound.
- **What actually happened:** Both `cue vet -c -d '#EvaluationLog'` (exit 0) and `gemara.Load[gemara.EvaluationLog]` (`err == nil`) silently accepted [`examples/broken-ref/evaluation-log-broken.yaml`](examples/broken-ref/evaluation-log-broken.yaml), which references `MINIMAL.CTL99` even though `examples/broken-ref/control-catalog.yaml` only defines `MINIMAL.CTL01`.
- **How to reproduce:**
  ```powershell
  cue vet -c -d '#EvaluationLog' github.com/gemaraproj/gemara@v1.6.0 examples/broken-ref/evaluation-log-broken.yaml
  python scripts/check_refs.py examples/broken-ref
  ```
- **Impact on newcomers:** Medium-to-High—typos in `entry-id`, stale `version` numbers in `mapping-references`, or local file URLs go undetected until an auditor inspects the evidence manually.
- **Suggested improvement:** Clarify in Gemara's modeling docs what single-file CUE validation guarantees vs. what multi-document cross-reference tooling must enforce, and consider where cross-artifact resolution belongs (CUE multi-file/bundle check vs. `go-gemara` vs. a standalone linter).
- **Verification / status:** Reproduced with minimal counterexample `examples/broken-ref/` and regression-tested in `tests/test_check_refs.py` (`test_minimal_broken_ref_example_fails_checker`).
