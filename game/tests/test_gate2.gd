extends "res://tests/test_gate.gd"
## 더 끈질긴 꼼수: 뛴 뒤 쓸 수 있을 때마다 대시(그림자 끈, 빠른 신발), 가시를 찍으며 건너기(용수철). 다리 없이는 하나도 되면 안 된다
func trick(p:Array,side:int,pogo:bool,j:float,d:float,ab:int)->Array:
	var pl=m.pl; G.s.ab=ab; G.s.shop={shoes=1}; G.s.charms=["shade","spring"]; G.s.worn=["shade","spring"]; var edge:float=(p[0] if side>0 else p[1])*24.0; var dir:="right" if side>0 else "left"
	pl.vel=Vector2.ZERO; pl.stun=0; pl.dash_cd=0; pl.dash_t=0; G.s.hp=99; pl.position=Vector2(edge-side*24*5.5,p[2]*24.0); await f(6); Input.action_press(dir); pl.safe=pl.position; pl.inv=0; var far:=-9.0; var jn:=false
	for i in 260:
		await f(1); var q:float=(pl.position.x-edge)*side/24.0
		if pl.stun>0: break
		far=maxf(far,q)
		if i%4==0:
			Input.action_release("dodge"); Input.action_release("swing"); continue
		if not jn and -q<=j:
			jn=true; Input.action_press("jump")
		elif jn and q>d and pl.dash_cd<=0 and pl.dash_t<=0:
			Input.action_press("dodge")
		if pogo:
			Input.action_press("down")
			if jn and pl.vel.y>0 and q>0 and pl.position.y>p[2]*24.0-14 and pl.act=="":
				Input.action_press("swing")
		if q>p[1]-p[0] and pl.ground: break
	for a in [dir,"dodge","jump","down","swing"]: Input.action_release(a)
	var w:=0
	await f(3)
	while (m.busy or pl.stun>0) and w<120: await f(1); w+=1
	await f(4); return [snappedf(far,.1),far>p[1]-p[0]]
func _ready()->void:
	m=G.m; m.ui.skip_test=true; m.playing=true; m.busy=false; G.s=G.fresh(); G.s.maxhp=99; for q in ["began","crowbar","s4","fell"]: G.set_flag(q)
	var ids:=["L10","L24","F06","V14"]
	for q in OS.get_cmdline_user_args(): if q.begins_with("--room="): ids=[q.substr(7)]
	for id in ids:
		await m.enter(id,null); await f(10); for e in m.room.foes.get_children(): e.queue_free()
		for p in pits(m.room):
			var r:=[0.0,0.0]; var got:=[0,0]
			for k in 2: for side in [1,-1]: for j in [1.0,.3,-.5,-1.5]: for d in [-1.0,1.0,3.0,5.0]:
				var z=await trick(p,side,k==1,j,d,1); r[k]=maxf(r[k],z[0]); got[k]+=int(z[1])
			bad+=int(got[0]+got[1]>0); print("통과  " if got==[0,0] else "실패  ",id," ",p," 대시만 가장 멀리 ",r[0],"칸 건넘 ",got[0]," / 내려찍기까지 ",r[1],"칸 건넘 ",got[1])
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
