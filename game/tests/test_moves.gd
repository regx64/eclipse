extends Node
## 도달성 검사(tools/solver.py)가 가정한 만큼 실제 몸이 움직이는지 잰다. 단위는 칸.
var m; var bad:=0
func ok(n:String,v:float,need:float,op:=">=")->void:
	var g:bool=v>=need if op==">=" else v<=need; print("%s  %s  잰 값 %.2f  필요 %.2f"%["통과" if g else "실패",n,v,need]); bad+=int(not g)
class Grid extends Object:
	pass
func _ready()->void:
	m=G.m; m.playing=true; m.busy=false; await fall_reach(0,8,"맨몸"); await fall_reach(2,7,"다리"); await jump_h(0,6.0,"맨몸 점프"); await jump_h(8,10.0,"두 번 뛰기"); await dash(); await wall(); await swim(); await crumb()
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
func fresh(ab:int,at:Vector2,rects:Array)->void:
	"""빈 방을 하나 만들고 네모들을 놓는다: [x,y,w,h,성질]"""
	G.s=G.fresh(); G.s.ab=ab; G.set_flag("crowbar"); await m.enter("V01",null); var r=m.room
	for c in r.foes.get_children()+r.ents.get_children(): c.queue_free()
	r.fl.fill(0); r.d=r.d.duplicate(); r.d.ex=[]
	for q in [[0,60,r.w,3,5],[0,0,2,r.h,5],[r.w-2,0,2,r.h,5]]+rects:
		for y in range(q[1],q[1]+q[3]): for x in range(q[0],q[0]+q[2]): r.fl[y*r.w+x]=q[4]
	m.pl.position=at*24.0; m.pl.vel=Vector2.ZERO; for i in 4: await get_tree().physics_frame
func hold(a:String,on:bool)->void:
	if on: Input.action_press(a)
	else: Input.action_release(a)
func rel()->void: for a in G.KEYS: Input.action_release(a)
func jump_h(ab:int,need:float,n:String)->void:
	await fresh(ab,Vector2(40,60),[]); var top:=9e9; hold("jump",true); var dj:=false
	for i in 90:
		await get_tree().physics_frame; top=min(top,m.pl.position.y)
		if ab&8 and not dj and i>10 and m.pl.vel.y>-60: hold("jump",false); await get_tree().physics_frame; hold("jump",true); dj=true
	rel(); ok(n+" 높이",60-top/24,need+.1)
func fall_reach(ab:int,_w:int,n:String)->void:
	# 검사기: 오르는 4칸 동안 옆으로 4칸, 같은 높이로 내려올 때까지 모두 8칸을 넘지 않는다
	await fresh(ab,Vector2(40,60),[[30,60,12,1,5]]); for x in range(42,90): for y in range(60,63): m.room.fl[y*m.room.w+x]=0
	m.pl.position=Vector2(36*24,60*24); hold("right",true); while m.pl.position.x<41.4*24: await get_tree().physics_frame
	hold("jump",true); var x0:float=m.pl.position.x; var far:=0.0; for i in 80: await get_tree().physics_frame; if m.pl.position.y<=60*24: far=m.pl.position.x-x0
	rel(); ok(n+" 달려 뛰기 거리",far/24,10.0)
func dash()->void:
	await fresh(2,Vector2(40,60),[]); var x0:float=m.pl.position.x; m.pl.position.y-=80; hold("right",true); await get_tree().physics_frame; hold("dodge",true); for i in 15: await get_tree().physics_frame
	rel(); ok("돌진 거리",(m.pl.position.x-x0)/24,10.0)
func wall()->void:
	await fresh(1,Vector2(40,60),[[44,30,6,30,5]]); hold("right",true); hold("jump",true); for i in 40: await get_tree().physics_frame
	hold("jump",false); hold("up",true); for i in 400:
		await get_tree().physics_frame
		if m.pl.ground and m.pl.position.y<31*24: break
	rel(); ok("벽 타고 턱 위로 올라서기",30-m.pl.position.y/24+.05,0.0); ok("턱 위에 섬",m.pl.position.x/24,44.0)
	await fresh(0,Vector2(40,60),[[44,30,6,30,5]]); hold("right",true); hold("jump",true); var top:=9e9; for i in 120: await get_tree().physics_frame; top=min(top,m.pl.position.y)
	rel(); ok("손톱 없이 벽에서 못 오름",60-top/24,7.0,"<=")
func swim()->void:
	for ab in [0,16]:
		await fresh(ab,Vector2(40,60),[[20,40,60,20,16],[56,36,20,3,5]]); hold("up",true); for i in 200: await get_tree().physics_frame
		hold("jump",true); var top:=9e9; for i in 60: await get_tree().physics_frame; top=min(top,m.pl.position.y)
		rel(); ok("물 위로 뛰어오르기 허파 %d"%(ab/16),40-top/24,3.0)
func crumb()->void: pass
