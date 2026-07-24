# Case Study: Feature Store Quality Monitor

## Problem

ML services can fail quietly when upstream feature pipelines change shape, introduce
new categories, duplicate entity keys, or drift away from the training baseline. This
project models a lightweight control point that can run before batch scoring or online
feature publication.

## Approach

The monitor defines a feature contract for a support-ticket routing model. The same
evaluation path powers the CLI, FastAPI endpoint, and tests. It checks schema presence,
numeric ranges, category allowlists, duplicate entity keys, null rates, and simple drift
signals against a baseline profile. A history-review path reuses the same evaluator
across dated feature windows so repeated failures can block a release before bad
features reach scoring jobs. A separate publication-readiness path checks freshness
SLAs and owner attribution, then routes blocked feature sets to accountable teams.
An offline/online consistency gate compares entity-level values within an explicit
tolerance, requires source, transformation, registry, and ownership lineage, and
fingerprints the reviewed evidence.

## Production Shape

- API endpoint for platform integration: `POST /evaluate`
- History endpoint for scheduled controls: `POST /history`
- Publication readiness endpoint: `POST /publication`
- Offline/online parity endpoint: `POST /consistency`
- CLI for CI jobs and batch pipelines: `feature-quality-monitor evaluate`
- CLI history report: `feature-quality-monitor history`
- CLI publication gate: `feature-quality-monitor publication`
- Prometheus metrics for evaluation status and issue classes
- Markdown release-readiness reports for failed feature windows
- Deterministic freshness and ownership incident evidence for publication reviews
- Deterministic lineage and offline/online parity evidence for feature releases
- Kubernetes manifests with probes, resources, non-root runtime, and scrape annotations
- Terraform skeleton for ECR and CloudWatch logging
- Dockerfile and Compose file for local service packaging
- Tests covering pass/fail behavior, CLI exit codes, and API metrics

## What This Demonstrates

This repo demonstrates practical MLOps controls around data quality and operational
readiness, not just model training. It is intentionally small enough to inspect during
a recruiter or hiring-manager screen while still showing production habits: shared
domain logic, deterministic samples, deployable service shape, and observable failures.
The history review gives the project a stronger incident-prevention story: a platform
team can show a release manager which windows failed, which checks recur, and why the
feature publication should be blocked or watched.

The publication review adds the operational ownership story that quality statistics
alone cannot provide. A stale feature view blocks scoring before silent data-age
regressions reach a model, while missing ownership is surfaced as an explicit routing
failure instead of becoming an unassigned production incident.

The consistency review covers a different failure mode: training and serving can use
valid but different feature values. Blocking on parity mismatches and incomplete
lineage makes that training-serving skew visible before model behavior degrades.

## Limitations

- Baseline data is synthetic and small.
- Drift checks are intentionally transparent rather than statistically exhaustive.
- Terraform stops at an infrastructure skeleton so it can be reviewed without cloud
  credentials or spend.
