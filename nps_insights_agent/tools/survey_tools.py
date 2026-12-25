import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from functools import lru_cache

from nps_insights_agent.config import (
    SURVEY_PATH, REQUIRED_COLUMNS, PROMOTER_MIN_SCORE, PASSIVE_MIN_SCORE,
    LOW_SAMPLE_THRESHOLD, CONFIDENCE_LEVEL, CHURN_RATES, INR_PER_LAKH,
)
from nps_insights_agent.schemas import NPSMetrics, RevenueRisk

@lru_cache(maxsize=1)
def load_survey_data() -> pd.DataFrame:
    if not SURVEY_PATH.exists():
        raise FileNotFoundError(f"Survey CSV not found: {SURVEY_PATH}")
    df = pd.read_csv(SURVEY_PATH)

    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"Missing required CSV columns: {missing}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if df["date"].isna().any():
        raise ValueError("CSV contains invalid dates")

    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["annual_revenue_inr"] = pd.to_numeric(df["annual_revenue_inr"], errors="coerce")

    if df["score"].isna().any() or not df["score"].between(0, 10).all():
        raise ValueError("Scores must be numeric values from 0 to 10")
    if df["annual_revenue_inr"].isna().any() or (df["annual_revenue_inr"] < 0).any():
        raise ValueError("Annual revenue must be numeric and non-negative")
    if df["response_id"].isna().any() or df["response_id"].duplicated().any():
        raise ValueError("response_id must be present and unique")

    df["comment"] = df["comment"].fillna("").astype(str)
    df["month"] = df["date"].dt.strftime("%B")
    df["nps_category"] = df["score"].apply(classify_nps)
    return df


def classify_nps(score: int | float) -> str:
    if score >= PROMOTER_MIN_SCORE:
        return "Promoter"
    if score >= PASSIVE_MIN_SCORE:
        return "Passive"
    return "Detractor"


def calculate_nps(data: pd.DataFrame) -> NPSMetrics:
    n = len(data)
    if n == 0:
        return NPSMetrics(
            total_responses=0, promoters=0, passives=0, detractors=0,
            promoter_percentage=0, passive_percentage=0,
            detractor_percentage=0, nps=0, margin_of_error=0,
        )

    counts = data["nps_category"].value_counts()
    promoters = int(counts.get("Promoter", 0))
    passives = int(counts.get("Passive", 0))
    detractors = int(counts.get("Detractor", 0))

    p_prom = promoters / n
    p_det = detractors / n
    nps = (p_prom - p_det) * 100

    # Approximate 95% margin of error for the mean of promoter=+1,
    # passive=0, detractor=-1, expressed in NPS points.
    values = data["nps_category"].map(
        {"Promoter": 1.0, "Passive": 0.0, "Detractor": -1.0}
    )
    margin = CONFIDENCE_LEVEL * (values.std(ddof=1) / (n ** 0.5)) * 100 if n > 1 else 0

    return NPSMetrics(
        total_responses=n,
        promoters=promoters,
        passives=passives,
        detractors=detractors,
        promoter_percentage=round(promoters / n * 100, 2),
        passive_percentage=round(passives / n * 100, 2),
        detractor_percentage=round(detractors / n * 100, 2),
        nps=round(nps, 2),
        margin_of_error=round(margin, 2),
    )


def get_nps_overview() -> dict:
    df = load_survey_data()
    overall = calculate_nps(df)
    monthly = []
    for month, group in df.groupby("month", sort=False):
        monthly.append({"month": month, "metrics": calculate_nps(group).model_dump()})
    monthly.sort(key=lambda x: pd.to_datetime(x["month"], format="%B").month)
    worst = min(monthly, key=lambda x: x["metrics"]["nps"]) if monthly else None
    return {
        "overall": overall.model_dump(),
        "monthly_trend": monthly,
        "worst_month": worst,
    }


def get_nps_by_segment(segment_column: str, month: str | None = None) -> dict:
    if segment_column not in {"product", "channel", "tenure"}:
        raise ValueError("segment_column must be product, channel, or tenure")

    df = load_survey_data()
    if month:
        df = df[df["month"].str.lower() == month.lower()]

    segments = []
    for value, group in df.groupby(segment_column, dropna=False):
        metrics = calculate_nps(group)
        segments.append({
            "segment_column": segment_column,
            "segment_value": str(value),
            "sample_size": metrics.total_responses,
            "nps": metrics.nps,
            "promoters": metrics.promoters,
            "passives": metrics.passives,
            "detractors": metrics.detractors,
            "reliable_for_ranking": metrics.total_responses >= LOW_SAMPLE_THRESHOLD,
        })

    reliable = [x for x in segments if x["reliable_for_ranking"]]
    return {
        "segment_column": segment_column,
        "month": month,
        "segments": segments,
        "best_segment": max(reliable, key=lambda x: x["nps"]) if reliable else None,
        "worst_segment": min(reliable, key=lambda x: x["nps"]) if reliable else None,
    }


