# Contribute to VoicePilot

Start with a small change and describe one user-visible outcome. English, తెలుగు and हिन्दी examples are welcome.

1. Fork this repository and create a topic branch. Keep changes focused.
2. Run `python test_voicepilot.py`. For UI work, install Playwright in a virtual environment with `python -m pip install playwright` and `python -m playwright install chromium`, then run `python test_ui.py`. The screenshot is a test output.
3. Android contributors can extract VoicePilot.zip and run `bash tests/run.sh` inside VoicePilot with JDK 17. To make an Android change reviewable, include the changed source as a readable diff alongside the updated ZIP. Keep VoicePilot/ as the archive root and update the digest in .github/workflows/android.yml. Never include local.properties, signing keys or build outputs.
4. Open a pull request with the OS, browser or Android version, expected behavior, actual behavior, and tests run. CI checks the desktop app on Linux, Windows and macOS. Launch calls are simulated. Mention real-device testing separately.

## Good first contributions

- Test one Telugu or Hindi command with a real speech provider. Share the anonymized transcript and expected command.
- Improve keyboard focus visibility or narrow-screen layout. Include before and after screenshots with fictional data.
- Add a Linux editor to the fixed launch list, plus a test for the missing-app fallback.

Keep capture optional and visible. Never add arbitrary shell commands, silent background recording, automatic sending or permission changes. Do not post names, recordings, private screen images or credentials. Report sensitive problems privately to the maintainer. Treat other contributors respectfully.
