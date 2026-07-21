

## **What is a Trace?**

A **trace** is a complete record of a single request or action flowing through your system. Think of it as a story:

> When you ask Claude Code to do something, it records *everything* that happens from start to finish. That entire journey is one **trace**.

For example, if you ask an AI agent to answer a question:
1. The agent starts (trace begins)
2. It calls an LLM like Claude (a step in the trace)
3. The LLM processes your input (another step)
4. The agent calls a tool or function (another step)
5. It gets results back and returns the answer (trace ends)

That entire journey = **1 trace**

---

## **What is a Span?**

A **span** is a single, measurable unit of work *within* a trace.

Each span captures:
- **What happened**: The operation name (e.g., "llm_call", "tool_execution", "database_query")
- **When it happened**: Start and end timestamps
- **How long it took**: Duration
- **How much it cost**: Token counts, API costs
- **Extra details**: Attributes like model name, tool name, input tokens, output tokens

### **Example spans in an AI agent trace:**

```
Trace ID: abc123
├─ Span 1: "parse_user_input" (20ms)
├─ Span 2: "llm_call_to_claude" (1200ms)
│  ├─ input_tokens: 500
│  ├─ output_tokens: 150
│  └─ model: "claude-3-5-sonnet"
├─ Span 3: "execute_tool_search" (800ms)
│  └─ tool_name: "web_search"
└─ Span 4: "format_response" (50ms)
```

Each **span** is a building block. Together they form a **trace**.

---

## **The Relationship**

```
TRACE = Container of everything
  └─ SPAN = Individual pieces of work inside that container
  └─ SPAN = Individual pieces of work
  └─ SPAN = Individual pieces of work
```

Think of it like **a book**:
- **Trace** = the entire book
- **Spans** = the chapters

---

## **Why This Matters for Your dlt Workshop**

In your dlt course, you're building pipelines that **ingest agent traces**. These traces contain:
- Local Claude Code logs with spans describing each operation
- REST API traces from cloud services like Logfire or Langfuse
- Information about tokens used, models called, tools executed, etc.

When you load these into DuckDB and build dashboards, you're analyzing **which spans took the longest, which used the most tokens, which tools were called most often**.

---

## **Real Example from Your Course**

The test API you'll use serves **1 million fake Claude Code traces**. Each trace has:
- Many spans describing LLM calls, tool executions, etc.
- Timestamps, token counts, model names as span attributes
- Hierarchical structure (some spans contain sub-spans)

You pull this data with dlt, flatten it into tables, and query it to understand **agent behavior** — which spans are slow, which are expensive, which errors happen most.

**That's the power of spans and traces.**