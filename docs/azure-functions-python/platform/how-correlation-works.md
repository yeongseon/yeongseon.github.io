---
description: How Azure Functions Python invocation IDs reach handlers and log records, where thread context can be lost, and why Application Insights operation_Id is a different identifier.
---

# How correlation works

An invocation ID identifies one function execution. A distributed trace can span
many executions and services. This page explains those platform concepts without
requiring a logging package or telemetry backend.

For `azure-functions-logging` setup, injection modes and thread helpers, use
[the library's correlation usage guide](https://yeongseon.dev/azure-functions-python/logging/how-correlation-works/).

!!! note "Evidence and version scope"
    The sources below describe the public RPC contract, SDK surface and Python
    behavior, not undocumented host internals. Source citations use immutable
    commits or release tags; the W3C reference is a dated Recommendation.
    These are reference versions, not a claim that every deployed worker uses
    them. Python thread inheritance differs by version and build, as noted below.

## 1. Where `invocation_id` comes from

The host sends the language worker an `InvocationRequest`. Its public RPC
contract declares a unique ID for each invocation:

```proto
message InvocationRequest {
  // Unique id for each invocation
  string invocation_id = 1;
  ...
}
```

Source: [`FunctionRpc.proto`, release `v1.14.0-protofile`](https://github.com/Azure/azure-functions-language-worker-protobuf/blob/3757ce8285fa8a949cb95d4c62572ec32d72407d/src/proto/FunctionRpc.proto#L384-L386).
The contract says this is a string; do not infer a required UUID format from
that declaration alone.

## 2. How it reaches your handler

The Python invocation context exposes the function invocation ID through
`context.invocation_id`. The public SDK declares it as a string property:

```python
@property
@abc.abstractmethod
def invocation_id(self) -> str:
    """Function invocation ID."""
```

Source: [`Context.invocation_id`, Python SDK `2.2.0`](https://github.com/Azure/azure-functions-python-library/blob/d4ff8b2936c131df69388e88014294b8b10382dd/azure/functions/_abc.py#L97-L104).
This is the public value application code can read. Exposing a context property
does **not** by itself add an `invocation_id` attribute to Python log records.

## 3. Two ways the id lands on a record

Application-side enrichment can copy a bound invocation ID onto a Python
`LogRecord` at either of two points:

| Enrichment point | What happens | Boundary to check |
| --- | --- | --- |
| Handler filter | A filter adds fields before a handler emits the record | Only records passing that filter receive the fields |
| Record factory | A configured factory adds fields when the record is created | The factory is process-global and must compose with other configuration |

These are Python logging extension points, not automatic guarantees of the
Functions RPC protocol. See the pinned CPython documentation for
[handler filters](https://github.com/python/cpython/blob/fdb81425a9ad683f8c24bf5cbedc9b96baf00cd2/Doc/library/logging.rst#filter-objects)
and [record factories](https://github.com/python/cpython/blob/fdb81425a9ad683f8c24bf5cbedc9b96baf00cd2/Doc/library/logging.rst#logrecord-objects).
Whether a particular package uses one or both, and which handlers it covers,
belongs in that package's configuration guide. A field on a record also does
not guarantee export, ingestion or a particular backend column.

## 4. Why background threads lose the id

In CPython 3.12, each thread has its own top-level
[`contextvars.Context`](https://github.com/python/cpython/blob/fdb81425a9ad683f8c24bf5cbedc9b96baf00cd2/Doc/library/contextvars.rst#L147-L148).
Binding an ID in the invoking thread therefore does not automatically make it
available in an ordinary new thread or a plain thread-pool submission.
Propagate the needed context explicitly at the submission boundary; do not
cache one invocation's snapshot for later invocations.

This is **version- and build-sensitive**. Python 3.14 adds a thread `context`
argument and the `thread_inherit_context` flag. The default is to inherit a
copy on free-threaded builds and start empty otherwise; see the
[Python 3.14 thread contract](https://github.com/python/cpython/blob/v3.14.0/Doc/library/threading.rst#L529-L545).
Do not assume either inheritance or loss on every Python runtime.

Async tasks are a different boundary: an `asyncio` task copies the current
context when no explicit context is provided, as shown in the
[CPython 3.12 task implementation](https://github.com/python/cpython/blob/fdb81425a9ad683f8c24bf5cbedc9b96baf00cd2/Lib/asyncio/tasks.py#L95-L103).
That does not make work detached from an invocation safe to outlive it.

Missing host telemetry alone cannot identify where context was lost: record
enrichment and transport are separate steps. Check the record at the relevant
boundary before drawing conclusions about ingestion.

## 5. Relationship to Application Insights `operation_Id`

An invocation ID identifies one function execution. W3C
[Trace Context](https://www.w3.org/TR/2021/REC-trace-context-1-20211123/)
defines distributed-trace propagation through `traceparent` and `tracestate`.
Application Insights uses `operation_Id` to group telemetry in a distributed
trace and parent identifiers to describe causal relationships; see the
[Azure Monitor data model](https://github.com/MicrosoftDocs/azure-monitor-docs/blob/2245c1da56fd5a5174ac0305d5f9d6570e26666c/articles/azure-monitor/app/includes/application-insights-distributed-trace-data.md#L24-L30)
and [W3C mapping](https://github.com/MicrosoftDocs/azure-monitor-docs/blob/2245c1da56fd5a5174ac0305d5f9d6570e26666c/articles/azure-monitor/app/includes/application-insights-distributed-trace-data.md#L67-L73).

The identifiers are complementary, **not interchangeable**:

- `invocation_id`: one function execution; a log field only when the relevant
  logging path supplies it.
- `operation_Id`: distributed-trace grouping determined by the telemetry
  context and ingestion pipeline, not by naming a JSON field `invocation_id`.

Having an invocation ID does not prove that trace context is active or that an
exporter delivered correlated telemetry. Application Insights is one possible
destination, not a prerequisite for invocation-aware logging. For the package's
opt-in trace activation and export boundaries, read its
[OpenTelemetry guide](https://yeongseon.dev/azure-functions-python/logging/opentelemetry/).
