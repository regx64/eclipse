extends Node
## 부적 창을 찍는다: --out=폴더
func _ready()->void:
	var m=G.m; var out:="/tmp"; for a in OS.get_cmdline_user_args(): if a.begins_with("--out="): out=a.substr(6)
	m.playing=true; m.busy=false; G.s=G.fresh(); for q in ["crowbar","began"]: G.set_flag(q)
	G.s.charms=["wick","shell","wrist","sulfur","lead","shade","quilt","glasses","ash"]; G.s.worn=["wick","lead"]; G.s.knots=5; G.s.glass=8; G.s.em=140; var id:=""; for q in G.rooms: if G.rooms[q].region=="lantern" and G.rooms[q].ents.any(func(e): return e.t=="save"): id=q; break
	var e=G.rooms[id].ents.filter(func(x): return x.t=="save")[0]; await m.enter(id,null,Vector2((e.x+1)*24,(e.y+1)*24)); for i in 90: await get_tree().physics_frame
	m.ui.charms(); for i in 40: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out+"/menu.png"); get_tree().quit()
