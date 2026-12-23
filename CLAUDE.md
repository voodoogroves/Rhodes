# Rhodes: instructions for assistants

Start cold. Read `docs/decisions.md` and `refs/` before acting.

- **Context prep:** the first time a project is named or touched, before acting on it, run `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/<project>`. Read each "Read now" doc whole, then the project README and what it points to; read a lookup whole only when the task matches it. Report in two lines. Spec: `docs/memory-system.md`.
- **Phase:** the first line of a project's `docs/handoff.md` is its phase (`Phase: Concept`, `Prototype` or `Production`). Read it first, then follow `docs/work-process.md` for what that phase allows and reads, and name the phase in the first reply. Optional shortcuts at the start of a message: **sketch**, **prototype**, **reset**, **produce**, **stop the line**, **where are we**, **wrap up**.
- New knowledge: propose where it belongs (Alexandria memory, the project repo, or `docs/decisions.md`) and wait for approval.
- On "mine" or "curate" (memory maintenance), follow section 7 of `docs/memory-system.md`.
- **Where work goes:** Rhodes holds cross-project material (decisions, refs, shared scripts, the memory system) and brainstorming for ideas that have no repo yet. Once a project has a repo, all its work (spec, `docs/handoff.md`, build scripts, tests) goes in that repo, not in Rhodes. Sessions start in `~/Repos`, so name the project and work in its repo. Renders, proofs and throwaway scripts go in the repo's git-ignored `work/` folder (`work/renders/<topic>/`), never `~/Downloads`. Decision: `docs/decisions.md`, 2026-12-04.
- **Handoff and log:** each project keeps `docs/handoff.md` as current state only (what is built, installed and played, the branch, the next steps; under about 60 lines) and `docs/handoff-log.md` as history, newest first. A project with several items in work splits it: a short main handoff and one per active item, `docs/<item>/handoff.md` (`docs/work-process.md`, "Handoffs on a bigger project"); a session edits only its own item's. When rewriting the handoff, move what is no longer current to the top of the log, dated; never just delete it. Code that sessions dig through gets a map (`build/MAP.md`: which script makes what, where things are). Decision: `docs/decisions.md`, 2026-12-08.
- Never commit to `main`. Work on the repo's working branch (`dev` in Rhodes, typed branches in project repos), open a PR, merge by PR.
- Durable choices go in one line (only when the owner says "log this" or a real decision lands): `docs/decisions.md` here if it is a workspace-wide rule, the project's own `docs/decisions.md` if one project needs it.
- Ground rules are still being defined; do not invent more.
- `refs/working-with-chris.md` is a strong prior on working style, not a rulebook.
