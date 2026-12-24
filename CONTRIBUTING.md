# Contribute to VaaniOrbit

Start with a small change and describe one user-visible outcome. English, తెలుగు and हिन्दी examples are welcome.

1. Fork this repository and create a topic branch. Keep changes focused.
2. Run `python test_orbit.py`. For UI work, install Playwright in a virtual environment with `python -m pip install playwright` and `python -m playwright install chromium`, then run `python test_ui.py`. The screenshot is a test output.
3. Android contributors can extract VaaniOrbit.zip and run `bash tests/run.sh` inside VaaniOrbit with JDK 17. To make an Android change reviewable, include the changed source as a readable diff alongside the updated ZIP. Keep VaaniOrbit/ as the archive root and update the digest in .github/workflows/android.yml. Never include local.properties, signing keys or build outputs.
4. Open a pull request with the OS, browser or Android version, expected behavior, actual behavior, and tests run. CI checks the desktop app on Linux, Windows and macOS. Launch calls are simulated. Mention real-device testing separately.

## Good first contributions

- Test one Telugu or Hindi command with a real speech provider. Share the anonymized transcript and expected command.
- Improve keyboard focus visibility or narrow-screen layout. Include before and after screenshots with fictional data.
- Add a Linux editor to the fixed launch list, plus a test for the missing-app fallback.

Keep capture optional and visible. Never add arbitrary shell commands, silent background recording, automatic sending or permission changes. Do not post names, recordings, private screen images or credentials. Report sensitive problems privately to the maintainer. Treat other contributors respectfully.

## Inference and desktop checks

Run `node test_inference.js` to check the bundled neural network with held-out phrases. Run `python train.py` in an isolated environment with scikit-learn 1.8.0 to regenerate model.js. Changes to the model must also update the exported weights in the Android source and pass the Java tests. Report false positives and incomplete phrases, especially in multilingual commands.

The desktop browser suite mocks external launches. The separate practical input test types into a disposable Tk window, identifies Practice by OCR, clicks it and checks for Complete. Run it only in an isolated Linux virtual display with Tesseract, Tk, Xvfb, xauth and requirements.txt installed, using `xvfb-run -a python test_vision.py --isolated`. Never run it against a live personal desktop.

## 0.4 test additions

Use `python test_core.py` and `node test_jobs.js` for local planner, history and match checks. Run `python test_browser.py` after installing Playwright Chromium. It runs the same helper code as the extension against a synthetic form. Test the popup in Chrome separately. To run real local vision checks, install Pillow, start Ollama with qwen2.5vl:3b downloaded and run `python test_local_model.py`. Only generated red and blue fixtures are processed. Manual GitHub workflow runs also run this optional check.

## 0.5 contributors

Edit the root files listed in source_layout.json, then run `python assemble.py` and refresh the corresponding ZIP from assembled. Use the extracted Android project for Gradle builds. After installing advanced.txt and Playwright Chromium, run `python -m unittest test_gateway test_career` and `python test_advanced.py`. For the native shell, install the Tauri 2 platform prerequisites, Node 22, Rust and Pillow, then run `python build_launcher.py`, `cargo test --release` and `cargo build --release`.

Useful first PRs include a fictional mixed-salary listing test, a screen-reader test for keyboard navigation or a device report for Android Screen activity. Include reproducible steps and remove identifying information.

## Web and local tools

Install Playwright and its Chromium browser, then run `python test_web.py` from the repository root. It records a fictional walkthrough and tests interruption, language parsing, 375px layout and a two-tab WebRTC exchange. Use `python test_coach.py` with Pillow for simulated screen checks and `python test_workbench.py` with office.txt installed to reopen the generated files. Physical device testing is welcome. Never include private pairing codes or real applications in a report.


## Live tests

Run python test_flight.py for deterministic tests. For interactive checks, use only a disposable X11 display with Tk, Tesseract, Pillow and requirements.txt. Run `xvfb-run -a python test_vision.py --isolated` and `xvfb-run -a python test_live.py --isolated`. The second test records the entire disposable display. Never run it on a personal session. Windows CI checks local OCR against generated pixels and attempts a gated practice window on GitHub-hosted machines.

## Local model changes

Run `python intent.py` and `python test_flight.py` from the repository root. Include held-out paraphrases and cases that must be rejected. Use only synthetic inputs or public fixtures in test reports. Keep personal transcripts and screen captures out of commits. The model workflow runs on manual dispatch or pushes with [models] in the head commit message. It downloads several GB, so use it for changes that affect inference.
