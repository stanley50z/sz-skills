# mattpocock/skills Suite Customization Rationale

On 2026-12-21 we reviewed [upstream changes from v1.3.1 through 6634aff](https://github.com/mattpocock/skills/compare/v1.3.1...6634aff3416b6cd9cc6ac825ab68349096ff35eb) across all 27 installed skills. We kept local rules for review before commit, workspace handoffs, GitHub-only setup and Wayfinder checkpoints.

The development cycle runs from `grill-with-docs` or `wayfinder` through `to-spec` and `to-tickets`. Use `implement` per ticket or `implement-spec` for a whole spec. Both use `tdd` and `code-review`. The single-ticket workflow also uses `commit` and `pr`. The user can run `retro` after a session.

Skills without local edits are vendored unmodified and auto-updated by `update.py`. Skills with local edits are listed in `update.PATCHED`, so updates skip them; `README.md` lists them under Vendor Skills (customized). Each customization below records the problem it solves, the change, and the files it touches. `grilling` is customized in the same way (bounded design tree, see `README.md`).

**Origin:** the suite replaced the [obra/superpowers](https://github.com/obra/superpowers) suite in 2026-07. Several customizations below (requirement-driven testing, no-fallback rules, visual UI testing, change propagation, HTML companions, the user testing gate) were carried over from that era because the failure modes they guard against are model- and suite-independent. The superpowers-era rationale document and its migration history were removed with the suite; both are preserved in git history (`docs/superpowers-customization-rationale.md`, deleted 2026-07).

## 1. Requirement-Driven Testing

**Problem:** Left alone, agents write a failing test for every piece of code, which produces too many tests, tests that mirror implementation (tautologies that pass by construction), and tests that miss real problems — the feature can be broken while everything is green, because the tests verify internal plumbing rather than user-facing behavior.

**Solution:** The tdd skill derives tests from user requirements and applies a hierarchy:

1. **User-requirement tests** — verify features as the user described them, from the outside. These are the primary tests.
2. **Edge case / error tests** — cover failure modes and boundaries of the user-facing behavior.
3. **Implementation tests** — only when internal behavior is complex enough to warrant direct verification. The gate question: "would the user care if this worked differently internally?"

Tickets carry a **`Requirement:`** field tracing each ticket back to the spec item it implements, so the implementing session knows which behavior the tests must prove.

**Files changed:** `tdd/SKILL.md`, `to-tickets/SKILL.md`

## 2. Command-Level Test Timeouts

**Problem:** If a test command can hang, the agent hangs with it. Runner-level assertion timeouts don't help when the process itself is stuck.

**Solution:** Every test run must have an external, command-level timeout that kills the stuck process — never bare `npm test` / `pytest` / `go test` and similar. Defaults: 30–60s for a focused RED/GREEN check, 2–5min for a file-level suite, 5–15min for the full suite. A timeout is a failure to debug, not a command to blindly re-run.

**Files changed:** `tdd/SKILL.md`

## 3. No Fallbacks, No Silent Failure

**Problem:** Three related failure modes:

1. **Fallback code to pass tests** — default returns, swallowed errors, or `?? fallbackValue` make a test green while the feature doesn't actually work. The most damaging pattern because it's invisible.
2. **Auto-applying alternatives** — when the planned approach fails, the agent silently switches direction instead of asking.
3. **Version upgrade fallbacks** — when replacing v1 with v2, stale v1 tests fail (because v2 intentionally changed behavior) and the agent re-implements v1 as a "fallback" to make them pass. The stale tests are the root cause of the loop.

**Solution:**

- **Hard gate** against fallback code in both `tdd` and `implement`: if the feature can't be implemented, let the test fail. Don't fake success.
- **Suggest, don't auto-apply**: when the planned approach keeps failing, stop and present alternatives. The user decides.
- **Version upgrade rules**: remove or rewrite stale v1 tests *before* implementing v2; never add v1 fallback paths unless the user explicitly asks for backward compatibility.

**Files changed:** `tdd/SKILL.md`, `implement/SKILL.md`

## 4. Visual UI Testing

**Problem:** Agents treat UI work like ordinary code by adding component tests, DOM assertions, or snapshot tests. Those can pass while the real interface has clipped text, overflowing labels, misaligned controls, weak hierarchy, or unbalanced visual weight.

**Solution:** UI look-and-feel is tested visually, never with code tests:

- No code tests for UI layout, styling, responsive behavior, visual hierarchy, or interaction-state appearance.
- Agents drive the real browser through the `browser-harness` skill, full-screen on desktop unless the user explicitly requests another device or viewport.
- Visual checks explicitly cover clipping, overflow, alignment, horizontal/vertical visual balance, and interaction states on desktop.
- A dedicated `visual-tests.md` reference keeps the inspection checklist out of the main workflow.
- `to-tickets` writes UI acceptance criteria along the same axes; `implement` repeats the no-component-test rule.

**Files changed:** `tdd/SKILL.md`, `tdd/visual-tests.md`, `to-tickets/SKILL.md`, `implement/SKILL.md`

## 5. End-to-End Tests on Real Data (2026-07)

**Problem:** A green unit/integration suite — and even a visually clean UI — doesn't prove the feature works. Agents declare success without ever running the real thing: no full-stack run, synthetic toy inputs instead of the project's actual data, and web app changes verified by looking at the page rather than using it.

**Solution:** The suite biases toward end-to-end coverage, and every feature ends with a mandatory end-to-end pass:

- Every user requirement gets at least one end-to-end test or verified run through the real entry point (CLI invocation, HTTP request, browser workflow) with no mocked internals.
- The final run uses **real or production-like data** when available (sample files, fixture dumps, a dev database, a live dev API). Synthetic input is a fallback that must be called out in the report.
- For web apps, end-to-end means the **real browser**: open the app, click the actual buttons, type real input, and review the result the user would see — on top of the visual checks, not instead of them. The walkthrough covers the full workflow, the rendered result (correct data, state changes, redirects, persistence across reload), and reachable error flows.
- Scripted e2e suites (Playwright, Cypress, etc.) count as end-to-end tests where the project has them, but they do not replace the live walkthrough of the changed flow.
- The tdd workflow gains a final **End-to-End Pass** step; a failure there returns to the RED/GREEN loop — no patching around it, no partial success.
- `implement` runs the end-to-end pass before closing any ticket that changes user-facing behavior; `to-tickets` writes behavior-walkthrough acceptance criteria alongside the visual ones.

**Files changed:** `tdd/SKILL.md`, `tdd/visual-tests.md`, `implement/SKILL.md`, `to-tickets/SKILL.md`

## 6. Review-Stage Refactoring

**Problem:** Refactoring mid-implementation-loop churns code while behavior is still unproven, and cleanup decisions made one test at a time miss duplication that only shows up across the whole diff.

**Solution:** Refactoring is not part of the RED/GREEN loop. Get the behavior green first, then review the diff — running or requesting `code-review` for non-trivial diffs — and refactor deliberately from its Standards findings, re-running tests (with timeouts) after each step. Never refactor while RED. When `implement` or `implement-spec` owns the review phase, tdd defers that review to the caller so workers don't run redundant reviews; an unexpectedly skipped or uncollected required test fails the done gate.

**Files changed:** `tdd/SKILL.md`

## 7. Cross-Phase Change Propagation

**Problem:** Users request changes at every stage — during ticketing, during implementation, during manual testing. Agents typically patch the code in front of them, leaving the spec, tickets, and tests stale.

**Solution:** `to-tickets` and `implement` share the same rule: a user change at any stage has the same authority as an initial requirement and propagates to every artifact — spec (on the tracker), tickets (update/add/remove), tests (remove/rewrite old, write new), and implementation. Without a spec, the direct implementation issue is the record; already-landed work also updates its PR body and Evidence and reruns the affected validation.

**Files changed:** `to-tickets/SKILL.md`, `implement/SKILL.md`

## 8. Structured HTML Companions

**Problem:** Dense specs and plans are hard to review as linear Markdown — option comparisons, dependency maps, and traceability matrices lose clarity in prose.

**Solution:** Targeted HTML-companion guidance. HTML never replaces the canonical Markdown/tracker artifact; it is a review aid for cases where scanning beats prose.

- **to-spec** may create a Structured HTML Companion for option comparison cards, decision matrices, architecture sketches, requirement grouping, Approach Comparison, and Risks / Tradeoffs. Skipped for short specs.
- **to-tickets** may create an HTML Plan Companion (`docs/plans/<artifact-id>/plan.html` on a local tracker) for ticket dependency maps, file-change maps, requirement-to-ticket traceability, and plan overview dashboards.

**Files changed:** `to-spec/SKILL.md`, `to-tickets/SKILL.md`

## 9. Explicit Spec → Tickets Handoff

**Problem:** Upstream `to-spec` ends at the published spec; the next step of the cycle is implicit, so sessions stall or jump straight to code.

**Solution:** `to-spec` ends with an explicit handoff: once the spec is published and approved, break it into tracer-bullet tickets with `/to-tickets`.

**Files changed:** `to-spec/SKILL.md`

## 10. GitHub-Required Non-Interactive Setup, Model-Invocable

**Problem:** Upstream `setup-matt-pocock-skills` interviews the user section by section and shows drafts for approval. The answers are always the same for this user, so the interview is pure ceremony. It is also slash-command-only (`disable-model-invocation: true`), so no other skill can reach it.

**Solution:** The skill is model-invocable, so `setup-git-repo` can invoke it as part of repo bootstrap. It requires a configured, reachable GitHub remote before writing anything; once that prerequisite passes, setup is non-interactive — explore, apply the standing defaults, write, then report:

- **Issue tracker is always GitHub Issues**. Missing, unreachable, and non-GitHub remotes stop setup instead of falling back to local Markdown or another tracker.
- **Triage labels are always the five canonical defaults** (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`), created on the tracker when missing — and skipped entirely when the `triage` skill isn't installed.
- **Agent instructions file**: edit `CLAUDE.md` if present, else `AGENTS.md`; create `AGENTS.md` only when neither exists. Never create a second agent file.
- **Domain docs**: single-context by default; multi-context only on real monorepo signals. Since v1.3 the files are `GLOSSARY.md` / `GLOSSARY-MAP.md` (see #21).

**Files changed:** `setup-matt-pocock-skills/SKILL.md`

## 11. Close-Out User Testing Gate

**Problem:** Skills proceed to finishing as soon as automated tests pass, without the user ever trying the feature. Automated tests passing does not mean the feature works as the user expected.

**Solution:** `implement`'s close-out reviews with `/code-review`, commits with the `commit` skill, and — when the feature branch is complete — asks the user to test the feature themselves before wrapping up. Merge, PR, and cleanup decisions stay with the user.

**Files changed:** `implement/SKILL.md`

## 12. Handoff Saved to the Workspace, Model-Invocable

**Problem:** Upstream `handoff` writes the handoff document to the OS temp directory, where it is invisible to the next session and never committed, and it is slash-command-only.

**Solution:** The handoff doc is saved as `handoff-<topic>.md` in the workspace root, and the skill stays model-invocable so an agent can proactively hand off when a session needs to end.

**Files changed:** `handoff/SKILL.md`

## 13. Static UI Comparison Page

**Problem:** Upstream `prototype` builds UI variants on a single route switched by a URL param and a floating bar, served from a localhost dev server. The user sees one option at a time, the preview is unreachable from another device, and a dev server left running for review conflicts with the global rule to stop task-owned servers before handoff.

**Solution:** The UI branch mocks every option on one self-contained HTML comparison page (opens from `file://`, all options visible at once, labels matching the question) and links it before asking the user to choose. The page file stays available until the user decides. A dev server is used only when the comparison genuinely needs one; it binds to all interfaces (`--host` / `0.0.0.0`) with both localhost and Tailscale URLs, and is stopped before handoff with its port verified released unless the user explicitly asks to leave it running.

**Files changed:** `prototype/SKILL.md`, `prototype/UI.md`

**v1.2 rebase note (2026-08):** v1.2 reshaped the logic branch into a single shareable HTML file (free-play buttons + guided walkthroughs) and made prototypes primary sources captured on a `prototype/<name>` throwaway branch instead of deleted. That reshape was adopted wholesale; `LOGIC.md` is stock.

## 14. Resumable Wayfinder Grilling

**Problem:** A Wayfinder grilling ticket recorded only its final resolution. If the live interview stopped midway, settled answers and redirects remained trapped in the original chat and could not be resumed reliably from another machine or session.

**Solution:** Every response to a grilling round is persisted immediately as an append-only checkpoint comment before the agent continues. Each checkpoint preserves the questions, offered options, recommendations, user response, and per-question state; clarifications and redirects remain open rather than being converted into decisions. A resumed session rebuilds the design tree from the ticket's checkpoint history, while the issue body remains the original question.

**Files changed:** `wayfinder/SKILL.md`

## 15. Naming and Suite Wiring

- **`tdd` uses the upstream name.** The local skill was previously named `test-driven-development` for superpowers compatibility; those references are retired, so the skill was renamed to match upstream while keeping the local customizations.
- **`implement` references local skill names** (`/tdd`, `/code-review`, the `commit` skill) so its handoffs resolve in this repo's flattened skill layout.
- **`writing-for-agents` tracks the upstream rename.** v1.2 renamed `writing-great-skills` to `writing-for-agents`; the local directory, `update.py`, `README.md`, and `setup.py`'s retired list follow upstream (the skill itself is vendored unmodified).
- **Flattened layout**: upstream nests skills under `skills/engineering/` and `skills/productivity/`; this repo vendors each as an independent sibling directory under `skills/` because OpenCode discovers skills by a root-level `SKILL.md`. `update.py` maps each skill to its upstream path individually.
- **Codex metadata follows local invocation policy.** v1.2 added `agents/openai.yaml` beside every skill. For skills this repo makes model-invocable against upstream's user-invoked default (`setup-matt-pocock-skills`, `handoff`), the local yaml omits upstream's `policy.allow_implicit_invocation: false` block so Codex does not hide them from model invocation.

**Files changed:** `tdd/SKILL.md`, `implement/SKILL.md`, `update.py`, `setup.py`

## 16. Default-Branch-Aware Implementation

**Problem:** `implement` assumed every repository used `main`, so repositories and forks with another configured default branch could start feature work from the wrong base and open a PR against the wrong target.

**Solution:** Resolve the PR target repository's configured default branch from Git or hosting metadata, branch from its latest remote tip, and explicitly reuse that branch as the PR base.

**Files changed:** `implement/SKILL.md`

## 17. Non-executable specs and staged ticket publication

**Problem:** `to-spec` applied `ready-for-agent` to a broad spec issue. Automode correctly treated that label as an implementation queue entry. `to-tickets` also exposed child tickets to the queue before their native parent and dependency relationships had been verified, which allowed a polling agent to claim blocked work during publication.

**Solution:** Spec issues remain non-executable parents without a triage state. `to-tickets` creates implementation tickets without queue labels, wires and reads back the complete native graph, then applies `ready-for-agent` only after verification. A graph mismatch leaves every new ticket outside the queue.

**Files changed:** `to-spec/SKILL.md`, `to-tickets/SKILL.md`

## 18. Manual implementation records stay out of Automode

**Problem:** A direct `/implement` session created its recordkeeping issue with `ready-for-agent`. Automode correctly treated that label as an Auto-Implement queue entry, so the manual session and Automode started the same work concurrently.

**Solution:** When direct work has no existing implementation issue, `implement` creates one record with applicable category or metadata labels such as `bug` or `enhancement`, but without `ready-for-agent`. The active session owns implementation and opens a non-draft pull request that closes the record. Automode ignores the issue and discovers the pull request through Auto-Review.

**Files changed:** `implement/SKILL.md`

## 19. Direct single-ticket publication

**Problem:** A direct, self-contained request invoked with `/to-tickets` already fixes the ticket granularity and has no dependency graph to review. Asking the user to approve that one-ticket breakdown adds ceremony without resolving a decision.

**Solution:** Treat the invocation as approval when the request clearly maps to one complete ticket with no blockers, and publish it immediately. The review quiz remains for specs, plans, multi-requirement conversations, and multi-ticket breakdowns; ambiguity that prevents a complete ticket still triggers clarification.

**Files changed:** `to-tickets/SKILL.md`

## 20. Harness-Correct Skill Loading (2026-10)

**Problem:** v1.3 replaced prose like "run `/grilling`" with "Call the Skill tool with ...", because naming a skill did not reliably load it. Pi has no Skill tool, so that instruction cannot be followed there, and reading another skill's file must never reach a user-invoked skill.

**Solution:** The canonical policy is the `## Loading Skills` section of `global/AGENTS.md`. Each call site states both mechanisms in one clause: call the Skill tool when the harness has one; otherwise read the sibling `../<skill>/SKILL.md` (installed skills are sibling directories in every harness root). Call sites only target model-invoked skills. This customizes the `grill-me` and `grill-with-docs` wrappers, `triage`, `improve-codebase-architecture`, and `retro`.

**Files changed:** `grill-me/SKILL.md`, `grill-with-docs/SKILL.md`, `triage/SKILL.md`, `improve-codebase-architecture/SKILL.md`, `retro/SKILL.md`

## 21. GLOSSARY Migration (2026-10)

**Problem:** v1.3 renamed the domain glossary from `CONTEXT.md` / `CONTEXT-MAP.md` to `GLOSSARY.md` / `GLOSSARY-MAP.md`. `update.py` skips customized skills and never deletes files removed upstream, so an update alone left the customized setup writing old names and the obsolete `domain-modeling/CONTEXT-FORMAT.md` in place.

**Solution:** Every reader and writer in the repo uses the new names, and `CONTEXT-FORMAT.md` was deleted after confirming `GLOSSARY-FORMAT.md` is its renamed copy. Existing projects migrate one repository at a time: rerun `/setup-matt-pocock-skills` in that repository. Its **Legacy glossary names** rule (the single source for the procedure) `git mv`s only the domain glossary files, updates their pointers, and reports each rename; any unrelated `CONTEXT.md` stays put.

**Files changed:** `setup-matt-pocock-skills/SKILL.md`, `setup-matt-pocock-skills/domain.md`, `domain-modeling/CONTEXT-FORMAT.md` (deleted)

## 22. GitHub-Only Router

**Problem:** Upstream `ask-matt` routes per-ticket work through a local `.scratch/` tracker and advertises custom trackers, while this repo's setup is GitHub-only. Its "run `/retro`" lines also read as automatic steps.

**Solution:** Routing names GitHub Issues only, presents `/retro` as something the user chooses to run, notes that `/setup-git-repo` runs setup during bootstrap, and states that the summaries are orientation rather than a substitute for the skill definitions.

**Files changed:** `ask-matt/SKILL.md`

## 23. Scoped, Proposal-Only Retro

**Problem:** Upstream `retro` says to search "session logs on this machine" without naming where Pi, Codex, and Claude Code keep them, and does not bound what it reads or edits. A retro that rewrites its own environment can drift a repository through false-positive improvements.

**Solution:** `retro` names each harness's session directory, reads only the session the user names (or the current one), keeps raw transcripts local with secrets redacted, and changes nothing until the user approves a specific proposal. It stays user-invoked.

**Files changed:** `retro/SKILL.md`

## 24. Scoped Architecture Vocabulary

**Problem:** `codebase-design` and `improve-codebase-architecture` banned "component", "service", "API", and "boundary" everywhere, including where those are the code's actual names.

**Solution:** The deep-module vocabulary governs architectural discussion; real identifiers and glossary terms keep their names. `codebase-design` holds the rule; `improve-codebase-architecture` follows it.

**Files changed:** `codebase-design/SKILL.md`, `improve-codebase-architecture/SKILL.md`

## 25. v1.3 Execution and Writing Adaptations

- **`code-review`** reviews outstanding working-tree changes, so `implement`'s review-before-commit close-out covers the implementation it just wrote.
- **`implement-spec`** is user-invoked whole-spec orchestration. Its workers reuse the local `tdd` policy instead of running `implement`'s single-ticket branch and PR close-out, and the orchestrator owns integration, combined validation, the single final code review, and the aggregate PR. Cleanup keeps the integration branch and open PR and removes only landed ticket and fix worktrees and branches.
- **`unslop`** applies to user-facing prose, keeps exact technical terms and quotations, and treats punctuation as judgment rather than a ban.

**Files changed:** `code-review/SKILL.md`, `implement/SKILL.md`, `implement/REQUIREMENT-CHANGES.md`, `implement-spec/SKILL.md`, `to-spec/SKILL.md`, `to-tickets/SKILL.md`, `unslop/SKILL.md`

## Retired Skills

- **`resolving-merge-conflicts`** (retired 2026-10): removed upstream in v1.3 with no replacement. Its unconditional "never --abort" and "stage everything" rules did not fit every conflict; conflict resolution is ordinary task-specific Git work. `update.py` no longer tracks it and `setup.py`'s `RETIRED_SKILLS` removes installed copies.

## Retired Customizations

- **User Requirements vs Agent Design Decisions / `[USER-REQ]` tagging** (removed 2026-07): the requirement-source split was designed for the superpowers pipeline, where specs passed through several agent hands. The Pocock cycle front-loads user intent through the grilling interview and keeps the user in the loop at each stage (seam check, ticket quiz, close-out testing), so the tag machinery added ceremony without pulling its weight. Cross-phase change propagation (#7) and the ticket `Requirement:` trace (#1) carry the surviving intent.
- **Skill-level `docs/` path defaults in `to-spec`/`to-tickets`** (removed 2026-07): both skills are tracker-first per upstream design; the committed-`docs/` conventions survive only in the local tracker template (#11).
