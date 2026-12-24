# VaaniOrbit 0.8 · Implementation map

This is an independent command assistant. No proprietary model or service is included.

## Desktop and browser

```mermaid
flowchart TD
    A[Speech or text] --> B[Parser and intent model]
    A --> C[Question or goal]
    D[Shared window] --> E[Changed JPEG sample]
    C --> F[Local Ollama]
    E --> F
    F --> G[Validate proposal]
    G --> H[Advice and marker]
    H --> I[Review]
    B --> I
    I -->|Approved routine| J[App launch or notes]
    I -->|Single action| K[Optional input controller]
    K --> L[OCR feedback]
    L --> I
    M[Stop] --> N[Abort and invalidate pending work]
```

| Source | Responsibility | Boundary |
| --- | --- | --- |
| orbit.py | Loopback HTTP server, app launch, searches, optional inputs | Fixed endpoints and app arguments, no arbitrary commands |
| index.html | Dashboard, speech input, feedback, plan queue, stop | Routine whitelist and per-action confirmation |
| model.js and train.py | Intent inference and synthetic training data | Short phrases with vocabulary gates |
| studio.js | Video frame sampling, annotations, local activity and search review | One outstanding screen analysis, 30 checks per watch |
| assistant_core.py | Ollama request, output validation and SQLite | Fixed local endpoint and six allowed proposed action names |
| vision.py | OCR, locating a unique target twice, mouse and keyboard input | Optional primary-display controller with a single active operation |
| jobs.js | Compare text, draft, fill selected contact inputs | Deterministic text checks, no evidence of eligibility |
| extension | Chrome popup and active tab scripts | User invocation, reviewed domain and contact fields, no submit |
| VaaniOrbit/app | Android launcher, recognition activity, accessibility service, exported intent weights | One user-approved command and a time-limited overlay |

## Runtime behavior

Screen analysis never feeds a coordinate directly into the mouse controller. System input reads the primary display separately. A changed OCR result is an observation, not an employer submission receipt. Application launch, search and speech output depend on the host OS or browser. Screen preview, optional model requests and speech recognition are separate sessions. There is no shared continuous audio-video model or remote-control network.

## Test entry points

- Run `python -m unittest test_core test_orbit` and `node test_inference.js`, `node test_jobs.js` in the source folder.
- Install Playwright and Chromium as described in CONTRIBUTING.md for `python test_ui.py` and `python test_browser.py`.
- Follow the isolated display instructions before running test_vision.py. It generates real keyboard and mouse input on that display.
- With Pillow and Ollama set up, run `python test_local_model.py` against generated color images.
- In VaaniOrbit/ run `bash tests/run.sh` with JDK 17. Use its README for building an Android debug package.

## Manual acceptance checklist

1. On Windows 11, use a disposable editor document. Test moving focus during the countdown and cancelling a pending step. Check a non-sensitive window with one known label and another with duplicate labels.
2. On Android, test the supported speech languages one at a time. Check permission revocation, locked-screen behavior, recognition cancellation, Pause and Resume. Use the built-in Practice button before any outside app.
3. On macOS and X11, test actual display scaling, the pointer fail-safe and OS accessibility permission prompts. Never use a privileged window.
4. In a test Chrome profile load the extension on a trusted staging form with fictional data. Confirm the domain and fields. Verify that unrelated, populated and ambiguous fields remain unchanged.
5. For the screen guide, share only a synthetic window, move an object and wait for the next sample. Check Stop, an unavailable model and a slow response. Record model and hardware before making latency claims.

## Version 0.5

The React launcher uses Tauri and Rust to start or stop a Python process beside the executable. C++ calculates a sample interval estimate. The browser hosts the command studio. The standard Python server and optional FastAPI gateway share the input controller, provider validation and history store.

The gateway adds short recordings, local WAV synthesis, résumé extraction and WebSocket matching. In career.py, LangGraph separates résumé term extraction from vacancy checks. Playwright runs in a fresh context. A separate Chrome extension shares the contact-field helper in jobs.js. No model response can authorize a form submission.

Android uses a Java command handler and a Kotlin Compose screen for the MediaProjection experiment. The accessibility service and capture service have separate lifecycles. Desktop WebRTC uses same-browser loopback. The app has no remote-control endpoint. See GUIDE.md for optional dependencies and data retention.

## Web and desktop tools in 0.6

The static web build includes only studio.html (as index.html), studio.css, web.js, jobs.js, model.js and the MP4. Browser speech input and the command parser prepare a plan. A user gesture starts the approved steps. The PC and phone tabs optionally exchange text suggestions and coarse progress over a manually paired WebRTC data channel. Received text is displayed as text and needs local review. The peer cannot invoke the local Python server.

The desktop tools are standalone entry points. workbench.py exports an outline or requests local source review. coach.py samples a selected display for advice without input permission. career.py has separate gates for contact fill, document selection and optional receipt storage. See GUIDE.md for setup and limits.


## Live controller 0.8

live.py keeps Tk on the main thread. A cancellable worker compares the pinned window identity and rectangle with the foreground target. During a routine, another worker refreshes the preview independently. flight.py validates a bounded sequence and checks text with OCR. A click requires a unique matching label in successive readings and a stable pointer. target.py maps points to screen coordinates. Local inference can propose steps but only the reviewed plan can execute. The Live controller has no network listener. The optional guide and planner contact local services. Web hosting includes the laptop recording only.


### Offline previews

Run `python intent.py` to regenerate intent.json. Multinomial naive Bayes learns token counts from 144 synthetic English phrases in two classes. It only suggests reading visible text or pointing at a supported label after the strict parser rejects an input. Unknown words, mixed intents and ambiguous targets are rejected. Every proposal passes through the same parser and review screen. The 16 synthetic checks in test_flight.py cover examples and rejection behavior. They do not estimate accuracy on real speakers. The Whisper and Qwen weights are pretrained and unchanged.
