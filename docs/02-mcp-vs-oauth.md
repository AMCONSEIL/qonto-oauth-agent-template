# 02 — MCP vs direct OAuth

This template does not claim that MCP is inherently unsafe. MCP can be a good integration pattern when the exposed capabilities match the intended use case.

During our test of the official MCP consent flow, the permissions were presented as a broader global perimeter than required for this specific use case. We did not identify, in that tested flow, a way to disable specific families of actions at consent time. For this reason, this template demonstrates a direct OAuth integration with explicit scopes and an application-level endpoint allowlist.

This is not a criticism of Qonto MCP. MCP can be a good fit when the exposed capabilities match the intended use case. Here, the target was a narrower AI-agent workflow.

## Why direct OAuth was selected here

Direct OAuth made it easier to control:

- the exact requested scopes;
- the exact endpoints implemented;
- the absence of generic arbitrary requests;
- the redaction layer before agent-visible output;
- human approval gates before writes.

## Practical rule

Choose the integration surface whose scopes, tools, and operational boundaries are easiest to audit and explain. For this template, that is direct OAuth plus endpoint allowlisting.
