# Write the flow file

**Use it when** a project has no `.prodesign/flows.json` yet, or `prodesign flows check` asks for something.

**Not when** a change touches no way in, no end and no handoff.

## Copy this and replace it

```json
{
  "journeys": {
    "arrive": {"goal": "someone borrows a first tool", "flows": ["find-tool", "sign-in"]},
    "borrow": {"goal": "tools go out and come back", "flows": ["find-tool", "sign-in"]}
  },
  "flows": {
    "find-tool": {
      "goal": "a tool is reserved for certain days",
      "starts": {"app icon": "list", "alert: free again": "tool"},
      "steps": {
        "list": {"screen": "Tools", "go": {"choose": "tool", "leave": "@exit"}},
        "tool": {
          "screen": "Tool", "file": "lib/tool.dart:40", "keeps": "the chosen days",
          "receives": ["tool", "days"],
          "go": {
            "reserve": "reserved",
            "reserve without account": {"to": "sign-in", "when": "signed out", "carries": ["tool", "days"], "back to": "tool"},
            "taken meanwhile": "tool",
            "back": "list"
          }
        },
        "reserved": {"result": "the tool is yours for these days"}
      }
    },
    "sign-in": {
      "goal": "the person is known, and back where they were",
      "starts": {"needed for something": "form"},
      "steps": {
        "form": {"screen": "Sign in", "receives": ["tool", "days"], "go": {"done": "known", "not now": "@caller", "no code arrives": "?"}},
        "known": {"result": "signed in", "go": {"go on": "@caller"}}
      }
    }
  }
}
```

## What the words mean

| Word | Means |
|---|---|
| `starts` | each way in, and the step it leads to |
| `go` | what people do, or what happens, and where it leads: a step here, another flow, or `flow/step` if its starts lead to different steps |
| `@caller` | back to where the person came from |
| `@exit` | leaves the app on purpose |
| `?` | not known yet. It is listed as open, never as a fault |
| `result` | an end with what they came for, in words. A flow that only hands over, such as an alert, needs none |
| `stop` | a safe end without it |
| `when` | the condition for this way |
| `carries`, `receives` | what has to come along, and who takes it |
| `back to` | where the other flow has to return |
| `keeps` | what is still there if they stop here |
| `exceptions` | `[{"at": "flow/step", "why": "..."}]` for an end that is right as it is |

`journeys` are the superflows. One flow may stand in several.

## Check

Run `prodesign flows check`. It says what is proven, what is open, and the shortest way to each fault. `prodesign flows map` draws it.

**Source:** our own format. The example is made up. See [sources](sources.md).
