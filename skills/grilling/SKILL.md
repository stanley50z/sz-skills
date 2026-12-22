---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map the in-scope decisions as a **design tree**: every decision branches into the decisions that hang off it.

Bound the tree to the requested behavior and successful path:

- Discuss recovery, retries, fallbacks, rollback, and partial failure only when explicitly requested.
- Treat an unexpected step failure as a separate bug; let the operation fail visibly.
- Prevent user-triggered races by blocking conflicting UI actions while work is in progress.
- Discuss concurrency only when simultaneous actions are required or cannot be blocked.
- Stop when all in-scope decisions are settled; do not enumerate hypothetical failure combinations.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled — the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Phrase questions so "yes" accepts the recommendation. Use this format:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Each round the user answers reshapes the tree — settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Look up facts yourself. Send factual checks to a subagent with fresh context. Wait for its findings before asking dependent questions. Let the user make each decision.

Finish when every in-scope decision is settled, every fact checked and no assumption left unstated. Wait for the user to confirm the shared understanding before acting.
