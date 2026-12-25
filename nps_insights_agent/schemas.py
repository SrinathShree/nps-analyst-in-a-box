from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NPSMetrics(StrictModel):
    total_responses: int = Field(ge=0)
    promoters: int = Field(ge=0)
    passives: int = Field(ge=0)
    detractors: int = Field(ge=0)
    promoter_percentage: float = Field(ge=0, le=100)
    passive_percentage: float = Field(ge=0, le=100)
    detractor_percentage: float = Field(ge=0, le=100)
    nps: float = Field(ge=-100, le=100)
    margin_of_error: float = Field(ge=0)

    @model_validator(mode="after")
    def counts_must_add_up(self):
        if self.promoters + self.passives + self.detractors != self.total_responses:
            raise ValueError("Promoter + passive + detractor counts must equal total_responses")
        return self


class MonthlyNPS(StrictModel):
    month: str
    metrics: NPSMetrics


class SegmentNPS(StrictModel):
    segment_column: str
    segment_value: str
    sample_size: int = Field(ge=0)
    nps: float = Field(ge=-100, le=100)
    reliable_for_ranking: bool


class ScoreAnalystOutput(StrictModel):
    overall: NPSMetrics
    monthly_trends: list[MonthlyNPS]
    segments: list[SegmentNPS]
    health_verdict: Literal["GREEN", "AMBER", "RED"]
    key_observations: list[str]


class ThemeInsight(StrictModel):
    theme: str
    mention_count: int = Field(ge=0)
    affected_customers: int = Field(ge=0)
    evidence_quotes: list[str]
    root_cause_hypothesis: str


class VoiceOfCustomerOutput(StrictModel):
    total_comments_analyzed: int = Field(ge=0)
    themes: list[ThemeInsight]
    key_findings: list[str]


class RevenueRisk(StrictModel):
    group: str
    customer_count: int = Field(ge=0)
    annual_revenue_inr: float = Field(ge=0)
    expected_revenue_risk_inr: float = Field(ge=0)
    expected_revenue_risk_lakh: float = Field(ge=0)


class SentimentScores(BaseModel):
    positive: float
    neutral: float
    negative: float


class MismatchRecord(BaseModel):
    response_id: str
    score: int
    sentiment: Literal["positive", "negative", "neutral"]
    confidence: float
    all_scores: SentimentScores
    comment: str

class MismatchAnalysisOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: str
    model: str
    total_comments: int
    mismatch_count: int
    mismatches: list[MismatchRecord]

class ChurnAssumptions(BaseModel):
    Promoter: float
    Passive: float
    Detractor: float

class ChurnRiskOutput(StrictModel):
    total_customers: int = Field(ge=0)
    total_annual_revenue_inr: float = Field(ge=0)
    total_expected_risk_inr: float = Field(ge=0)
    total_expected_risk_lakh: float = Field(ge=0)
    assumptions: ChurnAssumptions
    product_risks: list[RevenueRisk]
    category_risks: list[RevenueRisk]
    data_quality_warnings: list[str]
    mismatches: list[MismatchRecord]


class RecommendedAction(StrictModel):
    priority: int = Field(ge=1)
    action: str
    target_segment: str
    expected_nps_improvement: float
    expected_revenue_saved_lakh: float
    rationale: str


class ActionPlanOutput(StrictModel):
    recommendations: list[RecommendedAction]
    callback_customer_ids: list[str]
    overlap_warning: str


class ExecutiveReport(StrictModel):
    alert_level: Literal["GREEN", "AMBER", "RED"]
    executive_summary: str
    nps_performance: str
    customer_feedback_findings: list[str]
    revenue_risk_summary: str
    recommended_actions: list[str]
    data_caveats: list[str]


class FactCheckIssue(StrictModel):
    check: str
    expected: str
    actual: str
    passed: bool


class FactCheckOutput(StrictModel):
    status: Literal["PASS", "FAIL"]
    checks: list[FactCheckIssue]
    errors: list[str]
