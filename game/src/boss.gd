class_name Boss extends Body
## 보스 넷. 공격 하나하나를 순서대로 적은 '생각' 함수(brain)로 움직인다. 붉은 달은 final.gd 에 있다.
signal tock
const HP:={lamplighter=250.0,foreman=440.0,ferryman=440.0,mother=600.0,station=230.0,astron=270.0,warden=340.0}
const NAME:={lamplighter="등불을 켜던 사람",foreman="공장장",ferryman="뱃사공",mother="정연",station="역장",astron="별을 세던 사람",warden="빗장지기"}
## 중간 보스: 이기면 내놓는 부적과 동전. 이야기에는 끼어들지 않는다
const MID:={station=["whistle",90],astron=["star",110],warden=["bar",130]}
var k:=""; var hp:=1.0; var mx:=1.0; var rig:Rig; var dir:=-1; var A:=0.0; var B:=0.0; var F:=0.0; var on:=false; var dead:=false; var cd:=0.0; var act:=""; var q:=0.0; var ql:=1.0; var fl:=0.0; var sp:=0.0; var hot:=0.0; var hits:=[]; var gone:=false; var shield:=false; var grav:=1.0; var seq:=0; var poise:=0.0; var hd:=0.0; var fence:Fence
const TALL:={lamplighter=205.0,foreman=230.0,ferryman=195.0,mother=165.0,station=165.0,astron=175.0,warden=170.0}      # 그림이 있는 데까지 맞는다
const SPAN:=27*24.0
func setup(e:Dictionary,rm)->void:
	k=e.k; room=rm; mx=HP[k]; hp=mx; A=(e.a+1)*24.0+30; B=(e.b)*24.0-30; F=(e.y+1)*24.0; position=Vector2((e.x+1)*24.0,F); hw=34; ht=132
	rig=Rig.make(k,{lamplighter=.92,foreman=.95,ferryman=.98,mother=1.12,station=1.62,astron=1.62,warden=1.66}[k]); add_child(rig)
	if k=="mother": position.x=(e.a+15)*24.0; hw=62; ht=120; dir=1; B=minf(B,A+SPAN*2)
	else: A=maxf(A,position.x-SPAN); B=minf(B,position.x+SPAN)      # 한 화면 남짓한 데서 싸운다
	if k=="foreman": hw=48
	rig.turn(dir)
func hitbox()->Rect2: return Rect2(-9999,-9999,1,1) if dead or not on or gone else Rect2(position.x-hw-10,position.y-TALL[k],hw*2+20,TALL[k])
func start()->void:
	on=true; if k in TALL: fence=Fence.new(); fence.c=G.TINT[room.region]; fence.xs=[A-46,B+46]; fence.y=F; get_parent().get_parent().add_child(fence)
	ledges(false); brain()
## 큰 몸과 겹치는 낮은 발판은 싸움이 시작될 때 무너지고 끝나면 돌아온다
var gone_:={}
func ledges(back:bool)->void:
	if back:
		if gone_.is_empty(): return
		for i in gone_: room.g[i]=gone_[i]
	else:
		var fy:=int(F/24)
		for y in range(fy-14,fy-1): for x in range(int(A/24)-3,int(B/24)+4):
			var i:int=y*room.w+x
			if room.g[i]&15==2: gone_[i]=room.g[i]; room.g[i]=room.g[i]&0xF0; if x%3==0: G.m.fx.burst(Vector2(x*24+12,y*24+8),4,Color(.10,.10,.14),170,"rock",.8,60)
		if gone_.is_empty(): return
		Snd.play("crash",.6); G.m.shake(9)
	room.refresh(); room.redraw()
