# Work process: concept, prototype, production

**Status: draft, 2026-12-23. Not yet tried on a project; PAX is the intended first.** How a project moves from an idea to a release, and the words that tell a session which phase it is in and what to read. Memory and context prep are in [`memory-system.md`](memory-system.md).

The picture: a car maker sketches, builds prototypes, learns from them, then writes the production guidelines. After that, every new car comes off the line built to those guidelines.

```mermaid
flowchart TD
    C["<b>Concept</b><br/>sketch the idea"] --> P["<b>Prototype</b><br/>build, play, tweak"]
    P -->|"still learning"| P
    P -->|"drifting, or learned enough"| R["<b>Reset</b><br/>align, then rewrite the spec"]
    R -->|"something is unproven"| P
    R -->|"proven, and the cold read passes"| L["<b>Production</b><br/>build sheet, build, check, play"]
    L -->|"next item"| L
    L -->|"the spec does not allow it"| X{"<b>Stop the line</b><br/>owner decides"}
    X -->|"drop it, stay in spec"| L
    X -->|"try it"| P
    X -->|"change the spec"| R
    L -->|"release scope is done"| V["<b>Release</b><br/>tag, package, publish"]
```

## Phases

| Phase | What is true | Allowed | Ends when |
|---|---|---|---|
| **Concept** | Nothing yet | Sketch, compare, mock up. No build. | The owner picks something to try |
| **Prototype** | What was played | Build, break, change direction. Log what was learned. | The owner calls a reset |
| **Reset** | The owner's new alignment | Talk, then rewrite documents. No build. | The spec is written and passes the cold read |
| **Production** | The production spec | Build items to the spec, tune numbers in their sheets. No redesign. | The release scope is done |

A project can be in production while one new idea is a prototype. The handoff carries the project's phase on its first line, and names any item in a different one.

## Two documents run production

- **Production spec**, `docs/production-spec.md`, one per project: how *any* item is built. Shared rules, what "done" means, the checks, and a short **Decided against** list so dropped ideas are not reinvented. Present tense, no history. Each rule is marked **proven** (how, when) or **to prove**.
- **Build sheet**, `docs/<item>/sheet.md`, one page per item: only what is unique to it (theme, parts, signature effect, numbers, release number), and its play checklist.

Match weight to stakes: a one-item mod needs only the spec.

## Keywords

Start a message with one, plus the project or item. It sets the phase, the reading and the finish.

| Say | Read | Leave alone | Finish with |
|---|---|---|---|
| **sketch** `<idea>` | The idea's notes | Build code | Notes updated, open questions in one place |
| **prototype** `<item>` | Handoff, the item's notes, matching lookups; the production spec if there is one | Other items' notes, the log | What was built, what was played, what we learned |
| **reset** `<project>` | Everything current: handoff, spec, notes, decisions, the build tables | Nothing | The reset steps below |
| **produce** `<item>` | Handoff, production spec, that item's sheet, the build map | Notes, roadmap, log, `historical/` | Checks passed, play checklist handed over, handoff rewritten |
| **stop the line** | What is needed to explain the problem | The build | The problem, the options, a recommendation. Then wait. |
| **where are we** | Handoff only | The rest | Phase, item in hand, next step, open calls. A few lines. |
| **wrap up** | What changed this session | The rest | Handoff rewritten, facts proposed for a home, what was not verified |

- Context prep still runs first: its "Read now" docs and `docs/decisions.md` are read in every phase.
- Already in use and unchanged: **log this**, **mine**, **curate**.
- No keyword: take the phase from the handoff and say it in the first reply. If the request does not fit the phase, ask.
- "Leave alone" means do not open it for context. If it seems necessary, say why and ask.

## The reset

A reset is a rewrite, not another layer. A note that says "this section wins" means the reset is not finished.

1. **Align.** The owner says what we learned and what changes. The session lists every place the documents and code disagree with it.
2. **Rewrite.** Production spec and build sheets are written fresh. Nothing in them says "supersedes".
3. **Retire.** Superseded notes and decision lines move to Alexandria `historical/<project>/`. `decisions.md` keeps only what still holds.
4. **List the gaps.** Where the code does not match the spec yet, it becomes a numbered work item, so old code is not read as intent.
5. **Cold read.** A new session gets **produce** `<item>` and says what it would build, without building. If a retired idea comes back, find the document it came from and return to step 3.

Small tuning in production edits the sheet directly. A change to a shared rule is a reset, however small, and it says what happens to finished items: updated, or left alone on purpose.

## Snags

In any phase: stop and ask. In production this includes anything the spec does not cover. Do not fill the gap with a guess or with an old document.

## What catches drift

| Drift | Caught by |
|---|---|
| A retired idea comes back | The cold read, at each reset. Between resets, nothing mechanical. |
| An item breaks a shared rule | The project's build checks, once they exist. Any rule broken twice becomes a check. |
| A rule goes in unproven | Its **to prove** mark; production waits for it |
| The wrong phase, or too much reading | The first reply names the phase and what was read; the owner notices |
