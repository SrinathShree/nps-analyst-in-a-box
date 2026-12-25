import asyncio
from agents import Runner
from nps_insights_agent.agents.score_analyst_agent import ScoreAnalystAgent
from nps_insights_agent.agents.voice_of_customer_agent import VoiceOfCustomerAgent
from nps_insights_agent.agents.churn_risk_agent import ChurnRiskAgent
from nps_insights_agent.agents.action_planner_agent import ActionPlannerAgent
from nps_insights_agent.agents.report_writer_agent import ReportWriterAgent
from nps_insights_agent.schemas import (
    ScoreAnalystOutput, VoiceOfCustomerOutput, ChurnRiskOutput,
    ActionPlanOutput, ExecutiveReport,
)


async def _run_agent(agent, prompt, model):
    result = await Runner.run(agent, input=prompt)
    output = result.final_output
    if isinstance(output, model):
        return output
    if isinstance(output, str):
        return model.model_validate_json(output)
    return model.model_validate(output)


async def run_full_analysis() -> dict:
    # Phase 1: launch all three independent analyses concurrently.
    score_task = _run_agent(
        ScoreAnalystAgent,
        "Analyze overall, monthly, product, channel and tenure NPS. Use tools.",
        ScoreAnalystOutput,
    )
    voice_task = _run_agent(
        VoiceOfCustomerAgent,
        "Analyze all available survey comments. Identify themes and source quotes.",
        VoiceOfCustomerOutput,
    )
    churn_task = _run_agent(
        ChurnRiskAgent,
        "Calculate total, product and NPS-category revenue risk. Inspect mismatches.",
        ChurnRiskOutput,
    )

    score, voice, churn = await asyncio.gather(
        score_task, voice_task, churn_task
    )

    # Phase 2: planning depends on all three Phase 1 outputs.
    planner_prompt = (
        "Create a prioritized action plan using these validated findings:\n"
        f"SCORE_ANALYSIS:\n{score.model_dump_json()}\n"
        f"VOICE_OF_CUSTOMER:\n{voice.model_dump_json()}\n"
        f"CHURN_RISK:\n{churn.model_dump_json()}\n"
        "Use the what-if and callback tools. Do not sum overlapping scenarios."
    )
    action = await _run_agent(
        ActionPlannerAgent, planner_prompt, ActionPlanOutput
    )

    # Phase 3: report synthesis depends on all four specialist outputs.
    report_prompt = (
        "Write the executive report from these validated findings:\n"
        f"SCORE_ANALYSIS:\n{score.model_dump_json()}\n"
        f"VOICE_OF_CUSTOMER:\n{voice.model_dump_json()}\n"
        f"CHURN_RISK:\n{churn.model_dump_json()}\n"
        f"ACTION_PLAN:\n{action.model_dump_json()}\n"
    )
    report = await _run_agent(
        ReportWriterAgent, report_prompt, ExecutiveReport
    )

    return {
        "score": score,
        "voice": voice,
        "churn": churn,
        "action": action,
        "report": report,
    }



