# Work process: concept, prototype, production

**Status: draft, 2026-12-23. Not yet tried on a project; PAX is the intended first.** How a project moves from an idea to a release, and how a session knows which phase it is in and what to read. Memory and context prep are in [`memory-system.md`](memory-system.md).

The picture: a car maker sketches, builds prototypes, learns from them, then writes the production guidelines. After that, every new car comes off the line built to those guidelines.

```mermaid
flowchart TD
    C["<b>Concept</b><br/>sketch the idea"] --> P["<b>Prototype</b><br/>build, play, tweak"]
    P -->|"still learning"| P
    P -->|"drifting, or learned enough"| R["<b>Reset</b><br/>rewrite the spec<br/>and the handoff"]
    R -->|"something is unproven"| P
    R -->|"proven, and the cold read passes"| L["<b>Production</b><br/>build sheet, build, check, play"]
    L -->|"next item"| L
    L -->|"the spec does not allow it"| X{"<b>Stop the line</b><br/>owner decides"}
    X -->|"drop it, stay in spec"| L
    X -->|"try it"| P
    X -->|"small rule change"| L
    X -->|"change of direction"| R
    L -->|"release scope is done"| V["<b>Release</b><br/>tag, package, publish"]
```

## The phase line

The first line of a project's `docs/handoff.md` says where it is:

```
Phase: Prototype
```

A session reads that line first. It sets what is true, what is allowed and what to read (the tables below). If one item is in a different phase, the line says so: `Phase: Production (Pharos: Prototype)`.

**Only a rewrite moves a project to Production.** The production spec and the handoff are rewritten together, and the handoff's first line changes once the cold read passes. Until then, the project is still a prototype. That move is the reset, below.

## Phases

| Phase | What is true | Allowed | Ends when |
|---|---|---|---|
| **Concept** | Nothing yet | Sketch, compare, mock up. No build. | The owner picks something to try |
| **Prototype** | What was played | Build, break, change direction. Log what was learned. | The spec and handoff are rewritten (the reset) |
| **Production** | The production spec | Build items to the spec, tune numbers in their sheets. No redesign. | The release scope is done |

## Two documents run production

- **Production spec**, `docs/production-spec.md`, one per project: how *any* item is built. Shared rules, what "done" means, the checks, and a short **Decided against** list so dropped ideas are not reinvented. Present tense, no history. Each rule is marked **proven** (how, when) or **to prove**.
- **Build sheet**, `docs/<item>/sheet.md`, one page per item: only what is unique to it (theme, parts, signature effect, numbers, release number), and its play checklist.

Match weight to stakes: a one-item mod needs only the spec.

## Handoffs on a bigger project

One handoff is a bind point once several items are in work: every session reads all of it and every branch edits it. Split it by item (for PAX, one per set).

| File | Answers | Edited by |
|---|---|---|
| `docs/handoff.md` | What phase is the project in, and where is each item? The phase line, then one line per item with a link. | A session that starts or finishes an item, or changes its phase |
| `docs/<item>/handoff.md` | Where is this item now, and what is next? About 20 lines: phase, branch, built, played, next step, open questions. | Only the session working on that item |
| `docs/<item>/sheet.md` | What should this item be? | The owner approves changes |

- **Only active items have a handoff.** When one is done, what was learned goes to its home, a short dated entry goes at the top of `docs/handoff-log.md`, then the item's handoff is deleted and its line in the main one says done.
- **Shared rules stay out of item handoffs.** They live in the production spec, once.
- **Reserve shared numbers first.** Before work starts on an item, give it its own block (record ids, for a mod), merged by PR to the branch that work starts from, so two branches cannot take the same ones.
- **On a new big project, keep all player-facing text in one source place from the start** (owner, 2026-12-31): names, descriptions, messages, quest and terminal words in one file (or one folder holding nothing else), which the build reads. Then a text pass is one sitting in one place. PAX keeps a `text.md` in each item's folder, so its pass means opening about a dozen files, and some on-screen messages sit in scripts. PAX stays as it is: too much rework this close to release.
- **Item detail stays in the item's folder,** not in the roadmap, which is the other file every branch edits.
- A small project keeps the single handoff.

## Keywords

Optional shortcuts. The phase line already steers a session; a keyword at the start of a message, plus the project or item, says which job this is. The table also shows what each kind of job reads.

| Say | Read | Leave alone | Finish with |
|---|---|---|---|
| **sketch** `<idea>` | The idea's notes | Build code | Notes updated, open questions in one place |
| **prototype** `<item>` | Main handoff, the item's handoff and notes, matching lookups; the production spec if there is one | Other items' handoffs and notes, the log | What was built, what was played, what we learned |
| **reset** `<project>` | Everything current: every handoff, spec, notes, decisions, the build tables | Nothing | The reset steps below |
| **produce** `<item>` | Main handoff, production spec, the item's handoff and sheet, the build map | Other items, notes, roadmap, log, `historical/` | Checks passed, play checklist handed over, the item's handoff rewritten |
| **stop the line** | What is needed to explain the problem | The build | The problem, the options, a recommendation. Then wait. |
| **where are we** | Main handoff, plus the item's if one is named | The rest | Phase, item in hand, next step, open calls. A few lines. |
| **wrap up** | What changed this session | The rest | The item's handoff rewritten (the main one if there is no item), facts proposed for a home, what was not verified |

