# Attachments

Tap **+** and pick up to 3 files (PNG, JPG, PDF, TXT, MD; 10 MB each). Chips above the message box
show them; **x** removes one. Sending with no message asks for a summary.

## Limits
- **Images:** the model is text-only. Text is read from the picture with on-device OCR (ML Kit, Latin
  script only). It cannot describe photos, objects or faces.
- **Length:** file text gets about half the context (about 1000 tokens with the default 2048). The app
  says when a file was cut. Older files are forgotten along with older messages.
- **PDF:** text from the first 20 pages; a PDF with no text is OCRed, first 3 pages only.
- **Permissions:** none added. Android's file picker grants access to the chosen files only.
- **Privacy:** OCR runs on the phone, but Google's ML Kit may send usage and diagnostic metrics when
  there is a connection. Files are copied to the app cache and deleted when sent or removed.

## Build
Copy the files over your repository, commit and push. New in `buildozer.spec`: `pypdf`,
the ML Kit Gradle dependency and AndroidX. The first build takes longer and the APK is larger.
Includes the home screen widget.

## Test on the Vivo Y27
1. TXT and MD file: ask a question about its contents.
2. A normal PDF, then a scanned one.
3. A screenshot with text (PNG), and a camera photo of a page (JPG, portrait).
4. A photo with no text: you should get "no text found".
5. A DOCX (unsupported), a password-protected PDF, a file over 10 MB.
6. Attach 3 files, remove one, send. Cancel the picker. Try all of it in airplane mode.
7. Voice typing and the widget should work as before.

Errors in the log: `adb logcat -s python`
