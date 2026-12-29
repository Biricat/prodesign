# Ask for access at the right moment

**Use it when** the app needs a device feature, such as a camera, or wants to offer notifications.

**Not when** access is already available or the task works through an ordinary system picker without a broad request. Check the actual capability first.

## Method

1. Write what the person gains, which part needs access and what remains possible after a refusal. If the app needs only one selected file, explore the system picker first.
2. Place the request at the action that needs it. Explain an unexpected use in everyday words. Use the real system prompt. Leave an optional explanation easy to close. Closing it should leave the prompt unopened.
3. Check the current permission before acting. Handle limited access, refusal, an interrupted request and a change in Settings. Follow the installed platform's options for asking again. Avoid a loop that prompts on every return.
4. Preserve work while the system is in front. On return, recheck access and the intended task. Resume only if both are still valid.
5. Provide the next useful step after refusal. If there is no alternative, explain what remains unavailable and give a way back.

## Worked example

A garden inventory has two ways to add a plant, “Scan label” and “Type code”. Someone has entered “North bed” and quantity 6. Camera access matters when they choose Scan label. The app explains “Use the camera to read the plant code”. If they decline access, keep the bed and quantity and reveal Type code.

Entering K72 should make the same draft as scanning K72. Returning from Settings after granting access should leave one draft. Adding the six plants still takes an explicit Save.

## Check

Start with no choice recorded. Try refusal, approval and later revocation on separate runs. Compare the same plant code each time. Count prompts from launch to Save. The manual route should need zero.

**Source:** Android Developers on onboarding and notification consent. Extending dismissal and recovery to the camera is our craft. See [sources](sources.md).
