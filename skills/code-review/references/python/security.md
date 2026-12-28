# Python Security Review Guidelines

## Injection

- Identify dynamically constructed SQL queries.
- Check for parameterized database operations.
- Inspect subprocess usage and shell execution.
- Identify unsafe eval() and exec() usage.

## Authentication and Authorization

- Check authentication on sensitive API endpoints.
- Check resource-level authorization.
- Identify missing access control checks.

## Secrets and Sensitive Data

- Identify hardcoded credential patterns.
- Inspect sensitive data written to logs.
- Distinguish dummy credentials from real secrets.
- Never reproduce actual credential values.

## Serialization

- Identify unsafe pickle deserialization.
- Inspect unsafe YAML loading.
- Check deserialization of untrusted input.

## FastAPI

- Inspect endpoint security dependencies.
- Check request validation.
- Inspect CORS configuration.
- Check sensitive error responses.

## Reporting

Provide source evidence for every finding.

Do not assume production deployment conditions.

Distinguish confirmed vulnerabilities from
potential security risks.
