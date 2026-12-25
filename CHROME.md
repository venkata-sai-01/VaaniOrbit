# VaaniOrbit for desktop Chrome 116+

Download [the ZIP](https://github.com/venkata-sai-01/VaaniOrbit/raw/refs/heads/main/VaaniOrbit-Chrome-1.2.zip), extract it and review the source. Open `chrome://extensions`, enable Developer mode and select **Load unpacked**. Choose the folder containing manifest.json. Pin VaaniOrbit.

Open an HTTPS page and click the toolbar icon. Type **Read headings**, select Preview, check the site and select Run. Use **Set up microphone** for voice, return to the site, select a language and press Speak. Chrome may process audio online. Speech is one command at a time. Recognition only prepares a preview.

- Try **Scroll down**, **Scroll up**, **List controls**, **Highlight Careers** or **Click Next**.
- Telugu examples include కిందికి వెళ్లు and శీర్షికలు చదువు. Hindi examples include नीचे जाओ and शीर्षक पढ़ो.
- **Find complete using Next or View** checks visible page text between up to six clicks. Allowed English labels are Next, Previous, More, Show more, View, Details and Expand. Use on trusted pages only. Any site can attach unexpected effects to a button. A text match does not prove success.
- Press Stop or Escape to interrupt pending navigation. Clicks already sent cannot be undone. Ambiguous targets, forms and links require manual navigation.
- Job review reads up to 40,000 characters of rendered page text. Review contact values and the destination before filling. Websites may capture edits immediately. Submit manually.

This unpacked extension uses activeTab, scripting and sidePanel. It runs on the selected page's main document. It has no persistent site permissions, telemetry, desktop control or model server. Test voice recognition on your hardware. To update, replace the extracted files and press Reload in Chrome's extension manager.

## Version 1.1

Select a language, expand **Test my voice** and press **Test one phrase** before each prompt. The score counts top transcripts mapped to the intended command. It measures intent matching for five prompts on your device. Repeat in quiet and noisy rooms. No audio or score is saved by the extension.

**Watch page** samples headings, notices and button availability roughly once a second on the current HTTPS document. Stop, a new command or navigation ends the watch. It cannot see a canvas, other windows or cross-origin frames.

A small local nearest-neighbour classifier compares character pairs when a phrase is unfamiliar. Only read and scroll previews use approximate matching. Chrome recognition may need internet. Delayed controls get up to 1.8 seconds to appear. Uncertain clicks are never replayed.

## Version 1.2 · Check your microphone

Open **Set up microphone** and press **Check microphone**. After granting access, speak normally with short pauses for six seconds. The extension displays the louder frame level, level range and percentage of clipped samples. Follow the suggestion and try again. Stop cancels the check. Switching away cancels recording. This optional tool processes audio locally and makes no changes to your device settings.

Back on a normal HTTPS tab, choose a language and use **Test my voice**. A clean signal can still yield a wrong transcript. Check the preview every time.

If Chrome repeatedly hears an unusual phrase, leave that transcript in the command box. Select **Teach a phrase**, choose a read or scroll command and press **Remember**. Preview again. Corrections match only in the selected language until you choose **Forget all** or close the panel. Never enter secrets. This adjusts command interpretation after recognition.
