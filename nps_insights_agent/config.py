from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

SURVEY_PATH = Path(
    os.getenv(
        "NPS_SURVEY_PATH",
        str(PROJECT_ROOT / "data" / "nps_survey.csv")
    )
)

# LLM configuration for future agent integration
MODEL_NAME = os.getenv("NPS_MODEL", "gpt-6-luna")

HF_TOKEN = os.getenv("HF_TOKEN")

# NPS classification rules
PROMOTER_MIN_SCORE = 9
PASSIVE_MIN_SCORE = 7
DETRACTOR_MIN_SCORE = 0

# Low sample threshold
LOW_SAMPLE_THRESHOLD = 30

# Confidence interval
CONFIDENCE_LEVEL = 1.96  # 95%

# Annual churn probability assumptions
CHURN_RATES = {
    "Promoter": 0.03,
    "Passive": 0.10,
    "Detractor": 0.25
}

# Survey columns
REQUIRED_COLUMNS = [
    "response_id",
    "date",
    "month",
    "product",
    "tenure",
    "channel",
    "score",
    "comment",
    "annual_revenue_inr"
]

# Columns used for segment analysis
SEGMENT_COLUMNS = [
    "product",
    "channel",
    "tenure"
]

# Number of customers to include in callback list
DEFAULT_CALLBACK_LIMIT = 20

# Currency conversion
INR_PER_LAKH = 100000
