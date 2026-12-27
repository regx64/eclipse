class_name Rig extends Node2D
## 관절 인물. 부위 그림을 부모-자식 회전축으로 이어 붙여 그린다.
var data:={}; var tex:Texture2D; var parts:=[]; var idx:={}; var rot:={}; var off:={}; var sc:={}; var hide_:={}; var kind:=""; var t:=0.0; var ph:=0.0; var sz:=1.0; var face:=1
var mat:ShaderMaterial; var order:=[]
static func make(n:String,size:=1.0)->Rig:
	var r:=Rig.new(); r.setup(n,size); return r
func setup(n:String,size:=1.0)->void:
	kind=n; data=G.rigs[n]; tex=G.tex("rigs/%s.webp"%n); parts=data.parts; sz=size; idx={}; order=[]
	for i in parts.size(): idx[parts[i].n]=i; order.append(i)
	order.sort_custom(func(a,b): return parts[a].z<parts[b].z if parts[a].z!=parts[b].z else a<b)
	mat=ShaderMaterial.new(); mat.shader=preload("res://shaders/flash.gdshader"); material=mat; scale=Vector2(size,size); t=randf()*9
	if n=="father": dress(0,true,true)
	if n=="moon": for i in 5: hide_["crack%d"%i]=true
func turn(f:int)->void:
	if f!=0: face=f; scale.x=sz*f
func flash(v:float,c:=Color.WHITE)->void: mat.set_shader_parameter("flash",v); mat.set_shader_parameter("col",c)
func ink(v:float)->void: mat.set_shader_parameter("ink",v)
func clear()->void: rot={}; off={}; sc={}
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
		draw_set_transform_matrix(xf(p.n)); draw_texture_rect_region(tex,Rect2(p.ox,p.oy,p.r[2]*k,p.r[3]*k),Rect2(p.r[0],p.r[1],p.r[2],p.r[3]))
func _legs(sw:float,li:=0.0)->void:
	for q in ["","_b"]:
		if idx.has("legF"+q): r("legF"+q,sw); r("legB"+q,-sw); o("legF"+q,0,-max(0.0,cos(ph))*li); o("legB"+q,0,-max(0.0,-cos(ph))*li)
