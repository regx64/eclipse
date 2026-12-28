#!/bin/bash
# 파일마다 따로 문법을 본다. 한 파일의 잘못이 다른 파일 오류로 번져 보일 때 쓴다.
cd "$(dirname "$0")/../game"; python3 ../tools/check_elif.py; ls src/*.gd tests/*.gd | xargs -P4 -I{} bash -c 'timeout 40 godot --headless --path . --check-only --script {} 2>&1 | grep -A1 "Parse Error" | grep -A1 -vE "Could not (parse|resolve)|not found in base|Identifier" | grep -B1 "{}:"'
exit 0
