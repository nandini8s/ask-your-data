# Ask Your Data — Natural-Language Data Analyst Agent

Ask questions about campus electricity consumption in plain English. A Python agent uses Gemini function calling to inspect a SQLite schema, generate a read-only SQL query, execute it through constrained tools, and explain the returned data.

> **Dataset note:** The campus readings and event records are synthetic, generated locally for this project. They do not represent real campus operations.

## What it demonstrates

- **LLM tool calling:** Gemini selects explicit Python tools instead of receiving direct database access.
- **Schema-aware SQL generation:** the agent inspects actual table and column names before composing SQL.
- **Read-only execution:** SQLite is opened in read-only mode, query-only mode is enabled, and an authorizer blocks writes and schema changes.
- **Query controls:** one statement, SELECT / read-only WITH queries, a two-second execution limit, and a 50-row result cap.
- **Inspectable agent behaviour:** the Streamlit UI exposes the tool-call trace.
- **Evaluation discipline:** a versioned question set separates development and test questions, automatic scoring, manual review, and API errors.

## Demo

No screenshot or hosted demo is currently committed. To capture a demo, run the app locally and record a short flow:

1. Ask: `Which building used the most electricity over the full period?`
2. Expand **View tool trace** to show schema inspection and SQL execution.
3. Show the generated answer alongside the returned query result.

Add a screenshot or GIF under `docs/images/` once captured; do not use mock screenshots as if they were live output.

## Architecture

```mermaid
flowchart TD
    U[User question] --> UI[Streamlit chat UI]
    UI --> A[Python agent loop]
    A --> G[Gemini API]
    G -->|function call| T{Tool dispatcher}
    T --> S[get_schema]
    T --> Q[run_sql]
    S --> DB[(SQLite campus.db)]
    Q --> DB
    DB -->|schema / rows| T
    T -->|tool result| G
    G -->|final answer| UI
```

The model does not open the database itself. It requests a tool; Python validates the tool name and arguments, and the database tool enforces read-only SQL constraints.

## Tech stack

| Layer | Technology | Responsibility |
| --- | --- | --- |
| User interface | Streamlit | Chat interface and visible tool trace |
| Agent orchestration | Python | Conversation handling, tool dispatch, bounded tool-call loop |
| LLM | Gemini via OpenAI-compatible API | Reasoning, tool selection, answer generation |
| Database | SQLite | Locally generated synthetic campus dataset |
| Evaluation | Python, JSON, pytest | Question scoring, run records, deterministic safety tests |

## How the agent works

1. The user submits a natural-language question in Streamlit.
2. The agent sends the recent bounded conversation, system instructions, and tool definitions to Gemini.
3. The model can call `get_schema` to inspect the available tables and columns.
4. The model can call `run_sql` with a single read-only query.
5. Python executes the tool and returns its result to Gemini.
6. Gemini produces a natural-language response, and Streamlit displays the answer and tool trace.

The agent is limited to a maximum of eight model turns per request. Conversation history is filtered to user/assistant messages and bounded in length.

## Data model

The generated database contains three tables:

- `buildings`: building ID, name, and building type.
- `events`: event name, start date, and end date.
- `readings`: building ID, timestamp, and electricity use in kWh.

The generator creates 8 buildings and 11,520 hourly readings over a 60-day synthetic period. A fixed random seed makes the generated data reproducible.

## SQL safety

The database tool applies multiple controls:

- Opens the database using SQLite read-only URI mode.
- Enables `PRAGMA query_only`.
- Uses a SQLite authorizer to deny writes, schema changes, attachment operations, pragmas, and selected unsafe functions.
- Accepts only a single `SELECT` or read-only `WITH` statement.
- Interrupts queries that exceed two seconds.
- Returns at most 50 rows.
- Converts SQLite errors into bounded messages that do not expose local database paths or internal exception details.

These controls are defence-in-depth for this local demonstration; they are not a claim that arbitrary untrusted SQL execution is universally safe.

## Evaluation

The evaluation set is stored in `evals/questions.json`. It currently contains **38 questions**, including lookup, joins, time/event analysis, refusal, ambiguity, follow-up, empty-result, and invalid-tool-argument cases. Some cases are marked for manual review instead of automatic scoring.

