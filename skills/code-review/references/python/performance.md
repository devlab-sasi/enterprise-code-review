# Python Performance Review Guidelines

## Async Programming

- Identify blocking operations inside async functions.
- Check synchronous HTTP and database operations.
- Identify sequential independent async operations.
- Inspect excessive concurrency.

## Database Access

- Identify N+1 query patterns.
- Check repeated database queries.
- Inspect connection lifecycle management.
- Identify unnecessary data retrieval.

## Memory and CPU

- Inspect large in-memory collections.
- Identify unnecessary object creation.
- Check inefficient algorithms and nested loops.
- Identify repeated expensive computations.

## Resource Management

- Check file and network resource cleanup.
- Inspect context manager usage.
- Identify unnecessary connection creation.

## Reporting

Do not invent benchmark measurements.

Distinguish suspected bottlenecks from
measured performance problems.
