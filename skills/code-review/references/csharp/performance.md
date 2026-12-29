# C# and .NET Performance Review

Inspect:

- Thread.Sleep in asynchronous methods.
- Task.Result and Task.Wait blocking.
- Unnecessary Task.Run usage in request handlers.
- N+1 database queries.
- Excessive EF Core entity tracking.
- Premature ToList or ToArray calls.
- Repeated IEnumerable enumeration.
- Unbounded database result sets.
- Inefficient serialization.
- Excessive allocations in hot paths.
- Missing cancellation propagation.
- Improper HttpClient lifetime.

Evaluate actual execution context before
reporting a performance issue.

Do not recommend AsNoTracking when tracked
entities are intentionally updated.

Explain expected impact without inventing
measured latency or throughput improvements.
