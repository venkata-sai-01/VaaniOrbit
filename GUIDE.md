# VaaniOrbit 0.4 · Operator guide

## First five minutes

Use START-HERE.txt to start the desktop server. The basic Python runtime needs no third-party libraries. The optional features are independent. Enable only the ones you need.

| Goal | Requirement | Quick check |
| --- | --- | --- |
| Offline intent model | Extract all desktop files | Type “Show my folders” and inspect the suggestion |
| Spoken instructions | Browser speech recognition and microphone permission | Select a language, press Speak and say “Go home” on Android or “Open calculator” on desktop |
| Screen advice | Ollama running locally with qwen2.5vl:3b | Share a test window and ask what color an object is |
| Desktop OCR and input | Tesseract, requirements.txt and --control | Open a harmless test document, choose Type Hello and switch focus within three seconds |
| Job preparation | A listing and skills you can substantiate | Load the fictional listing and compare at 4.5 and 6 LPA |
| Browser helper | Chromium extension support and an HTTPS page | Inspect a test form with empty labels before enabling contact fill |
| Local history | --history | Verify one timestamp and use Clear activity |

## How data moves

1. Exact commands go through the local parser. Unmatched phrases can use the bundled intent network. Voice recognition can transmit audio to your browser or phone provider. Stop speech capture when you no longer need it. Keep listening is available only where supported. It does not automatically restart a session ended by the provider.
2. A screen preview uses the browser's share chooser. Analyze once samples a JPEG up to 1,024 pixels on the long side. Watch changes samples again eight seconds after a response and skips identical frames. It ends after 30 checks or an error. This is periodic analysis, not continuous video inference. End preview or Stop to release the stream.
3. The Python process passes the question and optional image to the local Ollama chat endpoint. It does not use a hosted fallback. Use a trusted local installation. Runtime logs and third-party software have their own privacy settings. Model inference may be slow on CPUs. If it times out, check that the model fits in memory and retry once the pending inference finishes.
4. Model responses must match a fixed structure. Only Calculator, Files, Editor, reading notes, OCR or preview may be proposed. A new model proposal requires explicit review. A marker may be wrong or out of date. Do not act on a suggested target without checking it.
5. The optional input driver uses separate primary-display captures. It does not click the shared video's coordinates. It rejects duplicate labels and checks label position twice before clicking. Avoid sensitive windows and never rely on a focus countdown to protect private input.
6. Stop cancels pending app work and ignores late model answers. An in-flight server inference, external process or completed keystroke may continue. Escape works while the page is focused. Voice interruption depends on microphone and recognition availability. Use the mouse fail-safe or terminate the launcher when needed.
7. When enabled, local history writes categories and UTC timestamps only to ~/.vaaniorbit/activity.sqlite3. Clearing history removes its rows. It does not erase browser history or system logs. Job drafts and suggestions live in the current page. Reload to discard them.

## Job helper boundaries

The comparator looks for BCA, 2027, location, skills and the first recognizable LPA range. The lower end is compared against a minimum. A mention does not prove eligibility. Multiple salary bands, stipends, experience constraints, negative wording, degree restrictions and dates can be misread. Verify all of these on the employer site.

The extension reads up to 40,000 characters of visible top-level text. Its contact helper only handles matching empty text, email and telephone inputs. It checks the active tab and document again after review. Cross-origin frames, unusual labels and custom forms may need manual entry. It never uses the desktop controller to work around those limitations.

## Troubleshooting

- If the browser shows Type only, enter text or use a browser supporting speech recognition.
- If OCR cannot find a target, use a unique supported label on the primary display. Use X11 on Linux. Do not relax protected-window restrictions.
- If localhost is unavailable, open the URL printed by the launcher. Keep the terminal open.
- If the Android package signature conflicts, removing the older debug build clears its local settings. Enable only the accessibility service you reviewed.