## 싸움이 이어지는 동안 양쪽을 막는 빛
class Fence extends Node2D:
	var c:=Color.WHITE; var xs:=[]; var y:=0.0; var t:=0.0; var a:=0.0; var off:=false
	func _ready()->void: z_index=5
	func _process(dt:float)->void:
		t+=dt; a=move_toward(a,0.0 if off else 1.0,dt*1.6); queue_redraw()
		if off and a<=0: queue_free()
	func _draw()->void:
		for i in 2:
			var x:float=xs[i]; draw_texture_rect(Room.glow_tex(),Rect2(x-90,y-60,180,110),false,Color(c,.45*a))
			for j in 7:
				var h:float=(250.0+90.0*sin(t*1.3+j*2.1))*a; var w:=5.0+3.0*sin(t*2.0+j); var q:=x+(j-3)*9.0+4.0*sin(t*1.7+j*1.4)
				draw_polygon(PackedVector2Array([Vector2(q-w,y),Vector2(q+w,y),Vector2(q+w*.3,y-h),Vector2(q-w*.3,y-h)]),PackedColorArray([Color(c,.30*a),Color(c,.30*a),Color(c,0),Color(c,0)]))
func tick(t:float)->void: cd=t; await tock
func do(a:String,t:float)->void: act=a; q=0.0; ql=t; await tick(t)
func wind(a:String,t:float)->void:
	"""준비 동작. 끝나기 직전에 한 번 번쩍인다"""
	act=a; q=0.0; ql=t; await tick(maxf(.05,t-.15))
	if not dead: G.m.fx.ring(rig.point("armF",Vector2(0,40)) if k!="mother" else mid()+Vector2(dir*60,-40),34,Color(1,.96,.86),.2); Snd.play("clank",.14,1.9); await tick(.15)
func hurtful(t:float,off:Vector2,size:Vector2)->void: hits.append([t,off,size])
func struck(d:float,dr:int,_how:String)->bool:
	if dead or not on or gone or G.m.pl.dead: return false
	hp-=d; poise+=d; hd=dr; fl=1.0; Snd.play("hit",.8,.85); if k in MID: Snd.play("h_"+k,.7,.85)
	G.m.fx.burst(mid()+Vector2(-dir*10,0),12,Color(.05,.05,.08),260,"dot",.55); G.m.fx.burst(mid(),5,G.TINT[room.region],190,"spark",.3); G.m.ui.boss=[NAME[k],max(0.0,hp/mx)]
	if hp<=0:
		if fence: fence.off=true
		ledges(true)
		dead=true; act="down"; q=0; ql=1.4; vel.x=0; hits=[]; G.m.fx.shots.clear(); G.m.stop(.22); G.m.shake(14); Snd.play("cry"); G.m.story.boss_down(self)
	return true
func _physics_process(dt:float)->void:
	fl=max(0.0,fl-dt*7); rig.flash(fl*.55); rig.position.x=hd*7.0*fl; q=min(1.0,q+dt/ql)
	if on and cd>0: cd-=dt; if cd<=0 and not dead: tock.emit()
	var pl=G.m.pl
	if on and not dead and pl:
		pl.position.x=clamp(pl.position.x,A-20,B+20)
		for i in range(hits.size()-1,-1,-1):
			var h=hits[i]; h[0]-=dt; var R:=Rect2(position.x+(h[1].x if dir>0 else -h[1].x-h[2].x),position.y+h[1].y,h[2].x,h[2].y)
			if R.intersects(pl.box().grow(-4)): pl.hurt(1,sign(pl.position.x-position.x))
			if h[0]<=0: hits.remove_at(i)
		if not gone and box().grow_individual(-hw*.35,-14,-hw*.35,0).intersects(pl.box().grow(-5)): pl.hurt(1,sign(pl.position.x-position.x))
	if grav>0: vel.y=min(vel.y+1500*grav*dt,900.0)
	if grav>0 or vel!=Vector2.ZERO: move(dt)
	if on: position.x=clamp(position.x,A,B)
	rig.turn(dir); sp=clamp(absf(vel.x)/130.0,0,1.3)
	if k=="mother": rig.beast(dt,sp if act=="" else 0.0,act if act!="down" else "fall",q)
	else: rig.walk(dt,sp if act in["","hit","thrust"] else 0.0,false,0,act if not dead else "kneel",q)
	if k=="lamplighter" and not dead and randf()<dt*5: G.m.fx.burst(rig.point("hold",Vector2(102,-180)-Vector2(67,-82)),1,Color(1,.7,.35),40,"fire",.8,20)
	if k=="foreman" and randf()<dt*8: G.m.fx.burst(position+Vector2(-dir*22,-225),1,Color(.4,.36,.34,.5),30,"dot",1.2,90)
