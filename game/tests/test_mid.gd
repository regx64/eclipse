extends Node
## 중간 보스: 만나고, 이기면 부적을 받고, 다시 나오지 않는다. --out=폴더 를 주면 장면을 남긴다
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func _ready()->void:
	var m=G.m; var out:=""; var bad:=0
	for a in OS.get_cmdline_user_args(): if a.begins_with("--out="): out=a.substr(6)
	m.ui.skip_test=true; m.playing=true
	for id in {R05=1,O15=1,A11=1}:
		G.s=G.fresh(); G.s.ab=31; G.s.maxhp=9; G.s.hp=9; m.busy=false; for q in ["began","crowbar","s4","fell"]: G.set_flag(q)
		var e=G.rooms[id].ents.filter(func(x): return x.t=="boss")[0]; G.s.room=id; await m.enter(id,null,Vector2((e.x-9)*24,(e.y+1)*24)); var n:=0
		while not (m.boss and m.boss.on) and n<600: await fr(1); n+=1
		var b=m.boss; var on:bool=b!=null and b.on; m.ui.area=null
		if out!="": for i in 7:
			await fr(38); G.s.hp=9; m.pl.inv=9; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/m_%s_%d.png"%[out,e.k,i])
		if on: b.struck(9999,1,"swing")
		n=0
		while m.busy and n<1500: await fr(1); n+=1
		var c:String=Boss.MID[e.k][0]; var got:bool=G.s.charms==[c] and G.flag("beat_"+e.k) and G.s.hp==9; await m.enter(id,null,Vector2((e.x-9)*24,(e.y+1)*24)); await fr(60)
		var g:bool=on and got and m.boss==null; bad+=int(not g); print("통과  " if g else "실패  ",e.k," ",[on,got,m.boss==null])
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
