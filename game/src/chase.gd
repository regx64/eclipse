class_name Chase extends Node2D
## 추격전: 미친 기관차가 뒤에서 온다. 왼쪽 끝까지 달아나면 선로 끝에 처박혀 멈춘다.
var room; var on:=false; var rig:Rig; var x0:=0.0; var fy:=0.0; var tx:=0.0; var t:=0.0; var done:=false; var v:=0.0; var arm:=true; var gl:Sprite2D; var far:=9e9
func setup(e,rm)->void:
	room=rm; x0=(e.x+1)*24.0; fy=e.f*24.0; rig=Rig.make("train",1.15); rig.position=Vector2(x0+900,fy); rig.visible=false; add_child(rig); z_index=6; gl=Room.glow(rig,Vector2(-150,-90),240,Color(1,.86,.6),.75)
func _physics_process(dt:float)->void:
	var pl=G.m.pl; if pl==null: return
	if done: rig.train(dt,0.0); if randf()<dt*18: G.m.fx.burst(rig.position+Vector2(-60,-170),1,Color(.7,.72,.76,.5),40,"dot",1.8,110)
	if done: return
	if not on:
		if not pl.dead and not G.m.busy and pl.position.x<x0-110 and pl.position.x>x0-420 and pl.ground: _go(pl)
		return
	far=min(far,pl.position.x); t+=dt; var gap:float=rig.position.x-pl.position.x-150; var want:=540.0 if gap>330 else 385.0 if gap>200 else 322.0 if gap>90 else 268.0      # 늘 화면 끝에 보이게 따라붙는다
	if t<.9: want=0.0
	v=move_toward(v,want,dt*620); rig.position.x-=v*dt; rig.train(dt,clamp(v/260,0,1.4)); if t>.9: G.m.shake(dt*30*clamp(1.0-gap/700,.25,1))
	if fmod(t,1.1)<dt: Snd.play("train",clamp(1.0-gap/900,.25,.9))
	if randf()<dt*26: G.m.fx.burst(rig.position+Vector2(-60,-180),1,Color(.55,.56,.62,.6),40,"dot",1.4,80)
	if pl.dead: on=false; return
	if pl.position.x>rig.position.x-150 or pl.position.y>fy+90: _again(pl); return
	if pl.position.x<74*24.0: done=true; on=false; rig.position.x=max(rig.position.x,92*24.0); var tw:=create_tween(); tw.tween_property(rig,"position:x",96*24.0,.5); G.m.story.chase_done()
func _go(pl)->void:
	on=true; t=0.0; v=0; rig.visible=true; rig.position.x=pl.position.x+520; Snd.play("whistle"); Snd.music("chase",.4); G.m.shake(6); G.m.ui.hint("달아나야 한다!",3.0)
func _again(pl)->void:
	# 달아난 거리의 삼분의 일마다 다시 시작하는 자리가 있다
	var back:=x0-130
	for c in [300.0,188.0]: if far<c*24.0: back=c*24.0
	pl.inv=0; pl.hurt(1,-1,true); if pl.dead: on=false; return
	on=false; rig.visible=false; await G.m.blink(func(): pl.position=Vector2(back,fy); pl.vel=Vector2.ZERO; pl.cling=0; pl.stun=0; pl.face=-1)
	if G.m.pl==pl and not pl.dead: _go(pl)
func stop_here()->void: pass
