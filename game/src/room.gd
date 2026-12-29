class_name Room extends Node2D
## 방 하나: 칸 데이터, 충돌 성질, 지형·소품 그리기, 들어 있는 것들
const S:=24.0
var movers:=[]
const SOLID:=1; const ONEWAY:=2; const CLIMB:=4; const SPIKE:=8; const WATER:=16; const GAS:=32; const BRK:=64; const CRUMB:=128
var d:={}; var id:=""; var w:=0; var h:=0; var g:=PackedByteArray(); var fl:=PackedByteArray(); var region:=""; var mix:=""
var edges:Node2D; var special:Node2D; var terr:Sprite2D; var sdfi:Image; var ents:Node2D; var foes:Node2D; var over:Node2D
var open:={}; var chunks:={}; var crumbs:={}; var lights:=[]; var red:=0.0; var doors:=[]
const LIGHT:={"save_lamp":[0,-106,190],"hanglamp":[0,62,170],"streetlamp":[24,-120,200],"stall":[0,-62,150],"shop":[0,-80,230],"station":[0,-76,260],"boiler":[0,-48,190],"candles":[0,-60,150],"ritetable":[0,-50,150],"cottage":[0,-70,170],"tenement":[-20,-120,190],"traincar":[22,-70,150],"signal":[12,-140,120],"desk":[44,-66,140],"window":[0,0,150],"redcrystal":[0,-40,130],"moonengine":[0,-226,150],"coalheap":[0,-14,80]}
const TINT:={"village":Color(.20,.20,.42),"lantern":Color(.13,.22,.50),"factory":Color(.42,.20,.08),"rail":Color(.14,.30,.32),"water":Color(.05,.33,.30),"observatory":Color(.26,.16,.50),"altar":Color(.30,.27,.19),"moon":Color(.50,.07,.10)}
func setup(i:String)->void:
	id=i; d=G.rooms[i]; w=int(d.w); h=int(d.h); region=d.region; mix=d.mix
	g=Marshalls.base64_to_raw(d.g).decompress(w*h,FileAccess.COMPRESSION_DEFLATE)
	for q in G.s.taken: if q.begins_with(id+"*"): var c=q.get_slice("*",1).split(","); _break_at(int(c[0]),int(c[1]),false)
	refresh()
	red=1.0 if G.flag("rescued") and d.asc.size()>0 else .55 if G.flag("rescued") else 0.0
	if region=="moon": red=0.0
	sdfi=Image.new(); sdfi.load_png_from_buffer(FileAccess.get_file_as_bytes("res://art/sdf/%s.sdf"%id))
	_houses(); _props(); ents=Node2D.new(); add_child(ents); foes=Node2D.new(); foes.z_index=3; add_child(foes); _water(); _terrain()
	over=Node2D.new(); over.z_index=22; add_child(over)
func f(cx:int,cy:int)->int: return fl[clampi(cy,0,h-1)*w+clampi(cx,0,w-1)]
func k(cx:int,cy:int)->int: return g[clampi(cy,0,h-1)*w+clampi(cx,0,w-1)]&15
func px(cx:float,cy:float)->Vector2: return Vector2((cx+1)*S,(cy+1)*S)
func refresh()->void:
	var eye:bool=G.has("eye"); var T:=PackedByteArray(); T.resize(256)
	for v in 256:
		var o:=0
		match v&15:
			1: o=SOLID|CLIMB
			2: o=ONEWAY
			3,10,11: o=SPIKE      # 10은 검은 늪, 11은 거기서 자란 줄기: 가시처럼 다치지만 찍어도 튀지 않는다
			4: o=SOLID|CLIMB|BRK
			5: o=SOLID
			6: o=0 if eye else SOLID|CLIMB
			7: o=ONEWAY if eye else 0
			8: o=SOLID
			9: o=ONEWAY|CRUMB
		if v&0x10: o|=WATER
		if v&0x20: o|=GAS
		T[v]=o
	fl.resize(w*h)
	for i in w*h: fl[i]=T[g[i]]
	for r in doors: _fill(r.rect,SOLID if r.shut else 0)
func _fill(r:Rect2i,v:int)->void:
	for y in range(r.position.y,r.end.y): for x in range(r.position.x,r.end.x): fl[y*w+x]=v
# ---- 그리기
func _chunk(par:Node2D,x:int,y:int)->Ops:
	var q:=Vector3i(x/40,y/26,par.get_instance_id())
	if not chunks.has(q): var o:=Ops.new(); par.add_child(o); chunks[q]=o
	return chunks[q]
