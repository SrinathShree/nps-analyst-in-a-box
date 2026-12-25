
from pathlib import Path
import pandas as pd

# ==========================================================
# M0 - NPS ANALYST IN A BOX
# Overall NPS + Monthly NPS + Worst Month Drill-down
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "nps_survey.csv"

df = pd.read_csv(DATA_PATH)

print("=" * 70)
print("             NPS ANALYST IN A BOX - M0")
print("=" * 70)


# ----------------------------------------------------------
# 1. Validate data
# ----------------------------------------------------------

required_columns = [
    "score",
    "month",
    "product",
    "channel",
    "tenure",
    "comment"
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

df["score"] = pd.to_numeric(df["score"], errors="coerce")

if df["score"].isna().any():
    raise ValueError("Invalid or missing NPS scores.")

if not df["score"].between(0, 10).all():
    raise ValueError("NPS scores must be between 0 and 10.")


# ----------------------------------------------------------
# 2. Classify customers
# ----------------------------------------------------------

def classify_nps(score):

    if score >= 9:
        return "Promoter"

    elif score >= 7:
        return "Passive"

    return "Detractor"


df["nps_category"] = df["score"].apply(classify_nps)


# ----------------------------------------------------------
# 3. Reusable NPS calculation
# ----------------------------------------------------------

def calculate_nps(data):

    total = len(data)

    if total == 0:
        return {
            "total": 0,
            "promoters": 0,
            "passives": 0,
            "detractors": 0,
            "promoter_pct": 0.0,
            "passive_pct": 0.0,
            "detractor_pct": 0.0,
            "nps": 0.0
        }

    promoters = (data["nps_category"] == "Promoter").sum()
    passives = (data["nps_category"] == "Passive").sum()
    detractors = (data["nps_category"] == "Detractor").sum()

    promoter_pct = promoters / total * 100
    passive_pct = passives / total * 100
    detractor_pct = detractors / total * 100

    nps = promoter_pct - detractor_pct

    return {
        "total": total,
        "promoters": promoters,
        "passives": passives,
        "detractors": detractors,
        "promoter_pct": round(promoter_pct, 1),
        "passive_pct": round(passive_pct, 1),
        "detractor_pct": round(detractor_pct, 1),
        "nps": round(nps, 1)
    }


# ----------------------------------------------------------
# 4. Overall NPS
# ----------------------------------------------------------

overall = calculate_nps(df)

print("\n1. OVERALL NPS")
print("-" * 70)

print(f"Total responses : {overall['total']}")
print(f"Promoters       : {overall['promoters']}")
print(f"Passives        : {overall['passives']}")
print(f"Detractors      : {overall['detractors']}")
print(f"Overall NPS     : {overall['nps']:+.1f}")


# ----------------------------------------------------------
# 5. Monthly NPS
# ----------------------------------------------------------

monthly_results = []

for month, group in df.groupby("month", sort=True):

    result = calculate_nps(group)

    monthly_results.append({
        "Month": month,
        "Responses": result["total"],
        "Promoters": result["promoters"],
        "Passives": result["passives"],
        "Detractors": result["detractors"],
        "NPS": result["nps"]
    })

monthly_df = pd.DataFrame(monthly_results)

print("\n2. MONTHLY NPS")
print("-" * 70)

print(monthly_df.to_string(index=False))


# ----------------------------------------------------------
# 6. Identify worst month
# ----------------------------------------------------------

worst_month_row = monthly_df.loc[monthly_df["NPS"].idxmin()]

worst_month = worst_month_row["Month"]

worst_month_data = df[df["month"] == worst_month].copy()

worst_result = calculate_nps(worst_month_data)

print("\n3. WORST MONTH IDENTIFICATION")
print("-" * 70)

print(f"Worst month     : {worst_month}")
print(f"Monthly NPS     : {worst_result['nps']:+.1f}")
print(f"Total responses : {worst_result['total']}")


# ----------------------------------------------------------
# 7. Worst month customer category drill-down
# ----------------------------------------------------------

print("\n4. WORST MONTH - CUSTOMER CATEGORY BREAKDOWN")
print("-" * 70)

category_breakdown = (
    worst_month_data["nps_category"]
    .value_counts()
    .reindex(["Promoter", "Passive", "Detractor"], fill_value=0)
)

category_df = category_breakdown.reset_index()
category_df.columns = ["Category", "Customers"]

category_df["Percentage"] = (
    category_df["Customers"] / len(worst_month_data) * 100
).round(1)

print(category_df.to_string(index=False))


# ----------------------------------------------------------
# 8. Worst month - Product breakdown
# ----------------------------------------------------------

print("\n5. WORST MONTH - PRODUCT BREAKDOWN")
print("-" * 70)

product_results = []

for product, group in worst_month_data.groupby("product"):

    result = calculate_nps(group)

    product_results.append({
        "Product": product,
        "Responses": result["total"],
        "Promoters": result["promoters"],
        "Passives": result["passives"],
        "Detractors": result["detractors"],
        "NPS": result["nps"]
    })

product_df = pd.DataFrame(product_results)

print(product_df.sort_values("NPS").to_string(index=False))


# ----------------------------------------------------------
# 9. Worst month - Channel breakdown
# ----------------------------------------------------------

print("\n6. WORST MONTH - CHANNEL BREAKDOWN")
print("-" * 70)

channel_results = []

for channel, group in worst_month_data.groupby("channel"):

    result = calculate_nps(group)

    channel_results.append({
        "Channel": channel,
        "Responses": result["total"],
        "Promoters": result["promoters"],
        "Passives": result["passives"],
        "Detractors": result["detractors"],
        "NPS": result["nps"]
    })

channel_df = pd.DataFrame(channel_results)

print(channel_df.sort_values("NPS").to_string(index=False))


# ----------------------------------------------------------
# 10. Worst month - Tenure breakdown
# ----------------------------------------------------------

print("\n7. WORST MONTH - TENURE BREAKDOWN")
print("-" * 70)

tenure_results = []

for tenure, group in worst_month_data.groupby("tenure"):

    result = calculate_nps(group)

    tenure_results.append({
        "Tenure": tenure,
        "Responses": result["total"],
        "Promoters": result["promoters"],
        "Passives": result["passives"],
        "Detractors": result["detractors"],
        "NPS": result["nps"]
    })

tenure_df = pd.DataFrame(tenure_results)

print(tenure_df.sort_values("NPS").to_string(index=False))


# ----------------------------------------------------------
# 11. Worst month - Detractor comments
# ----------------------------------------------------------

print("\n8. WORST MONTH - DETRACTOR COMMENTS")
print("-" * 70)

detractor_comments = worst_month_data.loc[
    worst_month_data["nps_category"] == "Detractor",
    "comment"
].dropna()

detractor_comments = detractor_comments[
    detractor_comments.str.strip() != ""
]

print(f"Total detractor comments: {len(detractor_comments)}")

for index, comment in enumerate(detractor_comments.head(20), start=1):

    print(f"{index}. {comment}")


# ----------------------------------------------------------
# 12. Data quality - score/comment mismatches
# ----------------------------------------------------------

print("\n9. WORST MONTH - POSSIBLE SCORE/COMMENT MISMATCHES")
print("-" * 70)

# Basic heuristic only: this is not a semantic contradiction detector.
positive_words = [
    "excellent", "great", "love", "good", "helpful",
    "smooth", "easy", "quick", "wonderful", "happy"
]

negative_words = [
    "bad", "poor", "terrible", "slow", "issue",
    "problem", "fail", "failed", "unable", "unhappy",
    "complaint", "waiting", "difficult"
]

for _, row in worst_month_data.iterrows():

    comment = str(row["comment"]).lower()

    if not comment.strip():
        continue

    positive_hits = sum(word in comment for word in positive_words)
    negative_hits = sum(word in comment for word in negative_words)

    if row["score"] <= 6 and positive_hits > 0 and negative_hits == 0:

        print(
            f"Potential mismatch | "
            f"Score: {row['score']} | "
            f"Comment: {row['comment']}"
        )


# ----------------------------------------------------------
# 13. Final M0 validation
# ----------------------------------------------------------

print("\n10. M0 VALIDATION")
print("-" * 70)

print(f"Total responses : {len(df)}")
print(f"Overall NPS     : {overall['nps']:+.1f}")
print(f"Worst month     : {worst_month}")
print(f"Worst month NPS : {worst_result['nps']:+.1f}")

if len(df) == 600 and overall["nps"] == 18.5:
    print("\nSUCCESS: M0 overall NPS validation passed.")
else:
    print("\nWARNING: M0 validation did not match the project target.")

print("\nM0 COMPLETED")
print("=" * 70)
