# Insertion technique

Generic guidance for adding a new section safely in a Framer-like block/stack visual editor.
**This is a first draft, not a verified procedure** — no prototype run against a real Framer
editor was part of building this skill. Treat every step below as the working assumption
going into the first real session, and update this file once real behavior is confirmed
(what actually works, what `browser_snapshot` actually returns on the canvas, which
interactions actually need `browser_vision` instead).

## Preferred approach: native insert, not copy-paste

Prefer Framer's own "Add"/insert affordance (an insert panel, a "+" control, or an
Add-Component flow) over copy-pasting an existing section. Copy-paste risks accidentally
selecting, dragging, or modifying the original while trying to duplicate it — a native
"insert new" action never touches an existing node at all.

## If duplicating an existing section as a style-matching base

Sometimes the fastest way to match the site's existing look (spacing, typography, color
tokens) is to duplicate a similar section and edit the copy's content. If doing this:

1. Duplicate the section using the editor's duplicate action (not manual copy/paste of raw
   elements).
2. **Before touching anything else**, re-run `browser_snapshot` and/or `browser_vision` to
   confirm two things: the duplicate is a distinct, independent layer (not still linked to or
   overlapping the original), and the original section is unchanged and still exactly where
   it was.
3. Only then begin editing the duplicate's content (text, images). Never edit the original's
   properties panel while a duplicate exists nearby — canvas selection in visual editors is
   an easy place for an agent to click the wrong node.

## Things to never do on the canvas

- Never use "select all" or any broad/global keyboard shortcut — a canvas selection that
  wasn't scoped to exactly the new node risks acting on unrelated layers.
- Never drag anything. Dragging in a visual canvas editor is imprecise even for a human;
  for an automated agent working from accessibility-tree refs or screenshots, a drag is one
  of the highest-risk single actions available, since a small miscalculation moves an
  existing layer instead of the intended one. Prefer explicit "insert here" / "move to
  position" controls in a properties panel over freehand dragging, if the editor offers them.
- Never rely on keyboard-only navigation to move between unrelated layers (e.g. Tab/Arrow
  keys stepping through the Layers panel) without confirming, via snapshot, exactly which
  layer is now selected before acting on it.

## Reading the canvas vs. the Layers panel vs. the live preview

Framer's editor canvas is a bespoke, custom-rendered UI — not a normal web page — so
`browser_snapshot`'s accessibility tree may have low fidelity there (custom nodes can lack
meaningful ARIA roles or labels). Two other surfaces are much more likely to behave like
ordinary web content and give reliable `browser_snapshot` results:

- **The Layers panel** — typically a standard list/tree widget.
- **The published or preview page itself** — a real rendered web page.

Working assumption for the first real session: use `browser_snapshot` on the Layers panel and
the live preview, and `browser_vision` (screenshots) as the primary source of truth for the
canvas itself. If canvas snapshot refs (`@e1`, `@e2`, ...) turn out to work reliably once
actually tried, that's a welcome update to make here — but don't assume it going in.
