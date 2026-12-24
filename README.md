# 🔮 pipio

### functional pipeline composition for data engineering in Python

ETL starts out simple but grows complex quickly: pagination, retries, fault
tolerance, schema drift, delta tracking, and more. This often results in
convoluted code with yet another flag, another parameter, another class. The
code grows and becomes hard to reason about, hard to verify, and expensive to
maintain. Pipio is built on the idea that functional programming concepts
such as composition, immutable data structures, and higher-order functions
give data engineers better tools to handle this complexity. Pagination,
retries, schema drift: written once, composed everywhere.

The key features are:

- **Composable**: Build pipelines from small, focused primitives — `pipeline`,
`when`, `each`, `parallel`, `sequence`, `let`. Compose them like functions.
- **Readable**: Pipelines read like the whiteboard diagram. Every step
visible, every branch explicit, no logic buried in flags or parameters.
- **Fast to code**: Write each concern once, compose it everywhere. No
copy-pasting retry logic, delta tracking, or schema handling across pipelines.
Reusable primitives and strategies mean new pipelines are built from pieces
that already work.
- **Easy to learn**: Designed for data engineers, not FP academics. If you
know PySpark, you already understand lazy evaluation. The primitives are few,
focused, and do exactly what their names say.
- **Functional**: Built on immutable data structures and higher-order
functions. Pipelines are values you can inspect, reuse, and compose before
anything runs.
- **Strategies included**: Built-in toolkit for the most common data
engineering concerns — retries, fault tolerance, schema drift, schema
evolution, delta tracking, checkpointing, rate limiting, pagination,
deduplication, idempotency, dead letter queues, and observability hooks.
- **Pluggable**: Swap strategies without touching pipeline logic. Use
`NoRetry` in tests, `ExponentialBackoff` in production. Same pipeline,
different behaviour.
- **Pythonic**: No inheritance required. No new paradigms to learn. Just
Python functions and composition.
- **Execution-agnostic**: Pipio builds the specification. Your engine runs
it. Works with Spark, DuckDB, Fabric, or anything else.

---
