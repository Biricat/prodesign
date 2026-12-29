# Trace a colour cast

**Use it when** an office print turns pink, a photograph goes dull or two proofs disagree.

**Not when** the goal is a fluorescent or metallic effect. Start with [ink choice](choose-inks-and-check-the-plates.md).

## Method

1. Keep the original. Record the file and its embedded colour profile, application, printer, driver settings, loaded paper and paper setting. Compare the samples under the same light.
2. Trace who converts the file into values for this printer and paper. Look at the application's print settings and the driver's colour controls together. If both make the same conversion, test one path alone. For application control, use the right printer and paper profile and disable the driver's extra correction if supported. For driver control, let the application pass the source through as required.
3. Inspect the source profile. **Assign** changes what existing numbers mean. Use it only if the intended source is known and the tag is wrong or missing. **Convert** calculates values for a destination. Work on a copy and follow the printer's instructions on embedding.
4. If simulating the print on screen, use a profiled display and select the press and paper as the condition being simulated. Check a hard proof before deciding a colour is wrong.
5. If the fault remains, compare with the printer's own test page and a previously successful file on the same paper. Investigate paper and hardware before editing individual colours.

## Worked example

Red fruit turns pink on a market flyer. The artwork has three test areas, a red heading, a neutral crate and a red apple in the photo. Both application and driver have output corrections enabled.

Print A uses the current settings. For B disable the extra driver correction while keeping the application's matching profile. Mark the backs before comparing. If the crate and both reds recover together, save the working setup. If only the apple stays pink, inspect the photo's embedded profile separately.

## Check

Can another operator repeat the result from the saved file and settings? If the print path was unavailable, report double conversion as a possibility.

**Source:** Colour management guidance from Cianci and the Graphic Communications Open Textbook Collective. Our paired test. See [sources](sources.md).
