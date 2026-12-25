from collections import defaultdict
from nps_insights_agent.tools.survey_tools import load_survey_data

THEME_KEYWORDS = {
    "OTP/Login": ["otp", "login", "log in", "password", "verification", "authentication"],
    "Mobile App": ["app", "crash", "update", "slow", "mobile", "screen"],
    "Customer Service": ["support", "service", "call centre", "call center", "representative", "branch"],
    "Fees/Charges": ["fee", "fees", "charge", "charges", "deduction", "hidden cost"],
    "Relationship Manager": ["relationship manager", "rm", "advisor", "adviser"],
    "Transaction": ["transaction", "transfer", "payment", "withdrawal", "deposit"],
    "Account Opening": ["account opening", "onboarding", "open account", "kyc"],
}


def identify_themes(comment: str) -> list[str]:
    text = (comment or "").lower()
    return [
        theme for theme, keywords in THEME_KEYWORDS.items()
        if any(keyword in text for keyword in keywords)
    ]


def get_comment_themes(
    customer_group: str = "all",
    month: str | None = None,
    top_n: int = 10,
) -> dict:
    df = load_survey_data()
    if customer_group.lower() in {"promoter", "passive", "detractor"}:
        df = df[df["nps_category"].str.lower() == customer_group.lower()]
    elif customer_group.lower() != "all":
        raise ValueError("customer_group must be all, promoter, passive, or detractor")
    if month:
        df = df[df["month"].str.lower() == month.lower()]

    aggregates = defaultdict(lambda: {"quotes": [], "ids": set()})
    for row in df.itertuples():
        comment = str(row.comment).strip()
        if not comment:
            continue
        for theme in identify_themes(comment):
            aggregates[theme]["ids"].add(str(row.response_id))
            if len(aggregates[theme]["quotes"]) < 5 and comment not in aggregates[theme]["quotes"]:
                aggregates[theme]["quotes"].append(comment)

    themes = []
    for theme, item in aggregates.items():
        themes.append({
            "theme": theme,
            "mention_count": len(item["ids"]),
            "affected_customers": len(item["ids"]),
            "evidence_quotes": item["quotes"],
            "root_cause_hypothesis": (
                f"Customer comments mentioning {theme.lower()} indicate a potential "
                "process, usability, or communication issue; validate with operational data."
            ),
        })
    themes.sort(key=lambda x: x["mention_count"], reverse=True)
    return {
        "total_comments_analyzed": int((df["comment"].str.strip() != "").sum()),
        "themes": themes[:top_n],
    }
