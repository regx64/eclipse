class_name Foe extends Body
## 원래 사람이었던 것들. 표의 숫자와 공격 방식만 다르고 뼈대는 같다.
# hp, 걷는 빠르기, 보는 거리, 공격 거리, 준비, 휘두름, 쉬는 시간, 공격 방식, 동전
const T:={
neighbor=[13,58,300,62,.50,.22,.70,"claw",3],wick=[12,46,360,280,.65,.20,1.4,"lob",4],drunk=[22,74,300,120,.60,.45,.95,"lunge",5],
stoker=[25,50,420,330,.70,.20,1.5,"coal",7],gauge=[20,44,320,105,1.0,.25,1.3,"burst",7],conductor=[24,72,380,200,.55,.34,.95,"rush",8],runner=[16,66,430,330,.55,1.1,1.2,"charge",7],
drowned=[24,42,300,74,.55,.25,.85,"claw",8],eel=[17,70,380,240,.45,.55,1.1,"dart",8],watcher=[15,60,460,400,.80,.15,1.6,"aim",9],clerk=[20,48,430,360,.70,.20,1.5,"ink",9],
mourner=[28,38,380,270,.85,.25,1.6,"candle",11],guard=[34,44,340,140,.60,.24,.95,"spear",12],redone=[32,104,460,170,.45,.50,.80,"lunge",12],
roofbird=[8,80,360,260,.40,.70,1.3,"dive",3],moth=[9,60,340,220,.55,.20,1.5,"drop",4],redbat=[15,120,460,300,.34,.75,.95,"dive",9]}
const FLY:=["roofbird","moth","watcher","redbat"]
var key:=""; var k:=""; var c:=[]; var hp:=10.0; var st:="walk"; var t:=0.0; var rig:Rig; var dir:=1; var home:=Vector2.ZERO; var fl:=0.0; var fly:=false; var av:=Vector2.ZERO; var kb:=0.0; var dead:=false; var bob:=0.0; var fired:=false; var awake:=false; var drag:=1.0; var blocked:=false
func setup(kind:String,at_:Vector2,rm)->void:
	k=kind; c=T[kind]; hp=c[0]; room=rm; position=at_; home=at_; fly=k in FLY; rig=Rig.make(kind,.86); add_child(rig); dir=1 if randf()<.5 else -1; hw=17; ht=62; t=randf()*2; bob=randf()*9
	if k=="runner": ht=42; hw=20
	if fly: hw=16; ht=36
	if k=="eel": hw=26; ht=26
	if k=="guard": ht=70
func hitbox()->Rect2: return box().grow(7) if not dead else Rect2(-9999,-9999,1,1)
func struck(dmg:float,d:int,how:String)->bool:
	if dead: return false
	blocked=k=="guard" and st in["walk","chase"] and d==-dir and not how in["thrust","pogo","fire"]
	if blocked: G.m.fx.burst(mid()+Vector2(dir*20,0),6,Color(1,.9,.7),190,"spark",.3); Snd.play("clank",.8); kb=d*120; return true
	hp-=dmg; fl=1.0; kb=d*(230 if not fly else 300)*drag; awake=true; Snd.play("hit",.75); G.m.fx.burst(mid(),9,Color(.05,.05,.08),230,"dot",.5); G.m.fx.burst(mid(),4,G.TINT[room.region],150,"spark",.3)
	if st=="wind" and how=="thrust" and hp>0: st="rec"; t=.5
	if hp<=0: _die(d)
	elif st=="walk": st="chase"; t=.12
	elif st=="chase": t=minf(t,.12)      # 맞기만 하지 않고 되받아친다
	return true
