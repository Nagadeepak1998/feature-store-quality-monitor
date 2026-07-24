# feature-store-quality-monitor

Production-shaped MLOps service for validating feature-store batches before they feed
model scoring or training jobs. It checks schema, null rates, numeric ranges, categorical
allowlists, duplicate entity keys, and simple drift signals against a baseline profile.

## Architecture

```mermaid
flowchart LR
    A[Feature batch CSV or API rows] --> B[Feature quality contract]
    C[Baseline feature profile] --> D[Evaluator]
    B --> D
    A --> D
    D --> E[JSON quality report]
    D --> F[CLI exit code]
    D --> G[FastAPI /evaluate]
    D --> H[History review]
    H --> I[Markdown release report]
    D --> N[Publication readiness]
    N --> O[Freshness and owner incident routing]
    D --> P[Offline/online consistency]
    P --> Q[Lineage and parity evidence]
    G --> J[Prometheus /metrics]
    G --> K[Docker image]
    K --> L[Kubernetes manifests]
    K --> M[Terraform deployment skeleton]
```

## What It Demonstrates

- MLOps feature quality gates for production support workflows
- API and CLI parity through one shared evaluator
- Drift and contract checks that produce recruiter-readable JSON reports
- Scheduled history reviews that catch repeated failed feature windows
- Publication-readiness gates for feature freshness SLAs and owner attribution
- Offline/online consistency checks with lineage completeness and evidence fingerprints
- Markdown release-readiness reports for incident and deployment reviews
- Prometheus metrics for pass/fail counts, issue classes, and latency
- Docker, Kubernetes, Terraform, tests, linting, and CI-ready automation

## Local Setup

```bash
make install
```

## Run Tests

```bash
make test
make lint
```

## Evaluate a Feature Batch

Passing sample:

```bash
. .venv/bin/activate
feature-quality-monitor evaluate \
  --input samples/current_batch_good.csv \
  --baseline samples/baseline_profile.json \
  --output reports/good_report.json
```

Failing sample:

```bash
make sample-eval
```

`make sample-eval` is expected to exit non-zero because the sample includes out-of-range
values, unknown categories, and a duplicate entity key.

## Review Feature Quality History

Generate a multi-window release-readiness review:

```bash
make history-report
```

The sample history is expected to exit non-zero because it contains two consecutive
failed feature windows. It writes:

- `reports/history_review.json`
- `reports/history_review.md`

The same logic is exposed through `POST /history` for platform services that want to
review scheduled feature batches before publishing them.

## Gate Feature Publication

Generate a deterministic publication-readiness review:

```bash
make publication-report
```

The sample intentionally exits with code `2`: one feature set exceeds its freshness
SLA and another has no accountable owner. The command writes JSON automation evidence
and a recruiter-readable Markdown incident report:

- `reports/publication_review.json`
- `reports/publication_review.md`

Platform services can use the same decision through `POST /publication`. The request
includes an explicit `reference_time`, so tests and release evidence do not depend on
the machine clock.

## Review Offline/Online Consistency

Generate a parity and lineage review before publishing a feature view:

```bash
make consistency-report
```

The synthetic sample intentionally exits with code `2` because one online feature
value differs from its offline source beyond the configured tolerance. It writes:

- `reports/consistency_review.json`
- `reports/consistency_review.md`

The same evaluator powers `POST /consistency`. Every decision includes a deterministic
SHA-256 fingerprint over the compared values and lineage metadata, making the evidence
easy to bind to a release or incident record.

## Run the API

```bash
make run
```

Health check:

```bash
curl http://localhost:8000/healthz
```

Evaluate rows:

```bash
curl -X POST http://localhost:8000/evaluate \
  -H "Content-Type: application/json" \
  -d '{"rows":[{"ticket_id":"t-900","account_age_days":"120","prior_ticket_count":"3","message_length":"420","sentiment_score":"0.2","plan_tier":"pro","region":"us","channel":"email"}]}'
```

Metrics:

```bash
curl http://localhost:8000/metrics
```

## Docker

```bash
make docker-build
docker run --rm -p 8000:8000 feature-store-quality-monitor:local
```

Docker Compose:

```bash
make docker-up
```

## Kubernetes

Build and push an image, update `infra/k8s/deployment.yaml`, then apply:

```bash
kubectl apply -k infra/k8s
kubectl rollout status deployment/feature-quality-monitor
kubectl port-forward service/feature-quality-monitor 8000:80
```

The manifests include readiness/liveness probes, resource requests and limits,
Prometheus scrape annotations, and a restricted container security context.

## Terraform

`infra/terraform` contains a small AWS skeleton for ECR and CloudWatch Logs:

```bash
cd infra/terraform
terraform init
terraform plan
```

It avoids cloud-side service creation by default so the repo remains reviewable without
credentials or accidental spend.

## CI/CD

The workflow is stored at `docs/github-actions/ci.yml` because the current GitHub token
does not have `workflow` scope. To enable it as a live workflow, run:

```bash
gh auth refresh -h github.com -s workflow
mkdir -p .github/workflows
cp docs/github-actions/ci.yml .github/workflows/ci.yml
git add .github/workflows/ci.yml
git commit -m "Enable CI workflow"
git push
```

## Observability

Prometheus metrics exposed at `/metrics`:

- `feature_quality_evaluations_total{status=...}`
- `feature_quality_issues_total{severity=...,check=...}`
- `feature_quality_evaluation_latency_seconds`
- `feature_quality_history_reviews_total{status=...}`
- `feature_publication_reviews_total{status=...}`
- `feature_consistency_reviews_total{status=...}`

## Security Notes

- No hardcoded secrets
- Non-root Docker runtime user
- Read-only Compose container with `no-new-privileges`
- Kubernetes drops Linux capabilities
- Terraform variables avoid account-specific values

## Limitations

- Sample data is synthetic.
- Drift checks are deliberately transparent and lightweight.
- Publication metadata is supplied by the caller; this service does not schedule or
  materialize feature pipelines.
- Consistency inputs are caller-provided snapshots; the service does not connect to a
  managed online store.
- This is a portfolio-scale control plane component, not a managed feature store.
