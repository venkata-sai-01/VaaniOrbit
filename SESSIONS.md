# VaaniOrbit Sessions · Windows and Linux preview

Speak or type a task, select a running application, then review the destination and mode. A local Python planner and a native Rust client exchange screen changes, application controls, commands and feedback. Stop closes the client. Use a test document with no personal data.

## Windows 11

1. Install Python 3.12 x64 with Tcl/Tk and the Python launcher. Download **Sessions-windows-latest** from a successful [workflow run](https://github.com/venkata-sai-01/VaaniOrbit/actions/workflows/android.yml). Extract the artifact and its inner ZIP to a short directory such as C:\Orbit. The [source ZIP](https://github.com/venkata-sai-01/VaaniOrbit/raw/refs/heads/main/VaaniOrbit-Sessions.zip) also works with Rust stable and Visual Studio C++ build tools.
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

This independent VaaniOrbit launcher uses the supplied Freefall 0.3.1 MIT Python runtime, protocol and Rust client sources. Freefall contributors retain their copyright. See LICENSE inside the archive. The original internal executable and package names remain for compatibility. The upstream Swift UI, release automation and updater are not used by this launcher. The existing VaaniOrbit macOS launcher, Android and Chrome editions remain separate.