func _die(d:int)->void:
	dead=true; t=0.0; G.m.slain[key]=1; Snd.play("die",.35,1.35); vel=Vector2(d*170,-220); G.m.fx.coin(mid(),c[8]); G.m.fx.burst(mid(),20,Color(.05,.05,.08),260,"dot",.8); G.m.fx.burst(mid(),9,G.TINT[room.region],110,"motes",1.4,40)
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
	if dead:
		modulate.a=max(0.0,modulate.a-dt*1.9); vel.y+=1400*dt; move(dt); rig.ink(1.0-modulate.a); _pose(dt,0)
		if modulate.a<=0: queue_free()
		return
	var s:=signi(int(dp.x)) if absf(dp.x)>6 else dir; var sp:float=c[1]; var mv:=0.0
	match st:
		"walk":
			mv=dir*sp*.5; if t<=0: t=randf_range(1.6,4.0); dir=-dir if randf()<.5 else dir
			if not fly and k!="eel" and (_edge(dir) or wall==dir) : dir=-dir
			if (fly or k=="eel") and absf(position.x-home.x)>150: dir=signi(int(home.x-position.x))
			if see(pl): st="chase"; awake=true; t=randf_range(.15,.5)
		"chase":
			dir=s; var far:float=absf(dp.x); var r:float=c[3]
			if c[7] in["lob","coal","ink","candle","aim","drop"]: mv=dir*sp if far>r*.8 else (-dir*sp*.8 if far<r*.35 else 0.0)
			else: mv=dir*sp if far>r*.55 else 0.0
			if not fly and k!="eel" and _edge(signi(int(mv))): mv=0
			if t<=0 and far<r and absf(dp.y)<(120 if not fly else 300) and see(pl): st="wind"; t=c[4]; fired=false; Snd.play("swing",.18,.6)
			elif far>c[2]*1.6 or absf(dp.y)>330: st="walk"
		"wind": if t<=0: st="hit"; t=c[5]; _launch(pl,dp)
		"hit": mv=av.x; if t<=0: st="rec"; t=c[6]; av=Vector2.ZERO
		"rec": if t<=0: st="chase"; t=randf_range(.1,.4)
	if fly: _air(dt,pl,dp,mv)
	elif k=="eel": _water(dt,dp,mv)
	else:
		vel.x=mv+kb; vel.y=min(vel.y+1611*dt,720.0)
		if st=="hit" and c[7]=="charge" and wall!=0: st="rec"; t=1.0; G.m.shake(4); av=Vector2.ZERO
		move(dt)
		if touch()&8: hp=0; _die(-dir)
	if hitbox().grow(-13).intersects(pl.box().grow(-4)): pl.hurt(1,sign(dp.x))
	if st=="hit" and c[7] in["claw","spear"]: var R:=Rect2(position.x+(0 if dir>0 else -c[3]),position.y-ht+6,c[3],ht-10) if c[7]=="claw" else Rect2(position.x+(0 if dir>0 else -c[3]),position.y-48,c[3],24); if R.intersects(pl.box().grow(-3)): pl.hurt(1,dir)
	rig.turn(dir); _pose(dt,clamp(absf(mv)/90.0,0,1.2))
func _edge(d:int)->bool:
	if d==0 or not ground: return false
	var q:=at(d*(hw+8),6); return not q&3 or at(d*(hw+8),-6)&8!=0
func _launch(pl,dp:Vector2)->void:
	var fx=G.m.fx; var o:Vector2=mid()
	match c[7]:
		"claw": av=Vector2(dir*150,0); fx.slash(position+Vector2(dir*8,-36),0.0 if dir>0 else PI,dir,c[3]+4,Color(.8,.78,.85)); Snd.play("swing",.4,.8)
		"spear": av=Vector2(dir*60,0); fx.slash(position+Vector2(dir*18,-34),0.0 if dir>0 else PI,dir,c[3]+10,Color(.95,.9,.8),"line"); Snd.play("thrust",.5,.8)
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
func _air(dt:float,pl,dp:Vector2,mv:float)->void:
	var want:=Vector2(mv,0)
	if st=="chase" or st=="wind" or st=="rec": var hy:float=pl.position.y-(150 if c[7]!="aim" else 120)+sin(bob*1.7)*16; want.y=clamp((hy-position.y)*2.0,-150,150)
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
	if st=="wind": ac="wind" if fly else {claw="w_sweep",spear="w_rush",lunge="w_rush",rush="w_rush",charge="w_rush",lob="w_throw",coal="w_throw",candle="w_throw",ink="w_throw",burst="w_call"}.get(c[7],"wind"); q=1.0-t/c[4]
	elif st=="hit": ac="hit" if c[7]!="spear" else "thrust"; q=1.0-t/c[5]
	if fly: rig.fly(dt,1.0+float(st=="hit"),ac,q)
	elif k=="eel": rig.eel(dt,1.6 if st=="hit" else .3)
	else: rig.walk(dt,sp,not ground and not dead,vel.y,ac if not dead else "hurt",q)
