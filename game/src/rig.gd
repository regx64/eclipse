class_name Rig extends Node2D
## 관절 인물. 부위 그림을 부모-자식 회전축으로 이어 붙여 그린다.
var data:={}; var tex:Texture2D; var parts:=[]; var idx:={}; var rot:={}; var off:={}; var sc:={}; var hide_:={}; var kind:=""; var t:=0.0; var ph:=0.0; var sz:=1.0; var face:=1
var mat:ShaderMaterial; var order:=[]; var sx:=1.0
static func make(n:String,size:=1.0)->Rig:
	var r:=Rig.new(); r.setup(n,size); return r
func setup(n:String,size:=1.0)->void:
	kind=n; data=G.rigs[n]; tex=G.tex("rigs/%s.webp"%n); parts=data.parts; sz=size; idx={}; order=[]
	for i in parts.size(): idx[parts[i].n]=i; order.append(i)
	order.sort_custom(func(a,b): return parts[a].z<parts[b].z if parts[a].z!=parts[b].z else a<b)
	mat=ShaderMaterial.new(); mat.shader=preload("res://shaders/flash.gdshader"); material=mat; scale=Vector2(size,size); t=randf()*9
	if idx.has("legF"): U=-parts[idx.legF].y/32.0
	if n=="father": dress(0,true,true)
	if n=="moon": for i in 5: hide_["crack%d"%i]=true
func turn(f:int)->void:
	if f!=0:
		face=f; if kind!="father" or key=="": sx=f; scale.x=sz*f
func flash(v:float,c:=Color.WHITE)->void: mat.set_shader_parameter("flash",v); mat.set_shader_parameter("col",c)
func ink(v:float)->void: mat.set_shader_parameter("ink",v)
func clear()->void: rot={}; off={}; sc={}; bend={}; hip=Vector2.ZERO
func r(n:String,a:float)->void: rot[n]=a
func o(n:String,x:float,y:float)->void: off[n]=Vector2(x,y)
## 아버지의 모습: 능력마다 부위가 바뀐다
func dress(ab:int,coat:bool,bar:bool)->void:
	hide_={}
	var c:=ab&1; var l:=ab&2; var e:=ab&4; var b:=ab&8; var g:=ab&16; var a:=ab&32; var n:=0
	for i in 6: n+=int((ab>>i)&1)
	for p in ["body_0","body_1","body_2","head_0","head_1","head_2","armF_h","armF_c","armF_g","armB","armB_c","legB","legF","legB_b","legF_b","flap","flap_t","wing","gill","neck","collar","bar"]: hide_[p]=true
	hide_.erase("body_2" if not coat else "body_1" if b else "body_0"); hide_.erase("head_2" if e else "head_1" if n>=3 else "head_0")
	hide_.erase("armF_g" if a else "armF_c" if c else "armF_h"); hide_.erase("armB_c" if c else "armB")
	for q in ["legB","legF"]: hide_.erase(q+("_b" if l else ""))
	if coat: hide_.erase("flap_t" if b else "flap"); hide_.erase("collar")
	else: hide_.erase("neck")
	if b: hide_.erase("wing")
	if g: hide_.erase("gill")
	if bar: hide_.erase("bar")
	queue_redraw()
var _x:={}
func xf(n:String)->Transform2D:
	if _x.has(n): return _x[n]
	var p:Dictionary=parts[idx[n]]; var b:=Transform2D.IDENTITY; var pp:=Vector2.ZERO
	if p.p!="": b=xf(p.p); var q:Dictionary=parts[idx[p.p]]; pp=Vector2(q.x,q.y)
	var m:=Transform2D(rot.get(n,0.0),sc.get(n,Vector2.ONE),0.0,Vector2(p.x,p.y)-pp+off.get(n,Vector2.ZERO)); _x[n]=b*m; return _x[n]
func point(n:String,at:=Vector2.ZERO)->Vector2: _x={}; return global_transform*(xf(n)*at)
func _draw()->void:
	_x={}; var k:float=1.0/data.scale
	for i in order:
		var p:Dictionary=parts[i]
		if not p.has("r") or hide_.has(p.n): continue
		if bend.has(p.n): _strip(p,k); continue
		draw_set_transform_matrix(xf(p.n)); draw_texture_rect_region(tex,Rect2(p.ox,p.oy,p.r[2]*k,p.r[3]*k),Rect2(p.r[0],p.r[1],p.r[2],p.r[3]))