func facing()->void: dir=1 if G.m.pl.position.x>position.x else -1
func dist()->float: return absf(G.m.pl.position.x-position.x)
func walk_to(r:float,v:float,mxt:float)->void:
	var t:=0.0; act=""
	while t<mxt and dist()>r: facing(); vel.x=dir*v; await tick(.05); t+=.05
	vel.x=0; facing()
func brain()->void:
	await tick(.6); var last:=""
	while not dead:
		var o:Array={lamplighter=["sweep","throw","lunge","sweep"],foreman=["slam","spit","charge","vents"],ferryman=["swing","wave","dive","swing"],mother=["swipe","pounce","roar","swipe"],station=["flag","disc","rush","express"],astron=["wand","stars","columns","wand"],warden=["spear","stomp","bolts","spear"]}[k].duplicate()
		if hp<mx*.55: o.append({lamplighter="rain",foreman="slam2",ferryman="surge",mother="frenzy",station="express2",astron="shower",warden="stomp2"}[k])
		o=o.filter(func(x): return x!=last); var c:String=o[randi()%o.size()]; last=c; seq+=1
		await call("_"+c)
		if dead: return
		act=""; vel.x=0
		if poise>mx*.17: poise=0.0; act="hurt" if k!="mother" else "crouch"; q=0; ql=.3; Snd.play("cry",.5,1.25); G.m.shake(4); await tick(.85); act=""      # 몰아치면 비틀거린다
		if dead: return
		await tick(.50 if hp>mx*.5 else .30)
# ---- 등불을 켜던 사람
func _sweep()->void:
	await walk_to(130,150,1.4); await wind("w_sweep",.52 if hp>mx*.5 else .42); act="hit"; q=0; ql=.3; vel.x=dir*170; Snd.play("swing",.8,.6); G.m.fx.slash(position+Vector2(dir*30,-80),0.0 if dir>0 else PI,dir,150,Color(1,.86,.6)); hurtful(.18,Vector2(10,-150),Vector2(165,150)); await tick(.3); vel.x=0
	if hp<mx*.5: facing(); await wind("w_sweep",.26); act="hit"; q=0; ql=.3; Snd.play("swing",.8,.7); vel.x=dir*170; G.m.fx.slash(position+Vector2(dir*30,-80),0.0 if dir>0 else PI,-dir,150,Color(1,.86,.6)); hurtful(.18,Vector2(10,-150),Vector2(165,150)); await tick(.3); vel.x=0
	await do("",.5)
func _throw()->void:
	facing(); await wind("w_throw",.6); act="hit"; q=0; ql=.3; Snd.play("fire",.9); var n:=3 if hp>mx*.5 else 5; var dx:float=G.m.pl.position.x-position.x
	for i in n: var tt:=.95; var s=G.m.fx.shot(position+Vector2(dir*50,-180),Vector2((dx+(i-(n-1)/2.0)*150)/tt,(160-.5*900*tt*tt)/tt),"ember",3,900,11); s.ignite=true
	await tick(.8)
func _lunge()->void:
	facing(); await wind("w_rush",.5); act="thrust"; q=0; ql=.5; vel.x=dir*620; Snd.play("dash",.9,.7); hurtful(.42,Vector2(10,-110),Vector2(120,90)); await tick(.42); vel.x=0; await do("",.7)
