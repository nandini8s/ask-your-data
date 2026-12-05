# Engineering notes: early agent experiments

This page summarizes early experiments that informed the current design. These
were small exploratory runs, not a controlled benchmark. The observations are
useful design evidence, but they should not be interpreted as statistically
conclusive results.

## Schema discovery and tool descriptions

Early versions exposed only a SQL execution tool. When asked about a table that
was not known to the model, it sometimes generated a plausible query against
the assumed table instead of checking whether the table existed.

A schema-inspection tool changed the available workflow: the agent could ask
Python for the real table and column names before composing SQL. In a few
repeated trials, the model called the schema tool before attempting the query.
This observation motivated the current `get_schema` tool and the system
instruction to inspect the schema before writing SQL.

Tool descriptions also mattered. When descriptions did not identify the
database dialect clearly, the model sometimes guessed PostgreSQL syntax.
Explicitly identifying SQLite in the tool description and query parameter
reduced that ambiguity in the small sample.

## Tool calling is not tool execution

A model tool call is a structured request. The application—not the model—must
validate its arguments, select the implementation, execute the operation, and
return the result to the model. The early experiments helped separate tool
selection from tool execution and motivated the explicit dispatcher in
`loop.py`.

The model also sometimes answered general questions without using a tool. This
is expected: tools are available to the model, not mandatory for every
message. The current system prompt tells it to answer general questions
directly when campus data is unnecessary.

## Evaluation and limitations

The exploratory sample sizes were small, and some early experiments changed
more than one tool-definition detail at once. They cannot isolate the effect of
a single prompt or schema change. Identical prompts can also produce different
model decisions.

These observations motivated a versioned question set, deterministic tests for
database safety, visible tool traces, and a separate manual-review status for
ambiguous questions. See [the evaluation guide](../evals/README.md) for scoring
rules and [the main README](../README.md) for the currently documented
evaluation run.

## Dataset sanity checks

The synthetic database generator uses a fixed seed and is expected to create:

- 8 buildings
- 2 events
- 11,520 hourly electricity readings
- A 60-day period beginning August 1, 2026

Use `python check_gold.py` after generating the database to execute available
reference SQL and check expected numeric values.