- Context prep still runs first: its "Read now" docs and `docs/decisions.md` are read in every phase.
- Already in use and unchanged: **log this**, **mine**, **curate**.
- No keyword: go by the phase line and say the phase in the first reply. If the request does not fit the phase, ask.
- "Leave alone" means do not open it for context. If it seems necessary, say why and ask.

## The reset: moving to Production

A reset is a rewrite of the spec and the handoff, not another layer. No building while it runs. A note that says "this section wins" means the reset is not finished.

| Who | Does |
|---|---|
| **Owner** | Says what changed, approves what is retired, approves the spec |
| **Opus** | Finds the conflicts, rewrites the spec and handoff, retires the old documents |
| **A fresh Sonnet session** | The cold read. The documents have to be clear to a reader who was not there; the writer would fill its own gaps. |

1. **Align.** The owner says what we learned and what changes. The session lists every place the documents and code disagree with it.
2. **Rewrite.** The production spec, the build sheets and the handoff are written fresh. Nothing in them says "supersedes".
3. **Retire.** Show the owner the list of what would move and wait for a yes. Then superseded notes and decision lines move to Alexandria `historical/<project>/`. `decisions.md` keeps only what still holds.
4. **List the gaps.** Where the code does not match the spec yet, it becomes a numbered work item, so old code is not read as intent.
5. **Cold read.** A new Sonnet session gets **produce** `<item>` and says what it would build, without building. If a retired idea comes back, find the document it came from and return to step 3. When it passes, the handoff's first line becomes `Phase: Production`.

Small tuning in production edits the sheet directly.

**A small change to one shared rule** does not need a reset: edit the rule in the production spec, list the finished items it affects and what happens to each (updated, or left alone on purpose), and get the owner's yes. A change of direction, or one that makes several rules or documents wrong, is a full reset.

## Session habits

From a look back over the saved sessions, 2026-12-23.

- **End at the first compaction.** Finish the piece in hand, then **wrap up** and start a fresh session.
- **Two misses, then change the method.** After two failed tries at the same thing, stop nudging. Offer a simpler design, ask for a marked-up picture, or suggest dropping it.
- **A test card with every install.** One short block: what to tick, whether to re-craft the piece, the one thing that changed, what the owner should see.
- **Agree on directions once.** Say "toward the helmet / hand / center line" plus an amount in units. The owner's dots and arrows on a picture beat words.

## Which model

Opus builds, Sonnet does routine sessions. Measured from the saved sessions on 2026-12-25 (Sonnet 5.5 from 2026-12-09, Opus 5.6 from 2026-12-23):

| Per merged PR with code in it | Sonnet (40 PRs) | Opus (18 PRs) |
|---|---|---|
| Owner's messages | 37 | 11 |
| Tokens | 21M | 8M |
| Cost at API list prices | $5.02 | $4.74 |

About the same cost, with a third of the back-and-forth. Opus costs about 3x more per active hour, so it may reach plan limits sooner. This is early evidence: two and a half days of Opus, starting from a fresh balance plan, with some layouts not yet played. **Recheck around 2027-01-08**, counting any rework on those layouts.

| Sonnet, in its own session | Opus |
|---|---|
| Lookups, docs and text edits | Building, tuning and installing |
| Names, descriptions, page copy | Model merges, skins, placement |
| Cold reads | Balance, resets and spec rewrites |
| Branch and PR cleanup | New mechanisms nobody has proven |

Do not switch models mid-session for a small job like a merge: the new model has to reload the whole context. Finish it where you are.

**First pass on a merge or a skin,** before building:

1. Find two or three real objects in the game files with the look, show them, and sample their colors.
2. Map what each part and each grey of the texture controls, and say what stays untouched. For a merge, confirm the center line and the joins.
3. Say whether a palette can do it or it needs its own texture. A palette turns each grey into one color, so a two-color look (verdigris over bronze) only works if the greys already fall in the right places.
4. Render options with the real texture on, not flat color. The owner picks one, then it is built.

## Snags

In any phase: stop and ask. In production this includes anything the spec does not cover. Do not fill the gap with a guess or with an old document.

## What catches drift

| Drift | Caught by |
|---|---|
| A retired idea comes back | The cold read, at each reset. Between resets, nothing mechanical. |
| An item breaks a shared rule | The project's build checks, once they exist. Any rule broken twice becomes a check. |
| Two branches take the same ids | The block reserved and merged first; a build check for duplicates, once it exists |
| A rule goes in unproven | Its **to prove** mark; production waits for it |
| The phase line is missing or out of date | The first reply names the phase; the owner notices. Easy to script later. |
| The wrong phase, or too much reading | The first reply names the phase and what was read; the owner notices |
