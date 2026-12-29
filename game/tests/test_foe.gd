extends Node
## 1.0판에 더한 적 여덟, 그 뒤에 얻는 부적 셋, 적마다 다른 소리.
var m; var bad:=0; var pl
func ok(n:String,g:bool,v="")->void: print("%s  %s  %s"%["통과" if g else "실패",n,v]); bad+=int(not g)
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func tap(a:String,n:=2)->void: Input.action_press(a); await fr(n); Input.action_release(a)
func put(k:String,dx:float,go:=true):
	for c in m.room.foes.get_children(): c.free()
	m.fx.shots.clear(); pl.position=Vector2(40*24,60*24); pl.vel=Vector2.ZERO; pl.face=1 if dx>0 else -1; pl.act=""; pl.inv=0; pl.dinv=0; pl.dash_cd=0; G.s.hp=5
	var f=Foe.new(); f.key="t"; f.setup(k,pl.position+Vector2(dx,-60 if k in Foe.FLY else 0),m.room); f.dir=-pl.face; m.room.foes.add_child(f); f.set_physics_process(go); await fr(3); return f
func until(f,s:String,n:=400)->bool:
	for i in n:
		if not is_instance_valid(f): return false
		if f.st==s: return true
		await fr(1)
	return false
func _ready()->void:
	m=G.m; m.playing=true; m.busy=false; m.ui.skip_test=true; G.s=G.fresh(); for q in ["crowbar","beat_lamplighter","began","h_heal"]: G.set_flag(q)
	var miss:=[]; for k in Foe.T: for p in ["h_","d_"]: if not ResourceLoader.exists("res://audio/sfx/%s%s.wav"%[p,k]): miss.append(p+k)
	for k in Boss.MID: if not ResourceLoader.exists("res://audio/sfx/h_%s.wav"%k): miss.append(k)
	ok("적마다 소리",miss.is_empty(),miss)
	await m.enter("V01",null); var r=m.room; for c in r.foes.get_children()+r.ents.get_children(): c.free()
	r.fl.fill(0); r.d=r.d.duplicate(); r.d.ex=[]; for q in [[0,60,r.w,3],[0,0,2,r.h],[r.w-2,0,2,r.h]]: for y in range(q[1],q[1]+q[3]): for x in range(q[0],q[0]+q[2]): r.fl[y*r.w+x]=5
	pl=m.pl; var f
	f=await put("scare",260); await fr(120); var a:bool=f.st=="still" and G.s.hp==5; pl.position.x+=160; await fr(8); ok("허수아비는 가까이 가야 움직인다",a and f.st=="wind",f.st)
	f=await put("parasol",60,false); f.st="chase"; await tap("swing"); await fr(14); var h0:float=f.hp; f.st="rec"; await fr(14); await tap("swing"); await fr(14); ok("우산은 앞을 막고, 접었을 때 맞는다",h0==18.0 and f.hp<18.0,[h0,f.hp])
	f=await put("parasol",60,false); f.st="chase"; f.dir=1; await tap("swing"); await fr(14); ok("우산 뒤는 비어 있다",f.hp<18.0,f.hp); f=await put("parasol",150); await until(f,"hit"); await fr(6)
	f=await put("hopper",240); await until(f,"hit"); await fr(18); await until(f,"rec"); var n:int=m.fx.shots.filter(func(q): return q.k=="wave").size(); ok("뛰어내리면 양쪽으로 땅울림",n==2 and f.ground,n)
	f=await put("sigman",250); pl.position.x-=60; await until(f,"hit"); await fr(3); var q=m.fx.shots[0]; var x0:float=q.p.x; var far:=0.0; pl.position.y-=200; 
	for i in 100:
		await fr(1); far=maxf(far,absf(q.p.x-x0))
	ok("원판이 돌아온다",far>180 and absf(q.p.x-x0)<150,[far,q.p.x-x0])
	f=await put("bloat",70); var o=Foe.new(); o.key="o"; o.setup("neighbor",f.position+Vector2(50,60),r); r.foes.add_child(o); o.set_physics_process(false); f.position=pl.position+Vector2(60,0); f.struck(99,1,"swing"); await fr(20); var h1:int=G.s.hp; await fr(30); ok("부푼 것은 뒤늦게 터진다",h1==5 and G.s.hp==4 and o.hp<13,[h1,G.s.hp,o.hp])
	f=await put("starrer",300); x0=f.position.x; await until(f,"hit"); await fr(2); n=m.fx.shots.size(); ok("별을 세는 것은 자리를 옮겨 셋을 쏜다",absf(f.position.x-x0)>60 and n==3 and f.at(0,6)&3,[f.position.x-x0,n])
	f=await put("bellman",260); await until(f,"hit"); n=0; var seen:={}; 
	for i in 72:
		await fr(1); G.s.hp=5; if i%9==0: pl.position.x+=20
		for z in m.fx.shots: seen[z.p.x]=1
	ok("종을 세 번 친다",seen.size()==3,seen.keys())
	f=await put("split",80); await until(f,"wind"); f.struck(99,1,"swing"); await fr(4); n=r.foes.get_children().filter(func(z): return z is Foe and z.k=="redbat").size(); ok("겹친 것은 둘로 갈라진다",n==2,n)
	# 새 부적
	G.s.charms=["whistle","star","bar"]; var e:=[]
	for w in [[],["whistle"]]:
		G.s.worn=w; f=await put("neighbor",70,false); f.hp=99; await tap("dodge",1); await fr(24); e.append(99-f.hp)
	ok("호루라기: 대시로 다친다",e[0]==0 and e[1]>0,e); e=[]
	for w in [[],["star"]]:
		G.s.worn=w; await put("neighbor",400,false); G.s.em=99; await tap("heal"); await fr(3); e.append(99-G.s.em)
	ok("별 부스러기: 불씨를 덜 쓴다",e==[33,22],e); G.s.worn=["bar"]; await put("neighbor",400,false); pl.bar_t=0; pl.hurt(1,1); var g0:int=G.s.hp; pl.inv=0; pl.hurt(1,1); ok("빗장: 한 번만 막는다",g0==5 and G.s.hp==4 and pl.bar_t>19,[g0,G.s.hp]); G.s.worn=[]
	for i in 60: await fr(1)
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
