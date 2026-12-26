![Vaaniqora desktop companion, a three-dimensional orange knot beside the command box](cover.svg)

# Vaaniqora

[![Builds](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/android.yml/badge.svg)](https://github.com/venkata-sai-01/Vaaniqora/actions/workflows/android.yml) · [Open the 8K cover](Vaaniqora-8K.jpg)

[**Try the browser workspace**](https://vaaniqora.vercel.app) · [**Download desktop source**](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-Sessions.zip) · [Setup](SESSIONS.md) · [Builds](https://github.com/venkata-sai-01/Vaaniqora/actions)

Speak or type a task, review the steps and stop when you want to take over. Start with a blank document and ask **“Show me the File menu.”**

| Edition | How to start | Controls |
| --- | --- | --- |
| Browser | [Open workspace](https://vaaniqora.vercel.app) | Dry-run, Browser, pause, stop and phone pairing. Drive opens setup. |
| macOS | [Build the Swift menu bar app](SESSIONS.md#native-mac-panel) | Freefall popover, voice, overlays, Dry-run, Background and Drive |
| Windows 11 | Extract the ZIP and run `Vaaniqora.cmd` | Full desktop CLI with preview and explicit live approval |
| Windows and Linux X11 | [Sessions](SESSIONS.md#vaaniqora-sessions--windows-and-linux-preview) | Floating panel with Dry-run, Background, Guide and a simulated demo |

### From a request to a checked action

The Windows and Mac launcher uses the bundled Freefall engine. Whisper transcribes speech and the planner receives screen context. The engine checks streamed commands and can ask for approval before execution. It can inspect the next frame and replan after an interruption. Use the [session guide](SESSIONS.md#model-and-voice-controls) to choose a planner, a decision model or an audio recording for a dry run.

Try **Note Draft then note Review then make checklist** on the web. Check the plan and run it in Browser mode. **Undo plan** restores the document. Editing by hand cancels pending steps and discards the undo snapshot.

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

Try **Create checklist → Review in Browser mode → Run plan**. Pause or stop while the steps run. Editing the note cancels pending steps. Voice input accepts “stop”, “pause” and “resume” while recognition is active. Selecting Screen opens the panel and you choose whether to share a window. The web app has no system-wide input access.

[Open workspace](https://vaaniqora.vercel.app) · [Watch a practice desktop](https://vaaniqora.vercel.app/laptop.mp4) · [Contribute](CONTRIBUTING.md)

## Speech benchmark

The keyword training check trains a small convolutional network from scratch with Pete Warden’s Google Speech Commands [TensorFlow mini subset](https://www.tensorflow.org/tutorials/audio/simple_audio), distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It transforms audio into log mel spectra, separates speakers by a stable hash and holds out about one fifth for evaluation. Download the Vaaniqora-keyword-model artifact for weights, confusion matrix, labels and instructions in the script. With PyTorch installed, run `python voice_benchmark.py sample.wav` beside weights.pt for a one-second mono 16 kHz PCM16 clip.

The classifier always chooses one of eight English words. Use it for evaluation only. It cannot reject arbitrary speech or silence reliably. It does not replace Whisper, the visual planner or manual Stop.

## Desktop

[Installation and verification](SESSIONS.md) · [Classic setup](LIVE.md) · [Checksums](SHA256SUMS.txt)

## Android

[Android preview](https://github.com/venkata-sai-01/Vaaniqora/raw/refs/heads/main/VaaniOrbit-0.5.apk) is a separate older build. The current browser supports phone pairing for proposals that you review on the computer.
