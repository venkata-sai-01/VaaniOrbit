![Vaaniqora desktop companion, a three-dimensional orange knot beside the command box](cover.svg)

# Vaaniqora

[**Try the browser workspace**](https://vaaniqora.vercel.app) · [**Download desktop source**](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip) · [Setup](SESSIONS.md) · [Builds](https://github.com/venkata-sai-01/Vaaniqora/actions)

Speak or type a task, review the steps and stop when you want to take over. Start with a blank document and ask **“Show me the File menu.”**

| Edition | How to start | Controls |
| --- | --- | --- |
| Browser | [Open workspace](https://vaaniqora.vercel.app) | Dry-run, Browser, pause, stop and phone pairing. Drive opens setup. |
| macOS | [Build the Swift menu bar app](SESSIONS.md#native-mac-panel) | Freefall popover, voice, overlays, Dry-run, Background and Drive |
| Windows 11 | Extract the ZIP and run `Vaaniqora.cmd` | Full desktop CLI with preview and explicit live approval |
| Windows and Linux X11 | [Sessions](SESSIONS.md#vaaniqora-sessions--windows-and-linux-preview) | Floating panel with Dry-run, Background, Guide and a simulated demo |

**Testing.** The browser and desktop clients have separate checks. A passing build does not measure microphone accuracy, guarantee a correct model response or verify permissions on your hardware.

**Contribute.** [Report a reproducible issue](https://github.com/venkata-sai-01/Vaaniqora/issues/new) with your OS, mode, expected result and observed behavior. Remove private data before sharing logs. Voice tests in Telugu, Hindi and English are especially useful.

Vaaniqora adapts [Freefall](https://github.com/walidboulanouar/freefall/tree/a85dec96ac00fbbd59b36a1f308a3b57c9a1c16a) under its MIT license, included in the desktop ZIP. This independent build retains compatibility names for older packages. Install updates from this repository.

## Other editions

[Chrome extension 1.2](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Chrome-1.2.zip) · [Installation and voice commands](CHROME.md)
[Microphone training and evaluation](AUDIO.md) · [Privacy](PRIVACY.md)


**[Classic desktop 0.9.1](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Desktop-0.9.1.zip) · [Windows setup](LIVE.md) · [Watch actual desktop input](https://vaaniorbit.vercel.app/laptop.mp4)**

[Full test runs and Windows installer artifacts](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/android.yml) · [Checksums](SHA256SUMS.txt)

### Goal navigation

Select **Route**, choose **Pin in 4s**, then focus the practice window. Select **Preview steps**, check the goal and allowed buttons, then choose **Run approved plan** and focus the practice window again. The sample command is **find complete using next or view**. Live reads the screen after each click, picks the first available option in the approved order, and stops at Complete. Try a different goal only on a trusted, non-sensitive window.

[How to run every GitHub check](LIVE.md#full-verification) · [Navigation limits](LIVE.md#goal-navigation)

## Live 0.9.1

[Local installation and controls](LIVE.md) · [Training results and benchmarks](ACTION.md) · [Browser demo](https://vaaniorbit.vercel.app)

Select **Practice**, choose **Pin in 4s** and focus the empty field. Start with **point practice** and inspect the preview. You approve each routine. Press Esc on Windows or choose Stop to cancel pending input.

| Language | Example | Preview |
| --- | --- | --- |
| English | point help then click next | Point to Help, click Next |
| తెలుగు | సహాయం చూపించు తర్వాత తదుపరి క్లిక్ చేయి | Point to Help, click Next |
| हिन्दी | मदद दिखाओ फिर अगला पर क्लिक करो | Point to Help, click Next |

These examples need matching English labels in the target. **Watch OCR** streams the pinned area and reports actual capture rate. **Controls** lists visible Windows buttons. **Open app** confirms launches of Notepad or Calculator. The Android browser can send suggestions to a paired PC browser via **Pair**. Native desktop control stays local.

## Voice, planning and screen guidance

| Control | Try this | What to expect |
| --- | --- | --- |
| Whisper on/off | Say “show me the next button” | A proposed pointer move for review |
| AI plan | Ask “point to Help” | Qwen3 suggests steps using your text |
| Guide | Ask “where is the search box?” | Qwen2.5-VL sees one image of the pinned area |
| Stop | Press Esc on Windows | Pending input stops and the panel releases the pin |

[Model checks on GitHub Actions](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51509821303) use a public speech recording, a simple instruction and a generated shape. These are smoke tests. Use the desktop kit for local control. The hosted demo stays inside your browser.

## Live desktop mode

Pin a visible window, review up to six steps and watch the controller check the screen as it works. An orange marker in the panel shows the selected label. If the label is ambiguous, the window changes or a visual check fails, the routine stops. The controller retries observations without repeating clicks.

[![VaaniOrbit Live after typing and clicking in a disposable Linux window](laptop-preview.jpg)](https://vaaniorbit.vercel.app/laptop.mp4)

For Classic on Windows 11 x64, extract the entire Classic desktop ZIP and open **Install-AI.cmd**. First setup uses WinGet if needed and downloads several GB. Reopen with **Start-Live.cmd**. Follow the [practice walkthrough](LIVE.md). Try **type hello then click practice then wait for complete**. For typed practice alone, install Python 3.12 with Tk and the launcher and use **Start-Live.cmd** directly.

[Desktop test evidence](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51406701201) includes a real practice window in a virtual X11 desktop and generated-image OCR on Windows. Live currently targets Windows and Linux X11. The older studio remains available on macOS. Android and the Chrome extension remain at 0.5.

## Browser workspace

**[Open the live workspace](https://vaaniorbit.vercel.app) · [Watch the 23-second demo](https://vaaniorbit.vercel.app/walkthrough.mp4) · [Get started](GUIDE.md#web-studio-06)**

Speak or type a command, check the steps and decide when to run them. Try **Try an example → Compare & draft → Run plan** to prepare an editable application with fictional data. The website runs in your browser. Install the local tools for computer input and model-based screen guidance.

[![Build and tests](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/android.yml/badge.svg)](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/android.yml)
[![Android](https://img.shields.io/badge/Android-10%2B-17665b)](#android)
[![Desktop](https://img.shields.io/badge/Desktop-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-183c44)](#desktop)
[![Contributions](https://img.shields.io/badge/contributions-welcome-b8ec91)](CONTRIBUTING.md)

[Android test APK](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-0.5.apk) · [Desktop ZIP](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Desktop-0.9.1.zip) · [Test results](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51402631306) · [Chrome extension](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Chrome-1.2.zip) · [All sources](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Source-0.9.1.zip) · [Checksums](SHA256SUMS.txt) · [Contribute](CONTRIBUTING.md)

[![The browser workspace with a fictional job listing](web-preview.jpg)](https://vaaniorbit.vercel.app)

## New in 0.6

- Pair two browsers, send a text or voice command for PC review, pause between steps and monitor progress. The browser site never controls the operating system.
- Import TXT skills, draft an application, download notes and set one-time reminders while the tab stays open.
- Use the [local tools](GUIDE.md#local-tools) for Word, Excel and PowerPoint exports, code suggestions, monitor selection and separately approved résumé uploads.
- [Browser checks](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51402631306) exercise Chromium on a narrow viewport and connect two browser tabs. Microphone quality, physical phone pairing and multi-display hardware remain unverified. Android remains at 0.5. See [Chrome 1.2](CHROME.md) for the side panel.

### Desktop studio

![Desktop command studio with a two-step plan](preview.png)

Try **“Note buy coffee then read note”**. Select **Preview**, check both steps and choose **Run routine**. You can also run each step separately. The desktop planner handles up to five actions connected by “then”, “తర్వాత” or “फिर”.

## New in 0.5

- **Voice and screen** · Open the [advanced studio](GUIDE.md#advanced-studio) for local Whisper, Piper and a same-device WebRTC monitor. Optional providers need separate model files.
- **Job preparation** · Import a résumé locally and compare a Bengaluru listing. Run the [guided Chrome workflow](GUIDE.md#assisted-application-in-a-separate-chrome-window) to review contact fields. You decide whether to submit.
- **Android** · Try the new Compose screen for a 60-second screen activity check. It measures brightness changes only.
- **Desktop** · Try a short drag, a Find shortcut or a list of Windows buttons with controls enabled. The optional [React and Tauri launcher builds](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51345748997) run beside the extracted Python files. GitHub may require sign-in to download build artifacts.
- **Contributors** · [Pick a first issue](https://github.com/venkata-sai-01/Vaaniqora/issues) or [run the test suite](CONTRIBUTING.md). Use fictional examples when reporting problems.

## Core features

- Ask a local vision model about the selected window. Review its suggested actions and inspect a marker in the preview.
- Keep listening for a revised command or say “Stop”. New commands replace the remaining plan. Audio recognition depends on the speech provider.
- Try a BCA job search and prepare a draft locally. A separate Chrome extension fills reviewed contact fields.
- Android adds **Show controls**, **Pause controls** and **Search for**.
- [Setup and data flow](GUIDE.md) · [Implementation map](ARCHITECTURE.md) · [Contributor guide](CONTRIBUTING.md)

## What was tested

[Five 0.5 checks passed](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51397194395) covering the debug APK, an isolated Linux input test and Chromium on three desktop platforms. The advanced tests import a fictional résumé, compare it via WebSocket and check how a higher minimum changes the result. [The three native launchers compiled separately](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51345748997). Physical device checks, live audio, GPU performance, optional providers and cloud sync still need verification.

[All six earlier 0.4 verification jobs passed](https://github.com/venkata-sai-01/Vaaniqora/actions/runs/51341384773). The CI run exercised the Android APK build, browser UI on Windows, macOS and Linux, real input on an isolated Linux display, and a local Ollama model. In a two-image CPU check Qwen identified a red rectangle in 50.52 seconds and a blue one in 45.75 seconds. It returned markers even when asked to omit them. The markers cannot click anything. This small test does not establish real-time response or performance on complex screens.

Desktop application launches were simulated in browser UI tests. The contact-fill script ran against a synthetic form. Real employer portals, the full extension popup, microphone accuracy and physical phones still need testing.

## Desktop

Extract the desktop ZIP and open a terminal in that folder. Use Python 3.10 or newer.

| System | Start | Optional desktop input |
| --- | --- | --- |
| Windows PowerShell | `py -3 orbit.py` | `py -3 orbit.py --control` |
| macOS or desktop Linux | `python3 orbit.py` | `python3 orbit.py --control` |

A local page opens in your default browser. If needed, copy the printed address. Type a request or select a language and press **Speak**. Speech recognition and voices depend on the browser and can use online services. Use Ctrl+C in the terminal to shut down the launcher. Browser-only mode works by opening index.html with model.js alongside it, without OS actions.

| Action | Example | What happens |
| --- | --- | --- |
| Local inference | Show my folders | A neural network proposes opening Files |
| Routine | Open calculator then open editor | Run the approved sequence after a two-second countdown |
| Multilingual notes | గమనిక నమస్కారం or नोट नमस्ते | Append a line to this session’s scratchpad |
| Web search | Search Tirupati weather | Send a confirmed query to Google |
| Preview | Preview screen | Select a screen and mark a point inside the browser video |
| OCR | Read screen | Read visible English words on the primary display with Tesseract |
| Pointer | Point Next or Click Practice | Find one clear navigation label and move or click |
| Keyboard | Type Hello | Type into the focused field after three seconds |
| Scroll | Scroll down | Scroll at the pointer location |

### Optional desktop input

Start in a disposable test session without private content. Install Tesseract OCR with English data and make sure `tesseract --version` works. Use a virtual environment and install Python dependencies with `python -m pip install -r requirements.txt`. Restart with **--control**. macOS may ask for Accessibility and Screen Recording permission. Use a single display at native scaling. Linux input targets X11. Wayland, protected windows, scaling and multi-monitor setups can prevent control.

- Read screen, point, click, scroll, typing, searches and preview always need separate confirmation. Routine mode covers notes, read-aloud and app launches only.
- **Read screen** inspects the primary display independently of the optional video preview. Recognized text appears in the page. Use Stop to clear it. No cloud model receives screenshots.
- For pointer or keyboard actions, click **Run next step** and focus the target within three seconds. Typing supports up to 80 basic English characters and does not press Enter. A focus change can send input to the wrong place. Avoid payments, credentials, permission prompts and other sensitive windows.
- Click requires a unique label in two successive readings and checks for pointer movement before acting. Supported labels include Next, Back, Previous, Help, Home, View, About, Practice, Search and Refresh. A visible change is a hint, not proof of task success.
- **Stop** or **Esc** in the focused browser cancels pending work. When another app has focus, move the pointer to a primary-screen corner to trigger PyAutoGUI’s fail-safe at the next input call. Stop cannot undo an action or instantly interrupt an OCR call. Ctrl+C ends the launcher.
- Only run the launcher on a trusted personal computer. The loopback interface is intended for one local user. No global hotkey or background microphone is installed.

## Android

1. Download the debug APK above. VaaniOrbit.zip contains the Android source. The app keeps the original Android package ID for continuity. If an old debug signature conflicts, uninstall the previous test build first. This clears its preferences.
2. Install only a build you trust. Revoke temporary installer permissions afterwards. Choose English, తెలుగు or हिन्दी.
3. Review the access notice before enabling VaaniOrbit under Settings → Accessibility → Installed apps. This service can read accessible text and act in other apps. See [Android guidance](https://support.google.com/android/answer/12623953).
4. Return to the practice screen. In English say **Tap Practice** with the floating Speak button, then tap **Run**. Check for “Tap worked”. Try **Show my folders**, **Go back**, **హోమ్** or **वापस** with the matching speech language.
5. Try **Show controls** for up to six accessible labels. **Pause controls** hides Speak until Resume. **Search for** opens a confirmed Google query.
6. Disable the service in Accessibility when finished. Android handles one confirmed action at a time. “Type” replaces the focused field. Avoid sensitive screens.

## How the model works

Exact commands use a parser. Unmatched phrases can go to a small offline neural intent classifier with a 20-unit hidden layer trained on synthetic phrases. The desktop classifier proposes Calculator, Files, Editor or Read note. Android limits suggestions to Calculator and Files. Vocabulary checks and a score threshold reject some uncertain requests. Inspect suggestions carefully. The scores are not calibrated probabilities of correctness.

```mermaid
flowchart TD
    A[Voice or typed request] --> B{Known command?}
    B -->|Yes| C[Preview actions]
    B -->|No| D[Local intent model]
    D -->|Suggestion| C
    D -->|Uncertain| E[Ask for a clearer command]
    C --> F{User decision}
    F -->|Routine| G[Run approved steps]
    F -->|Single step| H[Run one action]
    F -->|Stop| I[Clear pending steps]
    H --> J[Check feedback]
    G --> J
```

No paid API key is required. The intent network handles short phrases without Ollama. The optional image model provides advice and proposed steps. VaaniOrbit does not run arbitrary model-generated code, act on screen instructions or operate unattended across arbitrary apps.

## Local screen guide

Start [Ollama](https://ollama.com/download), run `ollama pull qwen2.5vl:3b` and keep the service running on the default loopback port. Launch VaaniOrbit with Python. Choose a non-sensitive window. Use **Analyze once** or **Watch changes**. A marker is visual advice inside the video. It never clicks a coordinate. **Plan from text** sends only your question. Click **Review suggested plan** to replace your current plan, then decide what to run.

For opt-in local history, start `python orbit.py --history`. This stores up to 100 action categories and timestamps in the current user’s home folder. The history panel shows the most recent 20. See GUIDE.md for details.

## Job review and browser extension

1. Try “Open Chrome, search for BCA 2027 fresher jobs in Bengaluru and prepare my application”. Inspect the search terms first. The search opens in your default browser. Choose a listing yourself.
2. Paste its text in **Job review** and enter skills from your résumé. Use **Compare and draft**. Set the minimum salary with “Only consider jobs above ₹4.5 LPA”. This sets an inclusive minimum. Check unknown and borderline salaries yourself.
3. For on-page assistance, extract the separate browser ZIP. In Chrome open the extensions manager, enable Developer mode, select **Load unpacked** and choose the folder containing manifest.json. Review the source first.
4. On an HTTPS listing, open the extension and enter your skills and role. Click **Read this listing and draft**. Copy the draft before leaving. On a trusted employer form, enter your name, email or phone, inspect the displayed domain and values, and choose **Fill selected empty fields**. Even without submission, a site can see and autosave filled values. Review the result yourself.
5. The helper does not log in, upload documents, submit forms, verify employer identity or confirm application status. The popup loses entered information when closed. Disable or remove the extension when finished.


## Testing and contributions

[Workflow runs](https://github.com/venkata-sai-01/Vaaniqora/actions) · [Beginner tasks](https://github.com/venkata-sai-01/Vaaniqora/issues) · [Testing guide](CONTRIBUTING.md)

VaaniOrbit was formerly VoicePilot. Files with that name and older desktop packages are historical builds. Use the downloads at the top for the current version. Please report the platform, speech language, a fictional example, expected outcome and actual result. Never include private recordings or screens.

