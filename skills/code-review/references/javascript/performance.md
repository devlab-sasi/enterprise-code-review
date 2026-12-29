# JavaScript and Node.js Performance Review

## Objective

Identify performance, scalability and resource
management issues in JavaScript applications.

Evaluate the actual execution context, workload,
data volume and concurrency model.

Do not invent benchmark results or measured
performance improvements.

## 1. Event Loop Blocking

Inspect:

- CPU-intensive loops in request handlers.
- Busy-wait loops.
- Synchronous filesystem operations.
- Synchronous database operations.
- Synchronous child process execution.
- Expensive JSON parsing or serialization.
- Computationally expensive regular expressions.
- Large synchronous data transformations.

Determine whether the operation executes on the
Node.js event loop.

Declaring a function async does not make
synchronous operations non-blocking.

Recommend worker threads, asynchronous APIs,
batching or architectural changes only when
appropriate for the workload.

## 2. Asynchronous Execution

Inspect:

- Sequential awaits for independent operations.
- Unnecessary asynchronous wrappers.
- Missing await where completion is required.
- Redundant promise creation.
- Inefficient promise chains.
- Repeated asynchronous initialization.

Determine whether operations are independent before
recommending concurrent execution.

Preserve ordering, transaction boundaries and
business dependencies.

Do not assume that Promise.all improves the
performance of synchronous database operations.

## 3. Concurrency Management

Inspect:

- Unbounded Promise.all execution.
- Unbounded parallel network requests.
- Missing concurrency limits.
- Missing backpressure.
- Missing request timeouts.
- Missing cancellation propagation.
- Excessive retry attempts.
- Retry loops without appropriate delays.

Consider:

- Database connection pool capacity.
- External service rate limits.
- Available memory.
- Transaction safety.
- Failure propagation.
- Resource contention.

Prefer bounded concurrency when processing
large collections.

## 4. Database Performance

Inspect:

- N+1 database queries.
- Queries executed inside loops.
- Unbounded result sets.
- Missing pagination.
- Repeated database connections.
- Repeated expensive queries.
- Unnecessary retrieval of large records.
- Missing indexes supported by query evidence.
- Inefficient transaction boundaries.

For better-sqlite3, recognize that database
operations are synchronous.

Wrapping better-sqlite3 calls in async functions
does not make the database operations concurrent.

Prefer batch queries or set-based operations
when they preserve application behavior.

Do not recommend indexes without considering
the query pattern and available schema evidence.

## 5. Memory Management

Inspect:

- Unbounded arrays, maps and sets.
- Caches without expiration or size limits.
- Global collections that retain request data.
- Event listeners that are never removed.
- Timers that are never cleared.
- Closures retaining large objects.
- Streams that are not properly closed.
- Buffers containing unnecessarily large payloads.

Distinguish potential memory leaks from
intentional long-lived application state.

Evaluate object lifetime and growth patterns.

## 6. Algorithm and Collection Efficiency

Inspect:

- Unnecessary nested loops.
- Repeated sorting.
- Repeated filtering of large collections.
- Repeated expensive computations.
- Inefficient array membership checks.
- Excessive intermediate array creation.
- Unnecessary deep cloning.
- Repeated serialization and deserialization.

Consider input size and algorithmic complexity.

Do not prioritize minor micro-optimizations over
meaningful application bottlenecks.

## 7. HTTP and External Services

Inspect:

- Repeated calls for identical information.
- Missing connection reuse.
- Missing request timeouts.
- Excessive response payload sizes.
- Inefficient pagination.
- Unbounded retries.
- Unnecessary network round trips.
- Missing streaming for large payloads.

Evaluate caching recommendations against data
freshness and authorization requirements.

## 8. Resource Lifecycle

Inspect:

- Database connections that are not closed.
- File handles that are not released.
- Unmanaged timers.
- Improper stream cleanup.
- Unnecessary resource initialization per request.
- Missing graceful shutdown handling.

Evaluate ownership and expected resource lifetime.

## Evidence Requirements

For every finding, identify:

- Affected file and line.
- Relevant code evidence.
- Execution pattern causing the issue.
- Potential impact on latency, throughput,
  memory or scalability.
- Workload assumptions.
- Recommended minimal improvement.

Use complexity analysis when appropriate.

Do not invent latency, throughput, CPU usage
or memory consumption measurements.

## Review Constraints

- Remain read-only.
- Do not execute benchmarks.
- Do not run application code.
- Do not modify source files.
- Avoid speculative optimization recommendations.
- Preserve business behavior.
- Preserve the shared finding schema.
