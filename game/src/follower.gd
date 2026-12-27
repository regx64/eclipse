class_name Follower extends Node2D
## 은하. 아버지가 지나간 자리를 조금 뒤에서 그대로 따라온다. 싸우지 않는다.
var rig:Rig; var pl:Player; var last:=Vector2.ZERO; var dir:=1; var pose:=""; var pk:=0.0
func setup(p:Player)->void: pl=p; rig=Rig.make("eunha",.80); add_child(rig); z_index=4; last=position
func _physics_process(dt:float)->void:
	if pl==null or not is_instance_valid(pl): return
	var q=null
	for i in range(max(0,pl.trail.size()-30),pl.trail.size()): if q==null: q=pl.trail[i]
	var to:Vector2=q[0] if q!=null else pl.position
	# 멈춰 있으면 두 걸음 뒤에 선다
	var mode:String=q[4] if q!=null and q.size()>4 else ""; var by:=signf(position.x-pl.position.x) if absf(position.x-pl.position.x)>4 else -float(pl.face)      # 아버지가 돌아서도 서 있던 쪽에 그대로 있는다
	if mode=="" and pl.ground and absf(to.x-pl.position.x)<58 and absf(to.y-pl.position.y)<4:
		var gx:=absf(position.x-pl.position.x)
		if gx>=52 and gx<96 and absf(position.y-pl.position.y)<4: to=position
		else:
			to=pl.position
			for sd in [by,-by]: if to==pl.position and pl.room.f(int((pl.position.x+sd*60)/24),int((pl.position.y+6)/24))&3 and not pl.room.f(int((pl.position.x+sd*60)/24),int((pl.position.y-20)/24))&1: to=pl.position+Vector2(sd*60,0)
	var d:=to-position; position+=d*min(1.0,dt*14) if d.length()<260 else d; var v:=(position-last)/dt; last=position
	if absf(v.x)>24: dir=signi(int(v.x))
	elif absf(pl.position.x-position.x)>20: dir=signi(int(pl.position.x-position.x))
	rig.turn(dir); var air:bool=absf(v.y)>70 and not pl.room.f(int(position.x/24),int((position.y+5)/24))&3
	if mode!="" and pose=="": rig.ph+=dt*absf(v.y)*.06; rig.walk(dt,0,false,0,mode,0)
	elif pose!="": pk=min(1.0,pk+dt*1.6); rig.walk(dt,0,false,0,pose,pk)
	else: rig.walk(dt,clamp(absf(v.x)/264,0,1.1),air,v.y)