func _rain()->void:
	facing(); await wind("w_call",.7); act="ring"; Snd.play("cry",.7)
	for i in 11: var x:=lerpf(A,B,fmod(i*.37+randf()*.08,1.0)); var s=G.m.fx.shot(Vector2(x,F-430),Vector2(0,60),"ember",4,420,10); s.ignite=true; await tick(.17)
	await do("",.8)
# ---- 공장장
func _slam()->void:
	await walk_to(260,95,1.1); await wind("w_high",.72); act="hit"; q=0; ql=.35; _shock(); await tick(.95)
func _shock()->void:
	Snd.play("slam"); G.m.shake(10); hurtful(.14,Vector2(-60,-90),Vector2(180,90)); G.m.fx.burst(position+Vector2(dir*80,0),16,Color(.3,.24,.2),300,"rock",.7,160)
	for s in [-1,1]: var w=G.m.fx.shot(position+Vector2(s*70,0),Vector2(s*345,0),"wave",3.0,0,24); w.h=44.0; w.c=Color(1,.78,.52)
func _slam2()->void:
	for i in 3: facing(); await wind("w_high",.55 if i==0 else .42); act="hit"; q=0; ql=.3; vel.x=dir*120; _shock(); await tick(.42); vel.x=0
	await do("",1.1)
func _spit()->void:
	facing(); await wind("w_breath",.6)
	for i in (4 if hp>mx*.5 else 6): facing(); act="hit"; q=0; ql=.25; Snd.play("fire",.7); var tt:=.9; G.m.fx.shot(position+Vector2(dir*20,-104),Vector2((G.m.pl.position.x-position.x+randf_range(-90,90))/tt,(104-.5*1000*tt*tt)/tt),"coal",3,1000,13); await tick(.24)
	await do("",.8)
func _charge()->void:
	facing(); await wind("w_rush",.75); act="thrust"; ql=.3; q=0; Snd.play("train",.6); hurtful(1.05,Vector2(-30,-120),Vector2(100,120)); var t:=0.0
	while (t<1.0 and position.x>A+8 and position.x<B-8 and (G.m.pl.position.x-position.x)*dir>-190) or t<.2: vel.x=dir*600; await tick(.05); t+=.05
	hits=[]; vel.x=0; if position.x<=A+8 or position.x>=B-8: G.m.shake(12); Snd.play("crash"); act="hurt"; for i in 5: G.m.fx.shot(Vector2(randf_range(A,B),F-420),Vector2(0,90),"rock",3,800,13)
	await tick(1.3)
func _vents()->void:
	facing(); await wind("w_call",.45); act="ring"; Snd.play("steam",.8); var n:=5; var g:=(B-A)/n; var o:=randi()%2
	for w in (2 if hp>mx*.5 else 3):
		for i in range((w+o)%2,n*2,2): var s=G.m.fx.shot(Vector2(A+g*.25+i*g*.5,F),Vector2.ZERO,"steam",1.35,0,30); s.h=230.0
		await tick(1.05)
	await do("",.5)
# ---- 역장: 깃발로 후려치고, 원판을 던지고, 지나가는 급행을 부른다
func _flag()->void:
	await walk_to(140,190,1.3)
	for i in (1 if hp>mx*.55 else 2): facing(); await wind("w_sweep",.46 if i==0 else .28); act="hit"; q=0; ql=.3; vel.x=dir*210; Snd.play("swing",.8,.7); G.m.fx.slash(position+Vector2(dir*24,-66),0.0 if dir>0 else PI,dir if i==0 else -dir,138,Color(1,.62,.56)); hurtful(.18,Vector2(0,-130),Vector2(150,130)); await tick(.3); vel.x=0
	await do("",.5)
func _disc()->void:
	for i in (1 if hp>mx*.55 else 2): facing(); await wind("w_throw",.5 if i==0 else .3); act="hit"; q=0; ql=.25; Snd.play("swing",.8,1.2); for h in [-34.0,-104.0]: var s=G.m.fx.shot(position+Vector2(dir*40,h),Vector2(dir*640,0),"disc",2.0,0,15); s.ax=-dir*680.0
	await do("",1.15)
