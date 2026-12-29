#!/usr/bin/env python3
"""Runs prodesign's checks for one event in one process, and answers once."""
import contextlib
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

ORDER = {"SessionStart": ("memory", "parts_check"), "UserPromptSubmit": ("intent_gate", "memory", "faults_check"),
         "PreToolUse": ("intent_gate", "memory", "parts_check", "faults_check", "cards"), "PostToolUse": ("intent_gate", "memory", "faults_check"),
         "Stop": ("intent_gate", "memory", "faults_check")}


def answer(name, event):
    """What one check has to say. A broken check says nothing and never blocks work."""
    said = io.StringIO()
    before = sys.stdin
    try:
        sys.stdin = io.StringIO(event)
        with contextlib.redirect_stdout(said):
            __import__(name).main()
        return json.loads(said.getvalue()) if said.getvalue().strip() else {}
    except Exception as error:
        print(f"prodesign {name} skipped: {error}", file=sys.stderr)
        return {}
    finally:
        sys.stdin = before


# Keep well below Codex's default 2,500 approximate token context threshold.
# Apply the same budget to denials and stop feedback, which are separate fields.
MAX_BYTES = 7800


def bounded(event, text):
    raw = text.encode("utf-8")
    if len(raw) <= MAX_BYTES:
        return text
    import store
    import tempfile

    suffix = "\n… More checks omitted. Review the project decisions and run the relevant checks again."
    try:
        # One private, replaceable file per event kind and session. Do not put
        # hook output, which can include the user's own words, under version control.
        path = store.session_file(event, event["hook_event_name"] + "-details")[:-5] + ".txt"
        with tempfile.NamedTemporaryFile(dir=os.path.dirname(path), delete=False) as dest:
            dest.write(raw)
        os.replace(dest.name, path)
        suffix = f"\n… Full feedback for this event in {path}"
    except OSError:
        pass
    prefix = raw[:MAX_BYTES - len(suffix.encode("utf-8"))].decode("utf-8", "ignore")
    cut = prefix.rfind("\n")
    return (prefix[:cut] if cut > len(prefix) // 2 else prefix) + suffix


def tool_result(event):
    """Only completed, successful calls can supply evidence or a user's answer."""
    result = event.get("tool_response")
    if isinstance(result, str):
        if re.search(r"(?m)^Process exited with code [1-9][0-9]*\b", result):
            return False
        if event.get("tool_name") == "request_user_input":
            try:
                result = json.loads(result)
            except ValueError:
                return False
    if isinstance(result, dict) and (result.get("isError") or result.get("error") or
                                    result.get("exit_code") not in (None, 0, "0")):
        return False
    if event.get("tool_name") in ("AskUserQuestion", "request_user_input"):
        # Question text and suggested options are agent input, never user quotes.
        answers = result.get("answers") if isinstance(result, dict) else None
        if not isinstance(answers, dict):
            return False
        verified = {}
        for key, value in answers.items():
            if isinstance(value, dict):
                value = value.get("answers")
            if isinstance(value, list):
                value = "\n".join(x for x in value if isinstance(x, str))
            if isinstance(value, str) and value.strip():
                verified[key] = value
        if not verified:
            return False
        event.update(tool_name="AskUserQuestion", tool_input={}, tool_response={"answers": verified})
    return True


def main():
    data = json.load(sys.stdin)
    kind = data.get("hook_event_name")
    if kind not in ORDER:
        return
    codex = bool(os.environ.get("PLUGIN_ROOT"))
    if kind == "PostToolUse" and not tool_result(data):
        return
    if kind == "UserPromptSubmit" and data.get("agent_id"):
        return
    # Both clients deliver Bash and apply_patch with tool_input.command,
    # including when Codex calls them through code mode. No transcript needed.
    event = json.dumps(data)
    notes, reasons = [], []
    if codex and kind == "SessionStart":
        import store
        notes.append(f"In this Codex session run {store.command()} in place of prodesign in every example. "
                     "Use prodesign:prodesign for the design guide and prodesign:<skill> for a specific skill.")
    for name in ORDER[kind]:
        if name == "cards" and notes:
            continue
        said = answer(name, event)
        more = said.get("hookSpecificOutput", {})
        if more.get("permissionDecision") == "deny":
            more["permissionDecisionReason"] = bounded(data, more["permissionDecisionReason"])
            print(json.dumps(said, ensure_ascii=False))
            return
        if more.get("additionalContext"):
            notes.append(more["additionalContext"])
        if said.get("decision") == "block":
            reasons.append(said["reason"])
    if reasons:
        reason = bounded(data, "\n\n".join(reasons))
        print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
    elif notes:
        text = bounded(data, "\n\n".join(notes))
        print(json.dumps({"hookSpecificOutput": {"hookEventName": kind, "additionalContext": text}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"prodesign skipped: {error}", file=sys.stderr)
    sys.exit(0)
