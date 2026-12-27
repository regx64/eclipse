extends Node
## 방 하나를 열고 그림으로 남긴다: --room=V01 --at=cx,cy --ab=63 --flags=a,b --out=파일 --wait=초
func _ready()->void:
	var a:={room="V01",at="",ab="0",flags="crowbar,began",out="/tmp/shot.png",wait="1.2",stage="",menu=""}
	for q in OS.get_cmdline_user_args(): for k in a: if q.begins_with("--%s="%k): a[k]=q.substr(k.length()+3)
	var m=G.m
	for ro in a.room.split("+"):
		G.s=G.fresh(); G.s.ab=int(a.ab); for x in a.flags.split(",",false): G.set_flag(x)
		var id:String=ro.get_slice("@",0); var at=null
		if "@" in ro: var c=ro.get_slice("@",1).split("x"); at=Vector2((int(c[0])+1)*24,(int(c[1])+1)*24)
		G.s.room=id; m.playing=true; m.busy=false; m.fade.color.a=0; RenderingServer.render_loop_enabled=OS.has_feature("web"); await m.enter(id,null,at); await get_tree().create_timer(float(a.wait)).timeout; RenderingServer.render_loop_enabled=true
		for k in 5: await RenderingServer.frame_post_draw
		
		get_viewport().get_texture().get_image().save_png(a.out.replace("%s",id)); print("SHOT ",id," ",Engine.get_frames_per_second())
	get_tree().quit()
