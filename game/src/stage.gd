class_name Stage extends CanvasLayer
## 연극 무대처럼 꾸민 장면(1, 2, 16, 17, 18). 방, 창문, 소품, 배우를 놓고 지문대로 움직인다.
const FY:=590.0; const UPY:=66.0
var root:Node2D; var win:Win; var acts:={}; var tint:ColorRect; var lights:=[]; var pan:=0.0
class Act extends Node2D:
	var rig:Rig; var pose:=""; var pk:=0.0; var goal:=0.0; var sp:=0.0
	func setup(n:String,x:float,f:int,sz:float)->void: rig=Rig.make(n,sz); add_child(rig); rig.turn(f); position=Vector2(x,FY); goal=x
	func _process(dt:float)->void:
		var d:=goal-position.x
		if absf(d)>3 and sp>0: position.x+=sign(d)*sp*dt; rig.turn(signi(int(d))); rig.walk(dt,clamp(sp/190,0,1.2))
		else: pk=min(1.0,pk+dt*1.5); rig.walk(dt,0,false,0,pose,pk)
	func act(p:String)->void: pose=p; pk=0.0
	func go(x:float,v:=130.0)->void: goal=x; sp=v
class Win extends Node2D:
	var sz:=Vector2(230,250); var open:=0.0; var cloud:=1.0; var red:=0.0; var moon:=1.0; var day:=0.0; var fire:=0.0; var glowm:=1.0; var t:=0.0; var town:=false
	func _process(dt:float)->void: t+=dt; queue_redraw()
	func _draw()->void:
		var R:=Rect2(-sz/2,sz); var sk:=Color(.07,.09,.19).lerp(Color(.20,.05,.08),red).lerp(Color(.55,.68,.86),day); draw_rect(R,sk)
		for i in 8: var y:=R.position.y+R.size.y*i/8.0; draw_rect(Rect2(R.position.x,y,sz.x,sz.y/8+1),Color(1,1,1,.012*i*(1+day*3)))
		if day<.5: for i in 34: var q:=Vector2(G.hash2(i,3)%int(sz.x),G.hash2(i,8)%int(sz.y))+R.position; draw_circle(q,.8+(i%3)*.5,Color(1,1,1,(.35+.3*sin(t*1.5+i))*(1-cloud)*(1-day*2)))
		var c:=Vector2(sz.x*.10,-sz.y*.16); var r:=sz.x*.19
		if moon>0: var mc:=Color(.96,.94,.86).lerp(Color(.95,.27,.22),red); mc.a=moon*glowm; draw_texture_rect(Room.glow_tex(),Rect2(c-Vector2.ONE*r*2.6,Vector2.ONE*r*5.2),false,Color(mc.r,mc.g,mc.b,.42*moon*glowm)); draw_circle(c,r,mc,true,-1,true); for q in [[-.3,-.2,.24],[.28,.18,.30],[.05,-.45,.14],[-.35,.40,.16]]: draw_circle(c+Vector2(q[0],q[1])*r,q[2]*r,Color(mc.r*.82,mc.g*.80,mc.b*.82,mc.a*.6),true,-1,true)
		if town: for i in 11: var q:=Vector2(R.position.x+14+(G.hash2(i,21)%int(sz.x-28)),R.end.y-14-(G.hash2(i,5)%36)); var a:float=clamp(fire*11-i,0,1); draw_circle(q,2.2,Color(.03,.03,.05)); draw_texture_rect(Room.glow_tex(),Rect2(q-Vector2(15,15),Vector2(30,30)),false,Color(1,.72,.36,.9*a))
		for i in 9: var x:=fposmod(i*sz.x*.27+t*5.0,sz.x*1.6)-sz.x*.8+(1-cloud)*sz.x*1.5*(1 if i%2 else -1); var y:=-sz.y*.42+(i*37%int(sz.y*.62)); var a=.95*clamp(cloud*1.3,0,1); var cc:=Color(.10,.115,.18,a).lerp(Color(.24,.09,.11,a),red*.7).lerp(Color(.80,.85,.92,a),day); for j in 5: var p:=Vector2(x+(j-2)*sz.x*.13,y+sin(i+j)*7); var rr:=sz.x*(.15+.04*sin(j*2.0+i)); if absf(p.x)<sz.x/2-rr*.2: draw_circle(Vector2(clamp(p.x,-sz.x/2+rr*.9,sz.x/2-rr*.9),clamp(p.y,-sz.y/2+rr*.9,sz.y/2)),rr,cc)
		# 덧문 두 짝
		var w:=sz.x/2*(1.0-open*.82); var wc:=Color(.055,.062,.095)
		for s in [-1,1]:
			var q:=Rect2(-sz.x/2 if s<0 else sz.x/2-w,-sz.y/2,w,sz.y); draw_rect(q,wc); draw_rect(q,Color(.34,.38,.50),false,2.0); for i in range(1,5): draw_line(Vector2(q.position.x+5,q.position.y+sz.y*i/5),Vector2(q.end.x-5,q.position.y+sz.y*i/5),Color(.20,.23,.32),1.4,true)
			if open<.05 and moon*glowm>0 and cloud<.8: draw_line(Vector2(0,-sz.y/2+3),Vector2(0,sz.y/2-3),Color(.96,.94,.86).lerp(Color(1,.25,.2),red),2.2)
		draw_rect(R.grow(9),Color(.03,.034,.052),false,18); draw_rect(R.grow(18),Color(.42,.46,.58),false,1.8); draw_line(Vector2(-sz.x/2-30,sz.y/2+20),Vector2(sz.x/2+30,sz.y/2+20),Color(.42,.46,.58),3)
