class_name Foe extends Body
## 원래 사람이었던 것들. 표의 숫자와 공격 방식만 다르고 뼈대는 같다.
# hp, 걷는 빠르기, 보는 거리, 공격 거리, 준비, 휘두름, 쉬는 시간, 공격 방식, 동전
const T:={
neighbor=[13,58,300,62,.50,.22,.70,"claw",3],wick=[12,46,360,280,.65,.20,1.4,"lob",4],drunk=[22,74,300,120,.60,.45,.95,"lunge",5],
stoker=[25,50,420,330,.70,.20,1.5,"coal",7],gauge=[20,44,320,105,1.0,.25,1.3,"burst",7],conductor=[24,72,380,200,.55,.34,.95,"rush",8],runner=[16,66,430,330,.55,1.1,1.2,"charge",7],
drowned=[24,42,300,74,.55,.25,.85,"claw",8],eel=[17,70,380,240,.45,.55,1.1,"dart",8],watcher=[15,60,460,400,.80,.15,1.6,"aim",9],clerk=[20,48,430,360,.70,.20,1.5,"ink",9],
mourner=[28,38,380,270,.85,.25,1.6,"candle",11],guard=[34,44,340,140,.60,.24,.95,"spear",12],redone=[32,104,460,170,.45,.50,.80,"lunge",12],
scare=[18,62,250,170,.40,.45,.75,"lunge",4],parasol=[18,46,360,190,.55,.50,1.3,"spin",7],hopper=[26,40,420,330,.60,1.0,1.2,"stomp",8],sigman=[24,50,460,370,.60,.25,1.6,"disc",9],
bloat=[12,52,400,0,.5,.2,1.0,"none",7],starrer=[20,40,460,400,.55,.25,1.4,"blink",10],bellman=[32,34,440,360,.90,1.2,1.4,"toll",12],split=[34,92,460,92,.40,.24,.55,"claw",13],
roofbird=[8,80,360,260,.40,.70,1.3,"dive",3],moth=[9,60,340,220,.55,.20,1.5,"drop",4],redbat=[15,120,460,300,.34,.75,.95,"dive",9]}
const FLY:=["roofbird","moth","watcher","redbat","bloat"]
const POP:=.62
var key:=""; var k:=""; var c:=[]; var hp:=10.0; var st:="walk"; var t:=0.0; var rig:Rig; var dir:=1; var home:=Vector2.ZERO; var fl:=0.0; var fly:=false; var av:=Vector2.ZERO; var kb:=0.0; var dead:=false; var bob:=0.0; var fired:=false; var awake:=false; var drag:=1.0; var blocked:=false
func setup(kind:String,at_:Vector2,rm)->void:
	k=kind; c=T[kind]; hp=c[0]; room=rm; position=at_; home=at_; fly=k in FLY; rig=Rig.make(kind,.86); add_child(rig); dir=1 if randf()<.5 else -1; hw=17; ht=62; t=randf()*2; bob=randf()*9
	if k=="runner": ht=42; hw=20
	if fly: hw=16; ht=36
	if k=="eel": hw=26; ht=26
	if k=="guard" or k=="sigman" or k=="bellman": ht=70
	if k=="bloat": hw=24; ht=52; drag=1.5
	if k=="scare": st="still"      # 허수아비인 척 서 있다
func hitbox()->Rect2: return box().grow(7) if not dead else Rect2(-9999,-9999,1,1)
func struck(dmg:float,d:int,how:String)->bool:
	if dead: return false
	blocked=(k=="guard" and st in["walk","chase"] and d==-dir and not how in["thrust","pogo","fire"]) or (k=="parasol" and st in["walk","chase","wind"] and (d==-dir or how=="pogo") and how!="fire")
	if blocked: G.m.fx.burst(mid()+Vector2(dir*20,0),6,Color(1,.9,.7),190,"spark",.3); Snd.play("clank",.8); kb=d*120; return true
	hp-=dmg; fl=1.0; kb=d*(230 if not fly else 300)*drag; awake=true; Snd.play("hit",.42); Snd.play("h_"+k,.75); G.m.fx.burst(mid(),9,Color(.05,.05,.08),230,"dot",.5); G.m.fx.burst(mid(),4,G.TINT[room.region],150,"spark",.3)
	if st=="wind" and how=="thrust" and hp>0: st="rec"; t=.5
	if hp<=0: _die(d)
	elif st=="walk" or st=="still": st="chase"; t=.12
	elif st=="chase": t=minf(t,.12)      # 맞기만 하지 않고 되받아친다
	return true
