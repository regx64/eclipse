extends Node
## 조작감을 숫자로 잰다: 출발·정지, 점프 높이와 시간, 짧은 점프, 공격 중 막히는 시간, 화면이 뒤처지는 거리
var m; var p
func f(n:=1)->void: for i in n: await get_tree().physics_frame
func k(a:String,d:bool)->void:
	if d: Input.action_press(a)
	else: Input.action_release(a)
func still()->void:
	for a in ["left","right","jump","swing","thrust","dodge"]: k(a,false)
	await f(60)
static func plain(R)->void:
	"""아무것도 없는 넓은 바닥"""
	for c in R.foes.get_children()+R.ents.get_children(): c.queue_free()
	R.fl.fill(0); R.d=R.d.duplicate(); R.d.ex=[]; for y in range(60,63): for x in R.w: R.fl[y*R.w+x]=5
func hop(hold:int)->void:
	var y0:float=p.position.y; var top:=0.0; var n:=0; var apex:=0; k("jump",true); await f(1)
	while n<200:
		if n==hold: k("jump",false)
		await f(1); n+=1; if y0-p.position.y>top: top=y0-p.position.y; apex=n
		if p.ground and n>5: break
	print("점프 ",hold,"프레임 누름: 높이 ",snapped(top/24,.01),"칸 꼭대기 ",apex,"f 착지 ",n,"f"); k("jump",false); await f(30)
func _ready()->void:
	m=G.m; G.s=G.fresh(); G.set_flag("began"); G.set_flag("crowbar"); m.playing=true; m.busy=false; m.fade.color.a=0; await m.enter("V01",null); p=m.pl; plain(m.room); p.position=Vector2(60*24,60*24); await still()
	var n:=0; k("right",true); while absf(p.vel.x)<263 and n<100: await f(1); n+=1
	print("최고 속도까지 ",n,"f  속도 ",p.vel.x); await f(20); print("달릴 때 화면 뒤처짐 ",snapped(p.position.x-m.cpos.x,.1),"px"); k("right",false); n=0; var x:float=p.position.x
	while absf(p.vel.x)>1 and n<100: await f(1); n+=1
	print("멈추기까지 ",n,"f 미끄러짐 ",snapped(p.position.x-x,.1),"px"); await still()
	for h in [2,4,6,10,60]: await hop(h)
	for a in ["swing","thrust"]:
		k(a,true); await f(2); k(a,false); k("dodge",true); n=0; var t:float=0
		while p.dash_t<=0 and n<60:
			await f(1); n+=1
			if n%4==0: k("dodge",false); await f(1); n+=1; k("dodge",true)
		print(a," 뒤 회피가 나가기까지(연타) ",n,"f"); await still()
		k(a,true); await f(2); k(a,false); k("left" if p.face>0 else "right",true); var fc:int=p.face; n=0
		while p.face==fc and n<60: await f(1); n+=1
		print(a," 뒤 돌아서기까지 ",n,"f"); await still()
	k("dodge",true); await f(2); k("dodge",false); k("jump",true); n=0
	while p.vel.y>=0 and n<60: await f(1); n+=1
	print("회피 뒤 점프가 나가기까지 ",n,"f"); get_tree().quit()
