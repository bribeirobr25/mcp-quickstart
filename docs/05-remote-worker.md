# 05 — From local MCP to a remote AI tool

This second learning path uses TypeScript and Cloudflare Workers. A separate supervised experiment verified hosted MCP discovery, two HTTP tool calls, one ChatGPT plugin call, edge rate limiting and explicit shutdown. The example below is an independently written teaching version, not the deployed source or a tested release artifact. Run all checks yourself before publishing it. No AI inference API key is needed to serve this synthetic tool.

## 1. Prepare an isolated project

Use a supported Node.js version (22.16 or later), npm, curl, a Cloudflare account and an unused hostname in a zone you control. The experiment used macOS, Node 24.22.3 and npm 11.19.1; other environments were not verified. Shell commands below target macOS/Linux. Windows users can use WSL or translate the shell syntax; that route is untested.

Check Workers pricing, limits, zone features, existing routes and remaining quota before creating anything. A free subscription was sufficient in the observed experiment; it does not make domain registration, AI subscriptions, or every optional feature free. Do not upgrade or enable billable services merely to complete this exercise.

```sh
node --version
npm --version
mkdir mcp-learning-worker
cd mcp-learning-worker
npm init -y
npm install --save-exact @modelcontextprotocol/server@2.3.1 zod@4.6.7
npm install --save-dev --save-exact wrangler@4.169.0 typescript@5.9.3 @types/node@22.20.7
npm audit
```

These direct dependency versions were used in the separate experiment. Your transitive resolution can differ. Review the generated lockfile, package sources, warnings and install-script approvals. Preserve your reviewed lockfile and use `npm ci` for subsequent installs. Do not blindly approve install scripts or treat a clean audit as a security guarantee.

Ignore `node_modules/`, `.wrangler/`, `.env*`, `.dev.vars*` and private runtime files in Git. Never commit credentials, real account IDs, live hostnames or logs. Do not publish an existing local repository without checking its history and commit identity.

## 2. Create the teaching Worker

Save the following as `worker.ts`. The SDK handles MCP protocol negotiation and tool dispatch. The wrapper deliberately supports a small stateless POST-only exercise, not every MCP transport or production use case.

```ts
import { McpServer, createMcpHandler } from "@modelcontextprotocol/server";
import { z } from "zod";

const handler = createMcpHandler(() => {
  const server = new McpServer({ name: "learning-ping", version: "1.0.0" });
  server.registerTool("ping", {
    description: "Return a fresh synthetic connectivity proof.",
    inputSchema: z.object({}).strict(),
    outputSchema: z.object({
      status: z.literal("PONG"), proof_id: z.uuid(), timestamp_utc: z.iso.datetime(),
    }),
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: false, openWorldHint: false },
  }, async () => {
    const proof = { status: "PONG" as const, proof_id: crypto.randomUUID(), timestamp_utc: new Date().toISOString() };
    const text = JSON.stringify(proof);
    console.log(text);
    return { content: [{ type: "text" as const, text }], structuredContent: proof };
  });
  return server;
});

type Env = { ENABLED?: string; HOST?: string; START?: string; END?: string };
const path = "/sandbox/mcp";
const limit = 16 * 1024;
function utc(s = "") {
  const t = Date.parse(s);
  return Number.isFinite(t) && new Date(t).toISOString() === s ? t : NaN;
}
function open(e: Env) {
  const a = utc(e.START), b = utc(e.END), now = Date.now();
  return e.ENABLED === "true" && b > a && b - a <= 900_000 && a <= now && now < b;
}
function deny(status: number) {
  return new Response(null, { status, headers: { "Cache-Control": "no-store" } });
}
export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const url = new URL(req.url);
    const local = url.hostname === "127.0.0.1" || url.hostname === "localhost";
    if (url.hostname !== env.HOST || (url.protocol !== "https:" && !local)) return deny(403);
    const host = req.headers.get("Host");
    if ((host && host.toLowerCase() !== url.host.toLowerCase()) || req.headers.has("Origin")) return deny(403);
    if (url.pathname === "/health" && req.method === "GET") {
      return Response.json({ status: "ok" }, { headers: { "Cache-Control": "no-store" } });
    }
    if (url.pathname !== path || !open(env)) return deny(404);
    if (req.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });
    const length = req.headers.get("Content-Length");
    if (length !== null && (!/^\d+$/.test(length) || Number(length) > limit)) return deny(413);
    if (!req.body) return deny(400);
    const bytes = new Uint8Array(limit);
    const reader = req.body.getReader();
    let used = 0;
    try {
      for (;;) {
        const part = await reader.read();
        if (part.done) break;
        if (used + part.value.length > limit) { await reader.cancel(); return deny(413); }
        bytes.set(part.value, used);
        used += part.value.length;
      }
    } catch { return deny(400); }
    finally { reader.releaseLock(); }
    if (!open(env)) return deny(404);
    return handler.fetch(new Request(req.url, { method: "POST", headers: req.headers, body: bytes.slice(0, used) }));
  },
};
```

