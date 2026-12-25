
from agents import Agent, function_tool

from nps_insights_agent.config import MODEL_NAME
from nps_insights_agent.schemas import ChurnRiskOutput
from nps_insights_agent.tools.survey_tools import (
    get_revenue_at_risk,
    find_score_comment_mismatches,
)


@function_tool
def get_churn_risk_data() -> dict:
    """
    Collect all churn-risk calculations and data-quality findings.

    This tool:
    1. Calculates revenue risk grouped by product.
    2. Calculates revenue risk grouped by NPS category.
    3. Checks for contradictory NPS scores and comment sentiment.
    4. Returns the results in a single structured dictionary.

    All financial calculations are performed by Python tools.
    """

    # --------------------------------------------------
    # 1. Revenue risk grouped by product
    # --------------------------------------------------
    product_result = get_revenue_at_risk(group_by="product")

    # --------------------------------------------------
    # 2. Revenue risk grouped by NPS category
    # --------------------------------------------------
    category_result = get_revenue_at_risk(group_by="nps_category")

    # --------------------------------------------------
    # 3. Score and comment mismatch screening
    # --------------------------------------------------
    mismatch_result = find_score_comment_mismatches()

    # --------------------------------------------------
    # 4. Validate tool responses
    # --------------------------------------------------
    required_fields = [
        "groups",
        "total_customers",
        "total_annual_revenue_inr",
        "total_expected_risk_inr",
        "total_expected_risk_lakh",
        "assumptions",
    ]

    for field in required_fields:
        if field not in product_result:
            raise ValueError(
                f"Product revenue-risk result is missing: {field}"
            )

    if "groups" not in category_result:
        raise ValueError(
            "Category revenue-risk result is missing 'groups'."
        )

    if not isinstance(product_result["groups"], list):
        raise TypeError("Product risk groups must be a list.")

    if not isinstance(category_result["groups"], list):
        raise TypeError("Category risk groups must be a list.")

    # --------------------------------------------------
    # 5. Normalize assumptions for ChurnAssumptions
    # --------------------------------------------------
    raw_assumptions = product_result["assumptions"]

    assumptions = {
        "promoter": raw_assumptions.get(
            "promoter",
            raw_assumptions.get("Promoter")
        ),
        "passive": raw_assumptions.get(
            "passive",
            raw_assumptions.get("Passive")
        ),
        "detractor": raw_assumptions.get(
            "detractor",
            raw_assumptions.get("Detractor")
        ),
    }

    if any(value is None for value in assumptions.values()):
        raise ValueError(
            "Revenue-risk assumptions are incomplete."
        )

    # --------------------------------------------------
    # 6. Prepare data-quality warnings
    # --------------------------------------------------
    warnings = []

    mismatch_count = mismatch_result.get("mismatch_count", 0)
    total_comments = mismatch_result.get("total_comments", 0)

    if mismatch_count > 0:
        warnings.append(
            f"Sentiment screening identified {mismatch_count} "
            f"potential score/comment mismatches among "
            f"{total_comments} analyzed comments. "
            "These records should be reviewed; survey scores "
            "have not been changed."
        )

    if mismatch_result.get("status") not in (None, "success"):
        warnings.append(
            "The score/comment mismatch screening did not "
            "complete successfully."
        )

    # Preserve any warnings supplied by the underlying tool.
    warnings.extend(mismatch_result.get("warnings", []))

    # --------------------------------------------------
    # 7. Return consolidated structured results
    # --------------------------------------------------
    return {
        "total_customers": product_result["total_customers"],

        "total_annual_revenue_inr": (
            product_result["total_annual_revenue_inr"]
        ),

        "total_expected_risk_inr": (
            product_result["total_expected_risk_inr"]
        ),

        "total_expected_risk_lakh": (
            product_result["total_expected_risk_lakh"]
        ),

        "assumptions": assumptions,

        "product_risks": product_result["groups"],

        "category_risks": category_result["groups"],

        "data_quality_warnings": warnings,

        "mismatches": mismatch_result.get("mismatches", []),
    }


# ======================================================
# CHURN RISK AGENT
# ======================================================

ChurnRiskAgent = Agent(
    name="ChurnRiskAgent",

    model=MODEL_NAME,

    instructions="""
    You are the Churn Risk Analyst for a banking institution.

    Your responsibility is to analyze customer revenue exposure,
    churn risk, and survey data-quality issues.

    TOOL USAGE:
    - You MUST call get_churn_risk_data exactly once.
    - The tool already calculates revenue risk by product and
      NPS category and performs score/comment mismatch screening.
    - Use the returned results to populate the output schema.

    FINANCIAL REPORTING:
    - Preserve all financial figures returned by the tool.
    - Use INR for financial amounts.
    - Use INR lakh for lakh-denominated values.
    - Do not independently recalculate or invent financial figures.
    - Do not confuse annual revenue with expected revenue risk.

    CHURN ASSUMPTIONS:
    - Promoter: 3% assumed churn probability.
    - Passive: 10% assumed churn probability.
    - Detractor: 25% assumed churn probability.

    Clearly explain that revenue at risk is modeled expected
    loss based on assumed churn probabilities, not observed
    customer churn or confirmed lost revenue.

    DATA QUALITY:
    - Report all returned data-quality warnings.
    - Preserve all mismatch records returned by the tool.
    - Never silently exclude records.
    - Never modify survey scores.
    - Do not claim that a sentiment mismatch proves the
      original survey score is incorrect.

    OUTPUT:
    - Populate product_risks using the product breakdown.
    - Populate category_risks using the NPS category breakdown.
    - Populate assumptions using the returned assumptions.
    - Populate mismatches and data_quality_warnings using
      the returned screening results.
    - Do not leave either risk breakdown empty when the
      tool provides valid groups.
    """,

    tools=[
        get_churn_risk_data,
    ],

    output_type=ChurnRiskOutput,
)
