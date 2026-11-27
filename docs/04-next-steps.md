# 04 — Security and remote experiments

The local Python example is intentionally loopback-only. Do not expose it unchanged to the internet. A separate supervised experiment validated a synthetic hosted TypeScript MCP workflow over HTTPS, including discovery, remote calls, one reported ChatGPT plugin execution, edge protection and explicit shutdown.

Continue with [05 — From local MCP to a remote AI tool](05-remote-worker.md). This guide uses independently written teaching source that has not itself been executed. It includes a disabled-first configuration, short expiry window, verification and cleanup. Test the exact code before deployment, and obtain explicit approval for hosting, access control, costs and teardown.

Authentication, authorization, event subscriptions, delivery, replay resistance and automatic model execution remain separate work. A tool invocation is not proof of automatic model execution. No external messaging service is integrated. Do not assume a free plan, particular permissions, or existing AI subscription covers these operations.
