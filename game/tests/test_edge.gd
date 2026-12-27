extends Node
## 발판 끝을 벗어난 뒤 몇 프레임까지 점프가 되는지, 회피가 몇 칸 가는지, 최대로 뛰어 몇 칸 가는지
var m; var p
func f(n:=1)->void: for i in n: await get_tree().physics_frame
func k(a:String,d:bool)->void:
	if d: Input.action_press(a)
	else: Input.action_release(a)
func still()->void:
	for a in ["left","right","jump","dodge"]: k(a,false)
	await f(70)
func _ready()->void:
	m=G.m; G.s=G.fresh(); G.set_flag("began"); G.set_flag("crowbar"); m.playing=true; m.busy=false; m.fade.color.a=0; await m.enter("V01",null); p=m.pl
	var R=m.room; load("res://tests/test_feel.gd").plain(R); var spot:=Vector2i(60,40)
	for x in range(40,61): R.fl[40*R.w+x]=5
	for late in [0,1,2,3,4,5,6,7,8]:
		p.position=Vector2((spot.x-3)*24,spot.y*24); p.vel=Vector2.ZERO; await still(); p.position=Vector2((spot.x-3)*24,spot.y*24); await f(5); k("right",true); var n:=0
		while p.ground and n<90: await f(1); n+=1
		await f(late) if late>0 else null
		k("jump",true); var up:=false
		for i in 8:
			await f(1)
			if p.vel.y<-200: up=true
		print("벗어난 뒤 ",late,"f 점프: ",up); await still()
	p.position=Vector2(90*24,60*24); await still(); var x:float=p.position.x; k("right",true); k("dodge",true); await f(1); k("right",false); await f(40); print("사람 회피 거리 ",snapped((p.position.x-x)/24,.01),"칸"); await still()
	G.s.ab=2; p.position=Vector2(90*24,60*24); await still(); x=p.position.x; k("right",true); k("dodge",true); await f(1); k("right",false); await f(40); print("다리 돌진 거리 ",snapped((p.position.x-x)/24,.01),"칸"); get_tree().quit()
