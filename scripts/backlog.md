# Script backlog

Shared tools worth writing, ranked by how often the work was redone by hand. Counts come from the session transcripts up to 2026-12-08 (one-off Python snippets that did the job inline, and how many sessions they appeared in). Build one when a session next needs it, not as a project of its own. When one lands, move it out of this list and name it in the README of `scripts/` and in the Alexandria lookup that covers it.

Rule of thumb: if a session writes the same kind of snippet twice, it is a candidate here.

| # | Tool | Does | Redone by hand |
|---|---|---|---|
| 1 | `nifinfo` | One NIF in, a short summary out: shapes, vertex and triangle counts, bones and skin, shader and material paths, bounds. `--shape NAME` for one shape in full. | 769 snippets, 29 sessions |
| 2 | `esplook` | Find a record by EditorID, form ID or text across our plugin and the game's masters; print it as fields, not hex. Console IDs with the load-order prefix. Wraps `esp/esp.py` and `fo76utils/esmrec.py`. | 397 + 475 snippets, 34 sessions |
| 3 | `ba2find` | Search the game's archives (and loose files) for a path pattern; `--extract` into the project's `work/`. | 283 snippets, 35 sessions |
| 4 | `mo2state` | Active profile, whether our mod and plugin are on, their load order, the game running or not, what is installed versus what was last built (by hash). | 281 snippets, 24 sessions |
| 5 | `lastcrash` | The newest crash log, cut to the parts that matter: the exception, the top of the stack and the probable call stack, any of our records or files named. Plus the tail of the Papyrus log. | 194 snippets, 19 sessions; about 120 crash reports |
| 6 | `preflight` | Run by each project's build before install: checks the built plugin and models against every crash cause found so far (in `fo4-gotchas-build` and `fo4-gotchas-records`). Each new crash cause adds a check. | Sensor for the gotchas, which today are hopes |
| 7 | `contact` | Several renders into one small contact sheet (labelled), so a session looks at one picture per round. | Pictures are re-read on every later step |

Notes

- `preflight` is the only one that is not a lookup: it saves whole game rounds, so it matters most per use. Start it with the three or four crash causes seen most often and grow it.
- The lookups (1 to 5) save reasoning and context more than time: each inline snippet is re-derived, then stays in the session's context.
- Keep each tool's default output to a screen or less; add flags for more.
