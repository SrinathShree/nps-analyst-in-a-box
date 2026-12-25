from nps_insights_agent.tools.survey_tools import load_survey_data, calculate_nps
from nps_insights_agent.config import CHURN_RATES, INR_PER_LAKH
from nps_insights_agent.tools.theme_tools import identify_themes


def estimate_fix_impact() -> dict:
    df = load_survey_data()
    baseline = calculate_nps(df)
    scenarios = []

    # Each scenario is calculated independently. Customers can appear in
    # multiple themes, so scenario impacts must never be added together.
    for theme in [
        "OTP/Login", "Mobile App", "Customer Service", "Fees/Charges",
        "Relationship Manager", "Transaction", "Account Opening",
    ]:
        mask = df["comment"].apply(lambda c: theme in identify_themes(str(c)))
        affected = df[mask & (df["nps_category"] == "Detractor")].copy()
        if affected.empty:
            continue

        simulated = df.copy()
        simulated.loc[affected.index, "nps_category"] = "Passive"
        after = calculate_nps(simulated)

        revenue_saved = float(
            (affected["annual_revenue_inr"] *
             (CHURN_RATES["Detractor"] - CHURN_RATES["Passive"])).sum()
        )
        scenarios.append({
            "theme": theme,
            "affected_detractors": len(affected),
            "baseline_nps": baseline.nps,
            "simulated_nps": after.nps,
            "nps_improvement": round(after.nps - baseline.nps, 2),
            "expected_revenue_saved_inr": round(revenue_saved, 2),
            "expected_revenue_saved_lakh": round(revenue_saved / INR_PER_LAKH, 4),
        })

    scenarios.sort(key=lambda x: x["expected_revenue_saved_inr"], reverse=True)
    return {
        "scenarios": scenarios,
        "warning": (
            "Scenarios are independent what-if simulations. Themes overlap; "
            "do not sum their NPS improvements or revenue savings."
        ),
    }