## 사람과 걷는 괴물. sp 0..1 걷는 빠르기, air 공중, vy 세로 속도, act 동작 이름, k 동작 진행 0..1
func walk(dt:float,sp:float,air:=false,vy:=0.0,act:="",k:=0.0)->void:
	clear(); t+=dt; ph+=dt*(5.0+sp*9.0)*(1.0 if sp>.03 else 0.0)
	var b:=sin(t*2.1); var s1:=sin(ph)
	if air:
		var u:float=clamp(vy/500.0,-1.0,1.0); _legs(.35-.25*u); r("legB",-.5+.2*u); r("body",.05*u); r("armB",.5+.5*u); r("armF",-.25-.35*u); r("flap",-.5*u); r("flap_t",-.5*u); r("tail",-.7*u); r("wing",-.35*u); r("head",.10*u)
	elif sp>.03:
		_legs(s1*.62*(.4+.6*sp),4.0*sp); o("body",0,-absf(cos(ph))*2.6*sp); r("body",.09*sp); r("armB",-s1*.5*sp); r("armF",s1*.22*sp+.04); r("head",-.05*sp+.03*sin(ph*2.0)); r("flap",.16*sp+.08*sin(ph*2.0)); r("flap_t",.16*sp+.08*sin(ph*2.0)); r("tail",.10*sin(ph)); r("wing",.08*sin(ph))
	else:
		o("body",0,b*.8+.4); r("armB",b*.04); r("armF",-b*.035); r("head",b*.02); r("flap",b*.03); r("tail",sin(t*1.7)*.09); r("wing",b*.05); r("hold",b*.03)
	var q:float=clamp(k,0.0,1.0)
	match act:
		"swing": var a:float=lerp(-2.3,1.1,ease(clamp((q-.12)/.42,0.0,1.0),.35)) if q>.12 else lerp(-.3,-2.3,q/.12); r("armF",a); r("body",lerp(-.10,.16,q)); 
		"up": r("armF",lerp(-.2,-2.6,ease(clamp(q/.4,0.0,1.0),.4))); r("body",-.08)
		"thrust": var a:float=sin(clamp((q-.15)/.75,0.0,1.0)*PI); r("armF",.18); o("armF",-7.0*(1.0-a)*float(q<.2)+17.0*a,2.0); r("body",.14*a)
		"wind": r("armF",lerp(0.0,-1.9,ease(q,.4))); r("armB",lerp(0.0,-1.0,ease(q,.4))); r("body",-.16*q); r("head",-.1*q)
		"hit": r("armF",lerp(-1.9,.8,ease(q,.25))); r("armB",lerp(-1.0,.5,ease(q,.25))); r("body",.22*(1.0-q*.5)); r("head",.12)
		"climb": var c:=sin(ph); r("body",-.06); r("armF",-1.9+.35*c); r("armB",-1.7-.35*c); _legs(.5*c); r("flap",.12); r("head",-.25)
		"dash": r("body",.42); r("armB",.9); r("armF",.5); r("legF",.9); r("legB",1.15); r("legF_b",.9); r("legB_b",1.15); r("flap",.75); r("flap_t",.75); r("head",-.3); r("wing",.6)
		"swim": var c:=sin(t*5.0); r("body",1.05); r("legF",1.0+.4*c); r("legB",1.0-.4*c); r("legF_b",1.0+.4*c); r("legB_b",1.0-.4*c); o("legF",-22,-4); o("legB",-22,-6); o("legF_b",-22,-4); o("legB_b",-22,-6); r("armF",-1.4+.5*c); r("armB",-1.3-.5*c); r("head",-.8); r("flap",.2*c); r("flap_t",.2*c); r("wing",.3*c)
		"hurt": r("body",-.35); r("armF",.7); r("armB",-.8); r("head",-.35)
		"kneel": r("body",.35*q); o("body",3*q,17*q); r("legF",-1.0*q); r("legB",1.25*q); r("legF_b",-1.0*q); r("legB_b",1.25*q); r("armF",.5*q); r("armB",-.2*q); r("head",.28*q)
		"sit": o("body",0,15); r("legF",-1.35); r("legB",-1.2); r("body",.10); r("armF",-.55); r("armB",-.5); r("head",.22+b*.02)
		"give": r("armF",lerp(0.0,-1.05,ease(q,.4))); r("body",.10*q)
		"reach": r("armF",lerp(0.0,-1.5,ease(q,.4))); r("body",.06*q)
		"down": r("body",-1.5*q); o("body",0,20*q); r("legF",-1.4*q); r("legB",-1.3*q); r("head",-.2*q)
		"ring": r("armF",-2.0+.5*sin(t*4.0)); r("armB",-1.9+.5*sin(t*4.0)); o("body",0,2.0*sin(t*4.0))
		"bow": r("body",.25); r("head",.4)
	queue_redraw()
## 나는 괴물
func fly(dt:float,fast:=1.0,act:="",k:=0.0)->void:
	clear(); t+=dt; var w:=sin(t*(9.0*fast)); r("wingF",w*.62); r("wingB",w*.55+.12); o("body",0,sin(t*2.3)*4.0-w*1.5); r("body",sin(t*1.3)*.06)
	match act:
		"wind": r("body",-.4*k); r("wingF",-.9); r("wingB",-.8)
		"hit": r("body",.3); r("wingF",.7); r("wingB",.75)
	queue_redraw()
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
	queue_redraw()
func moon(dt:float,look:Vector2,lid:float,cracks:int)->void:
	clear(); t+=dt; o("iris",look.x*34,look.y*16); o("lidT",0,-58*(1.0-lid)+0.0); o("lidB",0,58*(1.0-lid)); sc["lidT"]=Vector2(1,max(.02,lid)); sc["lidB"]=Vector2(1,max(.02,lid)); o("lidT",0,64*lid*.0-0.0); o("lidB",0,0)
	for i in 6: r("root%d"%i,sin(t*.8+i*1.3)*.07)
	for i in 5: if i<cracks: hide_.erase("crack%d"%i)
	queue_redraw()
func train(dt:float,sp:float)->void:
	clear(); t+=dt*sp; for i in 5: r("w%d"%i,-t*(9.0 if i in [1,2,3] else 12.0))
	o("rod",cos(-t*9.0)*14,sin(-t*9.0)*14); o("body",0,sin(t*21.0)*1.6); queue_redraw()
