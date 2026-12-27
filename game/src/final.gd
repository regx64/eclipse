class_name Final extends Node2D
## 붉은 달. 이길 수 있는 상대가 아니다. 은하의 제사가 네 단계를 지날 때까지 버틴다. 눈이 열렸을 때 때리면 제사가 빨라진다.
signal tock
var k:="moon"; var room; var rig:Rig; var on:=false; var dead:=false; var A:=0.0; var B:=0.0; var F:=0.0; var ph:=0; var pg:=0.0; var lid:=1.0; var lidw:=1.0; var fl:=0.0; var cd:=0.0; var act:=""; var t:=0.0; var tx:=0.0; var gl:Sprite2D; var sun:=0.0; const DUR:=[26.0,30.0,32.0,34.0]
var hw:=150.0
func setup(e,rm)->void:
	room=rm; A=(e.a+4)*24.0; B=(e.b-4)*24.0; F=(e.y+1)*24.0; position=Vector2((e.x+1)*24.0,F-176); tx=position.x; rig=Rig.make("moon",1.0); add_child(rig); gl=Room.glow(self,Vector2(0,-170),460,Color(1,.25,.22),.5); gl.z_index=-1; z_index=-2; rig.moon(0,Vector2.ZERO,1.0,0)
func eye()->Vector2: return position+Vector2(0,-170)
func hitbox()->Rect2: return Rect2(eye()-Vector2(120,110),Vector2(240,220)) if on and not dead else Rect2(-9999,-9999,1,1)
func struck(d:float,_f:int,_h:String)->bool:
	if not on or dead: return false
	if lid<.5 and lidw<.5: pg+=d*.24; fl=1.0; Snd.play("hit",.9,.6); G.m.fx.burst(eye()+Vector2(0,80),16,Color(1,.5,.45),300,"spark",.5); return true
	Snd.play("clank",.6,.7); return false
func intro()->void: G.m.focus=position-Vector2(0,40); G.m.czt=.82; await G.m.story.w(1.0); lidw=0.0; Snd.play("roar",.8,.5); G.m.shake(12); await G.m.story.w(2.0); lidw=1.0; await G.m.story.w(.6)
func start()->void: on=true; G.m.pl.glow.z_index=-1; G.m.pl.glow.modulate=Color(1,.80,.74,.62); ph=0; pg=0.0; G.m.czt=.86; _line(); brain()
func _line()->void: var q=G.m.story.lines("17",1)[ph]; G.m.ui.voice(q.w,q.t,6.0); Snd.play("bell",.6)
func tick(s:float)->void: cd=s; await tock
func _physics_process(dt:float)->void:
	t+=dt; fl=max(0.0,fl-dt*6); lid=move_toward(lid,lidw,dt*3.2); var pl=G.m.pl; var lk:Vector2=(pl.position-eye()).limit_length(1.0) if pl else Vector2.ZERO
	rig.flash(fl*.6); rig.moon(dt,lk,lid,ph if not dead else 5); gl.modulate.a=.42+.12*sin(t*1.7)+.2*float(lid<.5); position.y=F-176+sin(t*.7)*8+(46.0 if lidw<.5 and on else 0.0)*(1.0-lid); position.x=lerp(position.x,tx,min(1.0,dt*1.1))
	if on and cd>0: cd-=dt; if cd<=0: tock.emit()
	if not on or dead or pl==null or pl.dead: return
	pl.position.x=clamp(pl.position.x,A-40,B+40); pg+=dt; var tot:=0.0; var got:=0.0
	for i in 4: tot+=DUR[i]; if i<ph: got+=DUR[i]
	got+=min(pg,DUR[ph]); G.m.ui.boss=["제사",got/tot,1]
	if pg>=DUR[ph]:
		if ph<3: ph+=1; pg=0.0; _line(); G.m.shake(10); Snd.play("crack"); G.m.fx.ring(eye(),320,Color(1,.6,.5),1.0); G.m.fx.shots.clear(); pl.heal(1)
		else: on=false; dead=true; G.m.ui.boss=null; G.m.fx.shots.clear(); G.m.story.finale()
func brain()->void:
	await tick(1.6); var last:=""
	while on:
		var o:Array=[["rain","thorn","open"],["rain","thorn","beam","open"],["beam","fan","wave","open"],["fan","thorn2","beam","wave","open"]][ph].filter(func(x): return x!=last)
		var c:String=o[randi()%o.size()]; last=c; await call("_"+c); if not on: return
		tx=clamp((A+B)/2+randf_range(-1,1)*(120+ph*110),A+300,B-300); await tick(.9-.13*ph)