func _reg(x:int,y:int)->String:
	if mix=="": return region
	return mix if sdfi.get_pixel(clampi(x*4+2,0,w*4-1),clampi(y*4+2,0,h*4-1)).b>.5 else region
## 집: 부딪히지 않는 뒷벽·기둥·들보·창. 지붕은 지형이 그린다
func _houses()->void:
	if d.get("house",[]).is_empty(): return
	var n:=Node2D.new(); n.z_index=-21; add_child(n); var gl:=Node2D.new(); gl.z_index=-15; add_child(gl); n.draw.connect(_draw_houses.bind(n))
	for q in d.house: glow(gl,Vector2(q[0]+q[2]*.5,q[1]-6.0)*S,210,Color(1,.78,.46),.22)
func _draw_houses(n:Node2D)->void:
	var t:Color=TINT[region]; var wall:=Color(t.r*.34,t.g*.34,t.b*.42,.86); var ink:=Color(.022,.026,.046); var rim:=Color(.60,.64,.86,.42); var hair:=Color(.60,.64,.86,.13)
	for q in d.house:
		var r:=RandomNumberGenerator.new(); r.seed=int(q[0])*31+int(q[1]); var x0:float=(q[0]+.6)*S; var x1:float=(q[0]+q[2]-.6)*S; var y0:float=q[1]*S+4; var ev:float=(q[1]-q[3]+1.6)*S; var c:=(x0+x1)/2; var rg:float=ev-min((q[2]/2.0)/2.0,q[2]/4.0)*S+S*.4
		n.draw_colored_polygon(PackedVector2Array([Vector2(x0,y0),Vector2(x0,ev),Vector2(c,rg),Vector2(x1,ev),Vector2(x1,y0)]),wall)
		var x:=x0+26.0      # 널빤지 금
		while x<x1-12:
			var u:float=1.0-absf(x-c)/(c-x0); var a:=ev+(rg-ev)*u+16; n.draw_line(Vector2(x,a+r.randf()*40),Vector2(x+r.randf_range(-2,2),y0-r.randf()*50),hair,1.2,true); x+=r.randf_range(22,34)
		for b in [ev+20.0,y0-S*1.7]: n.draw_line(Vector2(x0,b),Vector2(x1,b+r.randf_range(-3,3)),ink,11 if b<y0-60 else 5,true); n.draw_line(Vector2(x0,b-6 if b<y0-60 else b-3),Vector2(x1,b-6 if b<y0-60 else b-3),hair,1.4,true)
		for sd in [-1.0,1.0]:
			var p:float=x0+5 if sd<0 else x1-5
			n.draw_line(Vector2(p-sd*4,ev+76),Vector2(p-sd*62,ev+22),ink,7,true)      # 버팀목
			n.draw_colored_polygon(PackedVector2Array([Vector2(p-9,y0),Vector2(p-7,ev-6),Vector2(p+7,ev-6),Vector2(p+9,y0)]),ink); n.draw_line(Vector2(p-8,y0-4),Vector2(p-6.5,ev),rim,1.5,true); n.draw_line(Vector2(p+8,y0-4),Vector2(p+6.5,ev),hair,1.3,true)
			n.draw_rect(Rect2(p-14,y0-12,28,12),ink); n.draw_line(Vector2(p-14,y0-12),Vector2(p+14,y0-12),rim,1.4,true)
		var k:=1 if q[2]<17 else 2
		for i in k:
			var w0:=Rect2(c+(i-(k-1)/2.0)*S*6-30,y0-S*7.2,60,78); n.draw_rect(w0.grow(7),ink); n.draw_rect(w0,Color(.86,.60,.30,.80)); n.draw_rect(Rect2(w0.position+Vector2(0,40),Vector2(60,38)),Color(.62,.36,.18,.45))
			for v in [20.0,40.0]: n.draw_line(w0.position+Vector2(v,0),w0.position+Vector2(v,78),ink,3.5,true)
			for v in [26.0,52.0]: n.draw_line(w0.position+Vector2(0,v),w0.position+Vector2(60,v),ink,3.5,true)
			n.draw_rect(w0.grow(7),rim,false,1.4); n.draw_rect(Rect2(w0.position+Vector2(-13,84),Vector2(86,7)),ink); n.draw_line(w0.position+Vector2(-13,84),w0.position+Vector2(73,84),rim,1.4,true)
