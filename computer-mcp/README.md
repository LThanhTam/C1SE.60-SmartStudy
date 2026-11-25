# Computer MCP Server for Windows (`computer-mcp`)

Production-grade **Model Context Protocol (MCP)** server built in Python for Windows machines, enabling AI assistants such as ChatGPT Web (via Secure MCP Tunnel or HTTPS Remote Endpoint) to inspect filesystems, execute code, run commands, manage long-running processes, perform precise patch updates, and manage Git repositories.

---

## Features

- 📁 **Full Windows Filesystem Control**: Drive discovery (`C:\`, `D:\`, `E:\`, etc.), tree listing, metadata statting, file search, and grep.
- ✏️ **Advanced File Editing & Patching**: Unified diff patching with pre/post SHA256 checksums, text replacement with occurrence verification, line insertion, partial file reads.
- ⚡ **Command Execution & CLI Integration**: Execute PowerShell, CMD, Python, Node, npm, git, docker, pytest, etc., with cwd control, timeout guards, and output size caps.
- 🔄 **Long-Running Process Manager**: Asynchronously start, monitor, stream logs from, interact with, and kill background dev servers (`npm run dev`, `python app.py`).
- 🔒 **Enterprise Security Architecture**: Path canonicalization, Zip-Slip protections, Bearer/OAuth authentication support, and structured JSON line audit logging.
- 🌐 **ChatGPT Web Custom MCP App Integration**: Built-in support for OpenAI Secure MCP Tunnels and Custom MCP Apps.

---

## Quick Start

### 1. Installation

Run the PowerShell installer script:

```powershell
.\scripts\install.ps1
```

### 2. Start the Server

Launch the MCP HTTP/SSE server:

```powershell
.\scripts\start.ps1
```

The server will start listening on:
- Health check: `http://127.0.0.1:3080/health`
- MCP Endpoint: `http://127.0.0.1:3080/mcp`

### 3. Run Automated Tests

To execute the test suite and verify end-to-end functionality:

```powershell
.\scripts\test_mcp.ps1
```

---

## Connecting to ChatGPT Web

See the detailed step-by-step setup guide in [`docs/CHATGPT_SETUP.md`](docs/CHATGPT_SETUP.md).

---

## Documentation Index

- [Architecture Guide](docs/ARCHITECTURE.md)
- [Tools Dictionary & Reference](docs/TOOLS.md)
- [Security Model & Safeguards](docs/SECURITY.md)
- [ChatGPT Custom MCP App Setup](docs/CHATGPT_SETUP.md)
