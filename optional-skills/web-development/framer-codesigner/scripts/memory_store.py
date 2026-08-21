#!/usr/bin/env python3
"""
Framer Co-Designer memory store.

Persists what the framer-codesigner skill has learned about the user's single
Framer project between sessions: layer-naming conventions, the append-only
protected-components list, learned brand tokens, and a history of completed,
verified additions.

This script only *persists* records; it never judges whether a change was
safe. That judgment (comparing before/after structure and screenshots) stays
with the agent, because Framer's accessibility-tree ref IDs are session-scoped
and not stable across navigations -- a script-based diff here would create
false confidence rather than real safety.

Invoked via Hermes' terminal tool, e.g.:
    python3 memory_store.py show
    python3 memory_store.py add-protected --name "Shopiframe Cart Drawer" --reason "commerce element"
    python3 memory_store.py record-change --summary "Added testimonials section under Hero on Home" \
        --before-screenshot /path/before.png --after-screenshot /path/after.png
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATE_VERSION = 1

SCHEMA_TEMPLATE: dict[str, Any] = {
    "version": STATE_VERSION,
    "project_url": "",
    "layer_naming_conventions": [],
    "protected_components": [],
    "brand_tokens": {},
    "history": [],
}


class FramerMemoryError(Exception):
    """Domain-specific failure surfaced to the skill/user."""


def _hermes_home() -> Path:
    return Path(os.environ.get("HERMES_HOME", "~/.hermes")).expanduser()


def _state_path() -> Path:
    return _hermes_home() / "framer_codesigner" / "state.json"


def _load_state(path: Path | None = None) -> dict[str, Any]:
    state_file = path or _state_path()
    if not state_file.exists():
        return dict(SCHEMA_TEMPLATE)
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            merged = dict(SCHEMA_TEMPLATE)
            merged.update(data)
            return merged
    except Exception:
        pass
    return dict(SCHEMA_TEMPLATE)


def _save_state(state: dict[str, Any], path: Path | None = None) -> Path:
    state_file = path or _state_path()
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return state_file


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _cmd_init(args: argparse.Namespace) -> dict[str, Any]:
    path = _state_path()
    if path.exists() and not args.force:
        state = _load_state(path)
        return {"success": True, "created": False, "state_path": str(path), "state": state}
    state = dict(SCHEMA_TEMPLATE)
    if args.project_url:
        state["project_url"] = args.project_url
    _save_state(state, path)
    return {"success": True, "created": True, "state_path": str(path), "state": state}


def _cmd_show(_args: argparse.Namespace) -> dict[str, Any]:
    path = _state_path()
    state = _load_state(path)
    return {"success": True, "state_path": str(path), "exists": path.exists(), "state": state}


def _cmd_add_protected(args: argparse.Namespace) -> dict[str, Any]:
    if not args.name.strip():
        raise FramerMemoryError("--name is required and cannot be blank")
    if not args.reason.strip():
        raise FramerMemoryError("--reason is required and cannot be blank")
    state = _load_state()
    entries: list[dict[str, Any]] = state.setdefault("protected_components", [])
    if any(e.get("name") == args.name for e in entries):
        return {"success": True, "added": False, "reason": "already present", "state": state}
    entries.append({"name": args.name, "reason": args.reason, "added_at": _now_iso()})
    path = _save_state(state)
    return {"success": True, "added": True, "state_path": str(path), "state": state}


def _cmd_record_change(args: argparse.Namespace) -> dict[str, Any]:
    if not args.summary.strip():
        raise FramerMemoryError("--summary is required and cannot be blank")
    state = _load_state()
    history: list[dict[str, Any]] = state.setdefault("history", [])
    history.append(
        {
            "summary": args.summary,
            "before_screenshot": args.before_screenshot or "",
            "after_screenshot": args.after_screenshot or "",
            "recorded_at": _now_iso(),
        }
    )
    path = _save_state(state)
    return {"success": True, "state_path": str(path), "history_entries": len(history)}


def _cmd_set_token(args: argparse.Namespace) -> dict[str, Any]:
    if not args.key.strip():
        raise FramerMemoryError("--key is required and cannot be blank")
    state = _load_state()
    tokens: dict[str, Any] = state.setdefault("brand_tokens", {})
    tokens[args.key] = args.value
    path = _save_state(state)
    return {"success": True, "state_path": str(path), "brand_tokens": tokens}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hermes framer-codesigner memory helper")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create the memory file if it does not already exist")
    p_init.add_argument("--project-url", default="", help="Framer project editor URL to record")
    p_init.add_argument("--force", action="store_true", help="Overwrite an existing memory file")
    p_init.set_defaults(func=_cmd_init)

    p_show = sub.add_parser("show", help="Print the current memory state as JSON")
    p_show.set_defaults(func=_cmd_show)

    p_add = sub.add_parser("add-protected", help="Append a protected component (never removed by this tool)")
    p_add.add_argument("--name", required=True, help="Layer/component name as it appears in Framer")
    p_add.add_argument("--reason", required=True, help="Why this is protected (e.g. 'Shopiframe cart element')")
    p_add.set_defaults(func=_cmd_add_protected)

    p_record = sub.add_parser("record-change", help="Append a verified, completed change to history")
    p_record.add_argument("--summary", required=True, help="Plain-language description of what was added")
    p_record.add_argument("--before-screenshot", default="", help="Path to the before screenshot")
    p_record.add_argument("--after-screenshot", default="", help="Path to the after screenshot")
    p_record.set_defaults(func=_cmd_record_change)

    p_token = sub.add_parser("set-token", help="Record a learned brand token, e.g. brand.color.primary")
    p_token.add_argument("--key", required=True, help="Dotted token key, e.g. brand.color.primary")
    p_token.add_argument("--value", required=True, help="Token value, e.g. #2E6F5C")
    p_token.set_defaults(func=_cmd_set_token)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except FramerMemoryError as exc:
        print(json.dumps({"success": False, "error": str(exc)}, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
