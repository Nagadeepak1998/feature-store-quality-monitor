Draft:

Built a small MLOps/platform engineering project: `feature-store-quality-monitor`.

It checks feature-store batches for schema mismatches, null-rate spikes, duplicate entity keys, range violations, unknown categories, and distribution drift, then exposes the same gate through a CLI and FastAPI service with Prometheus metrics, tests, Docker, Kubernetes, and Terraform scaffolding.

Repo: https://github.com/Nagadeepak1998/feature-store-quality-monitor
