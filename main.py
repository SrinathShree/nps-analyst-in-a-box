
import argparse
import asyncio
import json
import logging
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

# main.py is located in the project root.
PROJECT_ROOT = Path(__file__).resolve().parent


# ---------------------------------------------------------
# COMMAND-LINE ARGUMENTS
# ---------------------------------------------------------

def parse_arguments():

    parser = argparse.ArgumentParser(
        description="NPS Analyst in a Box - AI-powered NPS analysis"
    )

    parser.add_argument(
        "--survey",
        type=str,
        default=None,
        help="Optional path to the NPS survey CSV file",
    )

    parser.add_argument(
        "--log-dir",
        type=str,
        default="logs",
        help="Directory for execution logs",
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Directory for generated reports",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed execution logging",
    )

    return parser.parse_args()


# ---------------------------------------------------------
# PATH RESOLUTION
# ---------------------------------------------------------

def resolve_project_path(path: str) -> Path:

    resolved = Path(path).expanduser()

    if not resolved.is_absolute():
        resolved = PROJECT_ROOT / resolved

    return resolved.resolve()


# ---------------------------------------------------------
# LOGGING
# ---------------------------------------------------------

def configure_logging(log_dir: str):

    path = resolve_project_path(log_dir)
    path.mkdir(parents=True, exist_ok=True)

    log_file = path / (
        f"nps_analysis_{datetime.now():%Y%m%d_%H%M%S}.log"
    )

    logging.basicConfig(
        level=logging.DEBUG,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        handlers=[
            logging.FileHandler(
                log_file,
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
        force=True,
    )

    return log_file


# ---------------------------------------------------------
# MAIN ANALYSIS WORKFLOW
# ---------------------------------------------------------

async def run_analysis(args):

    # 1. Load environment configuration.
    load_dotenv(PROJECT_ROOT / ".env")

    # 2. Configure optional survey override.
    if args.survey:

        survey_path = resolve_project_path(args.survey)

        if not survey_path.exists():
            raise FileNotFoundError(
                f"Survey CSV not found: {survey_path}"
            )

        os.environ["NPS_SURVEY_PATH"] = str(survey_path)

    # 3. Configure logging.
    log_file = configure_logging(args.log_dir)

    logger = logging.getLogger("nps_analyst")

    if args.verbose:
        logger.setLevel(logging.DEBUG)
    else:
        logger.setLevel(logging.INFO)

    logger.info("=" * 65)
    logger.info("NPS ANALYST IN A BOX")
    logger.info("=" * 65)

    start_time = datetime.now()

    try:

        # -------------------------------------------------
        # STEP 1: IMPORT PROJECT MODULES
        # -------------------------------------------------

        from nps_insights_agent.agents.orchestrator_agent import (
            run_full_analysis,
            render_markdown,
        )

        from fact_check import (
            fact_check_bundle,
            print_fact_check_report,
        )

        logger.info("Project modules loaded successfully.")

        # -------------------------------------------------
        # STEP 2: RUN ORCHESTRATOR
        # -------------------------------------------------

        logger.info(
            "Starting complete multi-agent analysis workflow..."
        )

        bundle = await run_full_analysis()

        logger.info(
            "Orchestrator completed all specialist analyses."
        )

        required_outputs = {
            "score",
            "voice",
            "churn",
            "action",
            "report",
        }

        missing_outputs = required_outputs - set(bundle.keys())

        if missing_outputs:
            raise RuntimeError(
                "Orchestrator returned incomplete outputs: "
                f"{sorted(missing_outputs)}"
            )

        # -------------------------------------------------
        # STEP 3: AUTOMATIC FACT CHECKING
        # -------------------------------------------------

        logger.info(
            "Starting independent Python fact-checking..."
        )

        fact_result = fact_check_bundle(bundle)

        print_fact_check_report(fact_result)

        logger.info(
            "Fact-check completed with status: %s",
            fact_result.status,
        )

        # -------------------------------------------------
        # STEP 4: GENERATE LEADERSHIP REPORT
        # -------------------------------------------------

        logger.info(
            "Generating executive leadership report..."
        )

        report = render_markdown(bundle)

        passed_checks = sum(
            1
            for item in fact_result.checks
            if item.passed
        )

        failed_checks = (
            len(fact_result.checks) - passed_checks
        )

        # Add automated validation results to the report.
        report += "\n\n## 7. Automated fact-check results\n\n"

        report += (
            f"- **Status:** {fact_result.status}\n"
            f"- **Total checks:** {len(fact_result.checks)}\n"
            f"- **Passed:** {passed_checks}\n"
            f"- **Failed:** {failed_checks}\n"
        )

        if fact_result.errors:

            report += "\n### Validation errors\n\n"

            for error in fact_result.errors:
                report += f"- {error}\n"

        # -------------------------------------------------
        # STEP 5: SAVE OUTPUT FILES
        # -------------------------------------------------

        output_dir = resolve_project_path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        report_path = (
            output_dir / f"nps_leadership_brief_{timestamp}.md"
        )

        json_path = (
            output_dir / f"nps_structured_outputs_{timestamp}.json"
        )

        # Save Markdown leadership report.
        report_path.write_text(
            report,
            encoding="utf-8",
        )

        # Serialize all specialist outputs.
        serializable = {
            key: value.model_dump(mode="json")
            for key, value in bundle.items()
        }

        # Include independent fact-check results.
        serializable["fact_check"] = (
            fact_result.model_dump(mode="json")
        )

        json_path.write_text(
            json.dumps(
                serializable,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        # -------------------------------------------------
        # STEP 6: DISPLAY FINAL RESULTS
        # -------------------------------------------------

        print("\n" + "=" * 65)
        print("NPS ANALYSIS COMPLETED")
        print("=" * 65)

        print(report)

        print("\n" + "=" * 65)
        print("GENERATED FILES")
        print("=" * 65)

        print(f"Leadership report : {report_path}")
        print(f"Structured JSON   : {json_path}")
        print(f"Execution log     : {log_file}")

        print("\n" + "=" * 65)
        print("FINAL VALIDATION STATUS:", fact_result.status)
        print("=" * 65)

        elapsed = (
            datetime.now() - start_time
        ).total_seconds()

        print(f"Total execution time: {elapsed:.2f} seconds")

        logger.info(
            "Analysis completed in %.2f seconds.",
            elapsed,
        )

        # Return failure if independent validation fails.
        return fact_result.status

    except Exception:

        logger.exception(
            "NPS analysis workflow failed."
        )

        raise


# ---------------------------------------------------------
# APPLICATION ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":

    args = parse_arguments()

    try:

        status = asyncio.run(
            run_analysis(args)
        )

        raise SystemExit(
            0 if status == "PASS" else 1
        )

    except KeyboardInterrupt:

        print("\nAnalysis interrupted by user.")

        raise SystemExit(130)

    except Exception as exc:

        print(f"\n[FATAL ERROR] {exc}")

        raise SystemExit(1)