The latest documented live run was a **partial run on November 11, 2026**, using `gemini-3.5-flash-lite`:

| Measure | Result |
| --- | ---: |
| Development questions automatically scored | 8/8 passed |
| Test questions automatically scored | 2/2 passed |
| Total automatically scored in that run | 10/10 passed |
| API errors | 1 rate limit (HTTP 429) |
| Manual-review cases in the full question set | 9 |

**Interpretation:** 100% is the result for the 10 automatically scored questions in that partial run only. The run stopped at question 11 after an HTTP 429 rate-limit response. It is not a full development-set, test-set, or 38-question result. Manual-review questions and API errors are not included in the automatic-accuracy denominator. Re-run the evaluation to obtain fresh results before quoting a new metric.

Run only selected question IDs or one split first; live evaluation makes Gemini API requests and may incur usage:

```bash
python3 run_evals.py --ids 1 2
python3 run_evals.py --split dev
python3 run_evals.py --split test --sleep 1
```

Use `--model MODEL` to select a model and `--output PATH` to write to a separate append-only JSONL file. Each record includes the model, UTC timestamp, question metadata, answer, status, score, tool calls, turn count, and error. The default output is under `evals/results_<model>.jsonl`; generated results are ignored by Git.

## Getting started

### Requirements

- Python 3.10 or newer
- A Gemini API key for live agent requests
- Internet access for Gemini API calls

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/nandini8s/ask-your-data.git
cd ask-your-data

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Configure the API key

```bash
cp .env.example .env
```

Edit `.env` and set your own key:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Never commit `.env` or paste your API key into source code, screenshots, issues, or logs.

### 3. Generate the local database

```bash
python make_db.py
```

A fresh clone does not include `campus.db`; the database is generated locally and ignored by Git. The generator refuses to overwrite an existing database. Use `python make_db.py --force` only when you intentionally want to replace it.

### 4. Start the application

```bash
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit.

## Run deterministic tests

The test suite uses temporary SQLite databases and mocked model responses; it does not call Gemini or modify your local campus database.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

To run the optional interactive smoke check against your generated local database:

```bash
python scripts/manual_tool_smoke.py
```

To check the reference SQL independently:

```bash
python check_gold.py
```

## Example questions

- How many readings are in the database?
- Which building used the most electricity over the full period?
- When does the Annual tech fest start?
- What was the Library's average use during Mid-semester exams overnight?
- Compare CS Lab Block use at night and during daytime hours.
- Which building types are represented in the database?

## Repository layout

```text
ask-your-data/
├── .github/workflows/tests.yml
├── docs/engineering-notes.md
├── evals/
│   ├── questions.json
│   ├── scoring.py
│   └── README.md
├── archive/experiments/day1/  # preserved early agent experiments
├── scripts/
│   ├── list_models.py
│   ├── manual_tool_smoke.py
│   └── ping_api.py
├── tests/
│   └── test_production_safety.py
├── .env.example
├── .gitignore
├── pytest.ini
├── check_gold.py
├── evals.json                 # compatibility copy of the question set
├── loop.py
├── make_db.py
├── requirements.txt
├── requirements-dev.txt
├── run_evals.py
├── streamlit_app.py
└── tools.py
```

## Current limitations

- The dataset is synthetic and does not represent real campus operations.
- Ambiguity handling is primarily guided by the model prompt and still requires manual-review evaluation cases.
- Live evaluation depends on Gemini availability and rate limits.
- The most recently documented live evaluation was partial; full-set accuracy is unverified.
- The application currently targets the generated SQLite database rather than arbitrary user-provided databases.

## Potential next steps

- Add a recorded application demo and screenshots from real local runs.
- Expand the manually reviewed ambiguity and adversarial test cases.
- Add structured query/answer observability and latency/cost reporting.
- Evaluate additional models using the same question set.
- Add a clear user-facing explanation of the SQL generated for each answer.

## Author

**Nandini Singh** · [GitHub](https://github.com/nandini8s)
