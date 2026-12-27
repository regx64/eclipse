extends Node
## 음악(서로 겹쳐 넘기기)과 효과음
var a:=AudioStreamPlayer.new(); var b:=AudioStreamPlayer.new(); var cur:=""; var pool:=[]; var sfx:={}; var mv:=0.7; var sv:=0.8; var last:={}; var tw:Tween
func _ready()->void:
	process_mode=Node.PROCESS_MODE_ALWAYS; add_child(a); add_child(b)
	for i in 12: var p:=AudioStreamPlayer.new(); add_child(p); pool.append(p)
func set_vol(m:float,x:float)->void:
	mv=m; sv=x; a.volume_db=linear_to_db(max(m,0.0001))
func music(n:String,t:=2.0)->void:
	if n==cur: return
	cur=n
	if tw: tw.kill()
	var o:=a; a=b; b=o; tw=create_tween().set_parallel()
	tw.tween_property(b,"volume_db",-60.0,t); tw.chain().tween_callback(b.stop)
	if n=="": return
	var st:AudioStreamOggVorbis=load("res://audio/mus/%s.ogg"%n); st.loop=true; a.stream=st; a.volume_db=-50.0; a.play()
	create_tween().tween_property(a,"volume_db",linear_to_db(max(mv,0.0001)),t*.7)
func play(n:String,vol:=1.0,pitch:=1.0,vary:=0.06)->void:
	var now:=Time.get_ticks_msec()
	if last.get(n,-999)>now-45: return
	last[n]=now
	if not sfx.has(n): sfx[n]=load("res://audio/sfx/%s.wav"%n)
	for p in pool:
		if not p.playing: p.stream=sfx[n]; p.volume_db=linear_to_db(max(vol*sv,0.0001)); p.pitch_scale=pitch*randf_range(1.0-vary,1.0+vary); p.play(); return
