# Windows controls

Use the current [desktop source](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip). Install Python 3.12 x64 with Tk and the Python launcher, then Ollama. Run `ollama pull qwen2.5vl:3b`. Extract into a short new folder and open **Vaaniqora.cmd**. Setup needs internet and several GB. Reopen the launcher for each session.

| Option | How to use it |
| --- | --- |
| 1 | Microphone with partial transcription. Choose en, hi, te or automatic, then speech model and interval. |
| 2 | One typed request with a model of your choice. |
| 3 and 4 | Download Whisper small, then run diagnostics. |
| 5 | Queue up to five typed requests. |
| 6 | Test a recorded request in preview. |
| 7 | Gemini Live guidance. A separate cloud service receives your microphone. Type MIC for audio alone or SCREEN to also send changed primary display images at up to one per second. Ctrl+C ends sharing. No desktop input tools are enabled here. |
| 8 | Windows panel for local voice or text tasks. The panel closes once you hand off to the console for execution and approval. |

**Voice configuration.** Enter accepts local Whisper small and a one-second partial interval. Other intervals are 0.5 and 2 seconds. For turbo, run `.session-env\Scripts\freefall.exe speech-model install whisper:turbo` after setup. For hosted recognition enter `openai:model`, `gemini:model` or `deepseek:asr` with an available transcription model. Set the matching OPENAI_API_KEY, GEMINI_API_KEY or DEEPSEEK_API_KEY privately in the local environment. Hosted transcription may send multiple audio clips per utterance. Cloud providers can charge for use. Choose a supported live model for your account if the bundled default is unavailable.

**Desktop control.** Full desktop preview can see your screen. Hide private content first. Use a blank editor and try “Show me the File menu.” Review prompts in the console. Live mode can type and click. Press Escape twice to stop or Ctrl+C to exit. Close the app before deleting its extracted folder. Model caches are separate.

**Integrations.** With the full environment installed, use `.session-env\Scripts\freefall.exe mcp` as a local stdio server only with a trusted MCP client. For one-app Windows control use Sessions below, which starts its own Python asyncio WebSocket service on loopback. Full desktop mode runs the Python loop directly.

# Native Mac panel

The source ZIP now includes an adaptation of the Freefall Swift menu bar app. Use a Mac with Apple silicon, macOS 14 or later, Swift 6 with the macOS SDK and Python 3.12. Extract into a fresh folder and open Terminal there. Review the scripts first. This local build uses ad hoc signing.

```sh
chmod +x app/scripts/bundle.sh
FREEFALL_SIGNING=adhoc sh scripts/install.sh
open app/build/Freefall.app
```

The bundle keeps its internal filename. Look for **Vaaniqora** in the panel. Pick your provider and speech settings. Start in Dry-run on a disposable document. Background binds to a single app. Drive can move the pointer and type across applications. Grant permissions only when needed and use the Stop control to interrupt. Cloud providers may process screen and voice data. This build uses a separate Vaaniqora brain path and disables upstream update checks for its bundle ID. Some engine labels, resources and configuration still use Freefall names. Avoid running both distributions together. This is source for a local build, without a notarized installer.

# Vaaniqora · Full desktop preview

Use option 5 for an ordered list of up to five instructions. Enter one task per line and finish with a blank line. Check the list and choose preview first. Option 1 offers en, te, hi and automatic language selection. Recognition varies by device.

1. Download and extract the [source ZIP](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip). Use Python 3.12 and a fresh directory. Install and start Ollama, then run `ollama pull qwen2.5vl:3b`. Downloads require internet and several GB.
2. Windows 11 users can run **Vaaniqora.cmd**. On macOS with Python 3.12 run `python3.12 session_setup.py --full` once and `.session-env/bin/python vaaniqora.py` to launch. Allow screen capture, microphone and accessibility only as needed.
3. Run option 4 for diagnostics. For speech, use option 3 once to download Whisper small, reopen and choose 1. Choose 2 for text. Type **preview** first. Ask where to find the File menu in a blank document.
4. Full desktop shares the visible desktop with the configured model. Close sensitive content and review environment overrides before starting. For actual input, choose **live** and confirm again when prompted. Stay present. Double Escape stops live control. Ctrl+C exits. Review each sensitive action yourself. Model decisions can be wrong.
5. Full desktop runs the upstream Python CLI, separate from the one-app client below. Hardware, microphone accuracy and live actions need local verification. Use separate extracted folders for the two setups to isolate Python dependencies.

