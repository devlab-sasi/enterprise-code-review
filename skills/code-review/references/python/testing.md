# Python Testing Review Guidelines

## Unit Testing

- Identify untested business logic.
- Inspect boundary conditions.
- Check invalid and negative input scenarios.
- Identify missing exception tests.

## Integration Testing

- Inspect database integration tests.
- Check FastAPI endpoint tests.
- Identify missing authentication tests.
- Check external dependency interactions.

## pytest

- Inspect fixture usage.
- Check test isolation.
- Identify weak assertions.
- Inspect parametrized test opportunities.

## Async Testing

- Check async test configuration.
- Inspect asynchronous error handling tests.
- Identify missing concurrency scenarios.

## Reporting

Do not invent coverage percentages.

Distinguish inspected test coverage
from measured runtime coverage.

Recommend concrete test scenarios.
