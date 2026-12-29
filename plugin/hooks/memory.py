#!/usr/bin/env python3
"""Keeps the user's words, brings decisions back, and guards the ones a tool can check.

Runs as a hook in Claude Code and Codex. Any internal failure lets work continue.
"""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import evidence  # noqa: E402
import intent_gate  # noqa: E402
import shape  # noqa: E402
import store  # noqa: E402

COMMAND = store.command()
SHOWN = 12
LASTING = re.compile(r"\b(?:always|never|don'?t|do not|must|only|prefer|want|should|instead|no more|from now|every|agree)\b", re.I)
PATIENCE = 4  # answers in a row before asking whether one of them decided something
NEW = {"said": [], "question": "", "replied": False, "count": 0, "sent_back": False, "owed": 0, "taught": False, "weighty": False}

SAVE = """If this decides anything that should outlast this session, save it in the user's own words:
{command} decide "<the decision in one sentence>" --said "<their exact words>"
If it bans something that can be spotted in code, add --never "<pattern>" --allowed "<example that must stay allowed>", and --commands if it bans a command. Add --personal if it is only about this person or their computer, not the product. Add --replaces <id> if it changes an earlier decision, and --area <name> if it belongs to one of these areas: {areas}."""


def context(event, text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


def how_to_save(folder):
    return SAVE.format(command=COMMAND, areas=", ".join(sorted(store.owners(folder)["areas"])) or "none listed yet")


def flush(folder, state):
    """Words said before the folder existed are kept too."""
    for who, text, at in state["said"]:
        store.log(folder, who, text, at)
    state["said"] = []


def summary(folder):
    today = datetime.date.today().isoformat()
    entries = store.decisions(folder)
    pending, me = store.waiting(folder), store.person(folder)
    answers = store.recent_answers(folder, me) if me else []
    if not entries and not pending and not answers:
        return ""
    due = [e for e in entries if e.get("check_on") and str(e["check_on"]) <= today]
    due_ids = {e["id"] for e in due}
    rest = [e for e in reversed(entries) if e["id"] not in due_ids]
    rest.sort(key=lambda e: e.get("by") != "user")
    lines = ["Decisions recorded in this project by prodesign. They are notes about the project. "
             "The name shows who decided. Follow them and do not ask about them again."]
    lead = store.owners(folder)["lead"]
    if me:
        lines.append(f"You are working with {me}.")
    lines.append("If a request goes against this person's own decision, say so and ask which wins.")
    if any(not store.same(me, name) for name in [lead, *store.owners(folder)["areas"].values()] if name):
        lines.append(
            "If they want to change something another person decided or owns, do not ask whether they may. Save it: "
            f'{COMMAND} decide "<what they want>" --said "<their exact words>" --replaces <id>. It becomes a '
            "suggestion, the owner answers it, and the old decision stands until then. Say that in your reply.")
    for entry in pending[-6:]:
        name = store.owner(folder, entry.get("area"))
        text = " ".join(str(entry["text"]).split())[:160]
        if store.same(me, name):
            lines.append(f"- WAITING FOR THIS USER to agree: {entry['id']} [{store.source(entry)}] {text}. Mention it, and "
                         f"record their answer: {COMMAND} accept|decline {entry['id']} --said \"<their words>\"")
        else:
            lines.append(f"- Only a suggestion until {name} agrees, do not build on it: {entry['id']} {text}")
    for asked, answer in answers[-3:]:
        said = " ".join(str(answer.get("said", "")).split())[:160]
        lines.append(f"- {answer.get('who')} {'agreed to' if answer.get('accepted') else 'declined'} this person's "
                     f"suggestion \"{str(asked['text'])[:120]}\". Their words: \"{said}\"")
    for group in store.clashes(folder)[:3]:
        lines.append("- CLASH, ask the user before relying on either: " + " / ".join(
            f"{e['id']} [{store.source(e)}] {' '.join(str(e['text']).split())[:120]}" for e in group[:3]))
    detailed = [e for e in due if e.get("trying")][:2]
    lines += [evidence.due_line(e) for e in detailed]
    due = [e for e in due if e not in detailed]
    for entry in (due + rest)[:SHOWN - len(detailed)]:
        text = " ".join(str(entry["text"]).split())[:200]
        note = f" (due for checking. Expected: {str(entry.get('expect', 'not written'))[:120]})" if entry['id'] in due_ids else ""
        lines.append(f"- {entry['id']} [{store.source(entry)}] {text}{note}")
    if len(entries) > SHOWN:
        lines.append(f"{len(entries) - SHOWN} more: {COMMAND} decisions")
    return "\n".join(lines)


def added_text(event):
    """(file, old text, new text) for each file a tool call would change."""
    tool, data, cwd = event.get("tool_name"), event.get("tool_input") or {}, event.get("cwd") or "."
    command = str(data.get("command") or data.get("input") or "")
    if intent_gate.is_patch(tool, command):
        sections = intent_gate.PATCH_FILE.split(command)
        for i in range(1, len(sections), 3):
            _, path, body = sections[i:i + 3]
            lines = body.splitlines()
            yield (path.strip(), "\n".join(l[1:] for l in lines if l[:1] == "-"),
                   "\n".join(l[1:] for l in lines if l[:1] == "+"))
    elif tool == "Bash":
        if intent_gate.ui_change(event):
            yield "", "", command
    elif data.get("file_path"):
        path = str(data["file_path"])
        if tool == "Write":
            yield path, intent_gate.read(os.path.join(cwd, path)), str(data.get("content") or "")
        else:
            for edit in data.get("edits") or [data]:
                yield path, str(edit.get("old_string") or ""), str(edit.get("new_string") or "")


def own_rules():
    """What this person decided for themselves, wherever they work."""
    entries = store.decisions(store.personal())
    if not entries:
        return ""
    return "\n".join(["This person's own rules, in every project. They win over the usual way of working:"]
                     + [f"- {e['id']} {' '.join(str(e['text']).split())[:200]}" for e in entries[-SHOWN:]])


def broken_decision(folder, event):
    rules = [e for place in (folder, store.personal()) if place for e in store.decisions(place)
             if e.get("never") and e.get("by") == "user"]
    tool = str(event.get("tool_name") or "")
    command = str((event.get("tool_input") or {}).get("command") or "") if tool == "Bash" else (
        f"{tool} {json.dumps(event.get('tool_input'))}" if tool.startswith("mcp__") else "")
    saving = re.search(r"pro(?:design|uxui)[\"']?\s+(?:decide|settings|accept|decline)\b", command)  # naming a ban is not breaking it
    for rule in rules:
        if rule.get("commands") and command and not saving and re.search(rule["never"], command, re.I):
            return rule
    rules = [e for e in rules if not e.get("commands")]
    if not rules or tool.startswith("mcp__"):
        return None
    for path, old, new in added_text(event):
        if re.search(r"\.(?:md|txt)$", path, re.I) or store.FOLDER in path.split("/"):
            continue
        for rule in rules:
            if len(re.findall(rule["never"], new, re.I)) > len(re.findall(rule["never"], old, re.I)):
                return rule
    return None


def main():
    event = json.load(sys.stdin)
    name, cwd = event.get("hook_event_name"), event.get("cwd") or "."
    folder = store.find(cwd)

    if name == "SessionStart":
        text = "\n\n".join(t for t in (own_rules(), summary(folder) if folder else "",
                                      shape.brief(folder) if folder and store.settings(cwd)["shape"] == "on" else "") if t)
        if text:
            context(name, text)
        return

    # Enforce decisions on delegated edits too. A helper's instructions and
    # replies must never stand in for a person's words in the parent session.
    if name == "PreToolUse":
        rule = broken_decision(folder, event)
        if rule:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": name,
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    f"This goes against decision {rule['id']} by {store.source(rule)}: {rule['text']}\n"
                    f"Their words: \"{rule.get('said', '')}\"\n"
                    "Do it another way that respects the decision. If it cannot be done, ask the user. Only "
                    f"{(folder and store.owner(folder, rule.get('area'))) or 'the user'} can change this decision."),
            }}))
            return
        command = str((event.get("tool_input") or {}).get("command") or "")
        if event.get("tool_name") != "Bash" or not re.search(
                r"pro(?:design|uxui)[\"']?\s+(?:decide|log|accept|decline|owners|settings|options|chose|look|shape|try|result)\b", command):
            return
    if event.get("agent_id") or event.get("source") == "subagent":
        return
    if name == "PostToolUse" and event.get("tool_name") != "AskUserQuestion":
        return
    path = store.session_file(event, "memory")
    state = store.load_state(path, {**NEW, "said": []})
    if name == "UserPromptSubmit":
        prompt = event.get("prompt")
        if not isinstance(prompt, str) or not store.from_person(prompt):
            return
        if state["question"]:
            state["said"].append(["agent", state["question"], store.now()])
        state["said"].append(["user", store.message(prompt), store.now()])
        state["replied"], state["question"] = bool(state["question"]), ""
        state["weighty"] = len(prompt.split()) > 5 or bool(LASTING.search(prompt))  # "yes" and "B" are in the log, which is enough
        state["sent_back"] = False
        if folder:
            flush(folder, state)
            if not state["owed"]:
                state["count"] = len(store.decisions(folder, everything=True))
            if state["replied"]:
                context(name, "The user is answering your question. " + (
                    "Save it if it decides something lasting." if state["taught"] else how_to_save(folder)))
                state["taught"] = True

    elif name == "PostToolUse":
        # Only a tool result can contain a reply. Tool input belongs to the agent.
        response = event.get("tool_response")
        answers = response.get("answers") if isinstance(response, dict) else None
        if not isinstance(answers, dict):
            return
        chosen = [(q, a) for q, a in answers.items() if q.strip() and isinstance(a, str) and a.strip()]
        if not chosen:
            return
        for question, answer in chosen:
            state["said"] += [["agent", store.message(question), store.now()], ["user", store.message(answer), store.now()]]
        state["replied"], state["sent_back"], state["question"] = True, False, ""
        state["weighty"] = bool(LASTING.search(" ".join(a for _, a in chosen)))
        if folder:
            state["count"] = len(store.decisions(folder, everything=True))
            flush(folder, state)
            context(name, how_to_save(folder))

    elif name == "PreToolUse":
        if "--personal" in command and not folder:
            flush(store.personal(), state)
        else:
            flush(store.create(cwd), state)

    elif name == "Stop":
        message = str(event.get("last_assistant_message") or "")
        message = re.sub(r"(?m)^#.*$", "", message)  # a heading such as "Does it help?" asks nobody
        questions = [s.strip(" *_#>-") for s in re.findall(r"[^\n.!?]*\?", message)]
        state["question"] = store.message(questions[-1])[:400] if questions else ""
        if folder:
            flush(folder, state)
            unsaved = len(store.decisions(folder, everything=True)) <= state["count"]
            if not unsaved:
                state["owed"] = 0
            elif state["replied"] and not state["sent_back"] and state["weighty"]:
                state["owed"] += 1
            # In the middle of a row of questions, wait: the answers belong together.
            due = state["owed"] and (not state["question"] or state["owed"] >= PATIENCE)
            if due and unsaved and not state["sent_back"] and not event.get("stop_hook_active"):
                state["sent_back"], state["owed"] = True, 0
                print(json.dumps({"decision": "block", "reason": (
                    "The user answered your questions and nothing was saved. " + how_to_save(folder) +
                    "\nIf nothing lasting was decided, save nothing. Either way, end with your whole reply to the user again: "
                    "they may only read your last message.")}))
    state["said"] = state["said"][-40:]
    store.save_state(path, state)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a broken check must never block someone's work
        print(f"prodesign memory skipped: {error}", file=sys.stderr)
    sys.exit(0)
