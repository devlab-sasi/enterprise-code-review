# JavaScript and Node.js Code Quality Review

## Objective

Identify correctness, maintainability, reliability
and design issues in JavaScript applications.

Prefer practical, minimal improvements over
unnecessary architectural changes.

## 1. Error Handling

Inspect:

- Empty catch blocks.
- Swallowed exceptions.
- Missing error propagation.
- Unhandled promise rejections.
- Inconsistent error handling.
- Returning null without a documented contract.
- Returning successful HTTP responses after failure.
- Loss of useful exception context.
- Missing resource cleanup after errors.

Distinguish intentional error recovery from
incorrect exception suppression.

Preserve existing error contracts unless changes
are explicitly approved.

Do not recommend logging sensitive information.

## 2. Asynchronous Correctness

Inspect:

- Missing await.
- Unhandled promises.
- Incorrect asynchronous control flow.
- Async callbacks used incorrectly with forEach.
- Race conditions.
- Shared state modified across asynchronous operations.
- Missing cancellation handling.
- Incorrect promise rejection handling.

Evaluate whether asynchronous operations complete
before dependent operations execute.

Do not report every return await expression as
a defect.

Consider error handling and stack trace behavior.

## 3. JavaScript Type Coercion

Inspect:

- Unexpected implicit type conversion.
- Incorrect use of loose equality.
- Unsafe numeric conversion.
- Incorrect truthiness checks.
- NaN handling.
- Undefined and null handling.
- Incorrect default values.
- Unexpected string and number concatenation.

Prefer explicit conversions and predictable
comparison semantics when appropriate.

Do not classify intentional coercion as a defect
without evidence of incorrect behavior.

## 4. Input and Business Validation

Inspect:

- Missing required field validation.
- Invalid numeric ranges.
- Negative monetary amounts.
- Empty or invalid identifiers.
- Invalid business state transitions.
- Missing boundary checks.
- Incorrect assumptions about external input.
- Inconsistent validation across service methods.

Distinguish transport-level validation from
business-domain validation.

Do not assume that validation at one entry point
protects every possible caller.

## 5. Shared Mutable State

Inspect:

- Global mutable variables.
- Shared arrays and objects.
- Exposed internal collections.
- Accidental object mutation.
- Unsafe singleton state.
- State shared across unrelated requests.
- Cross-user data contamination.
- Incorrect shallow-copy assumptions.

Evaluate state ownership, object lifetime and
concurrency implications.

Prefer controlled mutation and encapsulation.

## 6. Financial and Numeric Correctness

Inspect:

- Floating-point arithmetic for monetary values.
- Missing rounding policies.
- Incorrect percentage calculations.
- Missing currency handling.
- Invalid numeric inputs.
- Inconsistent precision across operations.

Evaluate the application's financial requirements.

Do not assume floating-point arithmetic is
acceptable for production financial calculations.

Recommend integer minor units or decimal arithmetic
when appropriate to the business requirements.

Do not introduce new dependencies without approval.

## 7. Duplication and Complexity

Inspect:

- Duplicated business rules.
- Repeated validation logic.
- Excessively complex functions.
- Deeply nested conditionals.
- Large functions with multiple responsibilities.
- Unnecessary abstractions.
- Dead code.
- Unreachable branches.
- Inconsistent implementation of shared rules.

Recommend extracting shared logic when it reduces
meaningful maintenance risk.

Do not recommend abstraction solely because
two small expressions happen to be identical.

## 8. Module and Layer Boundaries

Inspect:

- Business logic embedded in HTTP controllers.
- Database access embedded in unrelated layers.
- Excessive coupling between modules.
- Circular dependencies.
- Incorrect module initialization side effects.
- Hidden global dependencies.
- Inconsistent CommonJS and ES module usage.
- Unclear ownership of external resources.

Evaluate the existing architecture before
recommending structural changes.

Do not introduce unnecessary frameworks or
design patterns.

## 9. Express Application Quality

Inspect:

- Incorrect HTTP status codes.
- Multiple responses for the same request.
- Missing return after early responses.
- Inconsistent response contracts.
- Improper middleware ordering.
- Missing centralized error handling.
- Incorrect request lifecycle handling.
- Business failures reported as successful responses.

Consider the installed Express version when
evaluating asynchronous error propagation.

Do not apply Express 4 assumptions automatically
to Express 5 applications.

## 10. Data Integrity

Inspect:

- Missing transaction boundaries.
- Partial updates across multiple operations.
- Duplicate processing.
- Missing idempotency where required.
- Inconsistent database and application state.
- Unsafe read-modify-write sequences.
- Missing concurrency protection.
- Incorrect handling of database failures.

Evaluate actual business invariants and
transaction requirements.

Do not recommend transactions for unrelated
operations without justification.

## 11. Maintainability

Inspect:

- Unclear variable and function names.
- Unused variables and imports.
- Magic numbers.
- Inconsistent coding conventions.
- Misleading comments.
- Outdated documentation.
- Excessive configuration duplication.
- Inconsistent module exports.

Respect the project's existing conventions
and configured linting rules.

Avoid reporting purely stylistic preferences
as significant correctness defects.

## Evidence Requirements

For every finding, identify:

- Affected file and line.
- Relevant code evidence.
- Incorrect or risky behavior.
- Maintainability or reliability impact.
- Recommended minimal improvement.
- Relevant assumptions or uncertainties.

Prioritize correctness and reliability over
subjective stylistic preferences.

## Review Constraints

- Remain read-only.
- Do not modify source files.
- Do not execute formatting or linting commands.
- Do not introduce unnecessary dependencies.
- Do not propose unrelated architectural rewrites.
- Preserve the shared finding schema.