# Vaaniqora Sessions · Windows and Linux preview

Speak or type a task, select a running application, then review the destination and mode. A local Python planner and a native Rust client exchange screen changes, application controls, commands and feedback. Stop closes the client. Use a test document with no personal data.

## Windows 11

1. Install Python 3.12 x64 with Tcl/Tk and the Python launcher. Download **Sessions-windows-latest** from a successful [workflow run](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/windows.yml). Extract the artifact and its inner ZIP to a short directory such as C:\Orbit. The [source ZIP](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip) also works with Rust stable and Visual Studio C++ build tools.
2. Review the files, then double-click **Start-Sessions.cmd**. Setup installs Python dependencies in .session-env, builds a missing native client and runs a simulated connection check. It requires internet on first use. The binary is unsigned.
3. Select **Practice demo**. It runs a scripted model on simulated windows without a microphone, Ollama or actual input.
4. For real tasks, install Ollama, start it, then run the following once. Allow several GB of disk space.

```
ollama pull qwen2.5vl:3b
ollama pull qwen3:1.7b
```

5. Open one blank Notepad window. Choose **guide**, target **notepad** and ask “Where is the File menu?” Select **Review & start**. Read the output. For speech, select en, hi or te and choose **Dictate**. Wait for “Speak now”. Whisper small downloads on first use. Edit the five-second transcript before starting.
6. Try **dry-run** to preview plans, then **background** only for tasks you authorize in the selected application. Example “Type hello in the blank document”. Keep the app visible. Some apps refuse background input. Requests needing extra confirmation can be refused. Stop from the panel or press Escape with it focused. Actions already sent cannot be undone.

## Linux X11

Install Python 3.12 with venv and Tk, PortAudio, and an X11 session. Use the Sessions-ubuntu-latest artifact or add Rust stable and a C compiler for a source build. From the extracted folder run `python3.12 session_setup.py`, then `.session-env/bin/python orbit_session.py`. Use the name of a running test app. Wayland capture is outside this build.

## Scope and provenance

The native client receives the task as a process argument. Avoid secrets. Real sessions send app images, accessible text and task data to local Ollama. Keep the panel and private content outside the target. Dictation captures a single utterance, without continuous voice streaming. Local model responses can be slow or wrong. The demo verifies integration only. Model accuracy and real-device behavior require separate testing.

This independent VaaniOrbit launcher uses the supplied Freefall 0.3.1 MIT Python runtime, protocol and Rust client sources. Freefall contributors retain their copyright. See LICENSE inside the archive. The original internal executable and package names remain for compatibility. The upstream Swift UI, release automation and updater are not used by this launcher. The existing VaaniOrbit macOS launcher and Chrome editions remain separate.

## Model and voice controls

On Windows or macOS, the full desktop launcher asks for three settings after you enter a task.

1. Press Enter for `ollama:qwen2.5vl:3b` or enter your installed vision model as `ollama:model`. For cloud planning, supply a supported vision model with the prefix `openai:`, `anthropic:`, `gemini:` or `openrouter:`. Configure the provider key locally in your environment. Never type a key into the model prompt. Cloud use requires typing SHARE and can send screenshots, task text and prior actions even during preview. Check any custom service endpoints before starting.
2. Press Enter for offline rules or use `structured:ollama:qwen3:4b` after running `ollama pull qwen3:4b`. Choose a model that reliably returns JSON. The planner and decision model can require additional RAM when loaded together.
3. Set a turn limit from 1 to 20 per task. Defaults are 6 for preview and 10 for live input. A turn may include several actions.

For repeatable speech checks, install Whisper with option 3 and use option 6 with your own mono PCM16 16 kHz WAV up to 60 seconds. This path always previews. Compare transcripts across languages using separate recordings. Use option 1 for the microphone. Partial voice decisions depend on the speech backend. The launcher runs a task or queue and exits. The Mac menu panel provides the persistent session UI.

For the web workspace, Browser mode supports a limited command grammar. The progress strip shows the current phase. Check the resulting document yourself before exporting. Undo affects edits in the current tab only. It cannot reverse a search, spoken audio or native desktop input.