func _die(d:int)->void:
	dead=true; t=0.0; G.m.slain[key]=1; Snd.play("d_"+k,.8); vel=Vector2(d*170,-220); G.m.fx.coin(mid(),c[8]); G.m.fx.burst(mid(),20,Color(.05,.05,.08),260,"dot",.8); G.m.fx.burst(mid(),9,G.TINT[room.region],110,"motes",1.4,40)
	if k=="bloat": t=POP; vel=Vector2(d*120,-60); Snd.play("h_bloat",.7,.7)
	if k=="split": for s in [-1,1]: var f:=Foe.new(); f.key=key+"/%d"%s; f.setup("redbat",mid()+Vector2(s*26,-18),room); f.hp=6; f.kb=s*260; f.st="chase"; f.t=.55; room.foes.call_deferred("add_child",f)
	if G.s.hp<G.s.maxhp and randf()<(.06 if G.s.hp>2 else .20): var e=Ent.make({t="warm",x=0,y=0},room,-1); e.position=mid(); room.ents.call_deferred("add_child",e)
func see(pl)->bool:
	var d:Vector2=pl.mid()-mid()
	if absf(d.x)>c[2] or absf(d.y)>(210 if not fly else 300) or pl.dead or G.m.busy: return false
	var n:=int(d.length()/22)+1
	for i in n: var p:=mid()+d*float(i)/n; if room.f(int(p.x/24),int(p.y/24))&1: return false
	return true
func _physics_process(dt:float)->void:
	var pl=G.m.pl
	if pl==null: return
	var dp:Vector2=pl.position-position; var near:bool=absf(dp.x)<1000 and absf(dp.y)<760
	if not near: return
	t-=dt; fl=max(0.0,fl-dt*6); kb*=pow(.004,dt); rig.flash(fl*.8); bob+=dt
	if dead and k=="bloat": _pop(dt); return
	if dead:
		modulate.a=max(0.0,modulate.a-dt*1.9); vel.y+=1400*dt; move(dt); rig.ink(1.0-modulate.a); _pose(dt,0)
		if modulate.a<=0: queue_free()
		return
	var s:=signi(int(dp.x)) if absf(dp.x)>6 else dir; var sp:float=c[1]; var mv:=0.0
	match st:
		"still":
			if near and absf(dp.x)<118 and absf(dp.y)<90 and see(pl): dir=s; st="wind"; t=c[4]; fired=false; awake=true; Snd.play("h_scare",.7,.8); G.m.fx.burst(mid(),8,Color(.85,.72,.46),130,"leaf",.7,60)
		"walk":
			mv=dir*sp*.5; if t<=0: t=randf_range(1.6,4.0); dir=-dir if randf()<.5 else dir
			if not fly and k!="eel" and (_edge(dir) or wall==dir) : dir=-dir
			if (fly or k=="eel") and absf(position.x-home.x)>150: dir=signi(int(home.x-position.x))
			if see(pl): st="chase"; awake=true; t=randf_range(.15,.5)
		"chase":
			dir=s; var far:float=absf(dp.x); var r:float=c[3]
			if c[7] in["lob","coal","ink","candle","aim","drop","disc","blink","toll"]: mv=dir*sp if far>r*.8 else (-dir*sp*.8 if far<r*.35 else 0.0)
			else: mv=dir*sp if far>r*.55 else 0.0
			if not fly and k!="eel" and _edge(signi(int(mv))): mv=0
			if t<=0 and far<r and absf(dp.y)<(120 if not fly else 300) and see(pl): st="wind"; t=c[4]; fired=false; Snd.play("swing",.18,.6)
			elif far>c[2]*1.6 or absf(dp.y)>330: st="walk"
		"wind": if t<=0: st="hit"; t=c[5]; _launch(pl,dp)
		"hit":
			mv=av.x
			if c[7]=="stomp" and ground and t<c[5]-.15: _land(); t=0.0
			elif c[7]=="toll": _toll(pl)
			if t<=0: st="rec"; t=c[6]; av=Vector2.ZERO
		"rec": if t<=0: st="chase"; t=randf_range(.1,.4)
	if fly: _air(dt,pl,dp,mv)
	elif k=="eel": _water(dt,dp,mv)
	else:
		vel.x=mv+kb; vel.y=min(vel.y+1611*dt,720.0)
		if st=="hit" and c[7]=="charge" and wall!=0: st="rec"; t=1.0; G.m.shake(4); av=Vector2.ZERO
		move(dt)
		if touch()&8: hp=0; _die(-dir)
	if st!="still" and hitbox().grow(-13).intersects(pl.box().grow(-4)): pl.hurt(1,sign(dp.x))
	if st=="hit" and c[7] in["claw","spear","spin"]: var R:=Rect2(position.x+(0 if dir>0 else -c[3]),position.y-ht+6,c[3],ht-10) if c[7]!="spear" else Rect2(position.x+(0 if dir>0 else -c[3]),position.y-48,c[3],24); if R.intersects(pl.box().grow(-3)): pl.hurt(1,dir)
	rig.turn(dir); _pose(dt,clamp(absf(mv)/90.0,0,1.2))
