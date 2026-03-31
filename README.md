# AutoResearch

A multi-agent research pipeline that takes a plain-English research question, breaks it into sub-questions, retrieves free web information, summarises findings, critiques gaps/contradictions, and writes a structured Markdown report.

This project is built to match the assignment requirements in **Small Assignment for agentic class.pdf**: at least 5 distinct agents, JSON-only inter-agent messages, schema validation, safe JSON parsing with retry, critic loop capped at 2 iterations, sample reports in `outputs/`, and message logs in `run_traces/`.

## Agents

- **PlannerAgent**
  - Input: raw research question
  - Output JSON: `{"sub_questions": [...], "keywords": [...], "scope": "..."}`

- **RetrieverAgent**
  - Input: one sub-question and a keyword list
  - Uses:
    - Wikipedia REST API
    - DuckDuckGo Instant Answer API
  - Output JSON: `{"snippets": [{"text", "url", "title"}]}`

- **SummarizerAgent**
  - Input: snippets for one sub-question
  - Output JSON: `{"facts": [{"claim", "source_url", "confidence", "sub_question", "possibly_unreliable"}]}`

- **CriticAgent**
  - Input: all facts and all sub-questions
  - Output JSON: `{"gaps": [...], "requery_needed": bool, "requery_questions": [...]}`

- **WriterAgent**
  - Input: scope, sub-questions, facts
  - Output: Markdown report saved to disk

## Architecture

```text
Research Question
      |
      v
  PlannerAgent
      |
      v
For each sub-question:
  RetrieverAgent -> SummarizerAgent
      |
      v
   CriticAgent
      |
      +-- if gaps found and iteration < 2 --> RetrieverAgent -> SummarizerAgent
      |
      v
   WriterAgent
      |
      v
 Markdown report + JSON run trace
```

## Project Structure

```text
autoresearch_project/
├── autoresearch/
│   ├── __init__.py
│   ├── agents.py
│   ├── cli.py
│   ├── config.py
│   ├── llm.py
│   ├── messages.py
│   ├── mock_data.py
│   ├── orchestrator.py
│   ├── retrieval.py
│   └── utils.py
├── outputs/
├── run_traces/
├── tests/
│   └── test_messages.py
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

### 1. Create a virtual environment

#### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your OpenAI key
Create a `.env` file from the example:
```bash
cp .env.example .env
```

Then set:
```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
```

## Running

### Real online mode
This uses OpenAI plus free public APIs.

```bash
python -m autoresearch.cli \
  --question "Explain the architecture and key innovations of the Transformer model." \
  --output outputs/transformer_report.md \
  --trace run_traces/transformer_trace.json
```

### Offline mock mode
This is included so you can demo the pipeline without network calls or an API key.

```bash
python -m autoresearch.cli \
  --question "Explain the architecture and key innovations of the Transformer model." \
  --output outputs/transformer_report.md \
  --trace run_traces/transformer_trace.json \
  --mock
```

### Optional writer model override
```bash
python -m autoresearch.cli \
  --question "What are the environmental and social impacts of lithium mining for electric vehicle batteries?" \
  --output outputs/lithium_report.md \
  --trace run_traces/lithium_trace.json \
  --writer-model gpt-4o
```

## What is already included

To help you submit fast, this zip already includes:

- clean source code
- 3 sample Markdown reports in `outputs/`
- 3 sample run traces in `run_traces/`
- schema validation and retry logic
- mock mode for offline demos
- basic tests

The sample reports and traces were generated using the included offline mock path, so they are safe to inspect and rerun without internet or API access.

## Estimated cost per run

Typical cost is low because:
- planning: 1 call
- summarization: 1 call per sub-question
- critic: 1–2 calls
- writer: 1 call

For 4 sub-questions, 1 critic retry loop, and `gpt-4.1-mini`, a normal run is usually still inexpensive. Real cost depends on prompt size, snippets returned, and number of critic retries.

## Known limitations

- Public free sources can be noisy or incomplete.
- DuckDuckGo Instant Answer is often sparse.
- Wikipedia is strong for broad topics, weaker for cutting-edge material.
- LLM summarisation can still over-compress nuance.
- The Writer is restricted to provided facts, but source quality still limits final quality.
- In mock mode, outputs are only demonstrations.

## Submission checklist mapping

The assignment asks for source code, 3 sample reports, run traces, and a README. Those items are included here. The PDF also asks for a separate written analysis PDF; that is **not included**, because it must be your own words.