func _ready()->void: layer=10; visible=false; root=Node2D.new(); root.position.y=-UPY; add_child(root)
func clear()->void:
	for c in root.get_children(): root.remove_child(c); c.queue_free()
	acts={}; win=null; tint=null; lights=[]; visible=false
func rect(r:Rect2,c:Color)->ColorRect: var q:=ColorRect.new(); q.position=r.position; q.size=r.size; q.color=c; q.mouse_filter=Control.MOUSE_FILTER_IGNORE; root.add_child(q); return q
func prop(n:String,x:float,y:float,s:=1.6,fl:=false)->Sprite2D:
	var t:=G.tex("props/%s.webp"%n); var q:=Sprite2D.new(); q.texture=t; q.scale=Vector2(-s if fl else s,s)/1.6; var h:=t.get_height()/1.6*s; var a:String=G.props[n].anchor; q.position=Vector2(x,y-h/2+26*s if a=="floor" else y+h/2-26*s if a=="ceil" else y); root.add_child(q); return q
func lamp(x:float,y:float,r:float,a:=.45,c:=Color(1,.76,.45))->Sprite2D: var q=Room.glow(root,Vector2(x,y),r,c,a); lights.append(q); return q
func actor(n:String,x:float,f:=1,s:=1.85)->Act: var a:=Act.new(); a.setup(n,x,f,s); root.add_child(a); acts[n]=a; return a
func set_(region:String,wall:Color,wx:float,wy:float,ws:Vector2)->void:
	"""안쪽 벽, 창문, 바닥"""
	clear(); visible=true; rect(Rect2(0,0,1280,800),wall)
	for i in 9: rect(Rect2(i*160-4,0,3,FY),Color(0,0,0,.22)); rect(Rect2(i*160,0,1.5,FY),Color(1,1,1,.035))
	for i in 12: rect(Rect2(0,UPY+i*30,1280,30),Color(0,0,.01,.42*(1.0-i/12.0)))
	win=Win.new(); win.position=Vector2(wx,wy); win.sz=ws; root.add_child(win); rect(Rect2(0,FY,1280,220),Color(.02,.024,.038)); var o:=Ops.new(); root.add_child(o); var P=G.tiles.parts.floor3; for i in 13: var r=P[i%P.size()]; o.add(G.tex("tiles/%s.webp"%region),Rect2(i*108-20,FY-24,108,72),Rect2(r[0]*1.5,r[1]*1.5,r[2]*1.5,r[3]*1.5))
func over()->void:
	tint=rect(Rect2(0,0,1280,800),Color(.5,.02,.03,0)); var v:=ColorRect.new(); v.size=Vector2(1280,720); v.position.y=UPY; v.mouse_filter=Control.MOUSE_FILTER_IGNORE; var m:=ShaderMaterial.new(); m.shader=preload("res://shaders/post.gdshader"); m.set_shader_parameter("vig",.86); v.material=m; root.add_child(v)
func tw(o:Object,p:String,v,t:float)->Tween: var q:=create_tween(); q.tween_property(o,p,v,t); return q
func rope(x:float,y:float)->void: prop("bigbell",x,40,1.35); var l:=Line2D.new(); l.points=PackedVector2Array([Vector2(x,250),Vector2(x+3,330),Vector2(x,y)]); l.width=4; l.default_color=Color(.42,.38,.34); root.add_child(l)
func shaft(c:Color,a:float)->Polygon2D:
	"""창으로 들어와 바닥에 눕는 빛"""
	var q:=Polygon2D.new(); var w:=win.sz.x/2; var x:=win.position.x; q.polygon=PackedVector2Array([Vector2(x-w,win.position.y+win.sz.y/2),Vector2(x+w,win.position.y+win.sz.y/2),Vector2(x+w*2.5,FY+40),Vector2(x-w*.6,FY+40)]); q.modulate=Color(c.r,c.g,c.b,a); var m:=CanvasItemMaterial.new(); m.blend_mode=CanvasItemMaterial.BLEND_MODE_ADD; q.material=m; root.add_child(q); return q
