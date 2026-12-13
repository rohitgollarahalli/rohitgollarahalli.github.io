---
title: Introducing mcpx
date: 2026-12-13
tags: AI security, Open source
source: https://x.com/sedZeplinn/status/2131957685423575439
---
Your AI assistant can read your files, query your database and call your APIs. By default, any client that connects to an MCP server can call any tool, with any input, as often as it likes.

I built mcpx to put a lock on that, without running new infrastructure: one binary, one YAML file.

What it does:
- Auth: only clients with a valid token, API key or OAuth JWT get in
- Policy: you pick which tools each client may call, and with which arguments
- Rate limits: global and per tool
- Audit log: who called what, and whether it was allowed
- Tool integrity: it notices when a server quietly changes a tool you already approved

Not sure your servers are safe? `mcpx scan` reads the MCP configs on your machine (Claude, Cursor, VS Code and more) and flags hidden Unicode, prompt injection, tool shadowing and data exfiltration. I pointed it at two MCP servers I built to be malicious, and it caught all four without ever calling a tool.

Open source (MIT), written in Go.

The write-up, with the real scan output: https://x.com/sedZeplinn/status/2131954589477855740
Repo and install: https://github.com/rohitgollarahalli/mcpx