func _rush()->void:
	facing(); await wind("w_rush",.5); act="thrust"; q=0; ql=.5; vel.x=dir*640; Snd.play("dash",.9,.8); hurtful(.42,Vector2(10,-100),Vector2(110,80)); await tick(.44); vel.x=0; await do("",.65)
func _express(n:=1)->void:
	facing(); await wind("w_call",.6); act="ring"; q=0; ql=1.0; Snd.play("whistle",.8); var s:=1 if G.m.pl.position.x<position.x else -1
	for i in n:
		for j in 4: G.m.fx.ring(Vector2(A-30 if s>0 else B+30,F-34),40+j*16,Color(1,.86,.55),.5); await tick(.16)
		Snd.play("train",.8); G.m.shake(5); for j in 3: var w=G.m.fx.shot(Vector2((A-30 if s>0 else B+30)-s*j*62.0,F),Vector2(s*600,0),"wave",3.0,0,30); w.h=60.0; w.c=Color(.86,.92,.95)
		await tick(1.0); s=-s
	await do("",.6)
func _express2()->void: await _express(2)
# ---- 별을 세던 사람: 흩어졌다가 곁에 서고, 별을 부른다
func _hop()->void:
	gone=true; G.m.fx.burst(mid(),26,Color(1,.94,.75),220,"motes",.7); Snd.play("dash",.5,1.6); var tw:=create_tween(); tw.tween_property(rig,"modulate:a",0.0,.12); await tick(.32)
	var pl=G.m.pl; var x:float=pl.position.x-pl.face*150.0; if x<A+30 or x>B-30: x=pl.position.x+pl.face*150.0
	position.x=clampf(x,A+20,B-20); facing(); G.m.fx.ring(mid(),80,Color(1,.94,.75),.35); await tick(.22); gone=false; rig.modulate.a=1.0
func _wand()->void:
	await _hop(); await wind("w_sweep",.44); act="hit"; q=0; ql=.3; vel.x=dir*230; Snd.play("swing",.8,.9); G.m.fx.slash(position+Vector2(dir*24,-70),0.0 if dir>0 else PI,dir,136,Color(1,.94,.72)); hurtful(.18,Vector2(0,-135),Vector2(148,135)); await tick(.3); vel.x=0; await do("",.6)
func _stars()->void:
	facing(); await wind("w_throw",.55)
	for i in (2 if hp>mx*.55 else 3):
		facing(); act="hit"; q=0; ql=.25; Snd.play("shot",.8,1.2); var o:=position+Vector2(dir*40,-90)
		for j in range(-2,3): G.m.fx.shot(o,(G.m.pl.mid()-o).normalized().rotated((j+.5*(i%2))*.30)*300,"spark",3.0,0,9)
		await tick(.55)
	await do("",.6)
func _columns()->void:
	facing(); await wind("w_call",.5); act="ring"; q=0; ql=1.0
	for i in (3 if hp>mx*.55 else 5): Snd.play("dial",.7,1.2+i*.08); var s=G.m.fx.shot(Vector2(clampf(G.m.pl.position.x,A,B),F),Vector2.ZERO,"beam",1.35,0,26); s.h=420.0; await tick(.42)
	await do("",.9)
func _shower()->void:
	await _hop(); await wind("w_call",.45); act="ring"; q=0; ql=1.0; Snd.play("cry",.6,1.3)
	for i in 14: G.m.fx.shot(Vector2(lerpf(A,B,fmod(i*.37+randf()*.1,1.0)),F-400),Vector2(randf_range(-50,50),190),"spark",3.0,240,9); await tick(.13)
	await do("",.8)