# ---- 1. 사건의 밤
func scene1(s:Story)->void:
	await G.m.ui.card("6년 전","천문대. 사흘째 구름이 하늘을 덮고 있다")
	set_("observatory",Color(.085,.085,.145),860,270,Vector2(250,270)); win.open=1.0; win.cloud=1.0; win.town=true; win.moon=.0; prop("bookshelf",130,FY,1.6); prop("starchart",330,250,1.5); prop("desk",430,FY,1.5); rope(1090,470); lamp(480,470,230)
	var f:=actor("father",560,1); f.rig.dress(0,true,false); var j:=actor("jinho",780,-1); over(); await G.m.fade_to(0.0,1.4); await s.w(.9)
	var bell:=func(): j.rig.turn(1); j.go(1050,90); await s.w(2.6); j.act("reach"); await s.w(.8); s.snd("bell",1.0); G.m.stage.tw(win,"fire",1.0,4.5); await s.w(1.8); s.snd("bell",.8); await s.w(3.4)
	await s.play("1",0,{4:func(): f.act("give"); s.snd("page",.5); await s.w(.9); f.act(""); j.rig.turn(1); await s.w(1.7); j.act("reach"); await s.w(.5),6:bell},0,7)
	await G.m.fade_to(1.0,.9); await G.m.ui.card("같은 밤","성현의 집")
	set_("lantern",Color(.10,.085,.10),700,280,Vector2(230,240)); win.open=1.0; win.cloud=.55; win.red=0.0; prop("bed",1010,FY,1.5); prop("desk",260,FY,1.3); lamp(300,480,240); var sh:=shaft(Color(.8,.82,.9),.05); var k:=actor("eunha_kid",690,1,1.75); k.rig.turn(-1); f=actor("father",380,1); f.rig.dress(0,true,false); over(); await G.m.fade_to(0.0,1.0); tw(win,"cloud",0.0,6.0); tw(sh,"modulate:a",.16,6.0); await s.w(.8)
	await s.play("1",0,{12:func(): k.act("reach"); s.snd("door",.4,1.3); tw(win,"open",0.0,1.0); tw(sh,"modulate:a",.03,1.0); await s.w(1.6); k.act(""); tw(win,"red",1.0,4.0); tw(sh,"modulate",Color(1,.12,.10,.10),4.0); tw(tint,"color:a",.20,5.0); s.snd("cry",.25,.4); await s.w(5.0)},8)
	await G.m.fade_to(1.0,1.6); await s.w(.8)
# ---- 2. 열하루 전
func scene2(s:Story)->void:
	await G.m.ui.card("6년 뒤","고향 마을. 다음 일식까지 열하루")
	Snd.music("village",3.0); set_("lantern",Color(.10,.085,.10),900,270,Vector2(230,240)); win.open=0.0; win.red=1.0; win.cloud=.3; prop("bed",1110,FY,1.5); prop("bookshelf",120,FY,1.5); prop("desk",520,FY,1.5); lamp(570,470,260,.55); var e:=actor("eunha",630,-1); var f:=actor("father",380,1); f.rig.dress(0,true,false); over(); await G.m.fade_to(0.0,1.4); await s.w(.8)
	var tap:=func():
		e.act("give")
		for i in 3: s.snd("type",.7,.8); await s.w(.22)
		await s.w(.5); e.act("")
	await s.play("2",0,{6:tap},0,11)
	await s.w(.4); f.go(120,110); await s.w(1.4); await G.m.fade_to(1.0,1.2); Snd.music("",1.0); await s.w(1.3); s.snd("crash",.9,.8); G.m.shake(8); await s.w(.5); s.snd("break"); await s.w(.8)
	set_("lantern",Color(.075,.055,.075),900,270,Vector2(230,240)); win.open=1.0; win.red=1.0; win.cloud=0.0; prop("bed",1110,FY,1.5); prop("bookshelf",120,FY,1.5); prop("desk",520,FY,1.5); shaft(Color(1,.10,.09),.34); f=actor("father",-60,1); f.rig.dress(0,true,false); over(); tint.color.a=.14; fade_quick(); f.go(700,330); await s.w(2.6); f.act("reach"); await s.w(1.8); f.act("kneel"); await s.w(2.4); await G.m.fade_to(1.0,1.0); await G.m.ui.card("은하가 잡혀갔다","일식 전에 찾아 데려와야 한다",3.4)
