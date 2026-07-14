# Feature Publication Readiness Review

- Status: `block`
- Reference time: 2026-07-14T16:00:00Z
- Feature sets reviewed: 3
- Blocked feature sets: 2
- Recommendation: Hold publication and notify the listed feature owners.

## Feature Set Summary

| Feature set | Owner | Age (minutes) | SLA (minutes) | Status |
| --- | --- | ---: | ---: | --- |
| support_ticket_realtime | ml-platform@company.example | 8 | 15 | ready |
| customer_account_daily | customer-data@company.example | 180 | 60 | block |
| ticket_sentiment_hourly | unassigned | 45 | 60 | block |

## Incident Routing

- Notify: customer-data@company.example, unassigned
- `customer_account_daily`: freshness SLA exceeded by 120 minute(s).
- `ticket_sentiment_hourly`: missing owner.
