---
name: framer-codesigner
description: Add new sections to a Framer site without breaking anything.
version: 0.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [framer, shopiframe, shopify, web-design, no-code, browser-automation, website-editing, ecommerce]
    category: web-development
    requires_toolsets: [browser, clarify]
    config:
      - key: framer-codesigner.project_url
        description: URL of the user's Framer project editor (framer.com/projects/<id>)
        default: ""
        prompt: Framer project editor URL
---

# Framer Co-Designer

A cautious, additive-only co-pilot for extending a Framer website. It exists to let a
non-expert user say something like "add a testimonials section under the hero on the
homepage" and have Hermes carry that out through the real Framer editor (via the `browser`
toolset — there is no Framer API), while treating everything that already exists on the site
as off-limits unless the user explicitly says otherwise.

This is not a general Framer editing tool. It does exactly one kind of thing well: add a new,
self-contained section to an existing page.

## When to use this skill

- "Add a [testimonials / FAQ / newsletter signup / about / etc.] section to my Framer site"
- "Add a section under the [hero / header / footer] on [page]"
- Any request to extend an existing Framer page with new, additional content, where nothing
  that's already there needs to change

## When NOT to use this skill

Load this skill only for additive requests. For anything else, say plainly that it's out of
scope for this skill and explain why, rather than attempting it:

- Redesigns, restyles, or "make it look more X" requests
- Deleting, hiding, reordering, resizing, or moving any existing section or layer
- Editing anything Shopiframe-managed (cart, checkout, product bindings, pricing) — see
  `references/haze-shopiframe-heuristics.md`
- Editing Framer CMS collections/data, code overrides, or site-wide settings
- Publishing the site — this skill never does that, see the Safety Contract below

## Prerequisites

- **`framer-codesigner.project_url`** must be set to the user's Framer project editor URL.
  If unset, ask for it once via `clarify`, then tell the user they can persist it with:
  `hermes config set skills.config.framer-codesigner.project_url <url>`
- The user must already be logged into Framer in whatever browser session the `browser`
  toolset drives. This skill never handles Framer credentials or attempts to log in.

## Safety contract (non-negotiable)

The full version lives in `references/safety-contract.md` — read it before the first write
action of a session. The headline rules:

1. **Additive only.** If a request can't be expressed as "add one new node," it's out of
   scope. Never move, resize, delete, or retheme anything that already exists.
2. **Protected means untouchable.** Anything the user has confirmed as protected (or that
   matches the seed heuristics and hasn't been cleared yet) is never selected, clicked into,
   or opened — not even to inspect it.
3. **One blocking confirmation before any write, every time.** Use the `clarify` tool to
   present the exact plan (target page, exact insertion point relative to two named existing
   sections, what's being added, an explicit "nothing else changes" statement) and wait for
   explicit approval. No write happens on an inferred "probably fine."
4. **Never publish.** This skill has no path to clicking Publish/Deploy, under any
   configuration. Publishing stays entirely the user's manual action, done by them, whenever
   they've reviewed the change themselves in Framer.
5. **Stop on any surprise.** If post-change verification finds anything different beyond the
   single new node, stop immediately, do not attempt a fix, and tell the user via `clarify`.
   There is no rollback available to this skill (unlike local-file checkpoints) — the user
   needs to know right away so they can use Framer's own undo/history if needed.

## Procedure

1. **Resolve project context.** Read `framer-codesigner.project_url` (ask via `clarify` and
   explain persistence if unset). Run `scripts/memory_store.py show`; if no memory file
   exists yet, run `scripts/memory_store.py init --project-url <url>`.
2. **Map existing structure.** `browser_navigate` to the project editor. `browser_snapshot`
   the Layers panel; `browser_vision` the canvas for the target page. Cross-reference every
   discovered layer against the memory file's `protected_components` and the seed heuristics
   in `references/haze-shopiframe-heuristics.md`.
3. **Full protected-list review — every session, no shortcuts.** Walk the user through the
   detected top-level sections/components via `clarify`, asking which are Shopiframe-managed
   or otherwise must never be touched, beyond what the heuristics already flag. Record
   confirmations with `scripts/memory_store.py add-protected --name "..." --reason "..."`.
   This always runs in full, regardless of what a prior session already confirmed — the user
   has chosen thoroughness over speed here.
4. **Identify the safe insertion point.** From the user's request, locate the named anchor
   section in the mapped structure and pick an insertion point that only requires adding a
   new sibling node. If text alone doesn't confidently identify the anchor, confirm visually
   with `browser_vision` before proceeding.
5. **Draft the concrete plan.** Exact page; exact insertion point named relative to two
   adjacent existing sections; what's being added (ask the user for copy/content via
   `clarify` if they haven't given it); which protected items are explicitly untouched.
6. **Clarify gate — blocking, mandatory.** Present the full plan from step 5 via `clarify`.
   Do not proceed without explicit confirmation.
7. **Pre-change capture.** `browser_vision` a before-screenshot of the target page (editor
   canvas and live preview where feasible). `browser_snapshot` a before-structure dump. Save
   screenshots somewhere durable (e.g. the scratchpad) and note the paths.
8. **Execute additively.** Insert the new section using `references/insertion-technique.md`.
   Touch nothing else during this step — no other layer is selected, dragged, or edited.
9. **Post-change verification.** `browser_vision` an after-screenshot, `browser_snapshot` an
   after-structure dump. Confirm exactly one new node exists and every previously-mapped
   layer — especially anything protected — is unchanged in name, position, and content. If
   anything else differs, stop and surface it via `clarify` per the Safety Contract; do not
   attempt to fix it yourself.
10. **Record and report.** `scripts/memory_store.py record-change --summary "..." \
    --before-screenshot <path> --after-screenshot <path>`. Tell the user in plain language
    exactly what was added and confirm nothing else changed.
11. **Never publish.** The workflow ends after step 10, always. If the user wants the change
    live, they publish it themselves in Framer, on their own time.

## Per-project memory

`scripts/memory_store.py` persists what this skill has learned about the user's project to
`${HERMES_HOME:-~/.hermes}/framer_codesigner/state.json`: layer-naming conventions, the
append-only protected-components list (with reasons), learned brand tokens, and a history of
completed, verified additions. Every session's mapping step (2-3 above) reads this first, so
returning sessions start from a warm map instead of zero context — this is what makes the
skill faster and more informed over time without ever skipping the safety review itself.

There is deliberately no automated way to remove an entry from `protected_components`, and no
automated structural diff tool — see the module docstring in `scripts/memory_store.py` for
why (Framer's accessibility-tree refs are session-scoped, so a script-based diff would create
false confidence; before/after comparison stays a judgment the agent makes itself each time).

## Pitfalls

Framer's editor canvas is a bespoke, custom-rendered UI, not a normal web page.
`browser_snapshot`'s accessibility tree is likely reliable on the Layers panel (a standard
list widget) and on the published/preview page, but may have low fidelity on the canvas
itself. Treat `browser_vision` as the primary source of truth for the canvas until proven
otherwise. **This has not been verified against a real Framer editor** — the first real
session is also the first real test of this assumption. If canvas snapshot refs turn out to
work reliably, update `references/insertion-technique.md` accordingly; don't assume they will
going in.