# ---- 빗장지기: 열쇠를 창처럼 쓴다
func _spear()->void:
	await walk_to(190,120,1.4)
	for i in (2 if hp>mx*.55 else 3): facing(); await wind("w_rush",.5 if i==0 else .27); act="thrust"; q=0; ql=.32; vel.x=dir*380; Snd.play("thrust",.9,.7); G.m.fx.slash(position+Vector2(dir*30,-62),0.0 if dir>0 else PI,dir,176,Color(1,.90,.66),"line"); hurtful(.18,Vector2(0,-92),Vector2(180,46)); await tick(.3); vel.x=0
	await do("",.75)
func _stomp()->void:
	facing(); await wind("w_low",.55); act="up"; q=0; ql=.6; vel=Vector2(clampf((G.m.pl.position.x-position.x)/.80,-560,560),-600); Snd.play("jump",.8,.6); await tick(.1); var t:=0.0
	while not ground and t<1.4: await tick(.03); t+=.03
	vel.x=0; act="hit"; q=0; ql=.3; Snd.play("slam",1,.9); G.m.shake(9); hurtful(.12,Vector2(-70,-80),Vector2(140,80)); G.m.fx.burst(position,18,Color(.4,.36,.28),300,"rock",.7,160)
	for s in [-1,1]: var w=G.m.fx.shot(position+Vector2(s*60,0),Vector2(s*340,0),"wave",2.4,0,22); w.h=40.0; w.c=Color(1,.88,.62)
	await tick(.75)
func _stomp2()->void:
	for i in 2: await _stomp()
	await do("",.8)
func _bolts()->void:
	facing(); await wind("w_high",.6); act="hit"; q=0; ql=.3; Snd.play("h_warden",.9,.6); Snd.play("slam",.6); G.m.shake(6)
	for i in range(1,9):
		for s in ([dir] if hp>mx*.55 else [-1,1]):
			var x:float=position.x+s*(50.0+i*74.0)
			if x>A-10 and x<B+10: var w=G.m.fx.shot(Vector2(x,F),Vector2.ZERO,"thorn",1.2,0,22); w.h=112.0
		await tick(.10)
	await do("",.95)
# ---- 뱃사공
func _swing()->void:
	await walk_to(150,170,1.3); await wind("w_sweep",.5); act="hit"; q=0; ql=.32; vel.x=dir*210; Snd.play("swing",.9,.5); G.m.fx.slash(position+Vector2(dir*24,-86),0.0 if dir>0 else PI,dir,178,Color(.75,1,.92)); hurtful(.2,Vector2(0,-160),Vector2(190,160)); await tick(.32); vel.x=0
	if randf()<.6: facing(); await wind("w_rush",.34); act="thrust"; q=0; ql=.4; vel.x=dir*300; Snd.play("thrust",.9,.6); G.m.fx.slash(position+Vector2(dir*30,-70),0.0 if dir>0 else PI,dir,200,Color(.75,1,.92),"line"); hurtful(.2,Vector2(10,-90),Vector2(205,40)); await tick(.3); vel.x=0
	await do("",.55)
func _wave()->void:
	facing(); await wind("w_low",.62)
	for i in (1 if hp>mx*.55 else 2): act="hit"; q=0; ql=.3; Snd.play("splash",1,.7); var w=G.m.fx.shot(position+Vector2(dir*80,0),Vector2(dir*390,0),"wave",4,0,34); w.h=78.0; w.c=Color(.65,1,.9); await tick(.75)
	await do("",.5)
