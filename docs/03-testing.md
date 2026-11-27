# 03 — Verify actual execution

Follow [00 — Environment setup](00-environment-setup.md) if the environment is not ready.

From `examples/python` in an activated virtual environment:

```sh
python -m unittest -v test_ping
```

Two tests check response/log equivalence, UUID format, timestamp awareness and uniqueness across repeated calls. Expected: `Ran 2 tests` and `OK`.

With the server running in a separate terminal:

```sh
python test_transport.py
```

The client initializes MCP, discovers exactly one tool, invokes it twice and checks successful responses and distinct proof IDs. Expected final line: `Local MCP transport check passed.` Compare both full response objects against the corresponding synthetic stdout entries on the server. The transport script does not automatically compare server logs.

## Example response (synthetic illustration)

```json
{"status":"PONG","proof_id":"00000000-0000-4000-8000-000000000001","timestamp_utc":"2026-01-01T00:00:00+00:00"}
```

Actual IDs and timestamps differ each time. Do not copy real terminal prompts or raw logs into issues or commits.

## Troubleshooting

- Import error: confirm the virtual environment is active and install dependencies there.
- Connection refused: confirm the server is running on port 8765.
- Port occupied: stop the conflicting test service or consistently change the server and client ports.
- HTTP errors: check the exact endpoint and SDK compatibility. Do not disable security controls to bypass errors.

## Recorded result

Both unit tests and local transport checks passed on macOS with Python 3.12.3 and MCP SDK 1.30.0. The reported server and client outputs contained matching proof IDs for both calls. This is a local interoperability result, not a hosted or ChatGPT integration result.