func px()->float: return clamp(G.m.pl.position.x,A,B)
func _rain()->void:
	for i in 7+ph*2: var x:=px()+randf_range(-330,330) if i%3 else px(); G.m.fx.shot(Vector2(clamp(x,A-40,B+40),F-470),Vector2(randf_range(-30,30),70),"shard",3.2,520,10); await tick(.24)
	await tick(.8)
func _thorn()->void:
	for w in 2+ph/2:
		for i in 4: var q=G.m.fx.shot(Vector2(px()+(i-1.5)*150+randf_range(-20,20),F),Vector2.ZERO,"thorn",1.35,0,24); q.h=92.0
		Snd.play("crack",.6,.7); await tick(1.0)
func _thorn2()->void:
	var d:=1 if randf()<.5 else -1; var x:=A if d>0 else B
	while x>=A-1 and x<=B+1 and on: var q=G.m.fx.shot(Vector2(x,F),Vector2.ZERO,"thorn",1.15,0,26); q.h=88.0; x+=d*92.0; await tick(.085)
	await tick(.8)
func _beam()->void:
	for i in 3+ph: var q=G.m.fx.shot(Vector2(px()+G.m.pl.vel.x*.25,F),Vector2.ZERO,"beam",1.45,0,20); q.h=560.0; Snd.play("shot",.4,.6); await tick(.48)
	await tick(1.0)
func _fan()->void:
	for w in 2:
		var a=(G.m.pl.mid()-eye()).angle(); for i in 7: G.m.fx.shot(eye()+Vector2.from_angle(a+(i-3)*.23)*90,Vector2.from_angle(a+(i-3)*.23)*(250+ph*18),"shard",3.2,0,10)
		Snd.play("shot",.7,.6); await tick(.95)
	await tick(.4)
func _wave()->void:
	for w in 1+ph/3:
		for s in [-1,1]: var q=G.m.fx.shot(Vector2(A+10 if s>0 else B-10,F),Vector2(s*330,0),"wave",5,0,24); q.h=50.0; q.c=Color(1,.6,.55)
		Snd.play("slam",.7); await tick(1.7)
	await tick(1.0)
func _open()->void:
	Snd.play("cry",.5,.5); tx=clamp(px(),A+260,B-260); await tick(.5); lidw=0.0
	for i in 5: await tick(.62); if i%2==1 and ph>0: var a:float=(G.m.pl.mid()-eye()).angle(); G.m.fx.shot(eye()+Vector2.from_angle(a)*60,Vector2.from_angle(a)*230,"shard",3,0,9)
	lidw=1.0; await tick(.4)
func shatter()->void:
	Snd.music("",2.5); G.m.focus=eye(); G.m.czt=.8
	for i in 9: Snd.play("crack",.8,.6+.05*i); G.m.shake(5+i); G.m.fx.burst(eye()+Vector2(randf_range(-140,140),randf_range(-140,140)),14,Color(.3,.06,.09),260,"rock",1.2); fl=1.0; await G.m.story.w(.32)
	Snd.play("crash"); Snd.play("bell"); G.m.shake(16); var s:=SunEdge.new(); s.position=eye(); s.z_index=-3; get_parent().add_child(s)
	for i in 60: G.m.fx.P.append({p=eye()+Vector2.from_angle(randf()*TAU)*randf()*160,v=Vector2.from_angle(randf()*TAU)*randf_range(60,520),c=Color(.26,.05,.08),k="rock",t=2.2,l=2.2,r=randf_range(4,15),a=randf()*TAU})
	rig.visible=false; gl.visible=false; await G.m.story.w(2.6)
class SunEdge extends Node2D:
	var u:=0.0
	func _process(dt:float)->void: u=min(1.0,u+dt*.32); queue_redraw()
	func _draw()->void:
		var m:=150.0; draw_circle(Vector2.ZERO,m+3+u*5,Color(1,.97,.86,u),true,-1,true)
		for i in 7: draw_texture_rect(Room.glow_tex(),Rect2(Vector2(m*.72,-m*.72)*u-Vector2.ONE*(60+i*60)*(.4+u),Vector2.ONE*2*(60+i*60)*(.4+u)),false,Color(1,.95,.82,.32*u))
		draw_circle(Vector2(-9,9)*u,m,Color(.02,.02,.035),true,-1,true)
