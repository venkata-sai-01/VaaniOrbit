# VoicePilot  ·  0.2

**Speak a command. Review the steps. Stay in control.**

[![Build and tests](https://github.com/venkata-sai-01/VoicePilot/actions/workflows/android.yml/badge.svg)](https://github.com/venkata-sai-01/VoicePilot/actions/workflows/android.yml)
[![Android](https://img.shields.io/badge/Android-10%2B-17665b)](#android)
[![Desktop](https://img.shields.io/badge/Desktop-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-183c44)](#desktop)
[![Contributions](https://img.shields.io/badge/contributions-welcome-b8ec91)](CONTRIBUTING.md)

[Download Android APK](https://github.com/venkata-sai-01/VoicePilot/raw/refs/heads/main/VoicePilot-0.2.apk) · [Download desktop ZIP](https://github.com/venkata-sai-01/VoicePilot/raw/refs/heads/main/VoicePilot-Desktop-0.2.zip) · [Verified build](https://github.com/venkata-sai-01/VoicePilot/actions/runs/51333505305) · [Checksums](SHA256SUMS.txt) · [Contribute](CONTRIBUTING.md)

![VoicePilot desktop showing a two-step note and read-aloud plan](preview.png)

VoicePilot turns a short spoken or typed instruction into actions you can inspect. No API key or paid account is required. Try **“Note buy coffee then read note”**. Review the two steps and click **Run next step** for each one.

| Platform | What you can do |
| --- | --- |
| Android 10+ | Launch installed apps by name, tap unique accessible labels, navigate, scroll and replace focused text |
| Windows, macOS and desktop Linux | Launch Calculator, the text editor or file manager, search Google, write and read notes, mark a local screen preview |
| Other browsers | Open index.html for notes and search. Speech and screen sharing depend on the browser. Native app control requires a supported platform. |

## Desktop

Download and extract the desktop ZIP. Open a terminal in the folder containing voicepilot.py and index.html. Use Python 3.10 or newer. There are no runtime packages to install.

| System | Start command |
| --- | --- |
| Windows PowerShell | `py -3 voicepilot.py` |
| macOS or Linux | `python3 voicepilot.py` |

Your default browser opens a local page. If it does not open, copy the address printed in the terminal. Type a command or select a language and press **Speak**. The launcher accepts requests from its own local page. Close it with **Ctrl+C** in the terminal when finished.

| Try saying | Result after confirmation |
| --- | --- |
| Open calculator then open files | Review and launch one app at a time |
| Search Python tutorials | Send a search to Google in your browser |
| గమనిక నమస్కారం | Append a Telugu greeting |
| नोट नमस्ते | Append a Hindi greeting |
| Preview screen | Choose what to share. Click the video to place a marker inside the preview |

Sequences support up to five steps using “then”, “తర్వాత” or “फिर”. Press **Esc** while the page has focus to end preview and clear pending steps. Stop cannot undo a completed action. Linux needs an installed calculator or text editor from the supported list in voicepilot.py and xdg-open for files.

## Android

1. Download the debug APK above or get VoicePilot-debug from a successful Actions run. VoicePilot.zip contains Android source.
2. Install only a build you trust. If a previous debug signature conflicts, uninstall the old test app first. This clears its settings. Revoke temporary installer access after installation.
3. Choose English, తెలుగు or हिन्दी. Read the access notice. If comfortable, enable VoicePilot under Settings → Accessibility → Installed or downloaded apps. Check [Android’s restricted settings guidance](https://support.google.com/android/answer/12623953) if blocked.
4. Return to the practice screen. In English, tap **Speak**, say **“Tap Practice”** and review the text. Tap **Run** within 15 seconds. Look for **“Tap worked”**. Hold Speak to move the button. Try “Go back”, “హోమ్” or “वापस” with the corresponding language selected.
5. Disable the service in Accessibility after use. “Type” replaces the whole focused field. Avoid passwords, payments, permissions and private screens.

For a local build, extract VoicePilot.zip and follow the included Android README. The repository workflow uses JDK 17, Android SDK 35 and Gradle 8.9.

## How actions work

```mermaid
flowchart TD
    A[Speech or text] --> B[Match supported commands]
    B --> C{Review next step}
    C -->|Cancel| D[Clear pending actions]
    C -->|Android| E[Accessibility action]
    C -->|Desktop| F[Local launcher or browser]
    E --> G[Check the visible result]
    F --> G
    G -->|More desktop steps| C
```

The command parser is rule-based. The preview stays local and does not drive the pointer or interpret pixels. Android runs one action at a time. Speech providers may process audio or spoken text online. VoicePilot does not record sessions. The desktop activity list stays in memory. The launch result means the request was dispatched, not that an app finished opening.

## Build with us

[Contribution guide](CONTRIBUTING.md) · [Open issues](https://github.com/venkata-sai-01/VoicePilot/issues) · [Report a problem](https://github.com/venkata-sai-01/VoicePilot/issues/new)

The most useful reports include your OS, speech language, a fictional command, expected behavior and observed behavior. Remove personal data. The next priorities are broader command vocabularies, physical device testing and accessible feedback. If the project helps you, star it or share a reproducible example.

## Design references

Independent implementation. These projects informed design choices. Their engines and branding are not bundled.

- [Opensky](https://github.com/saadkamal/opensky) inspired voice and text entry.
- [Freefall](https://github.com/walidboulanouar/freefall) inspired separating input and action execution.
- [Browser Use](https://github.com/browser-use/browser-use) inspired browser task feedback.
- [DeskDive](https://github.com/lymvista/DeskDive) inspired explicit confirmation and interruption.
- [Parachute](https://github.com/arpitjain099/parachute) inspired local command processing.
