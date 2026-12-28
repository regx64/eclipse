extends Node
## 0.8판 전투: 내려찍고 튀기, 불씨 모으기, 회복, 던지기, 달 앞 등불
var m; var bad:=0
func ok(n:String,g:bool,v="")->void: print("%s  %s  %s"%["통과" if g else "실패",n,v]); bad+=int(not g)
func rel()->void: for a in G.KEYS: Input.action_release(a)
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func tap(a:String,n:=2)->void: Input.action_press(a); await fr(n); Input.action_release(a)
func fresh(ab:int,at:Vector2,rects:Array)->void:
	G.s=G.fresh(); G.s.ab=ab; G.set_flag("crowbar"); await m.enter("V01",null); var r=m.room
	for c in r.foes.get_children()+r.ents.get_children(): c.free()
	r.fl.fill(0); r.d=r.d.duplicate(); r.d.ex=[]
	for q in [[0,60,r.w,3,5],[0,0,2,r.h,5],[r.w-2,0,2,r.h,5]]+rects:
		for y in range(q[1],q[1]+q[3]): for x in range(q[0],q[0]+q[2]): r.fl[y*r.w+x]=q[4]
	m.pl.position=at*24.0; m.pl.safe=m.pl.position; m.pl.vel=Vector2.ZERO; await fr(4)
func foe(k:String,at:Vector2,stay:=true):
	var f=Foe.new(); f.key="t"; f.setup(k,at*24.0,m.room); m.room.foes.add_child(f); f.set_physics_process(not stay); return f
func _ready()->void:
	m=G.m; m.playing=true; m.busy=false
	# 가시밭을 내려찍기만으로 건넌다
	await fresh(0,Vector2(38,60),[[42,60,16,1,0],[42,61,16,1,8],[42,62,16,1,5]]); var pl=m.pl; Input.action_press("right")
	while pl.position.x<41.2*24: await fr(1)
	Input.action_press("jump"); await fr(12); Input.action_release("jump"); Input.action_press("down"); var n:=0; var lo:=9e9
	for i in 400:
		await fr(1); if pl.ground and pl.position.x>58*24 or pl.position.x<41*24: break
		if pl.vel.y<-600 and i>10: n+=1
		if pl.vel.y>0 and pl.position.y>58.6*24 and pl.act=="": await tap("swing",1)
	rel(); ok("가시밭 열여섯 칸을 찍고 건넘",pl.position.x>58*24 and G.s.hp==5,"튄 횟수 %d 체력 %d"%[n,G.s.hp])
	# 적을 찍으면 튀고 불씨가 모인다
	await fresh(0,Vector2(40,56),[]); pl=m.pl; var f=foe("neighbor",Vector2(40,60)); Input.action_press("down"); await tap("swing"); var top:=9e9; var y0:float=pl.position.y
	for i in 40: await fr(1); top=minf(top,pl.position.y)
	rel(); ok("적을 찍고 튐",top<y0-24 and f.hp<13,"%.1f칸 위, 적 체력 %.0f, 불씨 %d"%[60-top/24,f.hp,G.s.em]); ok("불씨 한 대에 11",G.s.em==11)
	# 창지기는 앞에서 막지만 위에서 찍으면 맞는다. 막히면 불씨가 안 모인다
	await fresh(0,Vector2(38.4,60),[]); pl=m.pl; f=foe("guard",Vector2(40.4,60)); f.dir=-1; f.st="chase"; pl.face=1; await tap("swing"); await fr(20); ok("막히면 불씨 없음",G.s.em==0 and f.hp==34)
	pl.position=Vector2(40.4*24,55*24); await fr(4); Input.action_press("down"); await tap("swing"); await fr(20); rel(); ok("머리 위는 못 막음",f.hp<34,"%.0f"%f.hp)
	# 회복
	await fresh(0,Vector2(40,60),[]); pl=m.pl; G.s.hp=2; G.s.em=99; Input.action_press("heal"); var t:=0
	while G.s.hp<3 and t<200: await fr(1); t+=1
	ok("한 칸 낫는 데 걸린 초",G.s.hp==3 and G.s.em==66 and t<75,"%.2f"%(t/60.0)); await fr(130); rel(); ok("계속 누르면 이어서",G.s.hp==5 and G.s.em==0,"체력 %d 불씨 %d"%[G.s.hp,G.s.em])
	G.s.hp=2; G.s.em=99; Input.action_press("heal"); await fr(40); pl.hurt(1,1); await fr(30); ok("맞으면 끊긴다",G.s.hp==1 and G.s.em==99); rel(); await fr(90)
	G.s.em=20; Input.action_press("heal"); await fr(90); rel(); ok("모자라면 안 된다",G.s.hp==1 and G.s.em==20)
	# 던지기
	await fresh(0,Vector2(40,60),[]); pl=m.pl; pl.face=1; G.s.em=99; f=foe("guard",Vector2(50,60)); f.dir=-1; f.st="chase"; await tap("heal"); await fr(30); ok("보스 전에는 못 던짐",f.hp==34 and G.s.em==99)
	G.set_flag("beat_lamplighter"); var f2=foe("neighbor",Vector2(53,60)); await tap("heal"); await fr(50); ok("던지면 꿰뚫는다",f.hp<=19 and f2.dead and G.s.em==66,"%.0f"%f.hp)
	# 달 앞 등불
	G.s=G.fresh(); for q in ["crowbar","rescued","truth","moonbound","began"]: G.set_flag(q)
	G.s.ab=63; await m.enter("M03",null); var sv=m.room.ents.get_children().filter(func(e): return e is Ent and e.t=="save"); ok("달 방에 등불",sv.size()==1); m.rest(sv[0]); m.pl.position=sv[0].position; m.pl.hurt(99,1,true); await get_tree().create_timer(4.5).timeout; ok("죽으면 달에서 다시",m.room.id=="M03" and G.s.em==0,m.room.id)
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
