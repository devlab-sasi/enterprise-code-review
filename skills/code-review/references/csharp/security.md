# C# and .NET Security Review

## Review Areas

- SQL injection and unsafe raw SQL.
- Missing authentication or authorization.
- Insecure direct object references.
- Hardcoded credentials and secrets.
- Unsafe deserialization.
- Path traversal.
- Sensitive data exposure through logging.
- Improper cryptographic implementations.
- Unsafe ASP.NET Core configuration.
- Missing input validation.

## Framework-Specific Guidance

For ASP.NET Core, inspect endpoint authorization,
middleware configuration and resource-level access.

For EF Core, distinguish parameterized queries from
unsafe dynamically constructed SQL.

Do not report every raw SQL API as vulnerable.

## Evidence Requirements

Identify the affected file, line, data flow and
actual security impact.

Distinguish confirmed vulnerabilities from
potential risks requiring further investigation.

Do not treat clearly identified dummy credentials
as verified production secret exposure.
