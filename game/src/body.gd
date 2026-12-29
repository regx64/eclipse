class_name Body extends Node2D
## 칸 격자 위의 상자 물리. position = 발밑 가운데(px)
var room; var vel:=Vector2.ZERO; var hw:=14.0; var ht:=66.0; var ground:=false; var wall:=0; var ceil_:=false; var drop:=0.0; var stepper:=false; var lift:=0.0; var ghost:=false; var ride=null      # 타고 있는 움직이는 발판
const S:=24.0
func box()->Rect2: return Rect2(position.x-hw,position.y-ht,hw*2,ht)
func mid()->Vector2: return position-Vector2(0,ht*.5)
func _solid_col(x:float,y0:float,y1:float)->bool:
	var cx:=int(floor(x/S))
	for cy in range(int(floor(y0/S)),int(floor(y1/S))+1): if room.f(cx,cy)&1: return true
	return false
func move(dt:float)->void:
	drop=max(0.0,drop-dt); wall=0; ceil_=false
	if ride!=null:
		if vel.y<0.0 or drop>0.0 or ghost or absf(position.x-ride.p.x)>ride.hw+hw-2 or absf(position.y-ride.p.y)>absf(ride.d.y)+3.0: ride=null
		else:
			var rx:float=position.x+ride.d.x
			if ride.d.x==0.0 or not _solid_col(rx+signf(ride.d.x)*hw,position.y-ht+1,position.y-1): position.x=rx
			position.y=ride.p.y
	var d:=vel*dt; var n:int=max(1,int(ceil(max(absf(d.x),absf(d.y))/14.0))); d/=n; var was:=ground; ground=false
	for i in n:
		if d.x!=0.0:
			var e:float=position.x+d.x+sign(d.x)*hw
			if not ghost and _solid_col(e,position.y-ht+1,position.y-1):
				if stepper and (was or ground) and not _solid_col(e,position.y-ht-S+1,position.y-S-1) and not _row(position.y-S-ht+1): position.y-=S; lift=S; position.x+=d.x
				elif stepper and not (was or ground) and d.y>=0.0 and _ledge(e): pass
				else:
					position.x=(floor(e/S)*S-hw-.01) if d.x>0 else (floor(e/S)*S+S+hw+.01); vel.x=0; d.x=0; wall=1 if e>position.x else -1
			else: position.x+=d.x
		if d.y<0.0:
			if not ghost and _row(position.y+d.y-ht) and not (stepper and _nudge(position.y+d.y-ht)): position.y=floor((position.y+d.y-ht)/S)*S+S+ht+.01; vel.y=0; d.y=0; ceil_=true
			else: position.y+=d.y
		elif not ghost:
			var ny:=position.y+d.y; var cy:=int(floor((ny+.5)/S)); var hit:=false
			for cx in range(int(floor((position.x-hw+1)/S)),int(floor((position.x+hw-1)/S))+1):
				var q:int=room.f(cx,cy)
				if q&1 or (q&2 and drop<=0.0 and position.y<=cy*S+1.0): hit=true
			if stepper and drop<=0.0 and _mover(ny) and not (hit and ride.p.y>cy*S): position.y=ride.p.y; vel.y=min(vel.y,0.0); d.y=0; ground=true
			elif hit: position.y=cy*S; vel.y=min(vel.y,0.0); d.y=0; ground=true; ride=null
			else: position.y=ny
		else: position.y+=d.y
func _mover(ny:float)->bool:
	for q in room.movers: if absf(position.x-q.p.x)<q.hw+hw-3 and position.y<=q.p.y+4.0+absf(q.d.y) and ny>=q.p.y-.6: ride=q; return true
	return false
func _ledge(e:float)->bool:
	"""떨어지다 턱에 발끝이 살짝(10px) 못 미치면 올려 준다"""
	var t:float=ceil((position.y-10.0)/S)*S; if t>=position.y or _solid_col(e,t-ht+1,t-1) or _row(t-ht+1): return false
	lift=position.y-t; position.y=t; position.x+=sign(e-position.x)*2.0; vel.y=0.0; return true
func _nudge(y:float)->bool:
	"""뛰어오르다 모서리에 머리가 살짝(9px) 걸리면 옆으로 비켜 준다"""
	var x0:=position.x
	for k in [3.0,-3.0,6.0,-6.0,9.0,-9.0]:
		position.x=x0+k
		if not _row(y) and not _solid_col(position.x+sign(k)*hw,position.y-ht+1,position.y-1): return true
	position.x=x0; return false
func _row(y:float)->bool:
	var cy:=int(floor(y/S))
	for cx in range(int(floor((position.x-hw+1)/S)),int(floor((position.x+hw-1)/S))+1): if room.f(cx,cy)&1: return true
	return false
func touch()->int:
	"""겹친 칸들의 성질을 모은다 (8 가시, 16 물, 32 독기)"""
	var o:=0
	for cy in range(int(floor((position.y-ht+4)/S)),int(floor((position.y-3)/S))+1):
		for cx in range(int(floor((position.x-hw+4)/S)),int(floor((position.x+hw-4)/S))+1): o|=room.f(cx,cy)
	return o
func at(dx:float,dy:float)->int: return room.f(int(floor((position.x+dx)/S)),int(floor((position.y+dy)/S)))
