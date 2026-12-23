# VaaniOrbit Live · laptop guide

[Download the desktop kit](https://github.com/venkata-sai-01/VaaniOrbit/raw/bca0221807683a6313643a1ca2cb45b35eda0e0c/VaaniOrbit-Desktop-0.7.zip) · [Watch a desktop run](https://vaaniorbit.vercel.app/laptop.mp4) · [Checksums](SHA256SUMS.txt)

Live is a floating local controller for one visible window at a time. Test it on the practice form first. It can type into the wrong field or click an unintended control if focus, layout or recognition is wrong. Keep confidential data, consoles, payment pages, accounts, system settings, file managers and destructive actions out of the target. Use ordinary user privileges.

## Windows 11

1. Install 64-bit Python 3.12 with Tk and the Python launcher. Verify with `py -3.12 --version`. Use Extract All on the ZIP. Keep the files together in a writable folder.
2. Open Start-Live.cmd after reviewing it. It uses pip to install dependencies from requirements.txt into .live-env. The first start requires internet. Later starts reuse that environment. Windows uses the bundled RapidOCR models when the Tesseract executable is absent from PATH.
3. Place the floating panel beside the target. Use a single primary screen at standard scaling. Keep the entire target window visible, uncovered and restored. A pin identifies the current window and its client rectangle. Pixels are read from the screen, so overlapping content will also be visible.
4. Click **Practice**. Select **Pin in 4s** and click inside the empty text field in the practice window. Check the name and preview after the countdown.
5. Select **Preview steps**. Review the command **type hello then click practice then wait for complete**. Choose **Run approved plan** and focus the empty field again before the countdown finishes. Leave the mouse still. Watch the field fill, the pointer move and the button change to Complete.
6. Press **Stop** to release the preview. Close the practice window. Open a new one for each test. Stop cannot undo changes.

If installation fails, review the console error and retry from a fresh extracted folder. Avoid changing security settings to run scripts. A manual setup in PowerShell is also available.

```powershell
py -3.12 -m venv .live-env
.\.live-env\Scripts\python.exe -m pip install -r requirements.txt
.\.live-env\Scripts\python.exe live.py
```

## Linux X11

Use Python 3.12 with Tk, Tesseract English data and the system image capture support needed by Pillow. Create a virtual environment, install requirements.txt and run `python live.py`. The active window must be reported correctly by X11. Window managers vary. The new floating controller targets Windows and X11. For macOS or other desktops try the existing [browser-based local studio](GUIDE.md).

## Commands and review

| Command | What the controller checks |
| --- | --- |
| type hello | Types a literal into the focused field and checks for newly visible text |
| point help | Finds a single matching OCR label and moves the pointer |
| click next then wait for details | Checks the label twice, clicks once and looks for the requested text |
| read screen | Extracts visible words into the panel |
| wait for complete | Checks the pinned window up to four times |

Join up to six steps with “then”. Available pointer labels are practice, next, back, previous, help, home, view, about, search and refresh. Typing must be first and is limited to 60 basic English characters, digits, spaces, commas, hyphens or periods. It does not press Enter. OCR looks for visible text anywhere in the rectangle. A matching phrase is a clue, not proof of a specific change. If there is no explicit wait, a click checks for changed visible words. Only observation retries automatically. Input is never repeated on a failed check. Review the window before trying again.

**Stop and takeover** · Press Esc on Windows or use the panel Stop button. On X11, Esc is local to the panel. During execution, moving the pointer or changing the active window interrupts pending input at the next check. An in-flight input, screen capture or model request may finish. A late result is discarded. Keep the panel visible and do not rely on voice as an emergency stop.

## Speech and local AI

- Run Enable-Whisper.cmd after the first launch, then reopen Live. On Linux install sounddevice, PortAudio and faster-whisper separately. First use downloads model weights. Select en, hi or te and **Whisper on/off**. Speak one short instruction at a time. The recognizer records three-second segments, pauses while transcribing and previews the resulting command. A recognized Stop, ఆపు or रुको requests cancellation. Use the supported English action words for execution. Longer instructions can be split. The panel does not listen when the mic is off. Windows dictation into the command field is an alternative.
- Set VAANI_WHISPER to a supported model name or local directory before launch. VAANI_CUDA=1 opts into compatible NVIDIA hardware. The default is CPU. No GPU is required for the practice routine.
- **Watch OCR** checks up to 60 samples and refreshes the recognized text on changes. The live routine separately refreshes the preview about five times per second when capture permits. OCR and model speed depend on hardware.
- **AI plan** uses Ollama on 127.0.0.1 port 11434. Pull qwen2.5vl:3b for image-based proposals or qwen3:4b for text planning. Enter a short goal, select AI plan, focus the pinned window, then inspect every proposed step. The planner cannot generate typing, arbitrary coordinates or executable code. A proposal needs separate approval.
- **Guide** requests one image-based explanation or annotation. Select Qwen VL or another image provider described in GUIDE.md. Qwen3 is text only. UI-TARS advice and icon boxes do not authorize clicks. The marker is drawn on the local preview. Only use trusted local model servers.
- Screen content and microphone buffers are processed in memory by Live. A local model server or third-party dependency may keep its own logs. No browser pairing is required. The website pairing feature exchanges browser proposals only and never calls the Live controller.

## Scope

Live is an independent implementation of reviewed screen interaction. It does not reproduce proprietary continuous multimodal inference. Open apps manually before pinning. For the separate guided job search and application workflow use career.py as described in GUIDE.md. Real applications, protected windows, unsupported languages and high-DPI layouts require individual testing.
