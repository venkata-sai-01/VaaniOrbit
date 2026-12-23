# VoicePilot for Android

A push-to-talk Android 10+ prototype for one action at a time. It uses Android's speech recognition activity and accessibility controls. No AI account or API key is needed. This is an independent implementation inspired by voice control. It has no Skydive integration, visual reasoning, wake word or autonomous task chains.

## Get a test build

If you have the source ZIP on Windows, extract it. To publish a new public repository, install Git and GitHub CLI, open PowerShell in the folder containing this README and run the commands below. Skip this block if the repository already exists. Check the account shown by gh before creating the repo. Use a fresh folder with only these project files.

```powershell
gh auth login
gh auth status
gh auth setup-git
git init -b main
git add .github .gitignore app settings.gradle tests README.md
git diff --cached --stat
git commit -m "Add Android voice controls and debug build"
gh repo create VoicePilot --public --source=. --remote=origin --push
```

If Git asks for your identity, configure your Git name and verified or GitHub noreply email, then retry the commit before creating the repo. If the name is already taken, choose a new name. Never push to an unrelated repo.

1. Open the repository on GitHub. Select Actions → Android debug APK → the run for your commit. If Actions is disabled, review the workflow before enabling it and starting Run workflow.
2. Wait for a green check. Download VoicePilot-debug under Artifacts while signed in. Extract the ZIP and copy app-debug.apk to your phone. A failed build has no usable APK. Inspect the failed step's log.
3. Alternatively, install JDK 17, Gradle 8.9 and Android SDK platform 35 with build tools 35.0.0. Set ANDROID_HOME to the SDK directory. Run `gradle :app:assembleDebug` at the project root. Find the APK in app/build/outputs/apk/debug. No Gradle wrapper is bundled.
4. On your unlocked phone, open only the APK built from your reviewed source. If you trust the build, allow installation for that file manager temporarily and revoke it afterwards. A new CI runner can sign with a different debug key. Uninstall the old test build first if Android reports a signature mismatch.

## First session

1. Open VoicePilot. Review the access notice. Tap Enable or disable in Accessibility. Under downloaded or installed apps, select VoicePilot and enable the service only if comfortable with its access. If Android blocks restricted settings, stop and review [Android's guidance](https://support.google.com/android/answer/12623953).
2. Return to VoicePilot. A floating Speak button should appear. Hold it to move it between sides. Tap it and say “Tap Practice” in English. Allow your speech provider to use the microphone if prompted.
3. Check the preview and current screen. Tap Run within 15 seconds. Expect “Tap worked”. Cancel discards the action. Repeat with each test below.
4. Turn VoicePilot off in Accessibility after testing. The floating control should disappear. Uninstall from Android Settings to remove the app.

| Say | Expected after Run |
| --- | --- |
| Open Calculator | Launches an installed app with that exact launcher name |
| Go home | Shows the launcher |
| Recent apps | Opens the overview |
| Go back | Performs Android Back |
| Scroll down or Scroll up | Moves a single accessible scroll area forward or backward |
| Tap Practice | Activates a unique visible clickable label in VoicePilot |
| Type Hello Tirupati | Replaces all text in the focused practice field. Tap the field first |

## Checks and limitations

- Run `bash tests/run.sh` using JDK 17 and Bash. The checks cover parsing and exact labels. The workflow also compiles the Android APK. Device tests remain manual.
- Test Cancel and the 15-second timeout with Go home. Neither should navigate. Say “send message” and verify no action runs. Check that duplicate labels are refused.
- If speech fails, check that an English speech recognizer is installed and enabled. It may require network access. VoicePilot itself declares no internet or microphone permission and does not save transcripts. The external speech provider may process audio online.
- Accessibility can inspect other apps and act on your behalf. Never use this on payment, password, permission or other sensitive screens. A confirmed tap can have real consequences. The app checks for a locked device and skips fields marked as passwords. Screen content can change before Run.
- A changed window, multiple scroll containers, missing accessibility labels or a very large screen tree may prevent actions. Some phones restrict overlays or activity launches. Try the practice screen first.
- Development plan: verify the APK build, test the practice screen on a real phone, then check navigation in Calculator and a long list. Record Android version, recognizer and pass/fail per command before adding Telugu aliases or multi-step actions.

[Android accessibility service reference](https://developer.android.com/reference/android/accessibilityservice/AccessibilityService) · [Voice input reference](https://developer.android.com/reference/android/speech/RecognizerIntent)
