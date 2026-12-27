#!/bin/bash
# Vercel 빌드 서버에서 웹판을 만든다. 저장소를 받아 public/ 에 내보낸다.
# 테스터용이다. 프로젝트의 Vercel Authentication을 All Deployments로 둔 채로만 쓴다.
# 다른 설정에서는 대표 주소가 로그인 없이 열린다.
set -euo pipefail
V=4.7.2; REPO=https://github.com/regx64/eclipse.git; REF=${ECLIPSE_REF:-development/wonderful-cori-5xxuqb}
OUT=$PWD/public; W=$(mktemp -d); export HOME=$W/home; T=$HOME/.local/share/godot/export_templates/$V.stable; mkdir -p "$OUT" "$T"
U=https://github.com/godotengine/godot/releases/download/$V-stable
git clone -q --depth 1 --branch "$REF" "$REPO" "$W/src" & G=$!
curl -fsSL -o "$W/g.zip" "$U/Godot_v$V-stable_linux.x86_64.zip"
# 내보내기 틀은 1.3GB라 웹용 하나만 골라 받는다
python3 - "$U/Godot_v$V-stable_export_templates.tpz" "$W/g.zip" "$W" "$T" <<'P'
import io,sys,urllib.request as r,zipfile
url,gz,w,t=sys.argv[1:]
class Remote(io.RawIOBase):
    def __init__(s):
        q=r.urlopen(r.Request(url,headers={'Range':'bytes=0-0'})); s.n=int(q.headers['Content-Range'].split('/')[1]); s.p=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,wh=0): s.p=o if wh==0 else s.p+o if wh==1 else s.n+o; return s.p
    def readinto(s,b):
        if s.p>=s.n: return 0
        e=min(s.n,s.p+len(b)); d=r.urlopen(r.Request(url,headers={'Range':'bytes=%d-%d'%(s.p,e-1)})).read(); b[:len(d)]=d; s.p+=len(d); return len(d)
z=zipfile.ZipFile(io.BufferedReader(Remote(),4<<20))
for n in ('version.txt','web_nothreads_release.zip','web_nothreads_debug.zip'): open(t+'/'+n,'wb').write(z.read('templates/'+n))
zipfile.ZipFile(gz).extractall(w)
P
wait $G; GD=$W/Godot_v$V-stable_linux.x86_64; chmod +x "$GD"
"$GD" --headless --path "$W/src/game" --import >/dev/null 2>&1 || true
"$GD" --headless --path "$W/src/game" --export-release Web "$OUT/index.html" 2>&1 | tail -5
[ -s "$OUT/index.pck" ] && [ -s "$OUT/index.wasm" ]
ls -l "$OUT"
