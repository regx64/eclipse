extends Node
## 다리 없이는 못 건너야 하는 구덩이를 맨몸 대시와 점프의 온갖 때맞춤으로 넘어 보고, 다리가 있으면 건너지는지도 본다
var m; var bad:=0
func f(n:int)->void:
	for i in n: await get_tree().physics_frame
func pits(R)->Array:
	"""너비 14칸 검은 늪: [왼쪽 끝 칸, 오른쪽 끝 칸, 바닥 줄]"""
	var o:=[]
	for y in range(8,R.h-3):
		var x:=2
		while x<R.w-2:
			if R.k(x,y)==10 and R.k(x-1,y)!=10 and R.k(x,y-1)!=10:
				var b:=x
				while R.k(b,y)==10: b+=1
				if b-x==14 and R.f(x-1,y)&3 and R.f(b,y)&3 and R.f((x+b)/2,y-6)&1 and R.k(x+1,y-1)==11: o.append([x,b,y])
				x=b
			x+=1
	return o
func go(p:Array,side:int,dash:float,jump:float)->bool:
	"""끝에서 dash, jump 칸만큼 앞(음수면 끝을 지난 뒤)에서 누른다. 건너편을 밟으면 참"""
	var pl=m.pl; var edge:float=(p[0] if side>0 else p[1])*24.0; var goal:float=(p[1] if side>0 else p[0])*24.0; var dir:="right" if side>0 else "left"
	pl.vel=Vector2.ZERO; pl.stun=0; pl.dash_cd=0; pl.dash_t=0; G.s.hp=99; pl.position=Vector2(edge-side*24*5.5,p[2]*24.0); await f(6); Input.action_press(dir); var dn:=false; var jn:=false; var ok:=false; var hit:=false; pl.safe=pl.position; pl.inv=0
	for i in 110:
		await f(1); hit=hit or pl.stun>0; var q:float=(edge-pl.position.x)*side/24.0
		if not dn and q<=dash: dn=true; Input.action_press("dodge")
		elif dn: Input.action_release("dodge")
		if not jn and q<=jump: jn=true; Input.action_press("jump")
		if (pl.position.x-goal)*side>0 and pl.ground and absf(pl.position.y-p[2]*24.0)<30 and not hit: ok=true; break
	for a in [dir,"dodge","jump"]: Input.action_release(a)
	await f(3); return ok
func _ready()->void:
	m=G.m; m.ui.skip_test=true; m.playing=true; m.busy=false; G.s=G.fresh(); G.s.maxhp=99; for q in ["began","crowbar","s4","fell"]: G.set_flag(q)
	var n:=0; var ids:=["L10","L24","F06","V14"]
	for q in OS.get_cmdline_user_args(): if q.begins_with("--room="): ids=Array(q.substr(7).split(","))
	for id in ids:
		await m.enter(id,null); await f(10); for e in m.room.foes.get_children(): e.queue_free()
		for p in pits(m.room):
			n+=1
			for ab in [1,3]:
				G.s.shop={shoes=1} if ab==1 else {}      # 막혀야 하는 쪽은 빨라지는 신발까지 신고 재 본다
				G.s.ab=ab; var over:=[]; var tries:=0
				for side in [1,-1]:
					for d in ([99.0,4.0,2.0,1.0,.5,.0,-.5,-1.0,-1.5,-2.0] if ab==1 else [1.0,-1.0,-3.0]):
						for j in ([2.0,1.0,.3,-.3,-1.0,-2.0,-3.0,-4.0] if ab==1 else [.3,-.3]): tries+=1; if await go(p,side,d,j): over.append([side,d,j])
				var good:=over.is_empty() if ab==1 else over.any(func(q): return q[0]==1) and over.any(func(q): return q[0]==-1)
				bad+=int(not good); print("통과  " if good else "실패  ",id," 구덩이 ",p," 다리 ","있음" if ab&2 else "없음"," 건넌 횟수 ",over.size(),"/",tries," ",over.slice(0,4))
	print("구덩이 ",n,"  끝 실패 ",bad+int(n<ids.size())); get_tree().quit(1 if bad or n<ids.size() else 0)
