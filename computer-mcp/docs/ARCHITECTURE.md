# Architecture Specification (`computer-mcp`)

## System Design Diagram

```text
ChatGPT Web (Custom MCP App)
           │
           │ MCP (Streamable HTTP / SSE)
           ▼
Secure MCP Tunnel (ngrok / Cloudflare Tunnel / Dev Tunnel)
           │
           │ HTTP (127.0.0.1:3080/mcp)
           ▼
┌─────────────────────────────────────────────────────────┐
│                  Starlette Web Server                   │
├─────────────────────────────────────────────────────────┤
│ Security Layer: Auth Middleware (Bearer/OAuth)          │
│ Security Layer: Path Canonicalizer & Audit Logger       │
├─────────────────────────────────────────────────────────┤
│                   FastMCP Server Router                 │
├───────────────┬─────────────────┬───────────────────────┤
│ Filesystem    │ File Editing    │ Command & Process     │
│ Tools         │ & Patching      │ Management            │
│ (get_roots,   │ (read, write,   │ (exec_command,        │
│  list_tree)   │  patch_file)    │  ProcessManager)      │
└───────────────┴─────────────────┴───────────────────────┘
           │
           ▼
   Windows Computer OS (FileSystem C:\ D:\ E:\ ..., CLI tools)
```

## Core Modules

1. **Authentication & Transport Layer**:
   - Built on `FastMCP` and `Starlette`.
   - Exposes `/health` status endpoint and `/mcp` or `/sse` Streamable HTTP endpoints.
   - Enforces `127.0.0.1` binding when `MCP_AUTH_MODE=none`.

2. **Security & Path Resolution Layer**:
   - `normalize_path()` transforms input strings to canonical Windows `pathlib.Path` objects.
   - Enforces optional root restrictions if `ALLOWED_ROOTS` is configured.
   - Prevents Zip-Slip directory traversal attacks.

3. **Process Manager Service**:
   - Maintains async process registry (`ProcessManager`) tracking long-running subprocesses (`npm run dev`, `python server.py`).
   - Streams log output into bounded circular ring buffers to prevent memory leaks.
   - Automatically cleans up child processes when the MCP server shuts down.

4. **Structured Audit Logging**:
   - Logs every tool invocation to `logs/audit.jsonl` with ISO timestamps, tool names, parameters, execution times, and status.
   - Automatically redacts sensitive fields (passwords, tokens, API keys).
