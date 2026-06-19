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
signals against a baseline profile.

## Production Shape

- API endpoint for platform integration: `POST /evaluate`
- CLI for CI jobs and batch pipelines: `feature-quality-monitor evaluate`
- Prometheus metrics for evaluation status and issue classes
- Kubernetes manifests with probes, resources, non-root runtime, and scrape annotations
- Terraform skeleton for ECR and CloudWatch logging
- Dockerfile and Compose file for local service packaging
- Tests covering pass/fail behavior, CLI exit codes, and API metrics

## What This Demonstrates

This repo demonstrates practical MLOps controls around data quality and operational
readiness, not just model training. It is intentionally small enough to inspect during
a recruiter or hiring-manager screen while still showing production habits: shared
domain logic, deterministic samples, deployable service shape, and observable failures.

## Limitations

- Baseline data is synthetic and small.
- Drift checks are intentionally transparent rather than statistically exhaustive.
- Terraform stops at an infrastructure skeleton so it can be reviewed without cloud
  credentials or spend.