def _revenue_risk_rows(df: pd.DataFrame, group_by: str) -> list[RevenueRisk]:
    rows = []
    for group, part in df.groupby(group_by, dropna=False):
        risk = sum(
            float(row.annual_revenue_inr) * CHURN_RATES[row.nps_category]
            for row in part.itertuples()
        )
        revenue = float(part["annual_revenue_inr"].sum())
        rows.append(RevenueRisk(
            group=str(group),
            customer_count=len(part),
            annual_revenue_inr=round(revenue, 2),
            expected_revenue_risk_inr=round(risk, 2),
            expected_revenue_risk_lakh=round(risk / INR_PER_LAKH, 4),
        ))
    return rows


def get_revenue_at_risk(group_by: str = "product") -> dict:
    if group_by not in {"nps_category", "product", "channel", "tenure"}:
        raise ValueError("Unsupported group_by")
    df = load_survey_data()
    if group_by == "nps_category":
        rows = []
        for category, part in df.groupby("nps_category"):
            risk = sum(
                float(row.annual_revenue_inr) * CHURN_RATES[row.nps_category]
                for row in part.itertuples()
            )
            revenue = float(part["annual_revenue_inr"].sum())
            rows.append(RevenueRisk(
                group=category, customer_count=len(part),
                annual_revenue_inr=round(revenue, 2),
                expected_revenue_risk_inr=round(risk, 2),
                expected_revenue_risk_lakh=round(risk / INR_PER_LAKH, 4),
            ).model_dump())
    else:
        rows = [x.model_dump() for x in _revenue_risk_rows(df, group_by)]

    total_risk = sum(x["expected_revenue_risk_inr"] for x in rows)
    return {
        "group_by": group_by,
        "total_customers": len(df),
        "total_annual_revenue_inr": round(float(df["annual_revenue_inr"].sum()), 2),
        "total_expected_risk_inr": round(total_risk, 2),
        "total_expected_risk_lakh": round(total_risk / INR_PER_LAKH, 4),
        "groups": rows,
        "assumptions": CHURN_RATES,
    }


def get_callback_list(limit: int = 20, month: str | None = None) -> list[dict]:
    df = load_survey_data()
    df = df[df["nps_category"] == "Detractor"].copy()
    if month:
        df = df[df["month"].str.lower() == month.lower()]
    df["expected_risk_inr"] = df["annual_revenue_inr"] * CHURN_RATES["Detractor"]
    df = df.sort_values("expected_risk_inr", ascending=False).head(limit)
    return df[[
        "response_id", "date", "product", "channel", "score",
        "annual_revenue_inr", "comment", "expected_risk_inr",
    ]].assign(date=lambda x: x["date"].astype(str)).to_dict("records")


@lru_cache(maxsize=1)
def load_sentiment_model():
    model_name = "looky/finbert-minilm-sentiment"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)

    model.eval()

    return tokenizer, model



def find_score_comment_mismatches() -> dict:
    df = load_survey_data()

    tokenizer, model = load_sentiment_model()

    # --------------------------------------------------
    # 1. Keep only records with non-empty comments
    # --------------------------------------------------
    comment_mask = (
        df["comment"].notna()
        & df["comment"].astype(str).str.strip().ne("")
    )

    comment_df = df.loc[comment_mask].copy().reset_index(drop=True)

    comments = comment_df["comment"].astype(str).tolist()

    found = []
    batch_size = 16

    # --------------------------------------------------
    # 2. Get sentiment model labels
    # --------------------------------------------------
    id2label = {
        int(key): value.lower()
        for key, value in model.config.id2label.items()
    }

    # --------------------------------------------------
    # 3. Run sentiment inference in batches
    # --------------------------------------------------
    with torch.no_grad():

        for start in range(0, len(comment_df), batch_size):

            batch_comments = comments[start:start + batch_size]

            inputs = tokenizer(
                batch_comments,
                padding=True,
                truncation=True,
                max_length=128,
                return_tensors="pt"
            )

            outputs = model(**inputs)

            probabilities = torch.softmax(
                outputs.logits,
                dim=1
            )

            for index, scores in enumerate(probabilities):

                row = comment_df.iloc[start + index]

                label_scores = {
                    id2label[i]: float(scores[i])
                    for i in range(len(scores))
                }

                positive = label_scores.get("positive", 0.0)
                neutral = label_scores.get("neutral", 0.0)
                negative = label_scores.get("negative", 0.0)

                # Resolve close positive-neutral predictions.
                if (
                    abs(positive - neutral) <= 0.10
                    and positive > negative
                ):
                    sentiment = "positive"
                else:
                    sentiment = max(
                        label_scores,
                        key=label_scores.get
                    )

                # Identify score-comment contradictions.
                mismatch = (
                    (
                        row["score"] <= 6
                        and sentiment == "positive"
                    )
                    or
                    (
                        row["score"] >= 9
                        and sentiment == "negative"
                    )
                )

                if mismatch:
                    found.append({
                        "response_id": str(row["response_id"]),
                        "score": int(row["score"]),
                        "sentiment": sentiment,
                        "confidence": round(
                            label_scores[sentiment], 4
                        ),
                        "all_scores": {
                            key: round(value, 4)
                            for key, value in label_scores.items()
                        },
                        "comment": row["comment"],
                    })

    # --------------------------------------------------
    # 4. Return mismatch analysis
    # --------------------------------------------------
    return {
        "status": "success",
        "model": "looky/finbert-minilm-sentiment",
        "total_comments": len(comment_df),
        "mismatch_count": len(found),
        "mismatches": found,
    }
