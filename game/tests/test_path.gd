extends Node
## 1.1판 이동 구간: 가시길을 능력 없이 내려찍어 건너고, 움직이는 발판을 갈아타고, 지도에 표시를 찍는다. 실제 입력으로 움직인다. --out=폴더 면 장면도 남긴다
var m; var pl; var bad:=0; var out:=""; var shot:={}
func ok(n:String,g:bool,v="")->void: print("%s  %s  %s"%["통과" if g else "실패",n,v]); bad+=int(not g)
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func snap(n:String)->void:
	if out=="" or shot.has(n): return
	shot[n]=1; m.ui.area=null; m.ui.hint_=null; RenderingServer.render_loop_enabled=true; for i in 5: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/p_%s.png"%[out,n]); RenderingServer.render_loop_enabled=false
func key(a:String,on:bool)->void:
	if on and not Input.is_action_pressed(a): Input.action_press(a)
	elif not on and Input.is_action_pressed(a): Input.action_release(a)
func press(k:String)->void:
	for d in [true,false]:
		var e:=InputEventAction.new(); e.action=k; e.pressed=d; Input.parse_input_event(e); for i in 3: await get_tree().process_frame
func tap(p:Vector2)->void:
	for d in [true,false]:
		var e:=InputEventMouseButton.new(); e.position=p; e.global_position=p; e.button_index=MOUSE_BUTTON_LEFT; e.pressed=d; Input.parse_input_event(e); for i in 3: await get_tree().process_frame
func off()->void: for a in ["left","right","up","down","jump","swing"]: key(a,false)
func secret(k:String):
	for e in m.room.ents.get_children(): if e is Ent and e.t=="secret" and str(e.e.get("gate",""))==k: return e
	return null
func pit(e)->Array:   # 가시 구덩이의 두 끝(칸)과 발 높이
	var y:int=e.e.y; var x:int=e.e.x; var d:=0
	for s in [-1,1]:
		var n:=0
		while n<8 and m.room.f(x+s*n,y+1)&1: n+=1
		if n<8: d=s; x+=s*n; break
	var a:=x
	while not m.room.f(x,y+1)&1: x+=d
	return [x-d,a,-d,y]   # 들머리 쪽 끝, 보물 쪽 끝, 나아갈 쪽
func start(id:String,k:String)->Array:
	G.s=G.fresh(); G.s.hp=5; for q in ["began","crowbar","s4","fell","h_heal"]: G.set_flag(q)
	m.busy=false; G.s.room=id; await m.enter(id,null,Vector2(400,400)); pl=m.pl
	for f in m.room.foes.get_children(): f.queue_free()
	var e=secret(k); var p:=pit(e); pl.position=Vector2((p[0]-p[2]*2.5+.5)*24,(p[3]+1)*24); pl.vel=Vector2.ZERO; pl.safe=pl.position; await fr(6); return [e,p]
func pogo(id:String)->bool:
	var q=await start(id,"pogo"); var e=q[0]; var p:Array=q[1]; var dir:String="right" if p[2]>0 else "left"; var hits:=0; var n:=0; var pv:=0.0; var low:=5
	key(dir,true); await fr(4); key("jump",true); await fr(16); key("jump",false); key("down",true)
	while n<900 and is_instance_valid(e) and (e.position.x-pl.position.x)*p[2]>30:
		n+=1; low=mini(low,G.s.hp); var over:bool=(pl.position.x/24-p[1])*p[2]<0; var dy:float=(p[3]+4)*24-pl.position.y
		key("swing",over and pl.vel.y>0 and dy<62 and pl.act=="")
		if pl.vel.y<-400 and pv>=0:
			hits+=1
			if hits==2: await snap("pogo_"+id)
		pv=pl.vel.y; await fr(1)
	off(); var g:bool=low==5 and n<900; ok("가시길 "+id,g,"튄 횟수 %d, 체력 %d, %.1f초, 너비 %d칸"%[hits,low,n/60.0,absi(p[1]-p[0])+1]); return g
