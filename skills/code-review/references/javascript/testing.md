# JavaScript and Node.js Testing Review

## Objective

Identify meaningful gaps in automated testing,
test correctness and test reliability.

Support common JavaScript testing frameworks,
including Vitest, Jest, Mocha and the built-in
Node.js test runner.

Evaluate tests against actual application behavior
and business requirements.

## 1. Test Discovery

Inspect:

- tests and test directories.
- **tests** directories.
- _.test.js and _.spec.js files.
- Test scripts in package.json.
- Vitest and Jest configuration.
- Test setup and teardown files.
- Integration and end-to-end test directories.

Identify the configured testing framework before
applying framework-specific recommendations.

Do not assume that tests are missing solely
because they use an unfamiliar directory structure.

## 2. Business Logic Coverage

Inspect coverage of:

- Successful business operations.
- Invalid input.
- Boundary conditions.
- Negative numeric values.
- Zero values.
- Missing required fields.
- Invalid state transitions.
- Duplicate operations.
- Business rule violations.
- Financial calculations and rounding.

Identify specific untested behavior rather than
requesting generic additional coverage.

## 3. Asynchronous Testing

Inspect:

- Missing await in asynchronous tests.
- Promises that are not returned.
- Incorrect resolves or rejects assertions.
- Tests completing before operations finish.
- Incorrect asynchronous callback handling.
- Missing failure-path assertions.
- Unhandled promise rejections.
- Incorrect timeout handling.

Ensure asynchronous assertions are awaited or
returned where required by the framework.

A passing test is not meaningful if the tested
asynchronous operation never completes before
the test finishes.

## 4. Error and Failure Scenarios

Inspect coverage of:

- Database failures.
- Network failures.
- External API failures.
- Invalid responses.
- Missing records.
- Timeout behavior.
- Exception propagation.
- Partial operation failures.
- Retry behavior.
- Resource cleanup after failures.

Verify that tests assert the expected error
contract rather than merely checking that an
exception occurred.

## 5. Express API Integration Testing

Inspect coverage of:

- Successful HTTP requests.
- Invalid request bodies.
- Missing required parameters.
- Invalid route parameters.
- Authentication failures.
- Authorization failures.
- Resource ownership restrictions.
- Missing resources.
- Incorrect content types.
- Expected HTTP status codes.
- Response body contracts.
- Centralized error handling.

Evaluate whether integration tests exercise
middleware, routing, validation and service
interactions.

Supertest or equivalent HTTP testing tools may
be appropriate when already configured.

Do not require a particular testing library
without considering the existing project.

## 6. Database Integration Testing

Inspect coverage of:

- Repository queries.
- Parameterized query behavior.
- Record insertion and retrieval.
- Missing records.
- Duplicate records.
- Transaction behavior.
- Rollback behavior.
- Constraint violations.
- Database error handling.

Evaluate whether mocks hide important database
behavior.

For SQLite-based applications, consider isolated
in-memory databases for integration tests.

Ensure test data does not leak between tests.

## 7. Security Testing

Inspect coverage of:

- Missing authentication.
- Insufficient authorization.
- Cross-user resource access.
- Invalid or malformed input.
- SQL injection prevention.
- Unsafe object property handling.
- Sensitive information exposure.
- Input size restrictions.
- Invalid session or token handling.

Use evidence-supported security findings to
identify relevant missing regression tests.

Do not execute exploit attempts during
read-only review.

## 8. Mocking and Test Doubles

Inspect:

- Excessive mocking.
- Incorrect mock behavior.
- Mocks that differ from real dependency contracts.
- Mocked implementation details instead of behavior.
- Missing mock cleanup.
- Shared mocks across unrelated tests.
- Assertions that only verify mock calls.
- Tests that cannot detect meaningful regressions.

Prefer observable behavior over implementation
details when practical.

Distinguish unit tests from integration tests.

Do not require every unit test to use real
external dependencies.

## 9. Test Isolation

Inspect:

- Shared mutable test data.
- Test order dependencies.
- Global state contamination.
- Database state shared across tests.
- Unreleased resources.
- Unclosed servers.
- Unremoved event listeners.
- Timers that remain active after tests.
- Missing setup and teardown.

Evaluate appropriate use of:

- beforeEach
- afterEach
- beforeAll
- afterAll

Verify that cleanup occurs even when tests fail.

## 10. Test Determinism

Inspect:

- Dependence on real system time.
- Uncontrolled randomness.
- Arbitrary sleep-based synchronization.
- External network dependencies.
- Timing-sensitive assertions.
- Environment-dependent behavior.
- Uncontrolled concurrency.
- Flaky retry-based tests.

Recommend deterministic clocks, controlled
fixtures or appropriate test doubles when needed.

Do not recommend increasing timeouts as the
default solution to flaky tests.

## 11. Assertion Quality

Inspect:

- Tests without assertions.
- Assertions that are always true.
- Overly broad assertions.
- Missing expected error assertions.
- Incorrect equality checks.
- Assertions unrelated to the tested behavior.
- Excessive reliance on snapshots.
- Tests that duplicate implementation logic.

Verify that tests would fail if the expected
business behavior were broken.

Prefer meaningful assertions against observable
application behavior.

## 12. Regression Testing

For each confirmed defect, evaluate whether an
existing test would detect the problem.

Recommend targeted regression tests for:

- Confirmed security vulnerabilities.
- Incorrect business calculations.
- Error handling failures.
- Data integrity issues.
- Incorrect HTTP response behavior.
- Concurrency defects.
- Resource lifecycle problems.

Performance regression tests should use
controlled workloads and meaningful measurements.

Avoid fragile timing assertions for ordinary
unit tests.

## Evidence Requirements

For every finding, identify:

- Relevant source or test file.
- Relevant line when available.
- Existing behavior or business requirement.
- Missing or incorrect test scenario.
- Potential regression or business impact.
- Recommended test behavior.

For missing tests, reference the affected source
method or endpoint.

Do not invent test coverage percentages.

Do not claim that a test fails unless execution
results are available.

## Review Constraints

- Remain read-only.
- Do not execute tests.
- Do not modify source or test files.
- Do not install testing dependencies.
- Do not invent test execution results.
- Do not require unnecessary test cases.
- Preserve the shared finding schema.