def render_markdown(bundle: dict) -> str:
    score = bundle["score"]
    voice = bundle["voice"]
    churn = bundle["churn"]
    action = bundle["action"]
    report = bundle["report"]

    lines = [
        f"# NPS Leadership Brief — {report.alert_level}",
        "",
        "## 1. Executive summary",
        report.executive_summary,
        "",
        "## 2. NPS performance",
        "",
        f"- Total responses: {score.overall.total_responses:,}",
        f"- Promoters: {score.overall.promoters:,} "
        f"({score.overall.promoter_percentage:.2f}%)",
        f"- Passives: {score.overall.passives:,} "
        f"({score.overall.passive_percentage:.2f}%)",
        f"- Detractors: {score.overall.detractors:,} "
        f"({score.overall.detractor_percentage:.2f}%)",
        f"- Overall NPS: {score.overall.nps:+.2f}",
        f"- Approximate 95% margin of error: "
        f"±{score.overall.margin_of_error:.2f} NPS points",
        "",
        "### Monthly NPS",
        "",
        "| Month | Responses | Promoters | Passives | Detractors | NPS |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for item in score.monthly_trends:
        m = item.metrics
        lines.append(
            f"| {item.month} | {m.total_responses} | "
            f"{m.promoters} | {m.passives} | "
            f"{m.detractors} | {m.nps:+.2f} |"
        )

    # Customer feedback: use VoiceOfCustomerAgent as the source.
    lines += [
        "",
        "## 3. Customer feedback",
        "",
        f"Total comments analyzed: {voice.total_comments_analyzed:,}",
        "",
        "| Theme | Mentions | Affected customers |",
        "|---|---:|---:|",
    ]

    for theme in voice.themes:
        lines.append(
            f"| {theme.theme} | {theme.mention_count} | "
            f"{theme.affected_customers} |"
        )

    for theme in voice.themes:
        lines += [
            "",
            f"### {theme.theme}",
            "",
            f"**Root-cause hypothesis:** {theme.root_cause_hypothesis}",
            "",
            "**Customer evidence:**",
        ]

        if theme.evidence_quotes:
            for quote in theme.evidence_quotes[:3]:
                lines.append(f'- "{quote}"')
        else:
            lines.append("- No source quotes available.")

    # Revenue risk: use ChurnRiskAgent as the source.
    assumptions = (
        churn.assumptions.model_dump()
        if hasattr(churn.assumptions, "model_dump")
        else churn.assumptions
    )

    lines += [
        "",
        "## 4. Revenue at risk",
        "",
        f"- Total customers: {churn.total_customers:,}",
        f"- Total annual revenue: "
        f"₹{churn.total_annual_revenue_inr:,.2f}",
        f"- Modeled expected annual revenue risk: "
        f"₹{churn.total_expected_risk_inr:,.2f}",
        f"- Modeled expected revenue risk: "
        f"₹{churn.total_expected_risk_lakh:.4f} lakh",
        "",
        "**Assumed annual churn probabilities:**",
        "",
    ]

    for category, rate in assumptions.items():
        lines.append(f"- {category.title()}: {rate:.1%}")

    lines += [
        "",
        "### Product-level revenue risk",
        "",
        "| Product | Customers | Annual revenue (INR) | "
        "Expected risk (INR) | Expected risk (lakh) |",
        "|---|---:|---:|---:|---:|",
    ]

    for item in churn.product_risks:
        lines.append(
            f"| {item.group} | {item.customer_count:,} | "
            f"{item.annual_revenue_inr:,.2f} | "
            f"{item.expected_revenue_risk_inr:,.2f} | "
            f"{item.expected_revenue_risk_lakh:.4f} |"
        )

    lines += [
        "",
        "### NPS-category revenue risk",
        "",
        "| NPS category | Customers | Annual revenue (INR) | "
        "Expected risk (INR) | Expected risk (lakh) |",
        "|---|---:|---:|---:|---:|",
    ]

    for item in churn.category_risks:
        lines.append(
            f"| {item.group} | {item.customer_count:,} | "
            f"{item.annual_revenue_inr:,.2f} | "
            f"{item.expected_revenue_risk_inr:,.2f} | "
            f"{item.expected_revenue_risk_lakh:.4f} |"
        )

    # Action plan: use ActionPlannerAgent as the source.
    lines += [
        "",
        "## 5. Recommended actions",
        "",
        "| Priority | Action | Target | NPS improvement "
        "(points) | Expected revenue saved (lakh) |",
        "|---:|---|---|---:|---:|",
    ]

    for item in sorted(action.recommendations, key=lambda x: x.priority):
        lines.append(
            f"| {item.priority} | {item.action} | "
            f"{item.target_segment} | "
            f"{item.expected_nps_improvement:+.2f} | "
            f"{item.expected_revenue_saved_lakh:.4f} |"
        )

    for item in sorted(action.recommendations, key=lambda x: x.priority):
        lines += [
            "",
            f"### Priority {item.priority}: {item.action}",
            "",
            f"- Target: {item.target_segment}",
            f"- Rationale: {item.rationale}",
            f"- Modeled NPS improvement: "
            f"{item.expected_nps_improvement:+.2f} points",
            f"- Modeled revenue saved: "
            f"₹{item.expected_revenue_saved_lakh:.4f} lakh",
        ]

    lines += [
        "",
        "**Callback customers:**",
        "",
    ]

    if action.callback_customer_ids:
        lines.append(", ".join(action.callback_customer_ids))
    else:
        lines.append("No callback customers returned.")

    lines += [
        "",
        "## 6. Data quality and limitations",
        "",
    ]

    for warning in churn.data_quality_warnings:
        lines.append(f"- {warning}")

    for caveat in report.data_caveats:
        lines.append(f"- {caveat}")

    lines += [
        "- Revenue risk is modeled using assumed churn probabilities; "
        "it is not observed churn or actual lost revenue.",
        "- What-if scenarios are independent and may overlap. "
        "Do not add their NPS improvements or revenue savings together.",
        "- Segments with fewer than 30 responses must not be ranked.",
        "- Root-cause statements are hypotheses, not confirmed causes.",
        "- Customer scores are not automatically changed when a "
        "score/comment mismatch is detected.",
    ]

    return "\n".join(lines)
