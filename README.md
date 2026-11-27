# MCP Quickstart

A practical, evidence-driven introduction to building and testing Model Context Protocol (MCP) servers. Start with a read-only connectivity check, build a local server and verify actual protocol traffic, then explore bounded remote deployment.

## Provider-independent protocol, client-specific setup

The local reference implements standard MCP tool discovery and invocation over Streamable HTTP. Its Python setup, unit tests, protocol transport tests and response verification are independent of the AI model or provider. A compatible MCP client can use the same server without changing its implementation.

ChatGPT is the client used for the optional documentation connectivity exercise and one reported hosted synthetic tool invocation. Other clients, including Claude or Grok integrations where MCP is supported, may differ in supported transports, authentication, configuration, permissions and event-driven execution. Compatibility is a property of the client implementation, not the model name. No Claude or Grok connection has been tested by this project. Do not infer support for automatic events or agent activation from successful tool invocation.

See the [MCP specification](https://modelcontextprotocol.io/specification/) for the protocol reference.

## Start here

### Learning path 1 — Local Python server

0. [Prepare your development environment](docs/00-environment-setup.md).
1. [Test ChatGPT connectivity](docs/01-connectivity.md).
2. [Run a local Python MCP server](docs/02-local-server.md).
3. [Verify the tool and transport](docs/03-testing.md).
4. [Review security and next steps](docs/04-next-steps.md).

### Learning path 2 — Remote TypeScript server

5. [From local MCP to a remote AI tool](docs/05-remote-worker.md): an independent teaching example, local checks, disabled-first deployment, HTTPS, bounded access, edge protection, client verification and teardown. The workflow was exercised in a separate implementation; the exact teaching source has not been executed and is not a tested release artifact.

The reference server exposes only `ping`. Each call returns `PONG`, a fresh UUID, and a UTC timestamp, with a matching synthetic stdout record. No API keys, AI inference API, external integrations, or persistent storage are required for local execution.

## Quick start

First follow the [environment setup guide](docs/00-environment-setup.md) to install missing prerequisites, obtain the source and navigate to `examples/python`. The commands below use macOS/Linux shell syntax; the setup guide includes Windows PowerShell alternatives.

From `examples/python`, with Python 3.12 available:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v test_ping
python server.py
```

In a second terminal in the same directory:

```sh
source .venv/bin/activate
python test_transport.py
```

Stop the server with Ctrl+C. The example binds only to loopback; it is not a production service.

## Evidence and scope

| Capability | Status |
|---|---|
| Official documentation MCP in ChatGPT | Successful user-reported test; tool trace not independently inspected |
| Python core unit tests | Passed |
| Local MCP initialization, tool discovery and two calls | Passed in a local macOS environment |
| Matching server/client proof IDs | Verified from reported output |
| Hosted TypeScript MCP over HTTPS | Passed in a separate supervised synthetic experiment |
| ChatGPT custom-plugin call | One reported response exactly matched a live server proof |
| Explicit shutdown and edge rate limiting | Passed in the separate experiment |
| Public TypeScript teaching source | Authored; not yet executed |
| Authentication and event-driven execution | Not tested |

Recorded local Python environment: Python 3.12.3 and MCP SDK 1.30.0. The dependency range in the example is inherited from the tested prototype; other resolved versions are not certified. The remote guide describes its separate evidence and limitations. No claim of universal plan availability or production readiness is made.

## Contributing

Read [AGENTS.md](AGENTS.md) and [SECURITY.md](SECURITY.md). Run the privacy preflight and tests before publishing. Never submit raw personal logs, credentials, private service identifiers, or machine paths. The existing repository license governs distribution.
