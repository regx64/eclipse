extends Node
## 부적·유리 조각·매듭, 그리고 눈과 허파로만 열리는 방
var m; var bad:=0
func ok(n:String,g:bool,v="")->void: print("%s  %s  %s"%["통과" if g else "실패",n,v]); bad+=int(not g)
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func tap(a:String,n:=2)->void: Input.action_press(a); await fr(n); Input.action_release(a)
func foe(k:String,at:Vector2): var f=Foe.new(); f.key="t"; f.setup(k,at,m.room); m.room.foes.add_child(f); f.set_physics_process(false); f.hp=999; return f
func one(k:String,go:Callable):
	"""부적 하나를 끼기 전과 뒤"""
	var r:=[]
	for w in 2:
		G.s.charms=[k]; G.s.worn=[k] if w==1 else []; G.s.hp=5; G.s.em=0; m.pl.inv=0; m.pl.act=""; m.pl.dash_cd=0; m.pl.dinv=0; m.pl.vel=Vector2.ZERO; m.pl.position=Vector2(40*24,60*24); 
		for c in m.room.foes.get_children(): c.free()
		await fr(20); r.append(await go.call())
	return r
func busy(k:String)->float:
	var pl=m.pl; var n:=0; var top:=9e9
	match k:
		"act":
			await tap("swing",1); await fr(1)
			while pl.act!="": await fr(1); n+=1
		"heal":
			pl.stun=0; G.s.hp=1; G.s.em=33; Input.action_press("heal")
			while G.s.hp<2 and n<120: await fr(1); n+=1
			Input.action_release("heal")
		"top":
			foe("neighbor",pl.position); pl.position.y-=90; Input.action_press("down"); await tap("swing"); await fr(3); Input.action_release("down")
			for i in 50: await fr(1); top=minf(top,pl.position.y)
			return snappedf(60-top/24,.1)
	return n
func _ready()->void:
	m=G.m; m.playing=true; m.busy=false; m.ui.skip_test=true; G.s=G.fresh(); for q in ["crowbar","beat_lamplighter","began","h_heal"]: G.set_flag(q)
	await m.enter("V01",null); var r=m.room; for c in r.foes.get_children()+r.ents.get_children(): c.free()
	r.fl.fill(0); r.d=r.d.duplicate(); r.d.ex=[]; for q in [[0,60,r.w,3],[0,0,2,r.h],[r.w-2,0,2,r.h]]: for y in range(q[1],q[1]+q[3]): for x in range(q[0],q[0]+q[2]): r.fl[y*r.w+x]=5
	var pl=m.pl; var hitone:=func(dx:float): return func():
		var f=foe("neighbor",pl.position+Vector2(dx,0)); pl.face=1; await tap("swing"); await fr(24); return 999-f.hp
	var v=await one("wick",func(): await hitone.call(50).call(); return G.s.em); ok("마른 심지",v==[11,15],v)
	v=await one("lead",hitone.call(50)); ok("납 추",v[1]>v[0]+2,v); v=await one("pole",hitone.call(118)); ok("긴 자루",v[0]==0 and v[1]>0,v)
	v=await one("glasses",func(): G.s.hp=1; return await hitone.call(50).call()); ok("금 간 안경",v[1]>v[0]*1.5,v)
	v=await one("wrist",func(): return await busy("act")); ok("손목 끈",v[1]<v[0]*.8,v)
	v=await one("shell",func(): pl.hurt(1,1); return pl.inv); ok("조개껍데기",v[1]>v[0]+.5,v); v=await one("ash",func(): pl.hurt(1,1); return G.s.em); ok("재 한 줌",v==[0,16],v)
	v=await one("shade",func(): await fr(1); await tap("dodge",1); await fr(1); return [snappedf(pl.dash_cd,.01),snappedf(pl.dinv,.01)]); ok("그림자 끈",v[1][0]<v[0][0] and v[1][1]>v[0][1],v)
	v=await one("quilt",func(): return await busy("heal")); ok("누비 조각",v[1]<v[0]*.75,v)
	v=await one("sulfur",func(): var f=foe("neighbor",pl.position+Vector2(200,0)); pl.face=1; G.s.em=33; await tap("heal"); await fr(40); return 999-f.hp); ok("유황 가루",v[1]>v[0]*1.4,v)
	v=await one("spring",func(): return await busy("top")); ok("용수철",v[1]>v[0]+1.5,v)
	G.s.worn=["purse"]; G.s.coins=101; G.s.room="V01"; pl.inv=0; pl.hurt(99,1,true); await get_tree().create_timer(4.5).timeout; ok("속주머니",G.s.coins==50 and int(G.s.lost.coins)==51,G.s.coins)
	# 줍기, 매듭, 유리, 저장
	G.s.worn=[]; G.s.charms=[]; G.s.glass=3; for k in ["c_lead","glass","knot"]: await m.story._secret(Ent.make({t="secret",k=k,x=30,y=59,gate=""},m.room,0))
	ok("줍기",G.s.charms==["lead"] and G.s.glass==4 and G.emax()==132 and G.s.knots==4); G.s.worn=["lead"]; G.slot=2; G.save(); G.s=G.fresh(); G.load_slot(2); ok("저장에 남는다",G.on("lead") and G.emax()==132 and G.s.knots==4 and G.knots_used()==2); G.erase(2)
	var c:={}; var sum:=0; for id in G.rooms: for e in G.rooms[id].ents: if e.t=="secret": c[e.k]=int(c.get(e.k,0))+1
	for k in G.CHARM: if not k in["purse","spring","pole","whistle","star","bar"]: sum+=int(c.get("c_"+k,0))
	ok("부적 아홉이 땅에 하나씩",sum==9,c); ok("유리는 넷의 배수",c.glass%4==0,c.glass)
	# 굴: 능력이 없으면 못 가고, 있으면 걸어서 닿는다
	for id in G.rooms: for e in G.rooms[id].ents: if e.t=="secret" and e.gate=="gas": await gas(id,e)
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
func gas(id:String,e:Dictionary)->void:
	"""굴 입구부터 끝까지 걸어 본다"""
	for ab in [15,63]:
		G.s=G.fresh(); G.s.ab=ab; G.s.maxhp=9; G.s.hp=9; G.set_flag("crowbar"); await m.enter(id,G.rooms[id].ex[0]); for c in m.room.foes.get_children(): c.queue_free()
		var w:int=m.room.w; var y:int=e.y; var sd:=0; for s in [1,-1]: if m.room.f(e.x+s*8,y-6)&32: sd=s
		var x:int=e.x; while m.room.f(x,y-6)&32: x+=sd
		m.pl.position=Vector2((x+sd*2)*24,(y+1)*24); m.pl.vel=Vector2.ZERO; var a:="left" if sd>0 else "right"; var k:=0; Input.action_press(a)
		while absf(m.pl.position.x-(e.x+1)*24)>50 and k<900 and not m.pl.dead: await fr(1); k+=1; if m.pl.ground and k%6==0 and m.pl.at((12 if sd<0 else -12)+(-sd*8),-20)&1: await tap("jump",14)
		Input.action_release(a); var got:bool=absf(m.pl.position.x-(e.x+1)*24)<=50 and not m.pl.dead; ok("독한 굴 %s 허파 %s"%[id,ab==63],got==(ab==63),"체력 %d %.1f초"%[G.s.hp,k/60.0]); if m.pl.dead: await get_tree().create_timer(4.5).timeout
