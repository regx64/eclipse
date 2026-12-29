extends "res://tests/test_feel.gd"
## 늪 관문의 치수를 정하는 근거. 천장 낮은 통로에 늪을 놓고 땅 대시, 늦은 뛰기, 공중 대시를 모두 섞어 건너지는지 본다
## --set=w16i1xg : 너비 16, 줄기가 양 끝에서 1칸 안쪽부터, x 다리 없음 / l 다리 있음, g 빠른 신발과 그림자 끈, n 보통 솜씨만
var W:=16; var N:=1
func go(g:float,j:float,w:int)->Array:
	"""g, j = 끝에서 몇 칸 앞에서 대시·뛰기(음수면 지난 뒤, 99면 안 함), w = 뛴 뒤 몇 프레임에 공중 대시. [건넜나, 간 거리]"""
	p.position=Vector2((70-9)*24.0,60*24.0); p.vel=Vector2.ZERO; p.stun=0; p.dash_cd=0; p.dash_t=0; p.act=""; p.buf=0; p.buf_d=0; m.busy=false; G.s.hp=5; p.inv=0
	for a in ["jump","dodge"]: k(a,false)
	await f(3); k("right",true); var jf:=-1; var gd:=g>90
	for i in 200:
		await f(1); var q:float=(p.position.x-70*24)/24.0
		if i%2==1: k("dodge",false)
		if not gd and -q<=g: gd=true; k("dodge",true)
		if jf<0 and -q<=j and (g>90 or p.dash_t<=.17): jf=i; k("jump",true)
		if jf>=0 and i>=jf+w and p.airdash and p.dash_cd<=0 and p.dash_t<=0 and not p.ground: k("dodge",true)
		if q>0 and p.touch()&8: return [false,q]
		if q>W-1 and p.ground: return [true,q]
	return [false,-1.0]
func _ready()->void:
	m=G.m; G.s=G.fresh(); G.set_flag("began"); G.set_flag("crowbar"); m.playing=true; m.busy=true; m.fade.color.a=0; await m.enter("V01",null); p=m.pl; p.lock=false; plain(m.room); await still(); var a:=""
	for q in OS.get_cmdline_user_args(): if q.begins_with("--set="): a=q.substr(6)
	W=int(a.substr(1,2)); N=int(a.substr(4,1)); a=a.substr(5)
	for x in range(70,70+W): m.room.fl[60*m.room.w+x]=8; m.room.fl[54*m.room.w+x]=5
	for x in range(70+N,70+W-N): m.room.fl[59*m.room.w+x]=8
	var gear:bool="g" in a; G.s.ab=2 if "l" in a else 0
	if gear: G.s.shop={shoes=1}; G.s.charms=["shade"]; G.s.worn=["shade"]
	var n:=0; var won:=[]; var far:=0.0; var no:=[]
	var gs:=[99.0] if "n" in a else [99.0,5.0,3.5,2.5,1.5,.7,.1,-.5,-1.2]
	var js:=[.1,.4,.7,1.0] if "n" in a else [.5,.1,-.2,-.5,-.8,-1.1,-1.4,-1.9,-2.4]
	for g in gs: for j in js: for w in ([4,8,12,16,20] if "n" in a else [2,7,12,17]):
		var r:=await go(g,j,w); n+=1; far=maxf(far,r[1])
		if r[0]: won.append([g,j,w])
		else: no.append([j,w,snappedf(r[1],.1)])
	print("너비 ",W," 안쪽 ",N," ",a," 건넘 ",won.size(),"/",n," 가장 멀리 ",snappedf(far,.1)," ",won.slice(0,3) if "x" in a else no.slice(0,6)); get_tree().quit(int(("x" in a)==(won.size()>0)))
