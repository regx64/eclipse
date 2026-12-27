extends Node
## 보스전, 추격전, 메뉴를 저절로 돌리며 찍는다: --what=boss:foreman | chase | moon | ui  --out=폴더
var m; var n:=0; var out:="/tmp"; var tag:=""
func snap(t:float)->void:
	await get_tree().create_timer(max(t-.1,.02)).timeout; RenderingServer.render_loop_enabled=true
	for k in 4: await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled=false; get_viewport().get_texture().get_image().save_png("%s/%s_%02d.png"%[out,tag,n]); n+=1
func _ready()->void:
	m=G.m; var what:=""
	for q in OS.get_cmdline_user_args():
		if q.begins_with("--what="): what=q.substr(7)
		if q.begins_with("--out="): out=q.substr(6)
	tag=what.replace(":","-"); RenderingServer.render_loop_enabled=false; m.playing=true; m.busy=false; m.fade.color.a=0; m.ui.auto=true; G.s.ab=63; G.s.maxhp=8; G.s.hp=8; for f in ["began","crowbar","s4","fell","met_"+what.get_slice(":",1)]: G.set_flag(f)
	if what.begins_with("boss:"):
		var k:=what.substr(5); var id={lamplighter="L23",foreman="F23",ferryman="W15",mother="A12",moon="M01"}[k]; var e=G.rooms[id].ents.filter(func(x): return x.t=="boss")[0]
		if k=="moon": for f in ["rescued","moonbound","coat_off","truth"]: G.set_flag(f)
		G.s.room=id; await m.enter(id,null,Vector2((e.x+1-(9 if k!="mother" else -26+e.x-e.a))*24,(e.y+1)*24)); await get_tree().create_timer(1.4).timeout
		for i in 16:
			m.pl.inv=2.0 if i%3 else 0.0; if i==7 and k!="moon": m.boss.hp*=.4
			if i%4==3 and k=="moon": m.boss.pg=99
			m.pl.auto=0; await snap(.62)
	elif what=="chase":
		await m.enter("R01",null,Vector2(441*24,35*24)); Input.action_press("left"); await snap(1.0)
		for i in 7:
			m.pl.inv=9; await snap(1.1)
			if i%2==0: Input.action_press("jump"); await get_tree().create_timer(.05).timeout; Input.action_release("jump")
	elif what=="ui":
		for id in ["V01","V03","V05","V06","V07","V08","V10","V13","V15","V16","L09","L05"]: G.s.seen[id]="1".repeat(400)
		G.s.coins=333; await m.enter("L05",null,Vector2(178*24,102*24)); await snap(3.0); m.ui.map(); await snap(.8); m.ui.mapv.z=.8; await snap(.3); m.ui.mapv=null; await snap(.2); G.set_flag("s7a"); G.set_flag("s7b"); G.set_flag("s7c"); m.story.shop(m.room.ents.get_children().filter(func(e): return e is Ent and e.t=="shop")[0]); await snap(3.0); m.ui.cur=null; await snap(.4); m.ui.read(G.notes.clue_diary.title,G.notes.clue_diary.text); await snap(.8); m.ui.note_=null; m.ui.options(); await snap(.5); m.ui.cur=null; m.title(); await snap(2.5); m.ui.credits(false); await snap(6.0); m.ui.cred=null; m.ui.ask_date(); await snap(1.0)
	print("PLAY ",what," ",n); get_tree().quit()
