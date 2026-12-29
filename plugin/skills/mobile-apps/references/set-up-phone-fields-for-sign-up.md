# Set up phone fields for sign-up

**Use it when** adding account fields to a phone app or fixing sign-in, password suggestions, the Next key or a one-time code.

**Not when** deciding whether to ask for an account, which questions belong or how to split the flow. Start with `interface-design`.

## Method

1. Give every field a persistent label. Choose the keyboard for the characters people need. Use email keys for email, a phone keypad for phone numbers and digit keys only for all-digit codes. Turn off automatic capitals and spelling corrections for email and codes.
2. Tell autofill what the value means separately. For an email used to sign in, mark it as the account identifier. Use secure entry for passwords. Label a new password “Choose a password” and use the new password hint. Use the existing password hint for sign-in. Allow paste and test with a password manager.
3. Make Next move focus to the next visible field. Give the final key and the visible button the same action. Keep the button reachable on keypads without a return key.

| Framework | Connect the input and the action |
|---|---|
| SwiftUI | Pair keyboardType and textContentType with submitLabel, onSubmit and FocusState. |
| Compose | Set keyboardOptions, autofill contentType in semantics and the Next action in keyboardActions. |
| Flutter | Pair keyboardType and autofillHints with textInputAction and onFieldSubmitted. |
| React Native | Pair keyboardType and autoComplete with returnKeyType and onSubmitEditing. |

4. Field hints alone cannot guarantee a save prompt. In Flutter wrap the related fields in one `AutofillGroup`. Check when the app finishes the autofill session after success or cancellation. For iPhone credentials shared with a website, check Associated Domains for the sign-in domain and confirm that the site lists the app for shared credentials.
5. For a one-time code use one text field with the platform's code hint where supported. Keep leading zeros. If the design shows separate slots, let the whole code paste from any slot.

## Worked example

A seed library asks for email and a new password. This SwiftUI example for iOS 16 or later uses bound strings and a shared Continue action.

```swift
@FocusState private var editingPassword: Bool

var body: some View {
    Form {
        LabeledContent("Email") {
            TextField("", text: $email)
                .keyboardType(.emailAddress).textContentType(.username)
                .textInputAutocapitalization(.never).autocorrectionDisabled()
                .submitLabel(.next).onSubmit { editingPassword = true }
        }
        LabeledContent("Choose a password") {
            SecureField("", text: $password)
                .textContentType(.newPassword).focused($editingPassword)
                .submitLabel(.continue).onSubmit { proceed() }
        }
        Button("Continue") { proceed() }
    }
}
```

Enter `sam+seeds@example.org`. Next moves to the password. Try a generated password if offered. Continue opens verification. Paste `031572` at slot 4. All six slots should read 0, 3, 1, 5, 7, 2 in order. The submitted string still begins with 0.

## Check

Try typing, paste and autofill separately. Use a test account to sign out and sign back in with the saved details. Check the final action runs once.

**Source:** Android onboarding, GOV.UK account labels and WCAG 3.3.8 for web sign-in. Native settings and the example are our craft. See [sources](sources.md).
