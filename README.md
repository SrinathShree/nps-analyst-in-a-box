
# NPS Analyst in a Box

An agentic AI project that transforms customer Net Promoter Score (NPS) survey data into actionable business insights and an evidence-backed executive leadership report.

The system combines deterministic Python analytics with multiple specialist AI agents to analyze customer satisfaction, identify feedback themes, estimate modeled revenue risk, prioritize improvement opportunities, and generate a fact-checked leadership brief.

> **Important:** This project uses fictional survey data for educational and demonstration purposes. Revenue-at-risk and intervention savings are modeled estimates based on assumed churn probabilities. They are not actual lost revenue, observed customer churn, or guaranteed outcomes.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Project Objectives](#project-objectives)
- [Architecture](#architecture)
- [Multi-Agent System](#multi-agent-system)
- [Agent Responsibilities](#agent-responsibilities)
- [Workflow Execution](#workflow-execution)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Dataset Overview](#dataset-overview)
- [Installation and Setup](#installation-and-setup)
- [Configuration](#configuration)
- [Running and Testing the Project](#running-and-testing-the-project)
- [Generated Outputs](#generated-outputs)
- [Core Business Logic](#core-business-logic)
- [Fact Checking and Validation](#fact-checking-and-validation)
- [Testing](#testing)
- [Key Findings from the Dataset](#key-findings-from-the-dataset)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [Responsible AI and Data Usage](#responsible-ai-and-data-usage)

---

## Project Overview

Customer feedback is often distributed across numerical survey scores and unstructured customer comments. Analyzing this information manually makes it difficult for business leaders to identify customer experience problems, understand their root causes, quantify potential financial exposure, and determine which improvements should be prioritized.

**NPS Analyst in a Box** addresses this challenge through a multi-agent AI architecture.

The application analyzes customer survey responses and generates actionable insights by combining Python-based analytics with specialist AI agents.

The system performs the following activities:

1. Calculates overall, monthly, and segment-level NPS.
2. Identifies recurring themes in customer comments.
3. Extracts representative customer feedback and evidence.
4. Detects potential contradictions between survey scores and comment sentiment.
5. Estimates expected revenue risk using configurable churn assumptions.
6. Simulates the potential impact of addressing customer pain points.
7. Identifies high-priority customers for proactive follow-up.
8. Generates a prioritized business action plan.
9. Produces an executive leadership report.
10. Independently validates important calculations and evidence using Python.

### Core Design Principle

**Python calculates the facts. AI agents interpret the findings. Python independently validates the results.**

This separation helps reduce hallucinations and improves the reliability of business recommendations.

---

## Business Problem

The project uses a fictional banking organization, Future with Shivank Bank.

The bank wants to understand why customer satisfaction has deteriorated and how it can improve customer retention and protect revenue.

Leadership needs answers to the following questions:

- What is the current NPS?
- How has NPS changed over the last three months?
- Which products, channels, and customer segments have the lowest NPS?
- What are customers complaining about?
- Which customer experience issues are most frequently mentioned?
- Which customer segments represent the highest modeled revenue exposure?
- Which improvements could produce the greatest potential NPS improvement?
- Which customers should receive proactive callbacks?
- Are there inconsistencies in the survey data that require investigation?

The project converts these questions into a coordinated AI-driven analytical workflow.

---

## Project Objectives

The primary objectives are:

- Automate NPS analysis using Python.
- Use specialized AI agents for different analytical responsibilities.
- Perform independent analyses concurrently.
- Enable agents to use deterministic Python tools.
- Identify customer pain points from unstructured feedback.
- Estimate potential financial exposure using configurable business assumptions.
- Generate evidence-based recommendations.
- Validate AI-generated outputs independently.
- Produce a leadership-ready Markdown report.

---

## Architecture

The project follows a multi-agent architecture using the OpenAI Agents SDK.

```text
                         Survey CSV
                             |
                             v
                    Python Analytics Tools
                             |
              +--------------+--------------+
              |              |              |
              v              v              v
       Score Analyst    Voice of Customer  Churn Risk
          Agent              Agent           Agent
              |              |              |
              +--------------+--------------+
                             |
                    Consolidated Findings
                             |
                             v
                     Action Planner Agent
                             |
                     Prioritized Action Plan
                             |
                             v
                     Report Writer Agent
                             |
                     Executive Report
                             |
                             v
                     Python Fact Checker
                             |
                             v
                  Leadership Markdown Report
                             |
                             v
                      JSON Output
```

### Architectural Principles

**1. Deterministic analytics**

Python and Pandas calculate all numerical results, including NPS, percentages, revenue risk, and what-if simulations.

**2. Specialized agents**

Each agent has a clearly defined responsibility and receives only the information required for its task.

**3. Parallel execution**

Independent analysis agents execute concurrently to reduce total execution time.

**4. Structured communication**

Pydantic models define the expected structure of agent outputs.

**5. Independent fact checking**

Python validates important agent-generated findings against the original survey dataset.

**6. Separation of responsibilities**

Agents focus on interpretation and recommendations rather than independently inventing numerical calculations.

---

## Multi-Agent System

The application consists of six specialized agents.

| Agent | Responsibility |
|---|---|
| ScoreAnalystAgent | NPS calculation interpretation, trends, and segment analysis |
| VoiceOfCustomerAgent | Customer feedback analysis and theme identification |
| ChurnRiskAgent | Revenue risk analysis and data-quality screening |
| ActionPlannerAgent | Prioritized improvement recommendations and callback planning |
| ReportWriterAgent | Executive report generation |
| OrchestratorAgent | Multi-agent coordination and workflow execution |

---

## Agent Responsibilities

### 1. ScoreAnalystAgent

Analyzes numerical customer survey responses.

Responsibilities:

- Calculate overall NPS.
- Calculate monthly NPS.
- Analyze product-level NPS.
- Analyze channel-level NPS.
- Analyze tenure-level NPS.
- Identify significant changes in customer satisfaction.
- Calculate approximate 95% margins of error.
- Identify segments with insufficient sample sizes.
- Provide an overall customer experience assessment.

### 2. VoiceOfCustomerAgent

Analyzes unstructured customer comments to understand customer experience problems.

Responsibilities:

- Analyze customer comments.
- Identify recurring feedback themes.
- Calculate theme mention counts.
- Identify affected customers.
- Extract representative customer quotes.
- Develop potential root-cause hypotheses.
- Identify positive and negative customer experiences.
- Highlight recurring customer complaints.

Example themes:

- Mobile App
- Transaction
- Customer Service
- Fees/Charges
- OTP/Login
- Relationship Manager
- Account Opening

Root-cause explanations are hypotheses and should be validated against operational data.

### 3. ChurnRiskAgent

Estimates potential revenue exposure using customer revenue and configurable churn assumptions.

Responsibilities:

- Calculate total annual revenue.
- Calculate modeled expected revenue risk.
- Analyze revenue risk by product.
- Analyze revenue risk by NPS category.
- Apply configured churn probabilities.
- Identify potential score/comment mismatches.
- Generate data-quality warnings.

Revenue risk represents modeled expected loss, not observed customer churn or actual lost revenue.

### 4. ActionPlannerAgent

Creates prioritized business recommendations using the findings from the first three agents.

Responsibilities:

- Evaluate potential improvement opportunities.
- Execute independent what-if simulations.
- Estimate potential NPS improvement.
- Estimate modeled revenue savings.
- Prioritize customer experience improvements.
- Identify high-value detractors for callbacks.
- Recommend practical business interventions.

The action planner must not add independent scenario estimates together because customer populations can overlap.

### 5. ReportWriterAgent

Converts specialist findings into an executive leadership report.

Responsibilities:

- Generate an executive summary.
- Summarize NPS performance.
- Highlight important customer feedback themes.
- Explain modeled revenue exposure.
- Present recommended actions.
- Include data-quality warnings.
- Distinguish actual observations from assumptions and simulations.

The ReportWriterAgent should use only information supplied by the specialist agents.

### 6. OrchestratorAgent

Coordinates the entire multi-agent workflow.

Responsibilities:

- Execute independent agents concurrently.
- Collect structured agent outputs.
- Pass findings to dependent agents.
- Coordinate action planning.
- Coordinate executive report generation.
- Return consolidated results.

The orchestrator uses three execution phases:

1. Parallel analysis.
2. Dependent action planning.
3. Executive report synthesis.

---

## Workflow Execution

### Phase 1: Parallel Analysis

The following agents execute concurrently:

- ScoreAnalystAgent
- VoiceOfCustomerAgent
- ChurnRiskAgent

Each agent independently analyzes the survey dataset using its Python tools.

Their outputs are collected after all three agents complete execution.

### Phase 2: Action Planning

ActionPlannerAgent receives the outputs from Phase 1.

It performs:

- Improvement scenario simulations.
- Potential NPS improvement estimation.
- Modeled revenue savings estimation.
- Callback customer identification.
- Business action prioritization.

### Phase 3: Report Generation

ReportWriterAgent receives the outputs from all four specialist agents.

It generates the executive report.

### Phase 4: Independent Fact Checking

Python independently validates the generated results.

The application then generates:

- Leadership Markdown report.
- Machine-readable JSON output.
- Fact-checking results.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and business logic |
| OpenAI Agents SDK | Agent creation, tool calling, and orchestration |
| Pydantic | Structured agent outputs and schema validation |
| Pandas | Survey data processing and numerical calculations |
| PyTorch | Sentiment model inference |
| Hugging Face Transformers | Pretrained sentiment model |
| python-dotenv | Environment variable management |
| CSV | Survey data storage |
| JSON | Structured agent outputs |
| Markdown | Leadership report generation |

### Sentiment Model

The project uses the Hugging Face model:

`looky/finbert-minilm-sentiment`

The model is used to screen customer comments for possible sentiment contradictions with their numerical NPS scores.

---

## Project Structure

```text
nps-analyst/
│
├── data/
│   └── nps_survey.csv
│
├── nps_insights_agent/
│   │
│   ├── __init__.py
│   ├── config.py
│   ├── schemas.py│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── score_analyst_agent.py
│   │   ├── voice_of_customer_agent.py
│   │   ├── churn_risk_agent.py
│   │   ├── action_planner_agent.py
│   │   ├── report_writer_agent.py
│   │   └── orchestrator_agent.py
│   │
│   └── tools/
│       ├── __init__.py
│       ├── survey_tools.py
│       ├── theme_tools.py
│       └── whatif_tools.py
│
├── main.py
├── fact_check.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

---

## Dataset Overview

The project uses a fictional customer survey dataset.

| Attribute | Value |
|---|---:|
| Total survey responses | 600 |
| Total non-empty comments | 536 |
| Survey period | July–September 2026 |
| Months analyzed | 3 |
| Customer products | 3 |
| Customer channels | 3 |
| NPS categories | 3 |

### Important Dataset Columns

| Column | Description |
|---|---|
| response_id | Unique survey response identifier |
| date | Survey response date |
| month | Survey month |
| product | Banking product |
| tenure | Customer relationship duration |
| channel | Customer interaction channel |
| score | Numerical NPS score |
| comment | Customer feedback |
| annual_revenue_inr | Annual customer revenue |
| nps_category | Promoter, Passive, or Detractor |

---

## Installation and Setup

### Prerequisites

- Python 3.12 recommended.
- OpenAI API key.
- Internet connectivity for dependency installation and initial model downloads.
- Survey CSV file.
- VS Code or another Python IDE.

### 1. Clone or Open the Project

Navigate to the project directory.

```bash
cd path/to/nps-analyst
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Example dependencies:

```text
openai-agents>=0.4
pandas>=2.2
python-dotenv>=1.0
transformers
torch
```

Use the dependency versions tested in your environment if your existing requirements file contains additional pins.

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```dotenv
OPENAI_API_KEY=your_openai_api_key
NPS_MODEL=gpt-4o
```

Use a model supported by your OpenAI account and installed Agents SDK.

**Security:** Never commit your `.env` file or API key to GitHub.

### 5. Verify the Dataset

Ensure the survey file exists:

```text
data/nps_survey.csv
```

The dataset path can be configured through the project configuration or the `NPS_SURVEY_PATH` environment variable, if enabled.

---

## Configuration

Project settings are maintained in:

```text
nps_insights_agent/config.py
```

Important configuration parameters include:

| Parameter | Purpose |
|---|---|
| MODEL_NAME | LLM used by the agents |
| SURVEY_PATH | Survey dataset location |
| LOW_SAMPLE_THRESHOLD | Minimum segment sample size |
| CONFIDENCE_LEVEL | Confidence interval multiplier |
| CHURN_RATES | Assumed churn probabilities |
| INR_PER_LAKH | INR-to-lakh conversion |
| DEFAULT_CALLBACK_LIMIT | Default callback list size |

### Churn Assumptions

The current demonstration uses:

| NPS Category | Assumed Annual Churn Probability |
|---|---:|
| Promoter | 3% |
| Passive | 10% |
| Detractor | 25% |

These values are configurable assumptions, not measured customer churn rates.

---

## Running and Testing the Project

Run all commands from the project root directory (`nps-analyst`).

### 1. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Git Bash:**

```bash
source .venv/Scripts/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
NPS_MODEL=gpt-4o
```

### 4. Run the complete multi-agent workflow

Run the main application:

```bash
python main.py
```

Run with detailed logging:

```bash
python main.py --verbose
```

The complete workflow executes:

1. Score Analyst, Voice of Customer, and Churn Risk agents concurrently.
2. Action Planner after the three analysis agents complete.
3. Report Writer after the action plan is generated.
4. Python-based fact checking to validate the results.
5. Generation of the final leadership report.

### 5. Test individual tools

Run the tool-testing script:

```bash
python try_tools.py
```

This script allows you to test the underlying Python tools independently of the multi-agent workflow, including survey analysis, NPS calculations, revenue-risk calculations, and customer feedback analysis.

### 6. Validate NPS calculations manually

Run:

```bash
python nps_by_hand.py
```

This script provides an independent, manual calculation of NPS metrics from the survey dataset.

Use it to cross-check the NPS calculations produced by the application's Python tools and Score Analyst agent.

### 8. Generated outputs

After a successful full workflow, check the project root for:

- `nps_leadership_report.md` — generated leadership report.
- Timestamped report files — historical analysis reports, if enabled.
- JSON output files — structured agent results and fact-check results, if enabled.

**Recommended execution order**

For a complete development validation, use this sequence:

```bash
python try_tools.py
python nps_by_hand.py
python main.py --verbose
```

This sequence checks the underlying tools and calculations before testing individual agents and the complete multi-agent workflow.

---

## Generated Outputs

The application generates two main artifacts.

### 1. Leadership Report

A Markdown report containing:

- Executive summary.
- Overall NPS performance.
- Monthly NPS trends.
- Customer feedback themes.
- Representative customer quotes.
- Product-level revenue risk.
- NPS-category revenue risk.
- Prioritized business actions.
- Callback customer IDs.
- Data-quality warnings.
- Automated fact-check results.

### 2. JSON Output

A structured JSON artifact containing the consolidated agent outputs and fact-check results.

This can be used for:

- Further analysis.
- Dashboards.
- Integration with other applications.
- Audit and validation.
- Historical workflow comparisons.

Exact output filenames depend on the implementation and timestamp configuration in `main.py`.

---

## Core Business Logic

### 1. NPS Calculation

NPS classifies customers into three categories.

| Score | Category |
|---|---|
| 9–10 | Promoter |
| 7–8 | Passive |
| 0–6 | Detractor |

Formula:

```text
NPS = % Promoters - % Detractors
```

All valid responses are included in the denominator, including passives.

NPS ranges from -100 to +100.

NPS is a point score, not a percentage.

### 2. Segment Reliability

The project uses a minimum sample threshold of 30 responses.

Segments with fewer than 30 responses should not be ranked as definitively best or worst.

Small sample sizes must be accompanied by an appropriate reliability warning.

### 3. Revenue Risk Calculation

Expected revenue risk is calculated using annual customer revenue and assumed churn probability.

```text
Expected Revenue Risk =
    Sum(Annual Customer Revenue × Assumed Churn Probability)
```

Revenue is displayed in INR and lakh.

```text
Revenue Risk in Lakh =
    Revenue Risk in INR / 100,000
```

The calculation represents modeled expected loss, not observed churn or actual lost revenue.

### 4. What-If Simulation

The application independently simulates improvements for each customer feedback theme.

For example, it models the impact of moving affected detractors into the passive category after a successful intervention.

Modeled revenue savings:

```text
Revenue Saved =
    Affected Customer Annual Revenue
    × (Detractor Churn Rate - Passive Churn Rate)
```

Each theme is simulated independently.

**Important:** Theme populations can overlap. Therefore, individual scenario improvements and revenue savings must not be added together.

### 5. Sentiment Mismatch Detection

The sentiment model screens customer comments for possible contradictions between numerical scores and textual sentiment.

Examples:

- A customer gives a score of 0 but writes a strongly positive comment.
- A customer gives a score of 10 but writes a strongly negative comment.

These records are flagged for manual review.

Original survey scores must not be automatically modified based on model predictions.

---

## Fact Checking and Validation

Independent Python fact checking is an important part of this project.

The fact checker validates agent outputs against the original survey dataset and business rules.

Depending on the implemented checks, validation includes:

- Pydantic schema validation.
- Overall customer counts.
- Promoter, passive, and detractor counts.
- Overall NPS.
- Monthly NPS.
- Revenue calculations.
- Product-level revenue risk.
- NPS-category revenue risk.
- INR-to-lakh conversions.
- Churn assumptions.
- Segment sample-size reliability.
- Customer quotes against original survey comments.
- Callback IDs against source records.
- Action scenario calculations.
- Required financial and modeling caveats.

### Why Independent Fact Checking?

LLM-generated responses can contain inaccurate figures, unsupported claims, or incorrect interpretations.

The fact checker provides an independent validation layer before the final report is produced.

A `PASS` result means that all implemented validation checks passed. It does not guarantee that every natural-language interpretation or root-cause hypothesis is correct.

Human review remains necessary.

---

## Testing

Test individual agents and tools before executing the complete workflow.

Suggested testing areas:

| Component | Validation |
|---|---|
| Survey tools | NPS, monthly trends, segment calculations, revenue calculations |
| ScoreAnalystAgent | NPS interpretation and segment reliability |
| VoiceOfCustomerAgent | Theme counts, source quotes, and sentiment context |
| ChurnRiskAgent | Revenue risk and mismatch detection |
| ActionPlannerAgent | Scenario calculations and callback records |
| ReportWriterAgent | Correct use of structured findings |
| OrchestratorAgent | Parallel execution and dependent agent execution |
| Fact checker | Independent numerical and evidence validation |

### Full Workflow Acceptance Testing

Run the complete workflow at least three times.

Verify that:

1. All specialist agents return valid structured outputs.
2. The three independent Phase 1 agents execute concurrently.
3. Action planning starts only after Phase 1 completes.
4. Report writing starts only after action planning completes.
5. Numerical results remain consistent across runs.
6. Natural-language report wording may vary.
7. No unsupported customer IDs or quotes appear.
8. Fact checking passes on every run.

---

## Key Findings from the Dataset

The following results are from the current fictional survey dataset and latest successful workflow.

### Overall NPS

| Metric | Result |
|---|---:|
| Total responses | 600 |
| Promoters | 268 |
| Passives | 175 |
| Detractors | 157 |
| Overall NPS | +18.50 |
| Approximate 95% margin of error | ±6.58 |

### Monthly NPS

| Month | Responses | NPS |
|---|---:|---:|
| July | 200 | +32.00 |
| August | 200 | +30.00 |
| September | 200 | -6.50 |

September shows a significant deterioration in the supplied survey results and warrants investigation.

### Customer Feedback Themes

| Theme | Mentions |
|---|---:|
| Mobile App | 209 |
| Transaction | 103 |
| Customer Service | 96 |
| Fees/Charges | 68 |
| OTP/Login | 42 |
| Relationship Manager | 26 |
| Account Opening | 24 |

Comments can belong to more than one theme, so total theme mentions may exceed the number of comments analyzed.

### Modeled Revenue Risk

| Metric | Result |
|---|---:|
| Total annual revenue | ₹30,443,200 |
| Modeled expected revenue risk | ₹3,798,162 |
| Modeled expected revenue risk | ₹37.9816 lakh |

### Product-Level Revenue Risk

| Product | Customers | Modeled Revenue Risk |
|---|---:|---:|
| Credit Card | 185 | ₹3.7455 lakh |
| Savings Account | 312 | ₹2.7261 lakh |
| Wealth | 103 | ₹31.5100 lakh |

Wealth represents the largest modeled product-level revenue exposure.

These findings are dataset-specific and depend on the configured assumptions.

---

## Limitations

- The survey dataset is fictional and intended for educational purposes.
- Revenue-risk estimates depend on assumed churn probabilities.
- What-if scenarios are simulations, not guaranteed business outcomes.
- Customer feedback themes can overlap.
- Keyword-based theme classification may misclassify ambiguous comments.
- Sentiment models can misinterpret sarcasm, context, and mixed sentiment.
- Root-cause hypotheses require validation using operational data.
- Product-level and theme-level aggregates do not establish that the same customers belong to both groups.
- Automated fact checking validates only the rules explicitly implemented in the fact checker.
- Human review is required before using recommendations for real customer outreach or financial decisions.

---

## Future Enhancements

Potential improvements include:

- Add structured callback records with customer IDs, source comments, and reasons.
- Validate callback reasons directly against source survey records.
- Improve theme classification using embeddings or supervised machine learning.
- Add sentiment-aware theme summaries.
- Validate the relevance of every extracted quote.
- Add product, channel, theme, and NPS cross-segment analysis.
- Introduce deterministic GREEN/AMBER/RED alert thresholds.
- Validate action scenario values against Python calculations.
- Add automated unit and integration testing.
- Add run metadata and report versioning.
- Build an interactive leadership dashboard.
- Integrate with CRM systems for controlled customer follow-up workflows.

---

## Responsible AI and Data Usage

This project demonstrates agentic AI, multi-agent orchestration, business analytics, and automated report generation.

It is not a production banking decision system.

Before applying similar techniques to real customer data:

- Apply appropriate data privacy and security controls.
- Avoid exposing personally identifiable or confidential financial information to unauthorized services.
- Validate model outputs and business assumptions with domain experts.
- Keep human review in the loop for customer outreach and financial decisions.
- Maintain audit trails for source data, calculations, model versions, and generated recommendations.
- Treat AI-generated root causes and recommendations as hypotheses until independently verified.

---

## Author

Developed as an applied Agentic AI project demonstrating:

- Multi-agent orchestration.
- Deterministic Python analytics.
- Structured LLM outputs.
- Tool-enabled specialist agents.
- Parallel agent execution.
- Customer sentiment and feedback analysis.
- Financial risk estimation.
- What-if business simulations.
- Independent Python fact checking.
- Automated executive reporting.
