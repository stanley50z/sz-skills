---
name: handoff
description: Use when the user asks for a handoff, or to compact or summarize the conversation so another agent can pick up the work.
argument-hint: "What will the next session be used for?"
---

Save `handoff-<topic>.md` at the workspace root. Start with the date and time. Tell the next agent to verify current state before acting.

Include a "suggested skills" section in the document, which suggests skills that the agent should invoke.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
