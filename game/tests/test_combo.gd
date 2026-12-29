extends "res://tests/test_feel.gd"
## 처음부터 되어야 하는 이어 쓰기: 뛰다 대시, 대시하다 치기, 치다 대시, 찍고 대시, 벽에서 뛰고 대시
var bad:=0
func ok(v:bool,t:String,x="")->void: bad+=int(not v); print("통과  " if v else "실패  ",t,"  ",x)
func tap(a:String,n:=2)->void: k(a,true); await f(n); k(a,false)
func start(run:=true)->void:
	p.position=Vector2(60*24,60*24); await still(); p.position=Vector2(60*24,60*24); await f(3)
	if run: k("right",true); await f(12)
func until(c:Callable,n:=40)->int:
	for i in n:
		if c.call(): return i
		await f(1)
	return -1
func _ready()->void:
	m=G.m; G.s=G.fresh(); G.set_flag("began"); G.set_flag("crowbar"); G.s.ab=0; m.playing=true; m.busy=false; m.fade.color.a=0; await m.enter("V01",null); p=m.pl; plain(m.room)
	for y in range(40,60): m.room.fl[y*m.room.w+90]=5
	for wait in [2,8,16,26]:
		await start(); k("jump",true); await f(wait); var x:float=p.position.x; await tap("dodge"); var d:bool=p.dash_t>0; await until(func(): return p.dash_t<=0); ok(d and not p.ground,"뛴 지 %d프레임 뒤 대시"%wait,"%.1f칸"%((p.position.x-x)/24))
	await start(); k("jump",true); await f(6); await tap("dodge"); await until(func(): return p.dash_t<=0 and p.dash_cd<=0 or p.ground); var g0:bool=p.ground; await tap("dodge"); ok(g0 or p.dash_t<=0,"공중에서는 한 번만"); await until(func(): return p.ground,90); await until(func(): return p.dash_cd<=0,60); await tap("dodge"); ok(p.dash_t>0,"땅에 닿으면 다시")
	for e in [2,6,11]:
		for a in ["swing","thrust"]:
			await start(); await tap("dodge"); await f(e-2); await tap(a); var n:=await until(func(): return p.act==a,20); ok(n>=0,"대시 %d프레임째에 누른 %s"%[e,a],"%d프레임 뒤"%(n+2))
	for a in ["swing","thrust"]:
		await start(); await tap(a); await f(3); await tap("dodge"); ok(p.dash_t>0,"%s 하다 대시"%a)
	await start(); k("jump",true); await f(8); await tap("swing"); await f(4); await tap("dodge"); var d1:bool=p.dash_t>0; await tap("swing"); var n1:=await until(func(): return p.act=="swing",20); ok(d1 and n1>=0,"뛰고 치고 대시하고 다시 치기")
	await start(); await tap("dodge"); await f(4); k("jump",true); await f(2); ok(p.vel.y<0,"대시하다 뛰기"); await f(14); await until(func(): return p.dash_cd<=0); await tap("dodge"); ok(p.dash_t>0 and not p.ground,"대시하다 뛰고 다시 대시")
	for x in range(68,90): m.room.fl[59*m.room.w+x]=8
	await start(); k("jump",true); await f(16); await tap("dodge"); k("jump",false); k("down",true); await until(func(): return p.dash_t<=0 and p.vel.y>0 and p.position.y>57*24-6,60); await tap("swing"); var b:=await until(func(): return p.bounced,20); var a1:bool=p.airdash; k("down",false); await until(func(): return p.dash_cd<=0,30); await tap("dodge"); ok(b>=0 and a1 and p.dash_t>0,"대시하고 찍고 다시 대시")
	for x in range(68,90): m.room.fl[59*m.room.w+x]=0
	G.s.ab=1; p.position=Vector2(87*24,56*24); p.vel=Vector2.ZERO; await still(); p.position=Vector2(87*24,60*24); k("right",true); k("jump",true); await f(12); k("jump",false); var c:=await until(func(): return p.cling!=0,60); k("jump",true); k("right",false); await f(5); await tap("dodge"); ok(c>=0 and p.dash_t>0 and p.dash_v<0,"벽에서 뛰고 대시",[c,p.cling,p.dash_v])
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
