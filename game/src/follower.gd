class_name Follower extends Node2D
## 은하. 아버지가 지나간 자리를 조금 뒤에서 그대로 따라온다. 싸우지 않는다.
var rig:Rig; var pl:Player; var last:=Vector2.ZERO; var dir:=1; var pose:=""; var pk:=0.0
func setup(p:Player)->void: pl=p; rig=Rig.make("eunha",.80); add_child(rig); z_index=4; last=position
func _physics_process(dt:float)->void:
	if pl==null or not is_instance_valid(pl): return
	var q=null
	for i in range(max(0,pl.trail.size()-32),pl.trail.size()): if q==null: q=pl.trail[i]
	var to:Vector2=q[0] if q!=null else pl.position
	# 멈춰 있으면 두 걸음 뒤에 선다
	if to.distance_to(pl.position)<44 and absf(to.y-pl.position.y)<4: to=position if absf(position.x-pl.position.x)<70 and absf(position.y-pl.position.y)<4 else pl.position-Vector2(pl.face*46,0) if pl.room.f(int((pl.position.x-pl.face*46)/24),int((pl.position.y+6)/24))&3 else pl.position
	var d:=to-position; position+=d*min(1.0,dt*14) if d.length()<260 else d; var v:=(position-last)/dt; last=position
	if absf(v.x)>24: dir=signi(int(v.x))
	elif absf(pl.position.x-position.x)>20: dir=signi(int(pl.position.x-position.x))
	rig.turn(dir); var air:bool=absf(v.y)>70 and not pl.room.f(int(position.x/24),int((position.y+5)/24))&3
	if pose!="": pk=min(1.0,pk+dt*1.6); rig.walk(dt,0,false,0,pose,pk)
	else: rig.walk(dt,clamp(absf(v.x)/264,0,1.1),air,v.y)
