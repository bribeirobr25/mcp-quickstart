# 04 — Remote experiments (not yet validated)

The next experiment should expose a dedicated synthetic-only MCP endpoint over HTTPS, after explicit authorization and review of hosting, access control, resource limits, cost and teardown. Use a separate environment; never expose the local unauthenticated implementation unchanged.

Candidate sequence:

1. Implement an isolated hosted equivalent of `ping` with the same response contract.
2. Connect the endpoint to a supported MCP client and verify discovery and invocation.
3. Match a newly generated proof with a server-side record and stop the experiment.
4. Independently investigate authenticated access, event subscription, event delivery and execution. A tool invocation is not proof of automatic model execution.

Cloudflare Workers with TypeScript is a candidate, not a verified implementation. No hosting provider, public endpoint, authentication flow or event mechanism is implemented by this release. No external messaging service is integrated. Do not assume a free plan, particular permissions, or existing AI subscription covers these operations.