func _edge(d:int)->bool:
	if d==0 or not ground: return false
	var q:=at(d*(hw+8),6); return not q&3 or at(d*(hw+8),-6)&8!=0
func _launch(pl,dp:Vector2)->void:
	var fx=G.m.fx; var o:Vector2=mid()
	match c[7]:
		"claw": av=Vector2(dir*150,0); fx.slash(position+Vector2(dir*8,-36),0.0 if dir>0 else PI,dir,c[3]+4,Color(.8,.78,.85)); Snd.play("swing",.4,.8)
		"spear": av=Vector2(dir*60,0); fx.slash(position+Vector2(dir*18,-34),0.0 if dir>0 else PI,dir,c[3]+10,Color(.95,.9,.8),"line"); Snd.play("thrust",.5,.8)
		"spin": av=Vector2(dir*250,0); fx.slash(position+Vector2(dir*14,-38),0.0 if dir>0 else PI,dir,78,Color(1,.72,.70)); Snd.play("dash",.45,.8)
		"stomp": av=Vector2(clamp(dp.x/.74,-430,430),0); vel.y=-600; Snd.play("dial",.7,1.5); fx.burst(position,6,Color(.3,.25,.22),160,"rock",.4,60)
		"disc": var q=fx.shot(o+Vector2(dir*22,-14),Vector2(dir*560,clamp(dp.y*.35,-60,60)),"disc",1.9,0,13); q.ax=-dir*640.0; Snd.play("swing",.6,1.35)
		"blink": _blink(pl); for i in [-1,0,1]: fx.shot(mid()+Vector2(dir*20,-20),(pl.mid()-mid()).normalized().rotated(i*.30)*270,"spark",2.4,0,8)
		"lunge": av=Vector2(dir*(330 if k!="redone" else 420),0); vel.y=-330; Snd.play("jump",.4,.7)
		"rush": av=Vector2(dir*560,0); fx.slash(position+Vector2(dir*8,-36),0.0 if dir>0 else PI,dir,64,Color(.85,.95,.95)); Snd.play("dash",.5)
		"charge": av=Vector2(dir*430,0); Snd.play("dash",.5,.7)
		"lob","coal","candle":
			var n:=3 if c[7]=="candle" else 1
			for i in n: var tt:=.85+i*.16; var g:=900.0; var q=fx.shot(o+Vector2(dir*14,-26),Vector2(clamp(dp.x+(i-1)*70*float(n>1),-420,420)/tt,(dp.y-10-.5*g*tt*tt)/tt),"coal" if c[7]=="coal" else "ember",3.0,g,8); q.ignite=c[7]!="coal"
			Snd.play("fire",.5)
		"ink":
			for i in [-1,0,1]: fx.shot(o+Vector2(dir*16,-14),(pl.mid()-o).normalized().rotated(i*.22)*300,"ink",2.4,0,7)
			Snd.play("shot",.5)
		"aim": fx.shot(o+Vector2(dir*20,0),(pl.mid()-o).normalized()*390,"spark",2.4,0,8); Snd.play("shot",.5,1.3)
		"drop": var q=fx.shot(o,Vector2(dp.x*.7,40),"ember",3,520,7); q.ignite=true; Snd.play("fire",.4)
		"burst":
			for i in 8: fx.shot(o,Vector2.from_angle(i*TAU/8+.2)*260,"spark",.62,0,8)
			fx.ring(o,110,Color(1,.7,.45)); Snd.play("steam",.7); G.m.shake(3)
		"dive": av=(pl.mid()-o).normalized()*(410 if k!="redbat" else 520); Snd.play("swing",.4,1.4)
		"dart": av=(pl.mid()-o).normalized()*430; Snd.play("splash",.4,1.3)
## 내려선 자리에서 양쪽으로 땅울림
func _land()->void:
	Snd.play("slam",.6,1.2); G.m.shake(5); G.m.fx.burst(position,10,Color(.34,.28,.24),230,"rock",.5,120)
	for s in [-1,1]: var w=G.m.fx.shot(position+Vector2(s*26,0),Vector2(s*250,0),"wave",.85,0,15); w.h=28.0; w.c=Color(1,.78,.52)
## 종을 세 번 친다. 칠 때마다 그때 서 있던 자리에서 가시가 솟는다
var tolls:=0
func _toll(pl)->void:
	if not fired: fired=true; tolls=0
	if tolls<3 and t<c[5]-tolls*.38:
		tolls+=1; Snd.play("h_bellman",.8,.94+tolls*.06); G.m.fx.ring(mid()+Vector2(0,-30),120,Color(1,.88,.6),.5); var y:=int(pl.position.y/24)
		for i in 9:
			if room.f(int(pl.position.x/24),y+i)&3: var q=G.m.fx.shot(Vector2(pl.position.x,(y+i)*24.0),Vector2.ZERO,"thorn",1.15,0,15); q.h=74.0; break