func _props()->void:
	var par:=Node2D.new(); par.z_index=-20; add_child(par); var gl:=Node2D.new(); gl.z_index=-15; add_child(gl); var seen:={}
	for p in d.props:
		var n:String=p[0]; var t:=G.tex("props/%s.webp"%n); var sz:=t.get_size()/1.6; var a:String=G.props[n].anchor; var x:float=p[1]*S; var y:float=p[2]*S
		var o:=Vector2(x-sz.x/2,y-sz.y+26 if a=="floor" else y-26 if a=="ceil" else y-sz.y/2); var fx:=-1.0 if p[3] else 1.0; var m:=Color(.80,.80,.86) if p[4]==1 else Color(.94,.94,.97)
		if n in ["crate","barrel","jar"] and region in ["altar","factory","rail","moon"]: m*=Color(1.35,1.02,.72)
		_chunk(par,int(p[1]),int(p[2])).add(t,Rect2(o,Vector2(sz.x*fx,sz.y)),Rect2(Vector2.ZERO,t.get_size()),m)
		if LIGHT.has(n): var L=LIGHT[n]; glow(gl,Vector2(x+L[0]*fx,y+L[1]),L[2],Color(1,.45,.38) if n in["redcrystal","signal"] else Color(1,.78,.46),.30)
static var _g:GradientTexture2D
static func glow_tex()->GradientTexture2D:
	if _g==null:
		_g=GradientTexture2D.new(); _g.width=128; _g.height=128; _g.fill=GradientTexture2D.FILL_RADIAL; _g.fill_from=Vector2(.5,.5); _g.fill_to=Vector2(1,.5); var q:=Gradient.new(); q.offsets=[0.0,.22,.55,1.0]; q.colors=[Color(1,1,1,1),Color(1,1,1,.46),Color(1,1,1,.12),Color(1,1,1,0)]; _g.gradient=q
	return _g
static func glow(par:Node,at:Vector2,r:float,c:Color,a:=.4)->Sprite2D:
	var q:=Sprite2D.new(); q.texture=glow_tex(); q.position=at; q.scale=Vector2.ONE*r/64.0; q.modulate=Color(c.r,c.g,c.b,a); var m:=CanvasItemMaterial.new(); m.blend_mode=CanvasItemMaterial.BLEND_MODE_ADD; q.material=m; par.add_child(q); return q
func _water()->void:
	if int(d.wl)>0:
		var q:=ColorRect.new(); var y:float=float(d.wl)*S-8; q.position=Vector2(0,y); q.size=Vector2(w*S,h*S-y); q.z_index=10; var m:=ShaderMaterial.new(); m.shader=preload("res://shaders/water.gdshader"); m.set_shader_parameter("size",q.size); q.material=m; q.mouse_filter=Control.MOUSE_FILTER_IGNORE; add_child(q)
	var im:=Image.create(w,h,false,Image.FORMAT_L8); var any:=false
	for i in w*h: if g[i]&0x20: im.set_pixel(i%w,i/w,Color.WHITE); any=true
	if any:
		var q:=ColorRect.new(); q.size=Vector2(w,h)*S; q.z_index=11; var m:=ShaderMaterial.new(); m.shader=preload("res://shaders/gas.gdshader"); m.set_shader_parameter("size",q.size); m.set_shader_parameter("mask",ImageTexture.create_from_image(im)); q.material=m; q.mouse_filter=Control.MOUSE_FILTER_IGNORE; add_child(q)
func _terrain()->void:
	terr=Sprite2D.new(); terr.texture=ImageTexture.create_from_image(sdfi); terr.centered=false; terr.scale=Vector2(6,6); terr.z_index=12; terr.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	var m:=ShaderMaterial.new(); m.shader=preload("res://shaders/terrain.gdshader"); m.set_shader_parameter("sdf",terr.texture); m.set_shader_parameter("deep",G.tex("tiles/%s_deep.webp"%region)); m.set_shader_parameter("deep2",G.tex("tiles/%s_deep.webp"%(mix if mix!="" else region))); m.set_shader_parameter("tint",TINT.get(region,Color.WHITE)); m.set_shader_parameter("size",Vector2(w,h)*S); m.set_shader_parameter("eye",float(G.has("eye"))); m.set_shader_parameter("red",red*.6); terr.material=m; add_child(terr); redraw()
