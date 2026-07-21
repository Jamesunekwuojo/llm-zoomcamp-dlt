# LLM Zoomcamp: FAQ Agent & Logfire Trace Ingestion Pipeline

A production-grade RAG (Retrieval-Augmented Generation) teaching assistant agent built using **Pydantic AI** and **Groq (Llama-3.1)**, instrumented with **Pydantic Logfire** for observability, and integrated with a **dlt** pipeline to extract traces/metrics into a local **DuckDB** database.

---

## 🏗️ Architecture

The system consists of three main components:
1. **RAG Agent**: An interactive FAQ assistant that answers student questions using a local document index.
2. **Observability**: Direct instrumentation of `pydantic_ai` calls with Pydantic Logfire, exporting spans, logs, and metrics.
3. **Data Pipeline (ELT)**: A `dlt` pipeline using the `rest_api` source to pull traces/metrics from the Logfire v2 API and load them into a relational schema in DuckDB.

```mermaid
graph TD
    %% Agent & Observability
    User([Student]) -->|Asks Question| Agent[Pydantic AI Agent]
    Agent -->|Invokes Tool| SearchTool[FAQ Search Tool]
    SearchTool -->|Queries| Index[MinSearch Index]
    Agent -.->|Instrumentation Spans| Logfire[Logfire Cloud Platform]

    %% ETL Pipeline
    Logfire -->|Query API v2| DLT[dlt Ingestion Pipeline]
    DLT -->|Normalizes & Loads| DuckDB[(Local DuckDB)]
```

---

## 🛠️ Tech Stack
- **Core LLM Framework**: [Pydantic AI](https://ai.pydantic.dev/)
- **LLM Provider**: Groq (`llama-3.1-8b-instant`)
- **Search/Retrieval**: `minsearch` (In-memory BM25 index)
- **Observability**: [Pydantic Logfire](https://logfire.pydantic.dev/)
- **Data Ingestion (ELT)**: [dlt (data load tool)](https://dlthub.com/)
- **Data Warehouse**: [DuckDB](https://duckdb.org/)
- **Environment Management**: `uv` & `python-dotenv`

---

## 🚀 Getting Started

### 1. Prerequisites & Installation
Ensure you have [uv](https://github.com/astral-sh/uv) installed.

Clone the repository and install the dependencies:
```bash
uv sync
```

### 2. Environment Configuration
Create a `.env` file in the root directory (based on `.env.example` if available) and add your keys:
```env
# Groq API Key for the Llama-3.1-8b-instant model
GROQ_API_KEY=gsk_...

# Logfire Write Token (for agent tracing)
LOGFIRE_TOKEN=...

# Logfire Read Token (for dlt pipeline query API v2)
LOGFIRE_READ_TOKEN=pylf_v1_...
```

If you don't have Logfire configured locally yet, authenticate via:
```bash
uv run logfire auth
```

---

## 💻 Usage

### 1. Run the FAQ Agent (Interactive CLI)
To start the interactive FAQ assistant, run:
```bash
uv run python main.py
```
**Example interactions:**
- *What is RAG?*
- *How do embeddings work?*
- *How do I run Ollama locally?*

All LLM calls, tool execution details, and prompt token usages will be automatically streamed to Logfire.

### 2. Run the dlt Ingestion Pipeline
To pull the observability traces and metrics from the Logfire API and load them into DuckDB, run:
```bash
uv run python ingest.py
```
This script will:
- Instructure a `dlt` pipeline using the `rest_api` source.
- Authenticate via `LOGFIRE_READ_TOKEN`.
- Query Logfire's v2 query API for both `records` (spans/logs) and `metrics`.
- Normalize and load the data into the local `.dlt/data/dev/logfire_pipeline.duckdb` database under the `agent_traces` schema.

### 3. Query the Observability Data
You can query the normalized tables using DuckDB. To view the top 5 traces with non-null token usage, you can run a script like the following:
```python
import duckdb
import shutil

shutil.copy('.dlt/data/dev/logfire_pipeline.duckdb', 'logfire_copy.duckdb')
con = duckdb.connect('logfire_copy.duckdb', read_only=True)

query = """
SELECT 
    trace_id,
    span_name,
    message,
    attributes__gen_ai_usage_input_tokens
FROM agent_traces.records 
WHERE attributes__gen_ai_usage_input_tokens IS NOT NULL 
LIMIT 5
"""

res = con.execute(query).fetchall()
for row in res:
    print(row)
```

---

## 📂 Project Structure

- **`main.py`**: Interactive CLI wrapper running the RAG agent loop.
- **`agent.py`**: Defines the `faq_agent` with its system instructions, LLM setup, and the dependency-injected FAQ search tool.
- **`ingest.py`**:
  - Handles the downloading and parsing of FAQ documents.
  - Builds the `minsearch` index.
  - Contains the `dlt` Logfire source (`logfire_source`) and pipeline execution logic.
- **`minsearch.py`**: A light-weight search engine utilizing BM25 ranking.
- **`.dlt/`**: Holds local pipeline metadata, schemas, and configurations.
