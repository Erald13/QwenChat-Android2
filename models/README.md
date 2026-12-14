The GitHub workflow downloads the Qwen GGUF model into this folder during the build, and buildozer
packs it into the APK. Don't commit .gguf files here - GitHub rejects files over 100 MB.

Big models such as Qwen3-14B-Q4_K_M.gguf (~9 GB) do NOT go here and are never packed into the APK
(buildozer.spec excludes them, and the workflow stops if one is in this folder). Copy them to the phone:
Android/data/org.offlineai.qwenchat/files/ - see README.md, "Big models".
