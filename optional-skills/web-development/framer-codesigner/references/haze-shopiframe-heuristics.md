# Haze / Shopiframe seed heuristics

**These are starting guesses, not documented facts.** Neither the Haze Framer template nor
the Shopiframe plugin is integrated into this repo — nothing here has been verified against
their actual internals, naming conventions, or structure. Treat every pattern below as a
prompt to look closer during the mapping step, never as a reason to skip asking the user
about a specific layer. The real, authoritative protected list for a given project is
whatever the user confirms during the procedure's first-run walkthrough (procedure step 3),
which runs in full every session — this file only exists to make that walkthrough faster by
pre-flagging likely candidates, not to replace it.

## Naming patterns worth flagging for review

When mapping a page's layer tree, treat a layer as a candidate for the protected list (to
raise with the user, not to silently trust or silently ignore) if its name or the names of
its ancestors contain, case-insensitively:

- **Commerce / Shopiframe-adjacent**: "shopiframe", "cart", "checkout", "buy", "add to cart",
  "product grid", "product card", "collection", "price", "variant", "quantity", "inventory"
- **Global/site-wide symbols** (likely reused across every page — touching one instance risks
  touching all of them): "nav", "navbar", "header", "footer", "menu"
- **Template-branded components**: anything with "Haze" in the name, or components that look
  like they came from a component library (a "Master Component" / symbol instance rather than
  a plain Frame or Stack) — Framer's component-instance layers are usually distinguishable
  from plain layout frames in the Layers panel; if unsure whether something is a reusable
  component instance, ask the user rather than guessing from the name alone.

## Structural signals, not just names

- A layer bound to CMS/collection data (Framer's CMS feature) is a stronger signal than a
  name match — content-bound layers imply the section is templated and reused, so a manual
  edit in one place may not behave the way it looks like it will.
- A layer with an attached interaction/variant (hover states, click actions) is worth extra
  caution — Shopiframe's cart/checkout UI is very likely to have interactive states that a
  visual inspection alone won't fully reveal.

## What this file explicitly does not know

- The real name Haze gives its hero section, its footer, or any other specific component.
- Which exact layers Shopiframe injects or manages in this user's specific project.
- Whether the user's project has been customized away from Haze's defaults.

All of the above get filled in for real, per-project, in the memory file
(`brand_tokens`, `layer_naming_conventions`, `protected_components`) as the skill actually
inspects the live project across sessions — this file is deliberately generic and should stay
that way.
