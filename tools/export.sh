#!/bin/bash
# PC판과 웹판을 build/ 에 만든다. 웹판은 테스터에게만 보내고 공개로 올리지 않는다.
cd "$(dirname "$0")/../game"; R=$(cd .. && pwd); mkdir -p $R/build/{windows,linux,web}; touch $R/build/.gdignore
[ -d .godot/imported ] || godot --headless --import >/dev/null 2>&1
for t in "Windows:windows/Eclipse.exe" "Linux:linux/Eclipse.x86_64" "Web:web/index.html"; do godot --headless --export-release "${t%%:*}" "$R/build/${t#*:}" 2>&1 | grep -E "^(ERROR|SCRIPT|WARNING)" ; done
du -sh $R/build/*