## 다리 한 장을 여섯 토막으로 나눠 무릎과 발목에서 휘게 그린다
func _strip(p:Dictionary,k:float)->void:
	var g:Vector3=bend[p.n]; var L:float=-p.y; var A:=L*ANK; var kn:=A*.5; var y0:float=p.oy; var y1:float=p.oy+p.r[3]*k; var j:=L*.13; var x0:float=p.ox; var x1:float=p.ox+p.r[2]*k
	var ys:=[y0,kn-j,kn,kn+j,A-j*.5,A+j*.4,y1]; var an:=[g.x,g.x,(g.x+g.y)*.5,g.y,g.y,g.z,g.z]; var c:=Vector2(0,y0).rotated(g.x); var ts:=Vector2(tex.get_size()); draw_set_transform_matrix(xf(p.n))
	var pl:=Vector2.ZERO; var pr:=Vector2.ZERO; var v0:=0.0
	for i in 7:
		if i>0: c+=Vector2(0,ys[i]-ys[i-1]).rotated((an[i]+an[i-1])*.5)
		var l:=c+Vector2(x0,0).rotated(an[i]); var r_:=c+Vector2(x1,0).rotated(an[i]); var v:float=(p.r[1]+(ys[i]-y0)/k)/ts.y
		if i>0: var u0:float=p.r[0]/ts.x; var u1:float=(p.r[0]+p.r[2])/ts.x; draw_primitive(PackedVector2Array([pl,pr,r_,l]),PackedColorArray([Color.WHITE]),PackedVector2Array([Vector2(u0,v0),Vector2(u1,v0),Vector2(u1,v),Vector2(u0,v)]),tex)
		pl=l; pr=r_; v0=v
# ---- 다리: 엉덩이 자리(hip)를 정하고, 발을 땅에 놓거나(_plant) 각도를 바로 준다(_leg)
const ANK:=.86
var bend:={}; var hip:=Vector2.ZERO; var U:=1.0; var squat:=0.0; var step:=false; var lx:=INF; var up0:=-1.0
func _hip(x:float,y:float)->void: hip=Vector2(x,y); o("body",x,y)
func _leg(n:String,th:float,sh:float,ft:=0.0)->void:
	for q in ["","_b"]: if idx.has(n+q): off[n+q]=hip; bend[n+q]=Vector3(th,sh,ft)
## 발목이 (몸 한가운데에서 x, 땅에서 up) 에 오도록 무릎을 굽힌다. 무릎은 앞으로 나온다
func _plant(n:String,x:float,up:=0.0,ft:=0.0)->void:
	for q in ["","_b"]:
		if not idx.has(n+q): continue
		var p:Dictionary=parts[idx[n+q]]; var A:float=-p.y*ANK; var d:=Vector2(x-p.x,A-up)-hip; var l:=clampf(d.length(),A*.25,A*.999); var b:=atan2(-d.x,d.y); var a:=acos(l/A)
		off[n+q]=hip; bend[n+q]=Vector3(b-a,b+a,ft)
## 디딘 발은 땅에 붙어 있고 몸이 그 위를 지난다. 걸음은 시간이 아니라 실제로 간 거리로 센다
func _gait(dt:float,sp:float)->void:
	var v:=minf(sp,1.0); var A:=U*27.5; var S:=A*lerpf(.40,.68,v); var f:=lerpf(.62,.32,v); var H:=A*lerpf(.16,.46,v)
	var p:=get_parent(); var gx:float=p.position.x if p is Player else global_position.x; var d:=(gx-lx)*face if absf(gx-lx)<40.0 else 0.0; lx=gx
	if absf(d)<.02: d=sp*dt*150.0*sz
	ph+=TAU*d*f/(2.0*S*sz); var c:=ph/TAU; var bob:=cos(2.0*TAU*(c-f*.5))*(1.0 if f<.5 else -1.0)
	_hip(U*1.5*v,S*S/(2.0*A)*.8+U*(.6+2.0*v*bob+9.0*squat)); step=false
	for i in 2:
		var u:=fposmod(c+.5*i,1.0); var n:="legF" if i==0 else "legB"
		if u<f:
			_plant(n,S*(1.0-2.0*u/f)); if i!=int(up0): up0=i; step=true
		else: var w:=(u-f)/(1.0-f); _plant(n,-S*cos(PI*w),H*sin(PI*w)*(1.25-.5*w),1.0*v*sin(PI*minf(w*1.5,1.0))-.30*v*maxf(0.0,w-.7)/.3)
