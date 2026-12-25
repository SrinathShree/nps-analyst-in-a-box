from agents import Agent, function_tool
from nps_insights_agent.config import MODEL_NAME, LOW_SAMPLE_THRESHOLD
from nps_insights_agent.schemas import ScoreAnalystOutput
from nps_insights_agent.tools.survey_tools import get_nps_overview, get_nps_by_segment


@function_tool
def get_overall_nps_analysis() -> dict:
    """Calculate overall NPS and monthly NPS trends from the survey CSV."""
    return get_nps_overview()


@function_tool
def get_segment_nps_analysis(segment_column: str, month: str | None = None) -> dict:
    """Calculate NPS by product, channel, or tenure. Segments under 30 are not rankable."""
    return get_nps_by_segment(segment_column, month)


ScoreAnalystAgent = Agent(
    name="ScoreAnalystAgent",
    model=MODEL_NAME,
    instructions=f"""
    Use the Python tools to report overall NPS, monthly trends and product,
    channel and tenure segments. Never invent or recalculate figures.
    A segment with fewer than {LOW_SAMPLE_THRESHOLD} responses must not be
    described as best or worst. Distinguish NPS points from percentages.
    Return concise evidence-based observations.
    """,
    tools=[get_overall_nps_analysis, get_segment_nps_analysis],
    output_type=ScoreAnalystOutput,
)
