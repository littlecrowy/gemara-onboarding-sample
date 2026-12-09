package sdkcheck

import (
	"context"
	"os"
	"testing"

	"github.com/gemaraproj/go-gemara"
	"github.com/gemaraproj/go-gemara/fetcher"
)

func TestLoadValidArtifacts(t *testing.T) {
	ctx := context.Background()
	f := &fetcher.File{}

	guidance, err := gemara.Load[gemara.GuidanceCatalog](ctx, f, "../guidance-catalog.yaml")
	if err != nil {
		t.Fatalf("failed to load guidance-catalog.yaml: %v", err)
	}
	if guidance.Metadata.Id != "GEMARA.ONBOARDING.GUI" || len(guidance.Guidelines) == 0 {
		t.Fatalf("unexpected guidance catalog metadata or empty guidelines: id=%q guidelines=%d",
			guidance.Metadata.Id, len(guidance.Guidelines))
	}

	catalog, err := gemara.Load[gemara.ControlCatalog](ctx, f, "../control-catalog.yaml")
	if err != nil {
		t.Fatalf("failed to load control-catalog.yaml: %v", err)
	}
	if catalog.Metadata.Id != "GEMARA.ONBOARDING.CTL" || len(catalog.Controls) != 4 {
		t.Fatalf("expected GEMARA.ONBOARDING.CTL with 4 controls, got id=%q controls=%d",
			catalog.Metadata.Id, len(catalog.Controls))
	}

	policy, err := gemara.Load[gemara.Policy](ctx, f, "../policy.yaml")
	if err != nil {
		t.Fatalf("failed to load policy.yaml: %v", err)
	}
	if policy.Metadata.Id != "GEMARA.ONBOARDING.POL" || len(policy.Adherence.AssessmentPlans) != 4 {
		t.Fatalf("expected GEMARA.ONBOARDING.POL with 4 assessment plans, got id=%q plans=%d",
			policy.Metadata.Id, len(policy.Adherence.AssessmentPlans))
	}

	baseline, err := gemara.Load[gemara.EvaluationLog](ctx, f, "../evaluation-log-baseline.yaml")
	if err != nil {
		t.Fatalf("failed to load evaluation-log-baseline.yaml: %v", err)
	}
	if baseline.Result != gemara.Failed || len(baseline.Evaluations) != 3 {
		t.Fatalf("expected baseline Failed with 3 evaluations, got result=%v len=%d",
			baseline.Result, len(baseline.Evaluations))
	}

	verified, err := gemara.Load[gemara.EvaluationLog](ctx, f, "../evaluation-log-verified.yaml")
	if err != nil {
		t.Fatalf("failed to load evaluation-log-verified.yaml: %v", err)
	}
	if verified.Result != gemara.Passed || len(verified.Evaluations) != 4 {
		t.Fatalf("expected verified Passed with 4 evaluations, got result=%v len=%d",
			verified.Result, len(verified.Evaluations))
	}

	raw, err := os.ReadFile("../enforcement-log.yaml")
	if err != nil {
		t.Fatalf("failed to read enforcement-log.yaml: %v", err)
	}
	detected, err := gemara.DetectType(raw)
	if err != nil {
		t.Fatalf("DetectType failed: %v", err)
	}
	if detected != gemara.EnforcementLogArtifact {
		t.Fatalf("expected ArtifactType EnforcementLogArtifact, got %v", detected)
	}

	audit, err := gemara.Load[gemara.AuditLog](ctx, f, "../audit-log.yaml")
	if err != nil {
		t.Fatalf("failed to load audit-log.yaml: %v", err)
	}
	if audit.Metadata.Id != "GEMARA.ONBOARDING.AUD" || len(audit.Results) == 0 {
		t.Fatalf("expected GEMARA.ONBOARDING.AUD with results, got id=%q len=%d",
			audit.Metadata.Id, len(audit.Results))
	}
}

func TestSchemaVersionLag(t *testing.T) {
	ctx := context.Background()
	catalog, err := gemara.Load[gemara.ControlCatalog](ctx, &fetcher.File{}, "../control-catalog.yaml")
	if err != nil {
		t.Fatalf("failed to load control-catalog.yaml: %v", err)
	}
	if gemara.SchemaVersion == "" {
		t.Fatal("expected non-empty gemara.SchemaVersion")
	}
	t.Logf("go-gemara SchemaVersion=%s vs tutorial artifact gemara-version=%s",
		gemara.SchemaVersion, catalog.Metadata.GemaraVersion)
	if gemara.SchemaVersion == "v"+catalog.Metadata.GemaraVersion {
		t.Logf("SDK and tutorial schema versions match (%s)", gemara.SchemaVersion)
	}
}

func TestSDKPermissiveDecodeVsCueVet(t *testing.T) {
	// Mirrors Step 3 of /tutorials/first-control-catalog/ (undeclared group typo EXAMPLE.WEB.ACESS)
	// plus an unknown top-level key that `cue vet -c` rejects.
	brokenYAML := []byte(`
title: SDK Permissive Decode Test Catalog
nonexistent-field: true
metadata:
  id: SDK.DECODE.TEST
  type: ControlCatalog
  gemara-version: "1.6.0"
  version: 0.1.0
  description: Catalog with an undeclared group reference and unknown field.
  author:
    id: littlecrowy
    name: Daokai Huang
    type: Human
groups:
  - id: EXAMPLE.WEB.ACCESS
    title: Web Access
    description: Valid declared group.
controls:
  - id: SDK.CTL01
    title: Intentional group typo control
    objective: Verify whether go-gemara rejects invalid CUE constraints on Decode.
    group: EXAMPLE.WEB.ACESS
    assessment-requirements:
      - id: SDK.CTL01.AR01
        text: Placeholder requirement.
        applicability: ["all"]
`)

	decoded, err := gemara.Decode[gemara.ControlCatalog](brokenYAML)
	if err != nil {
		t.Fatalf("unexpected error; expected go-gemara Decode to be permissive, got: %v", err)
	}
	if len(decoded.Controls) != 1 || decoded.Controls[0].Group != "EXAMPLE.WEB.ACESS" {
		t.Fatalf("expected undeclared group typo EXAMPLE.WEB.ACESS to survive Decode, got %+v", decoded.Controls)
	}
}

func TestSDKDoesNotCheckCrossFileReferences(t *testing.T) {
	ctx := context.Background()
	evalLog, err := gemara.Load[gemara.EvaluationLog](ctx, &fetcher.File{}, "../examples/broken-ref/evaluation-log-broken.yaml")
	if err != nil {
		t.Fatalf("expected go-gemara Load to accept syntactically valid broken-ref EvaluationLog, got: %v", err)
	}
	if len(evalLog.Evaluations) != 1 || evalLog.Evaluations[0].Control.EntryId != "MINIMAL.CTL99" {
		t.Fatalf("expected dangling entry-id MINIMAL.CTL99 to load unchecked, got %+v", evalLog.Evaluations)
	}
}
