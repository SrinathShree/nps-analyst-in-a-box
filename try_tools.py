
import json
import logging
from datetime import datetime

from pydantic import BaseModel

from nps_insights_agent.tools.survey_tools import (
    load_survey_data,
    get_nps_overview,
    get_nps_by_segment,
    get_revenue_at_risk,
    find_score_comment_mismatches,
    get_callback_list,
)

from nps_insights_agent.tools.theme_tools import (
    get_comment_themes,
)

from nps_insights_agent.tools.whatif_tools import (
    estimate_fix_impact,
)


# ---------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# Helper: Convert Pydantic models / dictionaries to JSON
# ---------------------------------------------------------

def serialize_result(result):
    """
    Supports:
    - Pydantic v2 models
    - Dictionaries
    - Lists
    - Standard Python objects
    """

    if isinstance(result, BaseModel):
        return result.model_dump(mode="json")

    if isinstance(result, dict):
        return {
            key: serialize_result(value)
            for key, value in result.items()
        }

    if isinstance(result, list):
        return [
            serialize_result(item)
            for item in result
        ]

    if isinstance(result, datetime):
        return result.isoformat()

    return result


def print_result(title: str, result):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)

    output = serialize_result(result)

    print(
        json.dumps(
            output,
            indent=4,
            ensure_ascii=False,
            default=str,
        )
    )


# ---------------------------------------------------------
# 1. Test CSV loading and validation
# ---------------------------------------------------------

def test_load_survey_data():

    print_result(
        "1. SURVEY DATA VALIDATION",
        {
            "status": "success",
            "rows_loaded": len(load_survey_data()),
            "columns": list(load_survey_data().columns),
        },
    )


# ---------------------------------------------------------
# 2. Test overall NPS calculation
# ---------------------------------------------------------

def test_nps_overview():

    result = get_nps_overview()

    print_result(
        "2. OVERALL NPS ANALYSIS",
        result,
    )


# ---------------------------------------------------------
# 3. Test NPS segment analysis
# ---------------------------------------------------------

def test_nps_by_segment():

    for segment in ["product", "channel", "tenure"]:

        result = get_nps_by_segment(
            segment_column=segment
        )

        print_result(
            f"3. NPS BY {segment.upper()}",
            result,
        )


# ---------------------------------------------------------
# 4. Test monthly NPS and revenue risk
# ---------------------------------------------------------

def test_revenue_at_risk():

    for group_by in [
        "nps_category",
        "product",
        "channel",
        "tenure",
    ]:

        result = get_revenue_at_risk(
            group_by=group_by
        )

        print_result(
            f"4. REVENUE AT RISK BY {group_by.upper()}",
            result,
        )


# ---------------------------------------------------------
# 5. Test Transformers-based sentiment mismatch detection
# ---------------------------------------------------------

def test_score_comment_mismatches():

    result = find_score_comment_mismatches()

    print_result(
        "5. FINBERT-MINILM SCORE-COMMENT MISMATCHES",
        result,
    )


# ---------------------------------------------------------
# 6. Test customer feedback themes
# ---------------------------------------------------------

def test_customer_themes():

    result = get_comment_themes(
        customer_group="all",
        top_n=10,
    )

    print_result(
        "6. CUSTOMER FEEDBACK THEMES",
        result,
    )


# ---------------------------------------------------------
# 7. Test what-if impact simulations
# ---------------------------------------------------------

def test_whatif_impact():

    result = estimate_fix_impact()

    print_result(
        "7. WHAT-IF IMPACT ANALYSIS",
        result,
    )


# ---------------------------------------------------------
# 8. Test callback list
# ---------------------------------------------------------

def test_callback_list():

    result = get_callback_list(
        limit=20
    )

    print_result(
        "8. HIGH-VALUE CUSTOMER CALLBACK LIST",
        result,
    )


# ---------------------------------------------------------
# Main execution
# ---------------------------------------------------------

def main():

    tests = [
        ("Survey data validation", test_load_survey_data),
        ("Overall NPS", test_nps_overview),
        ("Segment NPS", test_nps_by_segment),
        ("Revenue at risk", test_revenue_at_risk),
        ("Sentiment mismatches", test_score_comment_mismatches),
        ("Customer themes", test_customer_themes),
        ("What-if impact", test_whatif_impact),
        ("Callback list", test_callback_list),
    ]

    failures = []

    print("\n")
    print("#" * 80)
    print("NPS ANALYST IN A BOX - TOOL TESTING")
    print("#" * 80)

    for name, test_function in tests:

        try:
            test_function()

            logger.info(
                "PASSED: %s",
                name,
            )

        except Exception as exc:

            failures.append({
                "test": name,
                "error": str(exc),
            })

            logger.exception(
                "FAILED: %s",
                name,
            )

    # -----------------------------------------------------
    # Final test summary
    # -----------------------------------------------------

    print("\n")
    print("#" * 80)
    print("TOOL TEST SUMMARY")
    print("#" * 80)

    print(f"Total tests: {len(tests)}")
    print(f"Passed: {len(tests) - len(failures)}")
    print(f"Failed: {len(failures)}")

    if failures:

        print("\nFAILED TESTS:")

        print(
            json.dumps(
                failures,
                indent=4,
                ensure_ascii=False,
            )
        )

    else:

        print("\nAll tool tests completed successfully!")


if __name__ == "__main__":
    main()
