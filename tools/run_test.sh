#!/bin/bash
# 게임 자동 시험 하나를 돌린다: tools/run_test.sh 이름 [초] [shot]
# shot 을 붙이면 가상 화면에서 실제로 그리며 돌린다.
cd "$(dirname "$0")/../game"; L=$(mktemp); D=$(mktemp -d); T=${2:-50}
if [ "$3" = shot ]; then XDG_DATA_HOME=$D timeout -k 2 $T xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --audio-driver Dummy $XTRA -- --test=$1 ${@:4} >$L 2>&1 &
else XDG_DATA_HOME=$D timeout -k 2 $T godot --headless --path . ${4:+$4} -- --test=$1 ${@:5} >$L 2>&1 & fi
P=$!; while kill -0 $P 2>/dev/null; do sleep .3; grep -qE "res://tests/test_.*gd:|Failed to load script" $L && { sleep .3; [ -n "$KEEP" ] || pkill -P $P; kill $P 2>/dev/null; echo "시험 코드에서 오류가 나 멈춤"; break; }; done
wait $P 2>/dev/null; c=$?; grep -vE "^Godot Engine|^OpenGL API|^$|MESA|libEGL" $L | awk '!s[$0]++' | head -${LINES_MAX:-60}; [ $c = 124 ] && echo "시간 초과($T초)"; rm -rf $L $D; exit $c
