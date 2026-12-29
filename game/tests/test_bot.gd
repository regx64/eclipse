extends Node
## 보스 난이도 어림. 강화 없이 단순한 규칙으로 싸우는 봇이 몇 초 만에 이기고 몇 번 맞는지 잰다: --boss=이름 --ab=능력
## 봇은 읽고 피하는 사람보다 못하므로 맞은 횟수는 어림값으로만 본다.
func _ready()->void:
	var m=G.m; var k:="lamplighter"; var ab:=1; var times:=[]
	for q in OS.get_cmdline_user_args():
		if q.begins_with("--boss="): k=q.substr(7)
		if q.begins_with("--ab="): ab=int(q.substr(5))
	m.ui.skip_test=true; m.playing=true; m.busy=false
	for run in 3:
		seed(run+1); G.s=G.fresh(); G.s.ab=ab; G.s.maxhp=9; G.s.hp=9
		for f in ["began","crowbar","s4","fell","met_"+k,"rescued" if k=="moon" else "x","moonbound" if k=="moon" else "x"]: G.set_flag(f)
		var id={lamplighter="L23",foreman="F23",ferryman="W15",mother="A12",moon="M01",station="R05",astron="O15",warden="A11"}[k]; var e=G.rooms[id].ents.filter(func(x): return x.t=="boss")[0]; G.s.room=id
		await m.enter(id,null,Vector2((e.x-8 if k!="mother" else e.a+26)*24,(e.y+1)*24))
		for i in 900:
			await get_tree().physics_frame
			if m.boss!=null and m.boss.on: break
		print("  시작 ",run," ",m.boss!=null and m.boss.on)
		var t:=0.0; var pl=m.pl; var act:=0.0; var low:=0
		while t<240 and m.boss!=null and is_instance_valid(m.boss) and m.boss.on:
			await get_tree().physics_frame; t+=1.0/60; low+=9-int(G.s.hp); G.s.hp=9; act-=1.0/60
			for a in ["left","right","jump","swing","dodge"]: if Input.is_action_pressed(a) and act<=0: Input.action_release(a)
			if not is_instance_valid(pl): print("실패  싸우다 방을 나갔다 ",m.room.id," ",snappedf(t,.1)); break
			if pl.dead: break
			if act>0: continue
			var b=m.boss; var c:Vector2=b.position-pl.position if k!="moon" else b.eye()+Vector2(0,120)-pl.position; var dg:=false
			for s in m.fx.shots:
				if s.p.distance_to(pl.mid())<90: dg=true
			if k!="moon":
				for h in b.hits: if h[0]>0 and absf(c.x)<h[2].x+60: dg=true
			var away:="left" if c.x>0 else "right"; var to:="right" if c.x>0 else "left"
			if dg and pl.dash_cd<=0 and randf()<.35: Input.action_press(away if randf()<.6 else to); Input.action_press("dodge"); act=.16
			elif dg and pl.ground and randf()<.2: Input.action_press("jump"); act=.2
			elif absf(c.x)>b.hw+44 if k!="moon" else absf(c.x)>60: Input.action_press(to); act=.05
			elif k=="moon" and b.lid<.5: Input.action_press("jump"); Input.action_press("up"); Input.action_press("swing"); act=.12; 
			elif k!="moon":
				if (c.x>0)!=(pl.face>0): Input.action_press(to); act=.03
				else: Input.action_press("swing"); act=.05
		for a in ["left","right","jump","swing","dodge","up"]: Input.action_release(a)
		for i in 3000:
			if not m.busy: break
			await get_tree().physics_frame
		times.append([snappedf(t,.1),low]); m.boss=null; m.busy=false
		await get_tree().create_timer(.1).timeout
		if k=="mother" or k=="moon": break
	RenderingServer.render_loop_enabled=false; print("봇 ",k," 능력 ",ab,"  [초, 맞은 횟수] ",times); get_tree().quit()