func fade_quick()->void: G.m.fade_to(0.0,.12)
# ---- 16. 관측실
func scene16(s:Story)->void:
	set_("observatory",Color(.075,.07,.125),900,270,Vector2(270,290)); win.open=0.0; win.red=1.0; win.cloud=0.0; win.moon=1.0; win.glowm=.35; prop("bookshelf",110,FY,1.6); prop("starchart",300,240,1.5); prop("telescope",1140,FY,1.35); prop("desk",520,FY,1.6); var lp:=lamp(575,460,260,.55); var paper:=prop("note",470,FY-124,1.2); var f:=actor("father",150,1); f.rig.dress(int(G.s.ab),false,false); var e:=actor("eunha",60,1); over(); await G.m.fade_to(0.0,1.4); f.go(420,120); e.go(640,150); await s.w(3.4); e.rig.turn(-1)
	await s.play("16",0,{3:func(): f.act("reach"); s.snd("page"); await s.w(1.2),7:func(): f.act("give"); await s.w(1.0); f.act("bow"); await s.w(1.8),13:func(): await s.w(3.4),27:func(): f.act(""); e.act("bow"); await s.w(1.8); f.act("reach"); await s.w(1.7); f.act("bow"); await s.w(2.0); f.act(""),
		31:func(): e.act(""); await s.w(.6); f.go(300,90); e.go(600,90); await s.w(1.4); f.rig.turn(1); e.rig.turn(-1); e.act("give"); await G.m.fade_to(.92,1.2); s.snd("page",.5); await s.w(.8); s.snd("page",.5,1.1); tw(lp,"modulate:a",.34,.1); await s.w(.8); await G.m.fade_to(0.0,1.2),
		36:func(): e.act(""); e.go(830,120); f.go(700,110); await s.w(2.4); e.rig.turn(1); f.rig.turn(1); e.act("reach"); f.act("reach"); s.snd("door",.6); tw(win,"open",1.0,1.6); await s.w(1.8); e.act(""); f.act(""); tw(win,"glowm",.12,4.0); await s.w(2.6)},3)
	if paper: pass
	await s.w(1.6)
# ---- 17. 일식 아침
func scene17(s:Story)->void:
	set_("observatory",Color(.12,.12,.17),820,260,Vector2(230,240)); win.open=.0; win.moon=0; win.cloud=.0; win.day=1.0; prop("starchart",130,230,1.4); var en:=prop("moonengine",420,FY,1.35); var egl:=lamp(420,FY-300,170,.35,Color(1,.4,.35)); var f:=actor("father",560,1); f.rig.dress(int(G.s.ab),false,true); var e:=actor("eunha",800,-1); prop("ritetable",1040,FY,1.5); prop("candles",1180,FY,1.3); lamp(1050,470,200); over(); await G.m.fade_to(0.0,1.4); await s.w(.8)
	await s.play("17",0,{3:func(): f.act("reach"); await s.w(1.5),7:func(): f.act(""); f.go(420,110); await s.w(1.9); e.rig.turn(-1); s.snd("clank"); s.snd("dial",.8,.6); G.m.shake(7); tw(win,"open",1.0,1.5); tw(f,"position:y",-300.0,2.6).set_parallel(); tw(en,"position:y",en.position.y-900,2.6); tw(egl,"position:y",egl.position.y-900,2.6); await s.w(2.8)})
# ---- 18. 몇 년 뒤
func scene18(s:Story)->void:
	await G.m.ui.card("몇 년 뒤","천문대")
	set_("observatory",Color(.085,.085,.145),820,270,Vector2(270,290)); win.open=1.0; win.cloud=1.0; win.moon=0; win.town=true; prop("bookshelf",110,FY,1.6); prop("starchart",300,240,1.5); prop("desk",500,FY,1.6); rope(1100,470); var lp:=lamp(555,460,240); var i_:=actor("isu_adult",1040,-1); var e:=actor("eunha_adult",660,1); over(); await G.m.fade_to(0.0,2.6); await s.w(1.0)
	await s.play("18",0,{4:func(): e.go(730,80); i_.go(930,80); await s.w(1.6); e.rig.turn(1); i_.rig.turn(-1); tw(win,"cloud",0.0,7.0); await s.w(8.0),
		6:func(): i_.act("bow"); await s.w(.6); i_.act(""); i_.go(1360,150); await s.w(1.2); e.go(590,90); await s.w(1.8); e.rig.turn(-1); e.act("give"); s.snd("page"); await s.w(1.0)})
	var d:Array=await G.m.ui.ask_date(); G.s.flags["date"]="%d.%d"%d; G.save(); await s.w(.9); e.act(""); s.snd("bell",.9); await s.w(1.0); e.go(730,80); tw(win,"fire",1.0,5.0); await s.w(2.6); e.rig.turn(1); s.snd("bell",.75); await s.w(3.2); s.snd("bell",.6); if lp: tw(lp,"modulate:a",.2,3.0)
	await s.w(3.5)