# ---- 자세가 바뀔 때 앞 자세에서 이어 간다
const MIX:={"swing":.04,"up":.04,"thrust":.05,"pogo":.03,"cast":.04,"focus":.12,"dodge":.05,"dash":.04,"hurt":.03,"air":.07,"walk":.09,"kneel":.10,"land":.03,"hit":.04}
var key:=""; var mt:=1.0; var md:=.08; var was:=[{},{},{}]; var now:=[{},{},{}]
func _mix(dt:float,k:String)->void:
	if k!=key: was=now; md=.30 if key=="kneel" or key=="sit" else MIX.get(k,.11) if key!="" else 0.0; key=k; mt=0.0
	if mt<md:
		mt+=dt; var w:=smoothstep(0.0,1.0,mt/md)
		for n in was[0]: if not rot.has(n): rot[n]=0.0
		for n in rot: rot[n]=lerpf(was[0].get(n,0.0),rot[n],w)
		for n in was[1]: if not off.has(n): off[n]=Vector2.ZERO
		for n in off: off[n]=was[1].get(n,Vector2.ZERO).lerp(off[n],w)
		for n in bend: bend[n]=was[2].get(n,bend[n]).lerp(bend[n],w)
	now=[rot,off,bend]; squat=maxf(0.0,squat-dt*5.5); queue_redraw()
	if sx!=float(face): sx=move_toward(sx,face,dt*22.0) if kind=="father" else float(face); scale.x=sz*(sx if absf(sx)>.2 else .2*face)
