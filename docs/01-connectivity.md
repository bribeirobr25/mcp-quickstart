# 01 — Check MCP connectivity with ChatGPT

This optional test isolates client connectivity from server implementation. It uses the official public OpenAI documentation endpoint, not a custom server under your control.

In ChatGPT, open the plugin/app settings and look for the option to add a custom MCP server. Labels and availability vary by account, plan, workspace, and release. If the option is unavailable, continue with the local exercises.

| Field | Example |
|---|---|
| Name | MCP Connectivity Test |
| Description | Read-only MCP connectivity validation. |
| Server URL | `https://developers.openai.com/mcp` |
| Authentication | None (public documentation endpoint only) |

Read the displayed security notice before proceeding. In a new conversation, select the newly added connector and ask it to search for official MCP documentation using that connector, not ordinary web search.

## Acceptance

Inspect the tool invocation and response if the interface exposes them. A natural-language success statement alone is weaker evidence. A successful read demonstrates discovery and invocation for this endpoint only. It does not establish custom event subscriptions, write permissions, agent activation, or availability for other users.

Reference observation: one user reported successful retrieval of official documentation through the selected connector. No independent tool trace was available for this observation.

Official references: [OpenAI developer documentation](https://developers.openai.com/), [MCP documentation](https://modelcontextprotocol.io/).

## Other MCP clients

The local server and transport tests in [02](02-local-server.md) and [03](03-testing.md) are provider-independent. For another client, consult its current documentation for remote MCP support, transport, authentication and tool permissions. Claude and Grok have not been tested in this project. Do not treat client connectivity as evidence of event support or automatic execution.