The UUID is not an authentication token. Host and Origin checks do not establish caller identity; SDK annotations are descriptive, not access enforcement. Only synthetic proof values are logged. The HTTPS check is an additional teaching safeguard; verify actual plain-HTTP behavior on the hosting platform before activation.

Save `wrangler.jsonc` with safe defaults. Choose a new Worker name if this example name is already used in your account. The compatibility date is an example; review Cloudflare's current compatibility requirements.

```json
{
  "name": "mcp-learning-worker",
  "main": "worker.ts",
  "compatibility_date": "2026-10-27",
  "workers_dev": false,
  "preview_urls": false,
  "observability": { "enabled": false },
  "vars": { "ENABLED": "false", "HOST": "", "START": "", "END": "" }
}
```

## 3. Validate locally first

```sh
npx --no-install tsc --noEmit --strict --skipLibCheck --target ES2023 --module ESNext --moduleResolution Bundler --lib ES2023,DOM,DOM.Iterable worker.ts
npx --no-install wrangler deploy --dry-run --outdir .wrangler/dry-run
```

A dry run is not a deployment. Do not proceed on errors. Start a loopback-only runtime with a short window:

```sh
START=$(node -p 'new Date().toISOString()')
END=$(node -p 'new Date(Date.now()+60000).toISOString()')
npx --no-install wrangler dev --local --ip 127.0.0.1 \
  --var ENABLED:true --var HOST:127.0.0.1 \
  --var "START:$START" --var "END:$END"
```

In a second terminal, define a reusable request helper (the response may be SSE-framed JSON):

```sh
BASE=http://127.0.0.1:8787
rpc() {
  curl -i --max-time 15 "$BASE/sandbox/mcp" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    -H 'MCP-Protocol-Version: 2025-06-18' -d "$1"
}
rpc '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"learning-client","version":"1.0.0"}}}'
rpc '{"jsonrpc":"2.0","method":"notifications/initialized"}'
rpc '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
rpc '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
rpc '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
```

Expect 200, 202, 200, 200, 200 respectively; one listed tool; two different proof IDs and matching text, structured outputs and server records. Repeat initialization after expiry: expect 404, while `curl -i "$BASE/health"` remains 200. Restart the local server for a fresh local window if time runs out. Also test missing/malformed/overlong windows, unexpected Origin, host mismatch, wrong path/method, oversized body and invalid tool arguments. Verify rejected requests never log a proof. Stop with Ctrl+C. Do not deploy until all applicable checks pass; automate these tests for any maintained implementation.

## 4. Deploy closed, then verify the boundary

Only in your own authorized account, review the least-privilege login scopes in the Wrangler documentation. The command `npx --no-install wrangler login --scopes-list` lists available scopes; use `login --scopes` to request only what your workflow needs. Confirm account and permissions with `wrangler whoami`. Do not share the OAuth URL, credentials or identity output. No billing-write permission is needed for this exercise.

With the safe defaults unchanged and no existing Worker using your chosen name, explicitly approve and run `npx --no-install wrangler deploy --config wrangler.jsonc`. Confirm the upload has no public targets. In the Worker dashboard, set `HOST` to your own unused hostname, keep `ENABLED=false` and both window values empty, and deploy the settings. Check that persistent logs, workers.dev and preview URLs are off. Attach only the approved Custom Domain; Cloudflare manages the DNS record and certificate. Do not replace an existing record. Confirm HTTPS health returns 200, MCP POST returns 404, other paths are closed, and plain HTTP cannot invoke MCP. Keep the real hostname and window values in dashboard/runtime configuration, not the repository.

## 5. Install and test edge protection

On the current Free zone plan, check that the single rate limiting rule slot is unused. In the WAF rate limiting section, create a rule matching URI Path exactly `/sandbox/mcp`, counting by IP, with 10 requests per 10 seconds and Block for 10 seconds. Cloudflare also partitions counting by data center. Free path matching is zone-wide, so stop if another service uses that path. Never overwrite an existing rule, upgrade a plan, or use a browser challenge to make the experiment work.