## 사람과 걷는 괴물. sp 0..1 걷는 빠르기, air 공중, vy 세로 속도, act 동작 이름, k 동작 진행 0..1
func walk(dt:float,sp:float,air:=false,vy:=0.0,act:="",k:=0.0)->void:
	clear(); t+=dt; var b:=sin(t*2.1); var ky:="walk"
	if idx.has("bar") and not hide_.has("armF_g"): o("bar",9.0,30.0)      # 큰 팔이면 큰 손에 쥔다
	if air:
		var u:float=clamp(vy/500.0,-1.0,1.0); var h:=u*.5+.5; _hip(0,0); _leg("legF",lerpf(-1.05,-.45,h),lerpf(.55,.05,h),lerpf(.5,.15,h)); _leg("legB",lerpf(.30,.05,h),lerpf(1.05,.75,h),lerpf(.9,.5,h))
		r("body",.10-.06*u); r("armB",.5+.5*u); r("armF",-.25-.35*u); r("flap",-.5*u); r("flap_t",-.5*u); r("tail",-.7*u); r("wing",-.35*u); r("head",.10*u); ky="air"; lx=INF
	elif sp>.03:
		var v:=minf(sp,1.1); _gait(dt,sp); var s1:=sin(ph+.6); r("body",.05+.13*v); r("armB",-s1*.75*v); r("armF",s1*.30*v+.10*v); r("head",-.10*v+.03*sin(ph*2.0)); r("flap",.10+.26*v+.10*sin(ph*2.0)); r("flap_t",.10+.26*v+.10*sin(ph*2.0)); r("tail",.10*sin(ph)); r("wing",.08*sin(ph))
	else:
		_hip(0,U*(.9+.7*b+10.0*squat)); _plant("legF",U*6.5); _plant("legB",U*-6.0); r("body",.02+.16*squat); r("armB",b*.04-.4*squat); r("armF",-b*.035+.25*squat); r("head",b*.02+.12*squat); r("flap",b*.03-.5*squat); r("flap_t",b*.03-.5*squat); r("tail",sin(t*1.7)*.09); r("wing",b*.05-.4*squat); r("hold",b*.03); ky=""; lx=INF
	var q:float=clamp(k,0.0,1.0); var still:=not air and sp<=.03; var by:=hip.y
	if act!="": ky=act
	match act:
		"swing":   # 뒤로 젖혔다가 머리 위를 지나 앞으로 내려친다. 판정이 나가는 .055~.17초에 팔이 앞을 지난다
			var a:float=lerpf(-2.5,-3.4,q/.18) if q<.18 else lerpf(-3.4,-.95,ease((q-.18)/.38,.5)) if q<.56 else -.95+.25*(q-.56)
			var g:=clampf((q-.12)/.35,0.0,1.0); r("armF",a); r("armB",lerpf(.5,-.7,g)); r("body",lerpf(-.12,.26,g)); r("head",lerpf(.05,-.18,g)); r("flap",.5*g); _grip()
			if still: _hip(U*lerpf(-3.0,6.0,g),by+U*(1.0+3.5*g)); _plant("legF",U*lerpf(6.0,15.0,g)); _plant("legB",U*-12.0,0.0,.35*g)
		"up":
			var a:float=lerpf(-.5,-1.5,q/.18) if q<.18 else lerpf(-1.5,-4.3,ease((q-.18)/.42,.5)) if q<.6 else -4.3
			var g:=clampf((q-.15)/.3,0.0,1.0); r("armF",a); r("armB",.5*g); r("body",lerpf(.10,-.10,g)); r("head",-.35*g); _grip()
			if still: _hip(0,by+U*lerpf(5.0,-.5,g)); _plant("legF",U*8.0); _plant("legB",U*-9.0)
		"thrust":  # 몸을 웅크렸다가 다리로 밀며 곧게 찌른다
			var g:=0.0 if q<.24 else ease((q-.24)/.16,.35) if q<.40 else 1.0 if q<.68 else 1.0-(q-.68)/.32*.45
			var h:=clampf(q/.24,0.0,1.0)*(1.0-g); r("armF",lerpf(-.35,-1.74,g)+.55*h); r("armB",lerpf(0.0,1.0,g)-.6*h); r("body",.26*g-.10*h); r("head",-.22*g); r("flap",.7*g); r("flap_t",.7*g); _grip(6.0*g-10.0*h)
			if still: _hip(U*(12.0*g-5.0*h),by+U*(6.0*g+4.0*h)); _plant("legF",U*lerpf(7.0,24.0,g)); _plant("legB",U*-14.0,0.0,.7*g)
		"pogo":    # 다리를 접고 아래를 쓸어 찍는다
			var a:float=lerpf(-1.2,-1.7,q/.16) if q<.16 else lerpf(-1.7,.75,ease((q-.16)/.42,.5)) if q<.58 else .75-.3*(q-.58)
			var g:=clampf((q-.1)/.35,0.0,1.0); r("armF",a); r("armB",lerpf(-.4,1.1,g)); r("body",.10+.16*g); r("head",.22*g); r("flap",-.6*g); r("flap_t",-.6*g); _leg("legF",-1.25,1.05,.5); _leg("legB",-.55,1.45,1.0); _grip()
		"cast":
			var g:=ease(clampf(q/.35,0.0,1.0),.4)*(1.0-.6*clampf((q-.6)/.4,0.0,1.0)); r("armB",-1.62*g); r("armF",.7*g); r("body",-.14*g); r("head",-.08*g); r("flap",.6*g); r("flap_t",.6*g)
			if still: _hip(-U*3.0*g,by+U*3.0*g); _plant("legF",U*13.0); _plant("legB",U*-11.0)
		"focus": var c:=sin(t*11.0)*.02; _hip(0,U*8.0*q); r("body",.20*q+c); r("armF",-.75*q); r("armB",-.85*q); r("head",.34*q); r("flap",-.2*q); r("flap_t",-.2*q); _plant("legF",U*9.0); _plant("legB",U*-9.0)
		"wind": var e:=ease(q,.4); r("armF",lerp(0.0,-1.9,e)); r("armB",lerp(0.0,-1.0,e)); r("body",-.16*q); r("head",-.1*q); if still: _hip(-U*2.0*q,by+U*2.5*q); _plant("legF",U*8.0); _plant("legB",U*-10.0)
		# 준비 동작은 공격마다 다르다. 무엇이 올지 몸을 보고 안다
		"w_sweep": var e:=ease(q,.35); r("armF",-1.35*e); r("armB",.6*e); r("body",-.24*e); r("head",.12*e); if still: _hip(-U*4.0*e,by+U*3.0*e); _plant("legF",U*11.0); _plant("legB",U*-13.0)      # 뒤로 크게 당긴다: 가로로 휩쓴다
		"w_high": var e:=ease(q,.4); r("armF",-2.75*e); r("armB",-2.55*e); r("body",-.26*e); r("head",-.30*e); if still: _hip(-U*1.0,by-U*1.0*e); _plant("legF",U*9.0); _plant("legB",U*-9.0)      # 두 팔을 치켜든다: 내려찍는다
		"w_throw": var e:=ease(q,.4); r("armF",-2.35*e); r("armB",.75*e); r("body",-.34*e); r("head",.10*e); if still: _hip(-U*4.0*e,by+U*2.0*e); _plant("legF",U*12.0,U*5.0*e,-.3*e); _plant("legB",U*-9.0)      # 한 발을 들고 젖힌다: 던진다
		"w_rush": var e:=ease(q,.4); var c:=sin(t*17.0); r("armF",.55*e); r("armB",.95*e); r("body",.46*e); r("head",-.36*e); if still: _hip(U*3.0*e,by+U*8.0*e); _plant("legF",U*13.0); _plant("legB",U*(-13.0-3.0*c*e),U*maxf(0.0,2.5*c)*e)      # 몸을 낮추고 땅을 긁는다: 달려든다
		"w_low": var e:=ease(q,.4); r("armF",1.35*e); r("armB",.35*e); r("body",.30*e); r("head",-.15*e); if still: _hip(0,by+U*7.0*e); _plant("legF",U*13.0); _plant("legB",U*-12.0)      # 낮게 숙여 당긴다: 바닥을 훑는다
		"w_breath": var e:=ease(q,.4); r("armF",.45*e); r("armB",-.55*e); r("body",-.42*e); r("head",-.45*e); if still: _hip(-U*2.0*e,by+U*1.5*e*(1.0+sin(t*22.0)*.3)); _plant("legF",U*8.0); _plant("legB",U*-10.0)      # 가슴을 젖혀 들이마신다: 뱉는다
		"w_call": var e:=ease(q,.6); r("armF",-1.75*e); r("armB",-1.65*e); r("body",-.06*e); r("head",-.42*e); if still: _hip(0,by); _plant("legF",U*6.5); _plant("legB",U*-6.0)      # 두 팔을 천천히 벌려 든다: 하늘이나 땅에서 온다
		"hit": var e:=ease(q,.25); r("armF",lerp(-1.9,.8,e)); r("armB",lerp(-1.0,.5,e)); r("body",.22*(1.0-q*.5)); r("head",.12); if still: _hip(U*4.0,by+U*3.0); _plant("legF",U*13.0); _plant("legB",U*-11.0,0.0,.3)
		"climb": var c:=sin(ph); _hip(U*2.0,0); r("body",-.04); r("armF",-1.9+.35*c); r("armB",-1.7-.35*c); _leg("legF",-1.0+.35*c,.45+.2*c,-.5); _leg("legB",-.75-.35*c,.55-.2*c,-.5); r("flap",.12); r("flap_t",.12); r("head",-.25)
		"dodge": _hip(U*2.0,U*11.0); r("body",.50); r("head",-.35); r("armB",1.1); r("armF",.55); r("flap",.85); r("flap_t",.85); r("wing",.6); _plant("legF",U*19.0,U*1.0,-.12); _leg("legB",.95,1.25,1.3)
		"dash": _hip(U*4.0,U*5.0); r("body",.95); r("head",-.65); r("armB",.75); r("armF",.45); r("flap",.55); r("flap_t",.55); r("wing",.6); _leg("legF",.55,1.35,1.5); _leg("legB",1.15,1.45,1.6)
		"swim": var c:=sin(t*5.0); _hip(-U*4.0,-U*3.0); r("body",1.05); _leg("legF",.95+.35*c,1.25+.25*c,1.7); _leg("legB",.95-.35*c,1.25-.25*c,1.7); r("armF",-1.4+.5*c); r("armB",-1.3-.5*c); r("head",-.8); r("flap",.2*c); r("flap_t",.2*c); r("wing",.3*c)
		"hurt": _hip(-U*2.0,U*1.0); r("body",-.35); r("armF",.7); r("armB",-.8); r("head",-.35); _leg("legF",-.75,-.05,-.2); _leg("legB",.05,.75,.6)
		"kneel": _hip(U*1.0*q,U*(.9+15.5*q)); r("body",.20*q); r("armF",.35*q); r("armB",-.25*q); r("head",.30*q); r("flap",-.35*q); r("flap_t",-.35*q); _plant("legF",U*lerpf(6.5,14.0,q)); _plant("legB",U*lerpf(-6.0,-15.0,q),0.0,1.0*q)
		"sit": _hip(0,U*15.0); _leg("legF",-1.40,-1.30,-.1); _leg("legB",-1.25,-1.15,-.1); r("body",.10); r("armF",-.55); r("armB",-.5); r("head",.22+b*.02)
		"give": r("armF",lerp(0.0,-1.05,ease(q,.4))); r("body",.10*q)
		"reach": r("armF",lerp(0.0,-1.5,ease(q,.4))); r("body",.06*q)
		"down": _hip(0,U*20.0*q); r("body",-1.5*q); _leg("legF",-1.4*q,-1.3*q,-1.2*q); _leg("legB",-1.3*q,-1.25*q,-1.2*q); r("head",-.2*q)
		"ring": r("armF",-2.0+.5*sin(t*4.0)); r("armB",-1.9+.5*sin(t*4.0)); _hip(0,U*(2.0+2.0*sin(t*4.0))); _plant("legF",U*6.5); _plant("legB",U*-6.0)
		"bow": r("body",.25); r("head",.4)
	_mix(dt,ky)
