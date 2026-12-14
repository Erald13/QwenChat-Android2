"""python-for-android build hook: adds the widget <receiver> inside <application>.

buildozer.spec has no option for that (android.extra_manifest_xml lands outside <application>).
"""
from pathlib import Path

RECEIVER = """
        <receiver android:name="org.offlineai.qwenchat.QwenWidgetProvider"
                  android:label="@string/app_name"
                  android:exported="false">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data android:name="android.appwidget.provider"
                       android:resource="@xml/qwen_widget_info" />
        </receiver>
    """


def before_apk_assemble(toolchain):
    # Runs in the dist folder, after the manifest is generated and before Gradle
    manifest = Path("src/main/AndroidManifest.xml")
    text = manifest.read_text(encoding="utf-8")
    if "QwenWidgetProvider" in text:
        return
    if "</application>" not in text:
        raise RuntimeError("Widget: </application> not found in " + str(manifest))
    manifest.write_text(text.replace("</application>", RECEIVER + "</application>"), encoding="utf-8")
    print("[widget] receiver added to AndroidManifest.xml")
