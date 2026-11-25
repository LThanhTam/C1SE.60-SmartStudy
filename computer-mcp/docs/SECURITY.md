# Security Architecture & Risk Controls (`computer-mcp`)

## Security Principles

1. **Privilege Boundary & Principle of Least Privilege**:
   - The MCP server runs within the privileges of the active Windows user account.
   - It will **never** attempt UAC bypass, privilege escalation, or unauthorized access to system files restricted by Windows ACLs.

2. **Path Normalization & Traversal Defense**:
   - All file and directory targets pass through `normalize_path()` to produce canonical Windows paths.
   - Optional `ALLOWED_ROOTS` configuration restricts server activity to specific directories (e.g. `D:\Projects`, `E:\Code`).
   - Zip extraction checks archive entries with `is_zip_slip()` to neutralize Zip-Slip vulnerabilities.

3. **Authentication Layer**:
   - `MCP_AUTH_MODE=none`: Strictly allowed only when binding to `127.0.0.1`. Attempts to bind to `0.0.0.0` with `none` auth will immediately fail on startup.
   - `MCP_AUTH_MODE=bearer`: Requires an `Authorization: Bearer <token>` header matching `BEARER_TOKEN`.
   - `MCP_AUTH_MODE=oauth`: Integrates with OAuth 2.0 / OIDC bearer tokens.

4. **Resource Capping & Execution Guards**:
   - File reads are checked against `MAX_FILE_READ_MB` (default 50MB). Files exceeding limits prompt partial line/offset reads.
   - Command output is capped at `MAX_COMMAND_OUTPUT_MB` (default 10MB) to prevent buffer overflows.
   - Command timeouts default to `COMMAND_TIMEOUT_SECONDS` (default 120s) to kill hung tasks.

5. **Structured Audit Logging & Redaction**:
   - Every tool call logs JSON events to `logs/audit.jsonl`.
   - All input parameters pass through `sanitize_payload()` to redact sensitive keys (`password`, `token`, `secret`, `api_key`).