## 지렛대 끝을 쥐고 팔이 뻗은 쪽으로 곧게 편다. 큰 팔이면 그만큼 더 밖에서 쥔다
func _grip(more:=0.0)->void:
	if idx.has("bar"): var g:=0.0 if hide_.has("armF_g") else 27.0; r("bar",1.72); o("bar",.5*g,15.0+more+g)
## 나는 괴물
func fly(dt:float,fast:=1.0,act:="",k:=0.0)->void:
	clear(); t+=dt; var w:=sin(t*(9.0*fast)); r("wingF",w*.62); r("wingB",w*.55+.12); o("body",0,sin(t*2.3)*4.0-w*1.5); r("body",sin(t*1.3)*.06)
	match act:
		"wind": r("body",-.4*k); r("wingF",-.9); r("wingB",-.8)
		"hit": r("body",.3); r("wingF",.7); r("wingB",.75)
	_mix(dt,act)
func eel(dt:float,sp:float)->void:
	clear(); t+=dt*(1.0+sp); for i in range(1,7): r("s%d"%i,sin(t*4.2-i*.85)*.20)
	r("head",sin(t*4.2)*.07); queue_redraw()
## 네 발로 걷는 정연
func beast(dt:float,sp:float,act:="",k:=0.0)->void:
	clear(); t+=dt; ph+=dt*(3.0+7.0*sp)*float(sp>.03); var s1:=sin(ph)*sp*.55; var b:=sin(t*1.7)
	r("legB",s1); r("armF",s1*.9); r("legF",-s1); r("armB",-s1*.9); o("body",0,b*2.2-absf(cos(ph))*5*sp); r("head",b*.03); r("cloth",sin(t*2.2)*.12+s1*.3); var q:float=clamp(k,0.0,1.0)
	match act:
		"wind": r("body",-.16*q); r("armF",-.9*q); r("head",-.25*q); o("body",-8*q,-6*q)
		"hit": r("body",.10); r("armF",lerp(-1.4,.5,ease(q,.3))); r("head",.15)
		"crouch": o("body",0,20*q); r("legB",.35*q); r("legF",.35*q); r("armB",-.35*q); r("armF",-.35*q)
		"leap": r("body",-.22+.4*q); r("legB",.8); r("legF",.7); r("armF",-1.0); r("armB",-.9)
		"roar": r("head",-.55*sin(q*PI)); r("body",-.12*sin(q*PI))
		"fall": o("body",0,54*q); r("legB",.9*q); r("legF",1.0*q); r("armF",-1.0*q); r("armB",-.95*q); r("head",.45*q); r("body",.04*q)
	_mix(dt,act)
func moon(dt:float,look:Vector2,lid:float,cracks:int)->void:
	clear(); t+=dt; o("iris",look.x*34,look.y*16); o("lidT",0,-58*(1.0-lid)+0.0); o("lidB",0,58*(1.0-lid)); sc["lidT"]=Vector2(1,max(.02,lid)); sc["lidB"]=Vector2(1,max(.02,lid)); o("lidT",0,64*lid*.0-0.0); o("lidB",0,0)
	for i in 6: r("root%d"%i,sin(t*.8+i*1.3)*.07)
	for i in 5: if i<cracks: hide_.erase("crack%d"%i)
	queue_redraw()
func train(dt:float,sp:float)->void:
	clear(); t+=dt*sp; for i in 5: r("w%d"%i,-t*(9.0 if i in [1,2,3] else 12.0))
	o("rod",cos(-t*9.0)*14,sin(-t*9.0)*14); o("body",0,sin(t*21.0)*1.6); queue_redraw()
