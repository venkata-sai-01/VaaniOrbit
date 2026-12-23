# VaaniOrbit 0.7 · Operator guide

For the new floating Windows or X11 controller, start with [Live mode](LIVE.md).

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

## Advanced studio

Use Python 3.12 in a fresh virtual environment. In PowerShell use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1`. On macOS or Linux use `python3 -m venv .venv` and `source .venv/bin/activate`. Then run these commands in the extracted desktop folder.

```sh
python -m pip install -r advanced.txt
python -m playwright install chromium
python gateway.py
```

Select **Load fictional listing**, enter Python and SQL, then select **Check Bengaluru criteria**. FastAPI accepts local requests and a WebSocket reports the LangGraph result. Change the salary threshold to 6 to see why a 5–6 LPA range needs review. You can load a local TXT, DOCX or text PDF up to 5 MB. The reader checks the first ten PDF pages and extracts a fixed vocabulary. Review detected skills before drafting. Scans and tables may be incomplete.

### Assisted application in a separate Chrome window

Run `python career.py "path/to/resume.pdf"` in the activated environment. The default search is BCA 2027 fresher jobs in Bengaluru. Use `--minimum 6` for a higher LPA floor. The assistant starts a fresh Chrome or Chromium window. Pick a real listing in that window, return to the terminal and press Enter to select its tab. After checking the criteria, choose a visible Apply link or the current page. Only type FILL if the destination and values are correct. A website may save fields immediately. Finish the application yourself. CHECK reads the current page for receipt or failure phrases. A receipt phrase alone cannot establish employer acceptance. Verify the submission in the employer portal. This terminal flow is separate from the voice search.

### Optional providers

Install only the packages for the features you intend to try. Models and GPU drivers are separate downloads. Verify the source and applicable license before use. Test with fictional content first. Dependencies may download weights on first use.

| Feature | Setup | Use |
| --- | --- | --- |
| Local microphone | `pip install faster-whisper` with integrated Silero voice detection. VAANI_WHISPER defaults to small. Set VAANI_CUDA=1 only with a compatible CUDA runtime. | Choose English, Hindi or Telugu and press Whisper. Finish within 15 seconds. Escape discards the pending result. Browser Speak uses its own provider. |
| Local voice | `pip install piper-tts`. Set VAANI_PIPER to a trusted .onnx voice with adjacent .onnx.json configuration. | Read a note of 1–500 characters with Piper. |
| Screen preview | Select a non-sensitive window in a WebRTC-capable browser. | WebRTC monitor mirrors the selected stream between two peers on this computer. Stop ends both. No remote pairing. |
| Ollama | Pull qwen2.5vl:3b, gemma3:4b or qwen3:4b. | Select a model. Qwen 3 is text only. Other providers below require a frame. |
| OCR | Install Pillow, paddlepaddle, paddleocr 3.x and opencv-python. | Select PaddleOCR to extract English labels. |
| Icon rectangles | Install Pillow, numpy and opencv-python. Set VAANI_ICONS to a single-class 640px YOLO ONNX export such as a compatible OmniParser icon detector. | Highlights candidate controls in the preview. No caption model is included. |
| Florence 2 | Install Pillow, torch and transformers with Florence2ForConditionalGeneration support. Set VAANI_FLORENCE to a compatible local model directory. | OCR only. |
| UI-TARS | Install Pillow and supply a compatible local vision server on 127.0.0.1 port 8000 at /v1/chat/completions. Set VAANI_TARS to the served model ID. | Advice only. |
| Desktop input | Follow the basic Tesseract and requirements.txt instructions, then run `python gateway.py --control`. Optional VAANI_CAPTURE values are mss or dxcam (Windows) with the corresponding package installed. | Try “shortcut find”, “shortcut select all”, “drag right” (100 pixels) or “windows labels” with pywinauto. Use one display with standard scaling. Confirm individually. A drag can change files or selections. |

### Optional history tools

Start with --history. Run `pip install qdrant-client`, `ollama pull bge-m3`, then `python memory_sync.py --find "open a folder"`. This searches recent action categories in a temporary Qdrant index. The index disappears on exit.

For a separate opt-in export, inspect schema.sql and run it once in your own new Supabase PostgreSQL project. Create a regular account in that project. Install supabase with pip. Set VAANI_SUPABASE_URL to the project HTTPS URL and VAANI_SUPABASE_PUBLISHABLE to its publishable key. Never use an admin key. Run `python memory_sync.py --sync`. Review the destination and counts before typing SHARE and signing in locally. This replaces your row with category counts for the latest 20 entries. Clearing local history leaves this cloud row in place. Delete the row separately in the project dashboard. No cloud project is provisioned by the app.

## Android screen activity

Choose Screen activity and approve a share. Android MediaProjection samples brightness changes for up to one minute. Stop from the app, system indicator or notification. This experiment has no semantic vision model and uses a separate permission from accessibility controls.

## Web studio 0.6

Open [VaaniOrbit](https://vaaniorbit.vercel.app) on your phone or computer. Select **Demo video** for the recorded 23-second example. For a hands-on test, choose **Try an example**, **Compare & draft**, then **Run plan**. Press **Pause** between steps, inspect the results and resume. The document can be edited, read aloud and downloaded as TXT. Clear removes work from the current tab.

- Press the microphone and try “note Practice Python”, “గమనిక రేపు చదవాలి” or “नोट कल पढ़ना” with the matching language. Speech recognition depends on browser support and can send audio to the browser provider. The optional wake phrase filters recognized transcripts while listening. It does not listen in the background.
- Search opens a Google query in a separate tab after review. The browser studio cannot read search results from other tabs. Paste the listing and import a TXT résumé, or use the separate desktop career tool for PDF and DOCX.
- History lists completed steps while the tab is open. A one-time reminder runs only in this tab and may be delayed by browser sleep. Stop cancels reminders. Only voice settings can be saved across reloads, with permission.
- Screen preview requires browser support and explicit selection. It checks for pixel changes and allows manual markers. Use coach.py for model-based guidance. The website cannot operate OS settings, launch local apps or attach files to another site.

### Phone to PC

Open the site on both devices. Use **Pair** on a trusted network. Create an offer on the PC, privately transfer the full outgoing code to the phone and select **Make answer** there. Transfer the phone's answer back into the PC's incoming box and select **Connect**. Keep both tabs open. Codes contain network information. Verify the recipient and never post them publicly.

The phone can send a spoken or typed proposal. On the PC, choose **Review incoming command** and inspect the steps before pressing **Run plan**. The WebRTC data channel returns basic progress only. No remote desktop, audio or video is transmitted. Select **Disconnect** or **Stop** to end pairing. No relay is configured, so different networks, guest Wi-Fi or browser privacy settings can prevent a connection.

### Local tools

- For office exports run `python -m pip install -r office.txt` then `python workbench.py outline.txt --office new-folder`. Use a UTF-8 title line followed by one paragraph per line. The tool creates a Word report, a workbook with a word-count chart and a presentation. It accepts up to 50 nonempty lines of 500 characters each. Slides use the first ten sections and up to 240 characters each. Existing folders are refused.
- For local code suggestions run `python workbench.py example.py --review deepseek-r1:7b` or select qwen3:4b with Ollama. For a running local llama.cpp server at 127.0.0.1 port 8080 use `--review llama.cpp`. The tool sends the chosen file to that local server and prints suggestions. Inspect code yourself before changing or running it.
- For screen coaching install mss and Pillow, then run `python coach.py` to list displays. Start Ollama with qwen2.5vl:3b and run `python coach.py --monitor 1 --count 5 --goal "Explain the next step"`. Type SHARE only after hiding private windows. Ctrl+C stops sampling. The tool skips unchanged samples and never sends pointer input. Keep the input controller on a single primary display.
- The desktop career tool now asks for a separate UPLOAD confirmation if it finds one visible file field marked for a résumé. A site may immediately receive the file. After a manual submission, CHECK reads page text. SAVE stores just the hostname, UTC time and status message in ~/.vaaniorbit/receipts.sqlite3. Delete that database separately to erase those entries. Verify receipts on the employer site.

### Hosting

The website is a static build. Run `node build-site.mjs` then `python -m http.server 8080 --bind 127.0.0.1 --directory public` and open http://127.0.0.1:8080. Vercel uses vercel.json. The production project was deployed from the web files directly. Future GitHub pushes require redeployment unless you connect Git integration. For Docker use `docker build -t vaaniorbit-web .` then `docker run --rm -p 127.0.0.1:8080:8080 vaaniorbit-web`. Native desktop, Android and AI providers run separately. The Docker recipe has not been runtime-tested.
