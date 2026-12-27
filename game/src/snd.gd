extends Node
## 음악(서로 겹쳐 넘기기)과 효과음
var a:=AudioStreamPlayer.new(); var b:=AudioStreamPlayer.new(); var cur:=""; var pool:=[]; var sfx:={}; var mv:=0.7; var sv:=0.8; var last:={}; var tw:Tween
var am:=AudioStreamPlayer.new(); var amc:=""; var pos:={}; var gain:={mus={},amb={}}   # 배경 소리, 곡마다 끊긴 자리, 곡마다 크기
func _ready()->void:
	process_mode=Node.PROCESS_MODE_ALWAYS; add_child(a); add_child(b); add_child(am); gain=JSON.parse_string(FileAccess.get_file_as_string("res://data/gain.json"))
	for i in 12: var p:=AudioStreamPlayer.new(); add_child(p); pool.append(p)
func set_vol(m:float,x:float)->void:
	mv=m; sv=x; a.volume_db=_mdb(cur)
	if amc!="": am.volume_db=_adb(amc)
func _mdb(n:String)->float: return linear_to_db(max(mv,0.0001))+float(gain.mus.get(n,0.0))
func _adb(n:String)->float: return linear_to_db(max(sv,0.0001))+float(gain.amb.get(n,0.0))
## 지역의 바람, 물, 기계 소리
func ambient(n:String)->void:
	if n==amc: return
	amc=n; var q:=create_tween(); q.tween_property(am,"volume_db",-60.0,.8 if am.playing else 0.0)
	q.tween_callback(func():
		if amc!=n or n=="": am.stop(); return
		var st:AudioStreamOggVorbis=load("res://audio/amb/%s.ogg"%n); st.loop=true; am.stream=st; am.play(randf()*10.0))
	if n!="": q.tween_property(am,"volume_db",_adb(n),1.6)
func music(n:String,t:=2.0)->void:
	if n==cur: return
	if cur!="" and a.playing: pos[cur]=a.get_playback_position()
	cur=n
	if tw: tw.kill()
	var o:=a; a=b; b=o; tw=create_tween().set_parallel()
	tw.tween_property(b,"volume_db",-60.0,t); tw.chain().tween_callback(b.stop)
	if n=="": return
	var st:AudioStreamOggVorbis=load("res://audio/mus/%s.ogg"%n); st.loop=true; a.stream=st; a.volume_db=-50.0; a.play(pos.get(n,0.0) if not n.begins_with("b_") and n!="chase" else 0.0)      # 지역 곡은 멈춘 데서 잇는다
	create_tween().tween_property(a,"volume_db",_mdb(n),t*.7)
func play(n:String,vol:=1.0,pitch:=1.0,vary:=0.06)->void:
	var now:=Time.get_ticks_msec()
	if last.get(n,-999)>now-45: return
	last[n]=now
	if not sfx.has(n): sfx[n]=load("res://audio/sfx/%s.wav"%n)
	for p in pool:
		if not p.playing: p.stream=sfx[n]; p.volume_db=linear_to_db(max(vol*sv,0.0001)); p.pitch_scale=pitch*randf_range(1.0-vary,1.0+vary); p.play(); return
