# Write the UX file

**Use it when** the needs stand and you write `ux.json` in the folder of the exploration.

**Not when** you only repair one flow of an app that exists. Then use the skill `user-flows`.

## Method

It is a flow map, as in `prodesign show user-flows/write-the-flow-file`, with the people and the content of each screen added. All words about `starts`, `go`, `@exit`, `back to`, `result` and `stop` count here too.

1. **People first.** Then one flow for the usual day, whole. Then the others.
2. **Write what stands on the screen,** in the words people read. No "list of items", but three real rows.
3. **Everything that can happen gets a line in `go`.** To another flow always as `flow/step`, or a missing end stays hidden. If it is also a `do` on the screen, people press it. If not, it happens to them: "no answer until noon".
4. **`tells` moves the other person's screen.** Without it nobody is told.
5. **`why`** names needs, or gives a reason in words.
6. Run `prodesign explore ux` after each flow, not at the end.

## Worked example

A made-up app for people who share a car.

```json
{
  "name": "The car in our street", "promise": "Everyone knows where it is and who has it.",
  "people": {
    "bea": {"name": "Bea", "who": "someone who shares the car", "moment": "at the door, bag in hand", "gets_in": "opens the link from a neighbour", "needs": []},
    "tom": {"name": "Tom", "who": "the next one who needs it", "moment": "at home, ten minutes before leaving", "gets_in": "the same link", "needs": []}
  },
  "days": {
    "Bea brings it back late": {"day": "wrong", "story": "It is 6. Tom wants to leave at 6, and Bea is stuck.", "start": {"bea": "drive/late", "tom": "wait/ready"}}
  },
  "journeys": {"share": {"goal": "the car is where the next one looks for it", "flows": ["drive", "wait"]}},
  "flows": {
    "drive": {
      "goal": "Bea brings the car back", "starts": {"it is nearly 6": "late"},
      "steps": {
        "late": {
          "who": "bea", "on": "phone", "screen": "Nearly 6",
          "shows": [{"title": "Tom has the car from 6"}, {"do": "I'm on time", "main": true}, {"do": "20 minutes late"}],
          "go": {"I'm on time": "@exit", "20 minutes late": {"to": "told", "tells": {"tom": "wait/later"}}},
          "why": ["N2", "One press, because Bea is driving soon"]
        },
        "told": {"who": "bea", "screen": "Tom knows", "shows": [{"title": "Tom knows"}], "go": {"drives on": "@exit"}, "why": ["N2"], "result": "Tom knows when to come down"}
      }
    }
  },
  "things": [{"name": "the car", "means": "the one they share", "shared": true}],
  "left out": {"A map of where Bea is": "Tom needs a time, not a place."},
  "ask": "Is it for neighbours who know each other, or also for strangers?",
  "tests": [{"find": "Do people press it when they are late?", "how": "Two weeks with a chat group and these two answers. Count."}]
}
```

`days` needs at least one each of `first`, `usual` and `wrong`. Others, such as `later`, are welcome. Every person has `needs`, `[]` if nothing has to be there first. `things` holds the names of what is in the app, with `shared` true or false when several people use it. The short file above lacks two days, and Tom's flow, so the check says so.

| On a screen | Means |
|---|---|
| `title`, `text`, `small` | what stands there, by weight |
| `list` | rows with `name`, `detail`, `do`, `picture` |
| `do` | something to press. `"main": true` for the one most people need, never where they should choose freely |
| `ask` | a question, with `options`, `several`, `value`, or `as`: number, date, time, tel |
| `picture` | what is to be seen on it |
| `says` | spoken words, in a call or quoted |
| `"keeps": "time"` on an `ask` | what they chose goes into every `{time}` on later screens. `"set": {"time": "9:20"}` in a `go` does the same. First values stand under `values` |

`on` is phone, tablet, computer, watch, call, message, paper or place.

## Check

Cover the file and look only at the page. Can somebody who knows nothing say what each person did and why?

**Source:** ours. The check for dead ends is the one of `user-flows`.