## 가장자리 돌을 다시 놓는다. 벽이 부서지거나 눈을 얻으면 다시 부른다.
func redraw()->void:
	if edges: edges.queue_free()
	if special: special.queue_free()
	chunks={}; crumbs={}; edges=Node2D.new(); edges.z_index=13; edges.modulate=Color.WHITE.lerp(Color(1.15,.72,.74),red*.7); add_child(edges); special=Node2D.new(); special.z_index=12; add_child(special)
	terr.material.set_shader_parameter("eye",float(G.has("eye"))); var eye:bool=G.has("eye"); var P=G.tiles.parts; var K:float=1.0/G.tiles.scale; var SC:float=G.tiles.scale
	var e:=PackedByteArray(); e.resize(w*h)
	for i in w*h: var v:=g[i]&15; e[i]=1 if v==1 or v==8 or (v==6 and not eye) or v==4 or v==5 else 0
	var put:=func(par:Node2D,x:int,y:int,nm:String,at:Vector2,fh:=false,fv:=false,mod:=Color.WHITE):
		var L=P[nm]; var r=L[G.hash2(x+int(at.y),y)%L.size()]; var tx:=G.tex("tiles/%s.webp"%_reg(x,y)); _chunk(par,x,y).add(tx,Rect2(at,Vector2(r[2]*(-1 if fh else 1),r[3]*(-1 if fv else 1))),Rect2(r[0]*SC,r[1]*SC,r[2]*SC,r[3]*SC),mod)
	# 옆벽
	for x in range(1,w-1):
		for sd in [1,-1]:
			var a:=-1
			for y in range(0,h+1):
				var on:bool=y<h and e[y*w+x]==1 and e[y*w+x+sd]==0 and (g[y*w+x]&15)!=8 and (g[y*w+x]&15)!=4
				if on and a<0: a=y
				if a>=0 and (not on):
					var q:=a
					while q<y:
						var n:int=min(1+G.hash2(x,q)%3,y-q); put.call(edges,x,q,"wall%d"%n,Vector2((x+1)*S-28 if sd>0 else x*S-16,q*S),sd<0); q+=n
					a=-1
	for y in range(1,h-1):
		for md in 2:
			var a:=-1; var dy:=-1 if md==1 else 1
			for x in range(0,w+1):
				var on:bool=x<w and e[y*w+x]==1 and e[(y+dy)*w+x]==0 and (g[y*w+x]&15)!=4
				if on and a<0: a=x
				if a>=0 and not on:
					var q:=a
					while q<x:
						var n:int=min(1+G.hash2(q,y)%3,x-q)
						if x-q-n==1 and n>1: n-=1
						if md==1: put.call(edges,q,y,"floor%d"%n,Vector2(q*S,y*S-16))
						else: put.call(edges,q,y,"ceil%d"%n,Vector2(q*S,(y+1)*S-24))
						q+=n
					a=-1
	# 발판, 가시, 특별한 칸
	for y in h:
		var x:=0
		while x<w:
			var v:=g[y*w+x]&15
			if v==2 or (v==7 and eye):
				var b:=x
				while b<w and (g[y*w+b]&15)==v: b+=1
				var c:=Color.WHITE if v==2 else Color(1.0,.92,1.35,.86); var n:=b-x; var m:=x+(n-3)/2 if n>=6 else -9
				for q in range(x,b):
					if q>m and q<m+3 and m>=0: continue
					if q==m: put.call(special,q,y,"oneC3",Vector2(q*S,y*S-12),false,false,c)
					elif q==x and n>1: put.call(special,q,y,"oneL1",Vector2(q*S-8,y*S-12),false,false,c)
					elif q==b-1 and n>1: put.call(special,q,y,"oneL1",Vector2(q*S,y*S-12),true,false,c)
					else: put.call(special,q,y,"oneM1",Vector2(q*S,y*S-12),false,false,c)
				x=b; continue
			if v==3:
				var up:bool=e[max(y-1,0)*w+x]==1 and e[min(y+1,h-1)*w+x]==0
				put.call(special,x,y,"spike1",Vector2(x*S,(y+1)*S-40) if not up else Vector2(x*S,y*S-4),false,up)
			elif v==10:
				if (g[y*w+maxi(x-1,0)]&15)!=10 and (g[maxi(y-1,0)*w+x]&15)!=10:
					var mi:=Mire.new(); while x+mi.n<w and (g[y*w+x+mi.n]&15)==10: mi.n+=1
					mi.position=Vector2(x*S,y*S); special.add_child(mi)
			elif v==4 or v==5:
				var r=P["break3"][0]; if v==4: _chunk(special,x,y).add(G.tex("tiles/%s.webp"%_reg(x,y)),Rect2(x*S,y*S,S+.5,S+.5),Rect2((r[0]+(x%3)*24)*SC,(r[1]+(y%3)*24)*SC,24*SC,24*SC))
				elif not _in_door(x,y): _chunk(special,x,y).add(Room.glow_tex(),Rect2(x*S,y*S,S+.5,S+.5),Rect2(63,63,2,2),Color(.022,.025,.04))
			elif v==8:
				for sd in [1,-1]:
					if e[y*w+clampi(x+sd,0,w-1)]==0: var r=P["slick3"][0]; _chunk(edges,x,y).add(G.tex("tiles/%s.webp"%_reg(x,y)),Rect2((x+1)*S-28 if sd>0 else x*S-16,y*S,44*sd,S+.5),Rect2(r[0]*SC,(r[1]+(y%3)*24)*SC,44*SC,24*SC))
			elif v==9:
				var b:=x; var o:=Ops.new(); special.add_child(o)
				while b<w and (g[y*w+b]&15)==9: var L=P["crumb1"]; var r=L[b%L.size()]; o.add(G.tex("tiles/%s.webp"%_reg(x,y)),Rect2(b*S,y*S-8,r[2],r[3]),Rect2(r[0]*SC,r[1]*SC,r[2]*SC,r[3]*SC)); b+=1
				crumbs[Vector2i(x,y)]={a=x,b=b,y=y,t=0.0,n=o,gone=false}; x=b; continue
			x+=1
