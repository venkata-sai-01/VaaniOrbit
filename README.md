![Vaaniqora desktop companion, a three-dimensional orange knot beside the command box](cover.svg)

# Vaaniqora for Windows

[![Builds](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/windows.yml/badge.svg)](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/windows.yml) · [Open the 8K cover](Vaaniqora-8K.jpg)

[**Try the browser workspace**](https://vaaniqora.vercel.app) · [**Download desktop source**](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip) · [Setup](SESSIONS.md) · [Builds](https://github.com/venkata-sai-01/Vaaniqora/actions)

Speak or type a task, review the steps and stop when you want to take over. Start with a blank document and ask **“Show me the File menu.”**

## Windows

1. Use Python 3.12 x64 with Tk and the Python launcher. Install Ollama and run `ollama pull qwen2.5vl:3b`.
2. Extract the desktop source ZIP to a short path such as `C:\VQ`. Run **Vaaniqora.cmd**. Alternatively, download **Windows-Setup** from the latest successful [build](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/windows.yml). The unsigned installer extracts the same runtime and asks before starting setup.
3. Select **3** to install Whisper. Reopen the launcher and choose **8** for the Windows panel. Start in Preview. During live input press Escape twice to stop.
4. Choose **7** for optional Gemini Live coaching. Only this conversation mode defaults to Gemini Live. It displays replies and cannot control the desktop. See [speech, privacy and setup](SESSIONS.md#windows-controls).

[How the engine works](ARCHITECTURE.md) · [Checksums](SHA256SUMS.txt) · [Contributing](CONTRIBUTING.md)

| Edition | How to start | Controls |
| --- | --- | --- |
| Browser | [Open workspace](https://vaaniqora.vercel.app) | Dry-run, Browser, pause, stop and phone pairing. Drive opens setup. |
| macOS | [Build the Swift menu bar app](SESSIONS.md#native-mac-panel) | Freefall popover, voice, overlays, Dry-run, Background and Drive |
| Windows 11 | Extract the ZIP and run `Vaaniqora.cmd` | Choose 8 for the Windows panel or 7 for Gemini Live coaching |
| Windows and Linux X11 | [Sessions](SESSIONS.md#vaaniqora-sessions--windows-and-linux-preview) | Floating panel with Dry-run, Background, Guide and a simulated demo |

### From a request to a checked action

The Windows and Mac launcher uses the bundled Freefall engine. Whisper transcribes speech and the planner receives screen context. The engine checks streamed commands and can ask for approval before execution. It can inspect the next frame and replan after an interruption. Use the [session guide](SESSIONS.md#model-and-voice-controls) to choose a planner, a decision model or an audio recording for a dry run.

Try **Note Draft then note Review then make checklist** on the web. Check the plan and run it in Browser mode. **Undo plan** restores the document. Editing by hand cancels pending steps and discards the undo snapshot.

**Testing.** The browser and desktop clients have separate checks. A passing build does not measure microphone accuracy, guarantee a correct model response or verify permissions on your hardware.

**Contribute.** [Report a reproducible issue](https://github.com/venkata-sai-01/Vaaniqora/issues/new) with your OS, mode, expected result and observed behavior. Remove private data before sharing logs. Voice tests in Telugu, Hindi and English are especially useful.

Vaaniqora adapts [Freefall](https://github.com/walidboulanouar/freefall/tree/a85dec96ac00fbbd59b36a1f308a3b57c9a1c16a) under its MIT license, included in the desktop ZIP. This independent build retains compatibility names for older packages. Install updates from this repository.
