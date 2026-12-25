
from nps_insights_agent.schemas import (
    ScoreAnalystOutput,
    VoiceOfCustomerOutput,
    ChurnRiskOutput,
    ActionPlanOutput,
    ExecutiveReport,
    FactCheckOutput,
    FactCheckIssue,
)

from nps_insights_agent.tools.survey_tools import (
    load_survey_data,
    calculate_nps,
    get_revenue_at_risk,
    get_callback_list,
)

from nps_insights_agent.config import (
    LOW_SAMPLE_THRESHOLD,
    INR_PER_LAKH,
)


def fact_check_bundle(bundle: dict) -> FactCheckOutput:
    """
    Independently validate all specialist outputs against source data.

    Python is the source of truth for numerical validation.
    LLM-generated explanations and summaries are not trusted
    as substitutes for deterministic calculations.
    """

    issues = []
    errors = []

    # ---------------------------------------------------------
    # 1. SCHEMA VALIDATION
    # ---------------------------------------------------------

    expected_models = {
        "score": ScoreAnalystOutput,
        "voice": VoiceOfCustomerOutput,
        "churn": ChurnRiskOutput,
        "action": ActionPlanOutput,
        "report": ExecutiveReport,
    }

    validated = {}

    for key, model in expected_models.items():

        try:
            validated[key] = model.model_validate(bundle[key])

            issues.append(
                FactCheckIssue(
                    check=f"{key} schema",
                    expected=model.__name__,
                    actual="valid",
                    passed=True,
                )
            )

        except Exception as exc:

            error_message = (
                f"{key} schema validation failed: "
                f"{type(exc).__name__}: {exc}"
            )

            errors.append(error_message)

            issues.append(
                FactCheckIssue(
                    check=f"{key} schema",
                    expected=model.__name__,
                    actual=str(exc),
                    passed=False,
                )
            )

    if errors:
        return FactCheckOutput(
            status="FAIL",
            checks=issues,
            errors=errors,
        )

    score = validated["score"]
    voice = validated["voice"]
    churn = validated["churn"]
    action = validated["action"]
    report = validated["report"]

    # ---------------------------------------------------------
    # 2. SOURCE DATA
    # ---------------------------------------------------------

    df = load_survey_data()

    expected_nps = calculate_nps(df)

    # ---------------------------------------------------------
    # 3. REUSABLE COMPARISON FUNCTION
    # ---------------------------------------------------------

    def compare(
        check,
        expected,
        actual,
        tolerance=0.02,
    ):
        try:
            expected_value = float(expected)
            actual_value = float(actual)

            passed = (
                abs(expected_value - actual_value) <= tolerance
            )

        except (TypeError, ValueError):
            expected_value = expected
            actual_value = actual
            passed = expected == actual

        issues.append(
            FactCheckIssue(
                check=check,
                expected=str(expected_value),
                actual=str(actual_value),
                passed=passed,
            )
        )

        if not passed:
            errors.append(
                f"{check}: expected {expected_value}, "
                f"got {actual_value}"
            )

        return passed

    # ---------------------------------------------------------
    # 4. OVERALL NPS VALIDATION
    # ---------------------------------------------------------

    actual_nps = score.overall

    compare(
        "overall response count",
        expected_nps.total_responses,
        actual_nps.total_responses,
        0,
    )

    compare(
        "overall promoter count",
        expected_nps.promoters,
        actual_nps.promoters,
        0,
    )

    compare(
        "overall passive count",
        expected_nps.passives,
        actual_nps.passives,
        0,
    )

    compare(
        "overall detractor count",
        expected_nps.detractors,
        actual_nps.detractors,
        0,
    )

    compare(
        "overall NPS",
        expected_nps.nps,
        actual_nps.nps,
    )

    # ---------------------------------------------------------
    # 5. MONTHLY NPS VALIDATION
    # ---------------------------------------------------------

    expected_months = {}

    for month, group in df.groupby("month"):

        expected_months[str(month).lower()] = calculate_nps(group)

    actual_months = {
        item.month.lower(): item.metrics
        for item in score.monthly_trends
    }

    for month, expected in expected_months.items():

        actual = actual_months.get(month)

        if actual is None:

            errors.append(
                f"Missing monthly NPS result: {month}"
            )

            issues.append(
                FactCheckIssue(
                    check=f"{month} monthly NPS",
                    expected=str(expected.nps),
                    actual="missing",
                    passed=False,
                )
            )

            continue

        compare(
            f"{month} response count",
            expected.total_responses,
            actual.total_responses,
            0,
        )

        compare(
            f"{month} promoter count",
            expected.promoters,
            actual.promoters,
            0,
        )

        compare(
            f"{month} passive count",
            expected.passives,
            actual.passives,
            0,
        )

        compare(
            f"{month} detractor count",
            expected.detractors,
            actual.detractors,
            0,
        )

        compare(
            f"{month} NPS",
            expected.nps,
            actual.nps,
        )

    for month in actual_months:

        if month not in expected_months:

            errors.append(
                f"Unexpected monthly result: {month}"
            )

            issues.append(
                FactCheckIssue(
                    check=f"{month} unexpected month",
                    expected="No additional month",
                    actual=month,
                    passed=False,
                )
            )

    # ---------------------------------------------------------
    # 6. REVENUE RISK VALIDATION
    # ---------------------------------------------------------

    expected_product_risk = get_revenue_at_risk(
        group_by="product"
    )

    expected_category_risk = get_revenue_at_risk(
        group_by="nps_category"
    )

    compare(
        "total customer count",
        expected_product_risk["total_customers"],
        churn.total_customers,
        0,
    )

    compare(
        "total annual revenue INR",
        expected_product_risk["total_annual_revenue_inr"],
        churn.total_annual_revenue_inr,
        0.02,
    )

    compare(
        "total expected revenue risk INR",
        expected_product_risk["total_expected_risk_inr"],
        churn.total_expected_risk_inr,
        0.02,
    )

    compare(
        "total expected revenue risk lakh",
        expected_product_risk["total_expected_risk_lakh"],
        churn.total_expected_risk_lakh,
        0.0001,
    )

    # ---------------------------------------------------------
    # 7. PRODUCT-LEVEL REVENUE VALIDATION
    # ---------------------------------------------------------

    expected_products = {
        item["group"]: item
        for item in expected_product_risk["groups"]
    }

    actual_products = {
        item.group: item
        for item in churn.product_risks
    }

    for name, expected in expected_products.items():

        actual = actual_products.get(name)

        if actual is None:

            errors.append(
                f"Missing product risk row: {name}"
            )

            issues.append(
                FactCheckIssue(
                    check=f"{name} product risk",
                    expected="Present",
                    actual="Missing",
                    passed=False,
                )
            )

            continue

        compare(
            f"{name} customer count",
            expected["customer_count"],
            actual.customer_count,
            0,
        )

        compare(
            f"{name} annual revenue INR",
            expected["annual_revenue_inr"],
            actual.annual_revenue_inr,
            0.02,
        )

        compare(
            f"{name} expected risk INR",
            expected["expected_revenue_risk_inr"],
            actual.expected_revenue_risk_inr,
            0.02,
        )

        compare(
            f"{name} expected risk lakh",
            expected["expected_revenue_risk_lakh"],
            actual.expected_revenue_risk_lakh,
            0.0001,
        )

    for name in actual_products:

        if name not in expected_products:

            errors.append(
                f"Unexpected product risk row: {name}"
            )

    # ---------------------------------------------------------
    # 8. CATEGORY-LEVEL REVENUE VALIDATION
    # ---------------------------------------------------------

    expected_categories = {
        item["group"]: item
        for item in expected_category_risk["groups"]
    }

    actual_categories = {
        item.group: item
        for item in churn.category_risks
    }

    for name, expected in expected_categories.items():

        actual = actual_categories.get(name)

        if actual is None:

            errors.append(
                f"Missing NPS category risk row: {name}"
            )

            issues.append(
                FactCheckIssue(
                    check=f"{name} category risk",
                    expected="Present",
                    actual="Missing",
                    passed=False,
                )
            )

            continue

        compare(
            f"{name} category customer count",
            expected["customer_count"],
            actual.customer_count,
            0,
        )

        compare(
            f"{name} category annual revenue INR",
            expected["annual_revenue_inr"],
            actual.annual_revenue_inr,
            0.02,
        )

        compare(
            f"{name} category expected risk INR",
            expected["expected_revenue_risk_inr"],
            actual.expected_revenue_risk_inr,
            0.02,
        )

        compare(
            f"{name} category expected risk lakh",
            expected["expected_revenue_risk_lakh"],
            actual.expected_revenue_risk_lakh,
            0.0001,
        )

    for name in actual_categories:

        if name not in expected_categories:

            errors.append(
                f"Unexpected NPS category risk row: {name}"
            )

    # ---------------------------------------------------------
    # 9. CHURN ASSUMPTION VALIDATION
    # ---------------------------------------------------------

    expected_assumptions = (
        expected_product_risk["assumptions"]
    )

    actual_assumptions = (
        churn.assumptions.model_dump()
        if hasattr(churn.assumptions, "model_dump")
        else churn.assumptions
    )

    for category, expected_rate in expected_assumptions.items():

        actual_rate = actual_assumptions.get(category)

        if actual_rate is None:
            actual_rate = actual_assumptions.get(
                category.lower()
            )

        if actual_rate is None:

            errors.append(
                f"Missing churn assumption: {category}"
            )

            issues.append(
                FactCheckIssue(
                    check=f"{category} churn assumption",
                    expected=str(expected_rate),
                    actual="missing",
                    passed=False,
                )
            )

            continue

        compare(
            f"{category} churn assumption",
            expected_rate,
            actual_rate,
            0.000001,
        )

    # ---------------------------------------------------------
    # 10. INR TO LAKH CONVERSION
    # ---------------------------------------------------------

    compare(
        "INR-to-lakh conversion",
        churn.total_expected_risk_inr / INR_PER_LAKH,
        churn.total_expected_risk_lakh,
        0.0001,
    )

    # ---------------------------------------------------------
    # 11. LOW-SAMPLE SEGMENT VALIDATION
    # ---------------------------------------------------------

    for segment in score.segments:

        expected_reliability = (
            segment.sample_size >= LOW_SAMPLE_THRESHOLD
        )

        compare(
            (
                f"{segment.segment_value} "
                "segment reliability flag"
            ),
            expected_reliability,
            segment.reliable_for_ranking,
            0,
        )

    # ---------------------------------------------------------
    # 12. CUSTOMER QUOTE VALIDATION
    # ---------------------------------------------------------

    source_comments = set(
        df["comment"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    for theme in voice.themes:

        for quote in theme.evidence_quotes:

            quote_found = (
                isinstance(quote, str)
                and quote.strip() in source_comments
            )

            issues.append(
                FactCheckIssue(
                    check=(
                        f"{theme.theme} evidence quote"
                    ),
                    expected="Exact source comment",
                    actual=(
                        "Found in source data"
                        if quote_found
                        else "Not found"
                    ),
                    passed=quote_found,
                )
            )

            if not quote_found:

                errors.append(
                    f"Unsupported customer quote: {quote[:80]}"
                )

    # ---------------------------------------------------------
    # 13. CALLBACK ID VALIDATION
    # ---------------------------------------------------------

    callback_candidates = get_callback_list(limit=20)

    valid_callback_ids = {
        str(item.get("response_id"))
        for item in callback_candidates
        if item.get("response_id") is not None
    }

    selected_callback_ids = [
        str(customer_id)
        for customer_id in action.callback_customer_ids
    ]

    for customer_id in selected_callback_ids:

        passed = customer_id in valid_callback_ids

        issues.append(
            FactCheckIssue(
                check=f"Callback customer ID {customer_id}",
                expected="Present in callback candidates",
                actual=(
                    "Valid callback candidate"
                    if passed
                    else "Not present"
                ),
                passed=passed,
            )
        )

        if not passed:

            errors.append(
                f"Invalid callback customer ID: {customer_id}"
            )

    if len(selected_callback_ids) != len(
        set(selected_callback_ids)
    ):

        errors.append(
            "Duplicate customer IDs found in callback list."
        )

        issues.append(
            FactCheckIssue(
                check="Callback ID uniqueness",
                expected="Unique customer IDs",
                actual="Duplicate IDs found",
                passed=False,
            )
        )

    # ---------------------------------------------------------
    # 14. ACTION PLAN VALIDATION
    # ---------------------------------------------------------

    priorities = [
        item.priority
        for item in action.recommendations
    ]

    compare(
        "Action priority uniqueness",
        len(priorities),
        len(set(priorities)),
        0,
    )

    for recommendation in action.recommendations:

        if recommendation.expected_revenue_saved_lakh < 0:

            errors.append(
                "Negative modeled revenue savings found "
                f"for priority {recommendation.priority}"
            )

        if recommendation.expected_nps_improvement < 0:

            errors.append(
                "Negative NPS improvement found "
                f"for priority {recommendation.priority}"
            )

    # ---------------------------------------------------------
    # 15. EXECUTIVE REPORT VALIDATION
    # ---------------------------------------------------------

    if report.alert_level not in {"GREEN", "AMBER", "RED"}:

        errors.append(
            f"Invalid executive alert level: {report.alert_level}"
        )

    # Report must disclose that revenue risk is modeled.
    report_text = " ".join([
        report.executive_summary,
        report.revenue_risk_summary,
        *report.data_caveats,
    ]).lower()

    modeled_disclosed = (
        "model" in report_text
        and (
            "churn" in report_text
            or "risk" in report_text
        )
    )

    issues.append(
        FactCheckIssue(
            check="Executive report modeled-risk disclosure",
            expected="Modeled revenue risk disclosed",
            actual=(
                "Disclosure present"
                if modeled_disclosed
                else "Disclosure missing"
            ),
            passed=modeled_disclosed,
        )
    )

    if not modeled_disclosed:

        errors.append(
            "Executive report does not adequately disclose "
            "that revenue risk is modeled."
        )

    # ---------------------------------------------------------
    # 16. FINAL RESULT
    # ---------------------------------------------------------

    return FactCheckOutput(
        status="PASS" if not errors else "FAIL",
        checks=issues,
        errors=errors,
    )


def print_fact_check_report(
    result: FactCheckOutput,
) -> None:

    print("\n" + "=" * 68)
    print(f"FACT CHECK STATUS: {result.status}")
    print("=" * 68)

    for item in result.checks:

        mark = "PASS" if item.passed else "FAIL"

        print(
            f"[{mark}] {item.check}: "
            f"expected={item.expected}; "
            f"actual={item.actual}"
        )

    passed_count = sum(
        1 for item in result.checks if item.passed
    )

    failed_count = len(result.checks) - passed_count

    print("\n" + "-" * 68)
    print(f"Total checks : {len(result.checks)}")
    print(f"Passed       : {passed_count}")
    print(f"Failed       : {failed_count}")
    print("-" * 68)

    if result.errors:

        print("\nErrors:")

        for error in result.errors:
            print(f"- {error}")

    print("=" * 68)
