# Build a settings page

**Use it when** people set preferences, choose between controls or need an off switch for keyboard shortcuts.

**Not when** the person is completing a one-time task. See [forms with steps](split-a-form-into-steps.md).

## Method

1. Group settings by what they affect. Say who sees the change and whether it applies to this device, this account or a shared space. Load current values before allowing edits.
2. Choose when to apply each group. For an independent change that is easy to reverse and see, try applying it immediately. For linked choices that must be valid together, show a draft with Save and Cancel. Separate those groups so the scope of Save is clear.
3. Pick the control by the answer it allows.

| Answer | Try |
|---|---|
| On or off now | A switch with a stable label |
| Include an item or several independent items | A checkbox for each |
| Exactly one of a few alternatives | Radio buttons together |
| One of many known values | Narrow the choices first, then try a list |
| A value the person supplies | A labelled text field |

4. Confirm success beside the setting or Save button. On a definite rejection show which value remains active. Keep failed drafts editable. For a lost reply, [check the original change](handle-waiting-and-failure.md).

## Worked example

An inbox has an immediate "Letter shortcuts" switch. When on, J moves to the next message and K to the previous one. Ignore these keys during typing. Also let people turn them off across the inbox. Speech input can trigger a letter outside a field. Alternatively, let people remap letters to combinations that leave browser, system and assistive shortcuts free. Test the chosen keys on each platform.

A separate "Daily digest" group contains checkboxes for two folders and a choice of morning or evening. Both folders are checked for morning. Uncheck one and choose evening. Until Save succeeds the active digest still covers two folders in the morning. Cancel restores both choices.

## Check

With shortcuts on, press J then K from the second of three messages. Expect positions 3 then 2. Turn them off and repeat outside a text field. Expect position 2 throughout.

**Source:** W3C on switches and character shortcuts, GOV.UK on choice controls. Save timing and the example are our craft. See [sources](sources.md).
