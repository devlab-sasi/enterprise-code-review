# Python Code Quality Review Guidelines

## Maintainability

- Identify duplicated business logic.
- Inspect overly complex functions.
- Check naming conventions.
- Identify unnecessary coupling.

## Python Best Practices

- Identify mutable default arguments.
- Inspect missing or incorrect type annotations.
- Check exception handling.
- Inspect broad exception handlers.
- Identify improper resource management.

## Architecture

- Check separation of responsibilities.
- Inspect dependency injection opportunities.
- Identify unnecessary global state.
- Check module boundaries.

## FastAPI

- Inspect dependency management.
- Check separation of endpoints and business logic.
- Inspect request and response models.

## Reporting

Prioritize practical maintainability concerns.

Avoid unnecessary architectural abstractions.

Do not report personal style preferences
as serious defects.