## 별빛으로 흩어졌다가 등 뒤나 앞쪽 다른 자리에 선다
func _blink(pl)->void:
	G.m.fx.burst(mid(),18,Color(1,.94,.75),170,"motes",.6); Snd.play("dash",.4,1.7); var xs:=[150.0,-150.0,210.0,-210.0,100.0,-100.0]; if randf()<.5: xs.reverse()
	for dx in xs:
		var p:=Vector2(pl.position.x+dx,position.y); var x:=int(p.x/24); var y:=int((p.y-4)/24); var free:=true
		for i in range(-1,2): for j in 4: if room.f(x+i,y-j)&9: free=false
		if free and room.f(x-1,y+1)&3 and room.f(x+1,y+1)&3 and not room.f(x,y)&56: position=p; break
	dir=1 if pl.position.x>position.x else -1; G.m.fx.burst(mid(),18,Color(1,.94,.75),150,"motes",.6); G.m.fx.ring(mid(),50,Color(1,.94,.75),.3)
## 부푼 것은 잠깐 떨다가 터진다
func _pop(dt:float)->void:
	vel*=pow(.05,dt); move(dt); var q:=1.0-clampf(t/POP,0,1); rig.scale=Vector2(rig.sz*rig.face,rig.sz)*(1.0+.35*q+.06*sin(q*60)); rig.flash(q*.7); rig.fly(dt,2.0)
	if t>0: return
	Snd.play("splash",.8,.8); G.m.shake(5); G.m.fx.ring(mid(),104,Color(.6,1,.88),.35); G.m.fx.burst(mid(),30,Color(.45,.9,.78),330,"dot",.6); var pl=G.m.pl
	if pl.mid().distance_to(mid())<104: pl.hurt(1,signf(pl.position.x-position.x))
	for e in room.foes.get_children(): if e is Foe and e!=self and not e.dead and e.mid().distance_to(mid())<104: e.struck(14.0,signi(int(e.position.x-position.x)),"fire")
	queue_free()
func _air(dt:float,pl,dp:Vector2,mv:float)->void:
	var want:=Vector2(mv,0)
	if st=="chase" or st=="wind" or st=="rec": var hy:float=pl.position.y-(8 if k=="bloat" else 150 if c[7]!="aim" else 120)+sin(bob*1.7)*16; want.y=clamp((hy-position.y)*2.0,-150,150)
	elif st=="hit" and c[7]=="dive": want=av.lerp(Vector2(av.x,-abs(av.y)*.9),clamp(1.0-t/c[5],0,1)); vel=want+Vector2(kb,0); move(dt); return
	else: want.y=(home.y-position.y)*1.2+sin(bob*1.9)*26
	vel=vel.lerp(want+Vector2(kb,0),min(1.0,dt*5)); move(dt)
	if wall!=0 and st=="walk": dir=-wall
func _water(dt:float,dp:Vector2,mv:float)->void:
	var want:=Vector2(mv,sin(bob*1.4)*22)
	if st=="chase": want.y=clamp(dp.y-30,-70,70)
	elif st=="hit": want=av
	if not at(0,-ht-14)&16: want.y=max(want.y,60.0)
	vel=vel.lerp(want+Vector2(kb,0),min(1.0,dt*5)); move(dt); if wall!=0: dir=-wall
func _pose(dt:float,sp:float)->void:
	var ac:=""; var q:=0.0
	if st=="wind": ac="wind" if fly else {claw="w_sweep",spear="w_rush",lunge="w_rush",rush="w_rush",charge="w_rush",lob="w_throw",coal="w_throw",candle="w_throw",ink="w_throw",burst="w_call",spin="w_sweep",stomp="w_low",disc="w_throw",blink="w_call",toll="w_high"}.get(c[7],"wind"); q=1.0-t/c[4]
	elif st=="hit": ac="hit" if not c[7] in["spear","spin"] else "thrust"; q=1.0-t/c[5] if c[7]!="toll" else fmod(1.0-t/c[5],.33)*3.0
	if st=="still": rig.r("armF",-1.05); rig.r("armB",1.35); rig.r("body",.04*sin(bob*1.1)); rig.queue_redraw(); return
	if fly: rig.fly(dt,1.0+float(st=="hit"),ac,q)
	elif k=="eel": rig.eel(dt,1.6 if st=="hit" else .3)
	else: rig.walk(dt,sp,not ground and not dead,vel.y,ac if not dead else "hurt",q)
