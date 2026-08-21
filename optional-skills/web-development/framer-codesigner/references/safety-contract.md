# Safety contract

This is the full, non-negotiable version of the rules `SKILL.md` states inline. Every rule
here exists because the `browser` toolset has full DOM/interaction access to whatever page
is open — there is no scoped Framer API to restrict calls to, and no filesystem checkpoint
(unlike `hermes_cli/checkpoints.py`) that covers Framer's hosted state. Safety is procedural,
enforced by following this contract, not by a runtime sandbox.

## Non-negotiable rules

1. **Additive only.** Every action this skill takes must be expressible as "add one new
   node." If a request requires moving, resizing, deleting, retheming, or reparenting
   anything that already exists, it is out of scope — say so and stop, don't attempt a
   creative workaround.
2. **Protected means untouchable, full stop.** Anything on the memory file's
   `protected_components` list, and anything matching the seed heuristics in
   `haze-shopiframe-heuristics.md` that the user hasn't yet explicitly cleared, must never be
   selected, clicked into, dragged, or have its properties panel opened — not even to look.
   Accidental selection is not accidental modification, but the margin for error on a bespoke
   canvas UI is too thin to risk it.
3. **One clarify gate, before the first write, every time.** No write action (anything that
   changes the project) happens until the user has explicitly confirmed the exact plan via
   the `clarify` tool. "The user asked for a testimonials section" is not itself
   confirmation — the specific plan (exact page, exact insertion point, exact content) must
   be confirmed.
4. **Never publish.** This skill never clicks Publish, Deploy, or any equivalent action,
   under any configuration. There is no flag that turns this on. Publishing is entirely the
   user's manual action, outside Hermes, whenever they've reviewed the change themselves.
5. **Stop on any surprise.** After executing, the post-change verification (step 9 of the
   procedure) must show exactly one new node and zero other differences. If anything else
   changed — a moved layer, an altered style, a missing element, anything unexpected — stop
   immediately, do not attempt to fix it, and surface it to the user via `clarify` with a
   plain description of what looks different. There is no rollback available to this skill;
   the user needs to know immediately so they can use Framer's own history/undo if needed.
6. **A changed plan needs a new confirmation.** If, once actually on the canvas, the real
   insertion point or structure turns out different from what was confirmed in step 6 of the
   procedure (e.g. the "Hero" section isn't where the Layers panel suggested), stop and run
   `clarify` again with the corrected plan. Never silently adapt and proceed on an
   already-approved plan that turned out to describe something else.

## What the `clarify` confirmation must contain

Before the first write, the confirmation question must state, explicitly:

- **Target page** — which page in the Framer project this affects.
- **Exact insertion point** — named relative to two existing, already-mapped neighboring
  sections (e.g. "between the Hero section and the Featured Products section"), never a
  vague location like "near the top."
- **What's being added** — a plain description of the new section's content and, if
  duplicating an existing section as a style base, which one.
- **An explicit "nothing else changes" statement** — naming the sections immediately
  adjacent to the insertion point and confirming they will not be touched.
- **What's being avoided** — the protected items relevant to this change, so the user can
  catch a mistake in the plan before anything happens.

## Abort conditions

Stop and use `clarify` to ask the user how to proceed (never guess) if:

- The target section named in the request can't be confidently located in the mapped
  structure.
- Any part of the planned insertion point overlaps a protected component.
- `browser_snapshot` and `browser_vision` disagree about the structure in a way that can't be
  resolved by re-checking.
- The post-change verification (procedure step 9) finds any difference beyond the single new
  node.
