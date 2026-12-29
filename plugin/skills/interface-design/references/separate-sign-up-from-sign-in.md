# Separate sign-up from sign-in

**Use it when** new and returning visitors meet the same password form or autofill puts the wrong value in a field.

**Not when** another service supplies the whole sign-in screen. Check the handoff and return route there. Keep a passwordless path free of password fields.

## Method

1. Find the first action that actually needs an account. Allow earlier steps without one where the service permits. Keep the destination so people can resume after signing in.
2. Give sign-up and sign-in separate screens. Name the job in both the heading and main action. Provide a clear link to the other route. Put password recovery on the returning route.
3. On sign-up make it clear that the person is choosing a new password. Show the service's actual requirements before entry. On sign-in ask for the existing password. Keep labels visible when fields fill.
4. On the web use password inputs and declare each field's purpose with `autocomplete`. Use `username` for the account identifier, `new-password` for a password being created and `current-password` for an existing one. Allow paste and password manager filling. Use a test account. For phones see the skill `mobile-apps`.
5. Show the real next step. If verification is pending, explain how to finish and what happens to the work. Do not promise that access has started before it has.

## Worked example

A seed exchange lets visitors browse 24 varieties. Joining is required to save a growing list. A visitor chooses "Save to my list" on item 17, "Striped bean".

A returning member takes "Sign in", fills their account name and existing password, then resumes at item 17. A new member takes "Join the exchange". The label "Choose a new password" and the field purpose both change. After any required verification, show the same item with the save action still available if it has yet to run.

## Check

Trace both routes from item 17. Use a saved test login, then a suggested new password. Check which fields fill and whether the right variety is still in view.

**Source:** GOV.UK on accounts and password fields, W3C on input purpose. Restoring the pending task is our craft. See [sources](sources.md).