While the sandbox remains disabled, set `BASE` to your own HTTPS origin in the terminal (not in Git). Run at most 15 short requests from your own client:

```sh
for i in $(seq 1 15); do
  curl -s --max-time 3 -o /dev/null -w '%{http_code}\n' "$BASE/sandbox/mcp"
done
curl -s --max-time 3 -o /dev/null -w '%{http_code}\n' "$BASE/health"
```

Look for 404 followed by 429, and an unaffected 200 health check. Counters are approximate; the exact transition can vary. If blocking cannot be demonstrated, do not activate. This is not authentication or a global quota. Monitor usage and confirm that the remaining free-tier quota is sufficient.

## 6. Open one bounded synthetic window

Wait for the rate limit block to clear. Connect live logs with `npx --no-install wrangler tail mcp-learning-worker --format pretty` (substitute your Worker name). Confirm the session is connected and persistent logging remains disabled. With the same reviewed code and no other changes, generate canonical UTC start and end values at activation time using Node: `new Date().toISOString()` and `new Date(Date.now()+900000).toISOString()`. Set `START` and `END` together, with a positive interval no longer than 15 minutes, and `ENABLED=true` in the dashboard. Verify the resulting deployment settings. A delay must not silently extend the authorized window.

Repeat the five `rpc` calls against the HTTPS origin. Pace requests to stay below the rate limit; record only redacted evidence. Compare both new proofs to live server records. Stop on unexpected activity, protocol errors or costs. Use at most 30 intentional client test requests in the window. No-auth public exposure is only for this explicitly approved synthetic experiment; it must never serve real data or actions. For a private or production integration, use authenticated access compatible with your client instead.

## 7. Connect a supported AI client

For ChatGPT, open Plugins and choose Add custom MCP server where available. Use a name such as Learning MCP, the HTTPS URL ending in `/sandbox/mcp`, and No authentication only for the bounded synthetic exercise. Review the risk notice and create the plugin. Select it in a new Work conversation and ask:

> Invoke the ping tool exactly once. Return its original JSON result, including status, proof_id and timestamp_utc. Do not simulate the result.

Match the result with a newly logged proof and inspect the tool trace if available. A generated success statement is not evidence. Other MCP clients may require different setup, protocol versions, transport or authentication. Consult their official docs; do not assume universal compatibility. If the client cannot discover the tool, close the window rather than bypassing the guards. A private secure tunnel is another option for supported clients; it was not tested in this exercise.

## 8. Close and verify

Do not wait for expiry: disable the flag and clear both timestamps, verify the active settings, then repeat tools/call and health. Expect 404 and 200, with no fresh proof logged. Stop the tail and disable or remove the test plugin. If no continued use is authorized, remove only the experiment's domain association and WAF rule and delete the dedicated Worker after checking that nothing else depends on them. Verify DNS, routes and usage. A retained health endpoint still consumes quota; a retained rule occupies a zone slot. Never publish raw logs or identifiers.

## Evidence and boundaries

In the separate supervised experiment, local unit/protocol/type checks and dry-run succeeded, local timed expiry was observed, a hosted disabled endpoint returned 404, health returned 200, and an edge test returned ten 404s then five 429s. Two remote HTTP proofs and one reported ChatGPT proof matched live logs. Explicit shutdown returned 404 while health stayed 200. Hosted automatic expiry, hosted CPU timing, independent billing totals, persistent log readback, other clients and the teaching source above were not verified. Tool invocation does not establish webhooks, automatic agent activation, authorization or production readiness.

## Official references

- [MCP specification](https://modelcontextprotocol.io/specification/)
- [TypeScript SDK web-standard handler](https://github.com/modelcontextprotocol/typescript-sdk/blob/main/docs/serving/web-standard.md)
- [Wrangler commands and permissions](https://developers.cloudflare.com/workers/wrangler/commands/)
- [Workers limits](https://developers.cloudflare.com/workers/platform/limits/)
- [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/)
- [WAF rate limiting](https://developers.cloudflare.com/waf/rate-limiting-rules/)
- [ChatGPT plugin quickstart](https://developers.openai.com/plugins/quickstart)
- [Plugin authentication](https://developers.openai.com/plugins/build/auth)
- [Secure MCP tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels)
