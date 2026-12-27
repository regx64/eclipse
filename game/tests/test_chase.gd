extends Node
## 추격전을 단순한 봇이 끝까지 달려 본다. --ab=능력. 앞에 구덩이나 턱이 보이면 뛴다.
func _ready()->void:
	var m=G.m; var ab:=3
	for q in OS.get_cmdline_user_args(): if q.begins_with("--ab="): ab=int(q.substr(5))
	m.ui.skip_test=true; m.playing=true; m.busy=false; G.s.ab=ab; G.s.maxhp=5; G.s.hp=5; seed(3)
	for f in ["began","crowbar","s4","fell","s9"]: G.set_flag(f)
	G.s.room="R01"; await m.enter("R01",null,Vector2(441*24,35*24)); var t:=0.0; var hits:=0; var best:=9e9; var tries:=0; var stuck:=0.0; var lx:=0.0
	while t<150 and not G.flag("rail"):
		await get_tree().physics_frame; t+=1.0/60; var pl=m.pl
		if pl==null or m.trans: continue
		hits+=5-int(G.s.hp); G.s.hp=5
		Input.action_press("left"); var x:int=int(pl.position.x/24); var y:int=int((pl.position.y-2)/24); var gap:=false; var wall:=false
		for k in [1]: if not (m.room.f(x-k,y+1)&3) and not (m.room.f(x-k,y+2)&3): gap=true
		for k in [1,2]: if m.room.f(x-k,y)&9 or m.room.f(x-k,y-1)&9 or m.room.f(x-k,y+1)&8: wall=true
		if pl.position.x>best+400: tries+=1; best=pl.position.x
		best=min(best,pl.position.x)
		if (gap or wall) and pl.ground: Input.action_press("jump")
		elif pl.vel.y>=0 and Input.is_action_pressed("jump"): Input.action_release("jump")
		var bad:=false
		for k in [0,1,2,3]: if m.room.f(x-k,35)&8 or m.room.f(x-k,34)&8 or not (m.room.f(x-k,35)&3): bad=true
		if not pl.ground and pl.vel.y>-60 and bad and pl.dash_cd<=0: Input.action_press("dodge")
		else: Input.action_release("dodge")
		if m.room.f(x-2,y)&0x40 or m.room.f(x-2,y-1)&0x40: Input.action_press("swing")
		else: Input.action_release("swing")
		if int(t*60)%60==0: if absf(pl.position.x-lx)<30: stuck+=1; print("   막힘 x=",x," y=",y," t=",snappedf(t,.1))
		if int(t*60)%60==0: lx=pl.position.x
	print("통과" if G.flag("rail") else "실패","  추격전 능력 ",ab,"  ",snappedf(t,.1),"초  맞음 ",hits,"  되돌아감 ",tries," 끝 x=",int(m.pl.position.x/24)); get_tree().quit()
