# Home screen widget

Buttons: the title opens the app. **New chat**, **Explain**, **Translate** and **Write** start a new chat,
put the prompt in the message box and open the keyboard. Nothing is sent until you tap Send.
The chat that was open stays in **Chats**. The title keeps it on screen.

## Files
| File | Purpose |
|---|---|
| `android_src/.../QwenWidgetProvider.java` | widget provider |
| `res_widget/` | layout, widget info, drawables, strings |
| `tools/p4a_hook.py` | adds `<receiver>` to the manifest |
| `widget_actions.py` | button actions and prompt texts |
| `main.py`, `buildozer.spec` | intent handling, three new build settings |

## Build
1. Copy these files into your repository, keeping the folders.
2. Commit and push to `main`. The GitHub workflow builds the APK as before.
3. In the build log, look for `[widget] receiver added to AndroidManifest.xml`.
4. Building locally instead: run `buildozer android clean` once, then `buildozer -v android debug`.

## Install on the Vivo Y27
1. Download the `qwen-chat-apk` artifact, unzip it, and install the APK over the old app.
   If Android refuses because of a different signature, uninstalling first also deletes downloaded models.
2. Open the app once.
3. On the home screen, long-press an empty area (or pinch with two fingers), then tap **Widgets**.
4. Find **Erald Bot** and drag it to the screen. Menu names vary between Funtouch OS versions.

## Test
- Swipe the app away from Recents, then tap **Explain**: the app starts with the prompt filled in.
- With a chat open, press Home and tap **New chat**: the chat is cleared.
- Tap **Translate** while a reply is being written: it stops, then a new chat starts.
- Type a draft, press Home, tap **Write**: the draft stays after the new prompt.
- Tap the title: the chat is unchanged.
- Tap a button, then reopen from Recents: the action does not repeat.

## Troubleshooting
- Widget not listed: check the log line in step 3, then restart the phone.
- Buttons do nothing from the background: in the phone's Settings, allow the app to run in the
  background (usually under Battery) and check its app permissions.
- A tap during the first seconds of the loading screen may be ignored. Tap again.
- Logs: `adb logcat -s python`