func lift(id:String)->bool:
	var q=await start(id,"lift"); var e=q[0]; var p:Array=q[1]; var dir:String="right" if p[2]>0 else "left"; var mv:Array=m.room.movers.filter(func(z): return z.a.y==z.b.y and absf(z.a.y-(p[3]+1)*24)<2); mv.sort_custom(func(a,b): return a.a.x*p[2]<b.a.x*p[2]); var n:=0; var rode:=0
	for i in 2:
		var z=mv[i]; var near:Vector2=z.a if z.a.x*p[2]<z.b.x*p[2] else z.b
		while n<900 and (z.p.distance_to(near)>6 if i==0 else absf(z.p.x-pl.position.x)>150): await fr(1); n+=1
		if i==1: await snap("lift_"+id)
		key(dir,true); key("jump",true); await fr(9); key("jump",false); var c:=0
		while c<90 and not (pl.ground and pl.ride==z): await fr(1); c+=1; key(dir,(z.p.x-pl.position.x)*p[2]>10)
		off(); rode+=int(pl.ride==z); await fr(20)
		if i==0: var x0:float=pl.position.x; await fr(60); ok("발판이 몸을 싣고 간다 "+id,pl.ride==z and absf(pl.position.x-x0)>40 and absf(pl.position.x-z.p.x)<60,absf(pl.position.x-x0))
	while n<1800 and absf(pl.position.x/24-p[1])>5.5: await fr(1); n+=1
	key(dir,true); key("jump",true); await fr(14); key("jump",false)
	while n<2400 and is_instance_valid(e) and (e.position.x-pl.position.x)*p[2]>30: await fr(1); n+=1
	off(); var g:bool=rode==2 and G.s.hp==5 and n<2400; ok("발판 길 "+id,g,"탄 발판 %d, 체력 %d"%[rode,G.s.hp]); return g
func _ready()->void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--out="): out=a.substr(6)
	get_window().size=Vector2i(1280,720); m=G.m; m.ui.skip_test=true; m.playing=true; G.s=G.fresh(); RenderingServer.render_loop_enabled=out==""; await m.enter("V08",null); pl=m.pl
	for id in G.rooms: for e in G.rooms[id].ents: if e.t=="secret" and str(e.get("gate",""))=="pogo": await pogo(id)
	for id in G.rooms: for e in G.rooms[id].ents: if e.t=="secret" and str(e.get("gate",""))=="lift": await lift(id)
	# 오르내리는 발판
	var up:=0; var tot:=0
	for id in G.rooms: for e in G.rooms[id].ents:
		if e.t!="mover" or e.x!=e.x2: continue
		tot+=1; m.busy=false; G.s.room=id; G.s.hp=5; await m.enter(id,null,Vector2((e.x+1)*24,(e.y+1)*24-2)); pl=m.pl
		for f in m.room.foes.get_children(): f.queue_free()
		var top:float=(e.y2+1)*24; var n:=0; await fr(3)
		while pl.position.y>top+1 and n<900:
			await fr(1); n+=1
			if tot==2 and n==150: await snap("up_"+id)
		var a:bool=pl.ground and absf(pl.position.y-top)<3; key("down",true); await fr(2); key("jump",true); await fr(3); off(); await fr(12); up+=int(a and pl.position.y>top+20); if not a: print("  못 오름 ",id," ",[pl.position,top])
	ok("오르내리는 발판",up==tot and tot>10,[up,tot])
	# 지도 표시
	RenderingServer.render_loop_enabled=true; await m.enter("V08",null); await fr(30); m.busy=false; m.pause(true); m.ui.map_(); for i in 30: await get_tree().process_frame
	await press("heal"); var c0:int=G.s.pins.size(); await tap(Vector2(300,300)); await tap(Vector2(900,420)); await tap(Vector2(900,420)); await tap(Vector2(500,460)); await tap(Vector2(500,460)); await tap(Vector2(500,460)); var c1:=[G.s.pins.size(),G.s.pins.map(func(q): return int(q[2]))]; await tap(Vector2(500,460)); await tap(Vector2(500,20)); var c2:int=G.s.pins.size()
	if out!="": await tap(Vector2(500,460)); await tap(Vector2(500,460)); await tap(Vector2(500,460)); m.ui.mapv.k=1.0; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out+"/p_map.png")
	ok("지도 표시: 찍고, 바꾸고, 지운다",c0==1 and c1==[4,[0,0,1,2]] and c2==3 and m.ui.mapv!=null,[c0,c1,c2]); await press("map"); await fr(3); ok("지도가 닫힌다",m.ui.mapv==null and not get_tree().paused)
	G.slot=2; var had:bool=FileAccess.file_exists(G.path(2)); if not had: var k:int=G.s.pins.size(); G.save(); G.s=G.fresh(); G.load_slot(2); ok("표시가 저장된다",G.s.pins.size()==k); G.erase(2)
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
