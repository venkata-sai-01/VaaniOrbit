# VaaniOrbit Live · laptop guide

[Download the desktop kit](https://github.com/venkata-sai-01/VaaniOrbit/raw/refs/heads/main/VaaniOrbit-Desktop-0.9.1.zip) · [Watch a desktop run](https://vaaniorbit.vercel.app/laptop.mp4) · [Checksums](SHA256SUMS.txt)

Live is a floating local controller for one visible window at a time. Test it on the practice form first. It can type into the wrong field or click an unintended control if focus, layout or recognition is wrong. Keep confidential data, consoles, payment pages, accounts, system settings, file managers and destructive actions out of the target. Use ordinary user privileges.

## Windows 11

**Full setup on x64** · Extract the ZIP to a writable directory. Review and run **Install-AI.cmd**. It tries the Python 3.12 launcher, uses Windows Package Manager for missing Python or Ollama, creates .live-env and installs the Python requirements. Review the prompts. Allow several GB for downloads. If WinGet is unavailable, install Python 3.12 with Tk and the launcher and Ollama manually, reopen the folder and retry. Stay online through setup.

The installer loads Whisper tiny on silence, asks Qwen3 1.7B for a pointer plan and asks Qwen2.5-VL 3B to identify a red rectangle. No microphone or desktop is needed for these model checks. If all pass, Live opens. Start at step 3 below. For subsequent launches keep Ollama running and open **Start-Live.cmd**. To retry one check from PowerShell in the extracted directory, run `./.live-env/Scripts/python.exe ai_setup.py --only speech`, replacing speech with text or vision as needed. Slow hardware may time out. If a model fails you can still use typed practice.

**Typed practice and first run**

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

## Local controls in 0.9.1

- Try “స్క్రీన్ చదవండి” or “स्क्रीन पढ़ें” to preview reading the screen. Try “ప్రాక్టీస్ చూపించు” or “अभ्यास दिखाओ” to point to the Practice button. Join supported steps with then, తర్వాత or फिर. The vocabulary is in action_lab.py. Target labels remain English. Entering literal text uses the existing restricted English command.
- With Whisper enabled, sound above the input threshold can interrupt pending work before transcription. A 40 ms audio block is a sampling interval. Noise can trigger a pause. A quiet voice may go undetected. Use Stop or Esc for reliable manual cancellation. A recognized stop command also releases the pin. Confirm the new preview before resuming.
- On Windows, type “open notepad” or “open calculator”, choose **Open app** and confirm. Pin the new window manually. Choose **Controls** and focus the pinned window for a Windows UI Automation button inventory. No click is issued by this inspection.
- **Watch OCR** requests 30 captures per second by default. Set VAANI_FPS from 1 to 60. VAANI_CAPTURE selects pillow, mss or optional dxcam on Windows with the dxcam package. DXcam may return no frame when nothing changes. This setting affects Watch OCR. The UI samples up to four previews per second and drops stale OCR frames. It does not stream video to a model.
- **Read advice** uses piper-tts on Windows with VAANI_PIPER set to a licensed local ONNX voice alongside its JSON configuration. Turn off Whisper first. Playback may finish after Stop. For llama.cpp select llama.cpp with a trusted local chat server on port 8080. Guide uses Qwen-VL for text-only planners.
- Automatic retries apply only to observations. Sending, purchases, destructive commands and final submissions are outside the routine vocabulary. Handle sensitive tasks yourself. A label alone cannot guarantee the effect of a click.
- Existing optional studio providers and memory settings are in GUIDE.md. Pair only exchanges reviewed browser suggestions and coarse progress. Never send passwords or confidential text.

## Speech and local AI

- For speech alone run Enable-Whisper.cmd after typed setup. For Linux install PortAudio and use `pip install -r speech.txt` in your environment. First use downloads model weights. Select en, hi or te and **Whisper on/off**. Speak one short instruction at a time. Live buffers audio in memory while transcribing. It splits on roughly 0.4 seconds of quiet or eight seconds per clip. Background noise or quiet speech may affect detection. A full queue stops recognition. A recognized Stop, ఆపు or रुको requests cancellation. See the supported commands above. Longer instructions can be split. The panel does not listen when the mic is off. Windows dictation into the command field is an alternative.
- Set VAANI_WHISPER to a supported model name or local directory before launch. VAANI_CUDA=1 opts into compatible NVIDIA hardware. The default is CPU. No GPU is required for the practice routine.
- **Watch OCR** captures for up to five minutes and refreshes recognized text on changes. The live routine separately refreshes the preview up to ten times per second when capture permits. OCR and model speed depend on hardware.
- **AI plan** uses Ollama on 127.0.0.1 port 11434. Setup installs qwen3:1.7b for text plans and qwen2.5vl:3b for image-based proposals. Enter a short goal, select AI plan, focus the pinned window, then inspect every proposed step. The planner cannot generate typing, arbitrary coordinates or executable code. A proposal needs separate approval.
- **Guide** requests one image-based explanation or annotation. Select Qwen VL or another image provider described in GUIDE.md. Guide automatically uses Qwen2.5-VL when a text-only Qwen3 model is selected. UI-TARS advice and icon boxes do not authorize clicks. The marker is drawn on the local preview. Only use trusted local model servers.
- Screen content and microphone buffers are processed in memory by Live. A local model server or third-party dependency may keep its own logs. No browser pairing is required. The website pairing feature exchanges browser proposals only and never calls the Live controller.

After practice, open a fresh Practice window and pin it. Choose English and toggle Whisper on. Say “point practice” and pause. Check the transcription and the single proposed step before approving. For AI plan, enter “Move the pointer to Practice without clicking” and inspect the returned plan. For Guide, ask “What button is visible?” Use Stop to end the session.

## Scope

Live is an independent implementation of reviewed screen interaction. It does not reproduce proprietary continuous multimodal inference. Open apps manually before pinning. For the separate guided job search and application workflow use career.py as described in GUIDE.md. Real applications, protected windows, unsupported languages and high-DPI layouts require individual testing.


## Goal navigation

Use the text field or English Whisper input. Try **find complete using next or view** in the Route practice window. The target is one to six English words or numbers. Choose up to four distinct labels from next, previous, back, home, help, view and about, in priority order separated by “or”. The preview lists the controls and goal. Approval applies to that run only. A label may be selected several times on different pages.

The controller looks for a stable OCR reading, checks whether the goal is visible, selects a unique matching control and rechecks its position before clicking. It stops after six clicks or at the next check after 90 seconds. It stops on an unexpected screen, repeated state, ambiguous target, detected sensitive words, loss of focus or pointer takeover. It retries visual observations only. Use Esc on Windows or Stop. Detection can be wrong. An approved label can have unintended effects. Avoid accounts, forms, installers, payments and any window containing sensitive information. The goal check only verifies visible text.

## Full verification

In GitHub Actions select VaaniOrbit builds and Run workflow on main. A push with [full] in the head commit message also requests all jobs. This includes local vision, native builds, model checks, the small adapter training experiment and Windows packaging. Ordinary commits and pull requests keep the shorter checks. Use the Windows-Setup artifact from the matching successful full run for an unsigned executable. GitHub artifact downloads require sign-in and have limited retention. The desktop ZIP is public and includes Install-AI.cmd.

A green run records success on the included test cases. The suite does not measure equivalence to Skydive, arbitrary desktop autonomy, or physical microphone performance.
