from agents import Agent, function_tool
from nps_insights_agent.config import MODEL_NAME
from nps_insights_agent.schemas import VoiceOfCustomerOutput
from nps_insights_agent.tools.theme_tools import get_comment_themes


@function_tool
def analyze_customer_themes(
    customer_group: str = "all",
    month: str | None = None,
    top_n: int = 10,
) -> dict:
    """Identify recurring customer-comment themes and return source quotes."""
    return get_comment_themes(customer_group, month, top_n)


VoiceOfCustomerAgent = Agent(
    name="VoiceOfCustomerAgent",
    model=MODEL_NAME,
    instructions="""
    Use the theme tool. Explain recurring themes and likely root causes.
    Include only quotes returned by the tool; do not invent or rewrite quotes.
    Treat root causes as hypotheses, not proven facts.
    """,
    tools=[analyze_customer_themes],
    output_type=VoiceOfCustomerOutput,
)