func _dive()->void:
	await do("bow",.45); gone=true; Snd.play("splash"); G.m.fx.burst(position,26,Color(.55,.95,.85),320,"dot",.8,200); var tw:=create_tween(); tw.tween_property(rig,"modulate:a",0.0,.18)
	for i in (1 if hp>mx*.55 else 2):
		await tick(.55); var x:float=clamp(G.m.pl.position.x,A+30,B-30); for j in 3: G.m.fx.ring(Vector2(x,F-4),70,Color(.65,1,.9),.5); Snd.play("splash",.3,1.5); await tick(.2)
		position=Vector2(x,F); vel=Vector2(0,-560); gone=false; rig.modulate.a=1.0; act="up"; q=0; ql=.4; Snd.play("splash"); G.m.shake(6); G.m.fx.burst(position,30,Color(.55,.95,.85),420,"dot",.9,240); hurtful(.35,Vector2(-60,-190),Vector2(120,190)); await tick(.75)
		if i==0 and hp<mx*.55: gone=true; rig.modulate.a=0.0; G.m.fx.burst(position,16,Color(.55,.95,.85),260,"dot",.6,160)
	gone=false; rig.modulate.a=1.0; await do("",.7)
func _surge()->void:
	facing(); await wind("w_call",.7); act="ring"; Snd.play("cry",.7,.7)
	for i in 7: var x:float=clamp(G.m.pl.position.x+randf_range(-60,60),A,B); var s=G.m.fx.shot(Vector2(x,F),Vector2.ZERO,"steam",1.25,0,34); s.h=300.0; await tick(.34)
	await do("",.7)
# ---- 정연: 문에서 멀리 떨어지지 않는다
func _swipe()->void:
	await walk_to(150,210,1.2)
	for i in (2 if hp>mx*.5 else 3): facing(); await wind("wind",.46 if i==0 else .28); act="hit"; q=0; ql=.26; vel.x=dir*300; Snd.play("swing",.9,.55); G.m.fx.slash(position+Vector2(dir*56,-62),0.0 if dir>0 else PI,dir if i%2==0 else -dir,132,Color(.95,.9,.98)); hurtful(.18,Vector2(20,-130),Vector2(170,130)); await tick(.26); vel.x=0
	await do("",.55); await _home()
func _pounce()->void:
	facing(); await do("crouch",.55); act="leap"; q=0; ql=.7; var dx:float=clamp(G.m.pl.position.x-position.x,-720,720); vel=Vector2(dx/.72,-540); Snd.play("jump",.8,.5); hurtful(.72,Vector2(-50,-110),Vector2(130,100)); await tick(.72); hits=[]; vel.x=0; act="crouch"; q=.8; G.m.shake(9); Snd.play("slam",.9)
	if hp<mx*.6: for s in [-1,1]: var w=G.m.fx.shot(position+Vector2(s*70,0),Vector2(s*330,0),"wave",2.4,0,22); w.h=38.0; w.c=Color(.9,.86,.8)
	await tick(.7); await _home()
func _roar()->void:
	facing(); act="roar"; q=0; ql=1.5; Snd.play("roar"); G.m.shake(7)
	for i in 9: var x:=lerpf(A,B,randf()) if i%3 else clampf(G.m.pl.position.x,A,B); G.m.fx.shot(Vector2(x,F-440),Vector2(0,70),"rock",4,520,14); await tick(.17)
	await do("",.55)
func _frenzy()->void:
	for i in 2: await _pounce_quick()
	await do("",.9); await _home()
func _pounce_quick()->void:
	facing(); await do("crouch",.34); act="leap"; q=0; ql=.55; var dx:float=clamp(G.m.pl.position.x-position.x,-600,600); vel=Vector2(dx/.56,-420); Snd.play("jump",.8,.6); hurtful(.56,Vector2(-50,-110),Vector2(130,100)); await tick(.56); hits=[]; vel.x=0; G.m.shake(6); Snd.play("slam",.7); act="hit"; q=0; ql=.25; hurtful(.16,Vector2(20,-120),Vector2(140,120)); await tick(.3)
func _home()->void:
	"""플레이어가 멀면 문 앞으로 돌아가 앉는다"""
	var hx:=A+330.0; var t:=0.0; act=""
	while absf(position.x-hx)>60 and t<1.3 and (dist()>340 or position.x>hx+500): dir=1 if hx>position.x else -1; vel.x=dir*250; await tick(.05); t+=.05
	vel.x=0; facing()
