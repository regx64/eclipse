extends Node
## 실제 방에서 새 적이 공격하는 순간을 찍는다: --out=폴더
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func _ready()->void:
	var m=G.m; var out:="/tmp"; var K:=[]; m.ui.skip_test=true; m.playing=true; RenderingServer.render_loop_enabled=false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out=a.substr(6)
		elif a.begins_with("--k="): K=Array(a.substr(4).split("+"))
	for k in (K if K.size() else ["scare","parasol","hopper","sigman","bloat","starrer","bellman","split"]):
		var done:=false
		for id in G.rooms:
			if done: break
			for e in G.rooms[id].ents:
				if e.t!="foe" or e.k!=k: continue
				var dx:=3 if k in ["scare","bloat"] else 5; var dy:=1
				if k=="bloat": dy=8
				G.s=G.fresh(); m.busy=false; for q in ["began","crowbar","s4","fell","h_heal"]: G.set_flag(q)
				G.s.room=id; await m.enter(id,null,Vector2((e.x-dx)*24,(e.y+dy)*24)); m.ui.area=null; m.ui.hint_=null; var f=null; var n:=0
				for c in m.room.foes.get_children(): if c is Foe and c.k==k and c.home.distance_to(m.room.px(e.x,e.y))<2: f=c
				if f==null or not m.room.f(e.x-dx-1,e.y+dy)&3 or m.room.f(e.x-dx-1,e.y+dy-2)&1: continue
				while is_instance_valid(f) and f.st!="hit" and n<500 and k!="bloat": await fr(1); n+=1; G.s.hp=5
				if n>=500 or not is_instance_valid(f): continue
				await fr({hopper=20,sigman=16,bellman=34,bloat=60}.get(k,7)); m.ui.hint_=null; RenderingServer.render_loop_enabled=true
				for i in 5: await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/g_%s.png"%[out,k]); RenderingServer.render_loop_enabled=false; done=true; print(k," ",id); break
	get_tree().quit()