func _in_door(x:int,y:int)->bool:
	for r in doors: if r.rect.has_point(Vector2i(x,y)): return true
	return false
# ---- 변하는 칸
func _break_at(cx:int,cy:int,fxon:=true)->int:
	var st:=[Vector2i(cx,cy)]; var n:=0
	while st.size():
		var c:Vector2i=st.pop_back()
		if c.x<0 or c.y<0 or c.x>=w or c.y>=h or (g[c.y*w+c.x]&15)!=4: continue
		g[c.y*w+c.x]&=0xf0; n+=1
		if fxon and n%2==0: G.m.fx.burst(Vector2(c.x+.5,c.y+.5)*S,3,Color(.10,.11,.16),190,"rock")
		for q in [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1)]: st.append(c+q)
	return n
func smash(r:Rect2)->bool:
	"""닿은 곳에 부술 수 있는 벽이 있으면 부순다. 팔이 없으면 튕긴다."""
	for cy in range(int(r.position.y/S),int(r.end.y/S)+1):
		for cx in range(int(r.position.x/S),int(r.end.x/S)+1):
			if f(cx,cy)&BRK:
				if G.has("arm"): _break_at(cx,cy); G.s.taken["%s*%d,%d"%[id,cx,cy]]=1; refresh(); redraw(); G.m.shake(9); Snd.play("break"); G.m.stop(.06)
				else: G.m.fx.burst(r.get_center(),5,Color(1,.86,.6),160,"spark"); Snd.play("clank",.7); G.m.ui.hint_once("arm","금이 가 있다. 지금 힘으로는 부서지지 않는다.")
				return true
	return false
func door(r:Rect2i,shut:=true)->Dictionary: var q:={rect=r,shut=shut}; doors.append(q); refresh(); return q
func step(dt:float,pl)->void:
	for q in crumbs:
		var c=crumbs[q]
		if c.gone:
			c.t-=dt
			if c.t<=0 and not pl.box().intersects(Rect2(c.a*S,c.y*S,(c.b-c.a)*S,S)): c.gone=false; c.t=0.0; c.n.modulate.a=1.0; c.n.position.y=0; _crumb(c,true)
		elif c.t>0:
			c.t+=dt; c.n.position.x=sin(c.t*70)*1.5
			if c.t>.65: c.gone=true; c.t=2.6; _crumb(c,false); Snd.play("crack",.6); c.n.position.x=0; var tw:=create_tween().set_parallel(); tw.tween_property(c.n,"position:y",70.0,.35); tw.tween_property(c.n,"modulate:a",0.0,.35)
		elif pl.ground and absf(pl.position.y-c.y*S)<2 and pl.position.x+pl.hw>c.a*S and pl.position.x-pl.hw<c.b*S: c.t=.01; Snd.play("crack",.35)
func _crumb(c:Dictionary,on:bool)->void:
	for x in range(c.a,c.b): fl[c.y*w+x]=(ONEWAY|CRUMB) if on else 0
