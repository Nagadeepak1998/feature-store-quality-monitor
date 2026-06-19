from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NumericRule:
    name: str
    min_value: float
    max_value: float
    max_null_rate: float = 0.01
    max_psi: float = 0.2


@dataclass(frozen=True)
class CategoryRule:
    name: str
    allowed_values: tuple[str, ...]
    max_null_rate: float = 0.01
    max_new_category_rate: float = 0.02


@dataclass(frozen=True)
class QualityContract:
    name: str
    entity_key: str
    numeric_rules: tuple[NumericRule, ...]
    category_rules: tuple[CategoryRule, ...]
    max_duplicate_entity_rate: float = 0.01
    max_failure_rate: float = 0.03

    @property
    def required_columns(self) -> set[str]:
        numeric = {rule.name for rule in self.numeric_rules}
        categorical = {rule.name for rule in self.category_rules}
        return {self.entity_key, *numeric, *categorical}


SUPPORT_TICKET_FEATURE_CONTRACT = QualityContract(
    name="support-ticket-routing-features",
    entity_key="ticket_id",
    numeric_rules=(
        NumericRule("account_age_days", min_value=0, max_value=3650, max_null_rate=0.02),
        NumericRule("prior_ticket_count", min_value=0, max_value=200, max_null_rate=0.01),
        NumericRule("message_length", min_value=20, max_value=5000, max_null_rate=0.01),
        NumericRule("sentiment_score", min_value=-1, max_value=1, max_null_rate=0.02),
    ),
    category_rules=(
        CategoryRule("plan_tier", allowed_values=("free", "pro", "enterprise")),
        CategoryRule("region", allowed_values=("us", "eu", "apac", "latam")),
        CategoryRule("channel", allowed_values=("email", "chat", "phone", "portal")),
    ),
)

