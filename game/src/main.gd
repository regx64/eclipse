extends Node
## 주 화면: 배경, 방 갈아 끼우기, 카메라, 죽음과 저장
const Z:=1.2; const VW:=1280.0/Z; const VH:=720.0/Z
var bgl:CanvasLayer; var bg:ColorRect; var world:Node2D; var cam:Camera2D; var room:Room; var pl:Player; var fx:Fx; var ui:Ui; var story:Story; var stage:Stage; var fade:ColorRect; var post:ColorRect; var eun:Follower; var motes:Node2D
var busy:=false: set=_busy
var shk:=0.0; var focus=null; var cz:=1.0; var czt:=1.0; var mixv:=0.0; var slain:={}; var boss=null; var chase=null; var playing:=false; var trans:=false; var cpos:=Vector2.ZERO; var lookt:=0.0; var lead:=0.0; var leadt:=0.0; var runt:=0.0; var rund:=0; var crate:=14.0; var ext_ok:=false; var mt:=[]; var white:=0.0; var rest_t:=0.0; var stop_u:=0; var ftw:Tween
func _busy(v:bool)->void:
	busy=v
	if pl: pl.lock=v; pl.auto=0.0
func _ready()->void:
	G.m=self; process_mode=Node.PROCESS_MODE_ALWAYS
	bgl=CanvasLayer.new(); bgl.layer=-10; add_child(bgl); bg=ColorRect.new(); bg.set_anchors_preset(Control.PRESET_FULL_RECT); bg.mouse_filter=Control.MOUSE_FILTER_IGNORE; var m:=ShaderMaterial.new(); m.shader=preload("res://shaders/bg.gdshader"); m.set_shader_parameter("roots",G.tex("bg/roots.webp")); bg.material=m; bgl.add_child(bg)
	world=Node2D.new(); world.process_mode=Node.PROCESS_MODE_PAUSABLE; add_child(world); fx=Fx.new(); world.add_child(fx); cam=Camera2D.new(); cam.zoom=Vector2(Z,Z); cam.process_mode=Node.PROCESS_MODE_ALWAYS; add_child(cam); cam.make_current()
	var fl:=CanvasLayer.new(); fl.layer=5; add_child(fl); motes=Node2D.new(); fl.add_child(motes); motes.draw.connect(_draw_motes); var am:=CanvasItemMaterial.new(); am.blend_mode=CanvasItemMaterial.BLEND_MODE_ADD; motes.material=am
	for i in 34: mt.append([Vector2(randf()*1400,randf()*800),randf_range(.4,1.0),randf()*TAU])
	var pp:=CanvasLayer.new(); pp.layer=8; add_child(pp); post=ColorRect.new(); post.set_anchors_preset(Control.PRESET_FULL_RECT); post.mouse_filter=Control.MOUSE_FILTER_IGNORE; var pm:=ShaderMaterial.new(); pm.shader=preload("res://shaders/post.gdshader"); post.material=pm; pp.add_child(post)
	stage=Stage.new(); add_child(stage)
	var fd:=CanvasLayer.new(); fd.layer=20; add_child(fd); fade=ColorRect.new(); fade.set_anchors_preset(Control.PRESET_FULL_RECT); fade.mouse_filter=Control.MOUSE_FILTER_IGNORE; fade.color=Color(.008,.01,.018,1); fd.add_child(fade)
	ui=Ui.new(); add_child(ui); add_child(Pad.new()); G.booted=true; story=Story.new(); add_child(story)
	var t:=""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--test="): t=a.substr(7)
	if t!="" and ResourceLoader.exists("res://tests/test_%s.gd"%t): 
		var sc=load("res://tests/test_%s.gd"%t)
		if sc==null or not sc.can_instantiate(): get_tree().quit(2); return
		var n=sc.new(); n.name="Test"; add_child(n); return
	title()
func title()->void:
	playing=false; busy=true; Snd.ambient(""); clear_room(); stage.clear(); get_tree().paused=false; Engine.time_scale=1.0; Snd.music("title"); ui.open_title(); fade_to(0.0,1.6)
func fade_to(a:float,t:=.35,c:=Color(.008,.01,.018))->void:
	if ui and ui.skip: fade.color=Color(c.r,c.g,c.b,a); await get_tree().process_frame; return
	fade.color=Color(c.r,c.g,c.b,fade.color.a); if ftw: ftw.kill()      # 겹치면 나중 것이 이긴다
	var tw:=create_tween(); ftw=tw; tw.tween_property(fade,"color:a",a,t)
	while tw.is_running():
		if ui and ui.skip: tw.kill(); fade.color.a=a; break
		await get_tree().process_frame
func wait(t:float)->void: await get_tree().create_timer(t,true,false,false).timeout
# ---- 새로 하기와 이어 하기
func new_game(slot:int)->void:
	G.slot=slot; G.s=G.fresh(); slain={}; await fade_to(1.0,.8); ui.close(); await story.prologue(); _start()
func continue_game(slot:int)->void:
	if not G.load_slot(slot): return
	slain={}; Snd.play("ok"); await fade_to(1.0,.6); ui.close(); _start()
func _start()->void:
	playing=true; busy=false; G.s.hp=G.s.maxhp; await enter(G.s.room,null); await story.on_start()
func clear_room()->void:
	boss=null; chase=null; focus=null; czt=1.0; fx.clear(); ui.boss=null
	if room: room.queue_free(); room=null
	if pl: pl.queue_free(); pl=null
	if eun: eun.queue_free(); eun=null
func spawn_xy(id:String,e)->Vector2:
	"""들어온 문 앞의 설 자리. 아래에서 올라왔으면 통로의 맨 아래 발판 위에 세운다."""
	var r=G.rooms[id]
	if e==null:
		if G.s.room==id and G.s.x>0: return Vector2(G.s.x,G.s.y)
		for q in r.ents: if q.t=="save": return Vector2((q.x+1)*24.0,(q.y+1)*24.0)
		e=r.ex[0]
	var p:=Vector2((e.spawn[0]+1)*24.0,(e.spawn[1]+1)*24.0)
	if e.dir=="D":
		for y in range(int(r.h)-3,int(r.h)-24,-1):
			var xs:=[]
			for x in range(int(e.rect[0]),int(e.rect[0]+e.rect[2])): if room.f(x,y)&3 and not room.f(x,y-1)&1: xs.append(x)
			if xs.size()>=2: return Vector2((xs[0]+xs[-1]+1)*12.0,y*24.0)
	return p
func enter(id:String,e,at=null)->void:
	"""방을 갈아 끼운다. e = 새 방에서 내가 나온 문"""
	trans=true; var old:=""; if room: old=room.region
	if G.flag("began"): G.save()      # 창을 그냥 닫아도 주운 것은 남는다
	clear_room(); room=Room.new(); world.add_child(room); room.setup(id); pl=Player.new(); pl.room=room; world.add_child(pl); fx.clear()
	pl.position=at if at!=null else spawn_xy(id,e); pl.safe=pl.position; pl.lock=busy; pl.rig.turn(1)
	if e!=null:
		if e.dir=="D" and G.has("claw") and not room.f(int(pl.position.x/24),int((pl.position.y+6)/24))&3:
			# 발판이 없는 구멍으로 올라왔다: 벽에 매달린 채 시작한다
			pl.position=Vector2((e.rect[0]+e.rect[2])*24.0-pl.hw-.01,(room.h-6)*24.0); pl.cling=1
		if e.dir=="L": pl.face=1
		elif e.dir=="R": pl.face=-1
		elif e.dir=="U": pl.vel.y=60
	populate(); story.on_room(); _bg(); cpos=pl.position-Vector2(0,60); _cam(0.0,true); ext_ok=false
	if not G.s.seen.has(id) or G.s.seen[id].length()!=_bw()*_bh(): G.s.seen[id]="0".repeat(_bw()*_bh())
	_seen(); ui.enter_room(room.d,old); Snd.music(music_for()); Snd.ambient(room.region); trans=false; fade_to(0.0,.4)
	await get_tree().physics_frame
func music_for()->String:
	if boss and boss.on: return {lamplighter="b_lamp",foreman="b_foreman",ferryman="b_ferry",mother="b_mother",moon="b_moon",station="b_lamp",astron="b_mother",warden="b_ferry"}[boss.k]
	if G.flag("truth") and room.region!="moon": return "truth"
	if G.flag("rescued") and room.region!="moon": return "ascent"
	return room.region
func populate()->void:
	var d=room.d; var asc:bool=G.flag("rescued") and d.asc.size()>0
	for i in d.ents.size():
		var e=d.ents[i]
		match e.t:
			"foe": if not asc: _foe(e,"%s#%d"%[room.id,i])
			"boss":
				if G.flag("beat_"+e.k) or (e.k in Boss.MID and G.flag("rescued")): continue
				if e.k=="moon": boss=Final.new(); room.foes.add_child(boss); boss.setup(e,room)
				else: boss=Boss.new(); boss.setup(e,room); room.foes.add_child(boss)
			"chase": if not G.flag("rail") and not G.flag("rescued"): chase=Chase.new(); room.ents.add_child(chase); chase.setup(e,room)
			_: room.ents.add_child(Ent.make(e,room,i))
	if asc:
		for i in d.asc.size():
			var e=d.asc[i]
			if e.t=="foe": _foe(e,"%s*%d"%[room.id,i])
			else: room.ents.add_child(Roots.make(e,room))
	if G.s.lost.has("room") and G.s.lost.room==room.id: var q:=Ent.make({t="lost",x=0,y=0},room,-1); q.position=Vector2(G.s.lost.x,G.s.lost.y); room.ents.add_child(q)
	if G.flag("rescued") and not G.flag("moonbound"): eun=Follower.new(); eun.position=pl.position; world.add_child(eun); eun.setup(pl)
func _foe(e,key:String)->void:
	if slain.has(key) or not G.flag("crowbar"): return      # 빈손일 때는 적이 없다
	var f=Foe.new(); f.key=key; f.setup(e.k,room.px(e.x,e.y),room); room.foes.add_child(f)
func _bg()->void:
	var m:ShaderMaterial=bg.material; var a:String=room.region; var b:String=room.mix if room.mix!="" else a
	for l in ["sky","far","mid","arc","near"]: m.set_shader_parameter(l,G.tex("bg/%s_%s.webp"%[a,l])); m.set_shader_parameter(l+"2",G.tex("bg/%s_%s.webp"%[b,l]))
	m.set_shader_parameter("red",room.red); m.set_shader_parameter("dim",1.0); mixv=_mix_at(pl.position)
func _mix_at(p:Vector2)->float:
	if room.mix=="": return 0.0
	var s:=0.0
	for q in [Vector2(-500,0),Vector2(0,0),Vector2(500,0),Vector2(0,-300),Vector2(0,300)]: s+=room.sdfi.get_pixel(clampi(int((p.x+q.x)/6),0,room.sdfi.get_width()-1),clampi(int((p.y+q.y)/6),0,room.sdfi.get_height()-1)).b
	return s/5
# ---- 매 프레임
func _process(dt:float)->void:
	if room==null or pl==null: return
	if not get_tree().paused:
		G.s.time+=dt; _cam(dt); mixv=lerp(mixv,_mix_at(cpos),min(1.0,dt*1.4))
		var m:ShaderMaterial=bg.material; m.set_shader_parameter("mixv",mixv); m.set_shader_parameter("cam",(cam.position-Vector2(VW,VH)/2)*1.0)
		for q in mt: q[0]+=Vector2(sin(q[2]+Time.get_ticks_msec()*.0004)*8,-10*q[1])*dt; if q[0].y<-20: q[0].y=760; q[0].x=randf()*1400
	motes.queue_redraw()
func _draw_motes()->void:
	if room==null or stage.visible: return
	var c:=cam.get_screen_center_position(); var col:Color=G.TINT[room.region] if room.red<.8 else Color(1,.4,.36)
	for q in mt: var p:=Vector2(fposmod(q[0].x-c.x*q[1]*.9,1400)-60,fposmod(q[0].y-c.y*q[1]*.9,800)-40); var r:float=3.0+5.0*q[1]; motes.draw_texture_rect(Room.glow_tex(),Rect2(p-Vector2(r,r),Vector2(r,r)*2),false,Color(col.r,col.g,col.b,.34*q[1]*(.6+.4*sin(q[2]+Time.get_ticks_msec()*.001))))
func _cam(dt:float,snap:=false)->void:
	# 달리는 쪽 앞을 넉넉히 보여 준다
	var free:bool=focus==null and not (boss and boss.on) and not (chase and chase.on); var rd:=int(signf(pl.vel.x)) if absf(pl.vel.x)>200.0 else 0
	# 한쪽으로 0.35초 넘게 달려야 앞을 비춘다. 짧게 오가거나 돌아서기만 해서는 화면이 쏠리지 않는다
	if rd!=0:
		runt=runt+dt if rd==rund else 0.0; rund=rd
	else: runt=maxf(0.0,runt-dt)
	if snap: leadt=pl.face*60.0; lead=leadt; runt=0.0; rund=0
	elif runt>.35: leadt=rund*115.0
	lead=lerp(lead,leadt,1-exp(-dt*2.8))
	var tgt:Vector2=(pl.position if snap else pl.vis())-Vector2(-lead,64); crate=move_toward(crate,14.0,dt*12) if free else 4.0
	if free and not pl.ground and pl.vel.y>500: tgt.y+=min((pl.vel.y-500)*.28,80)
	if pl.free_() and pl.ground and absf(pl.vel.x)<10:
		var ay:=Input.get_axis("up","down"); lookt=lookt+dt if absf(ay)>.5 else 0.0
		if lookt>.45: tgt.y+=ay*170
	else: lookt=0.0
	if focus!=null: tgt=focus if focus is Vector2 else focus.position-Vector2(0,60)
	if boss and boss.on: tgt.x=lerp(tgt.x,(boss.position.x+pl.position.x)*.5,.55); tgt.y=min(tgt.y,boss.F-190) if boss.k!="moon" else boss.F-245.0
	if chase and chase.on: tgt.x=pl.position.x-120
	cz=lerp(cz,czt,min(1.0,dt*3)) if not snap else czt; var hv:=Vector2(VW,VH)/2/cz
	if snap: cpos=tgt
	else: cpos.x=lerp(cpos.x,tgt.x,1-exp(-dt*(crate if free else 5.5))); cpos.y=lerp(cpos.y,tgt.y,1-exp(-dt*(minf(crate,7.0 if pl.ground or pl.vel.y>0 else 4.5) if absf(tgt.y-cpos.y)<170 else 10.0)))
	cpos.x=clamp(cpos.x,min(hv.x,room.w*12.0),max(room.w*24-hv.x,room.w*12.0)); cpos.y=clamp(cpos.y,min(hv.y,room.h*12.0),max(room.h*24-hv.y,room.h*12.0))
	shk=max(0.0,shk-dt*26); cam.zoom=Vector2(Z,Z)*cz; cam.position=cpos+Vector2(randf_range(-shk,shk),randf_range(-shk,shk))*.7*float(G.opt.shake); cam.force_update_scroll()
func _physics_process(dt:float)->void:
	if room==null or pl==null or get_tree().paused: return
	room.step(dt,pl); if Engine.get_physics_frames()%12==0: _seen()
	if not trans and not pl.dead and not (boss and boss.on) and not (chase and chase.on): _exits()
func _exits()->void:
	var b:=pl.box(); var hit=null
	for i in room.d.ex.size():
		var e=room.d.ex[i]; var r:=Rect2(e.rect[0]*24.0,e.rect[1]*24.0,e.rect[2]*24.0,e.rect[3]*24.0)
		var on:bool=false
		match e.dir:
			"L": on=pl.position.x<r.end.x-6 and pl.position.y>r.position.y-30 and pl.position.y<r.end.y+30
			"R": on=pl.position.x>r.position.x+6 and pl.position.y>r.position.y-30 and pl.position.y<r.end.y+30
			"U": on=b.position.y<r.position.y+26 and pl.position.x>r.position.x-20 and pl.position.x<r.end.x+20
			"D": on=pl.position.y>r.position.y+20 and pl.position.x>r.position.x-20 and pl.position.x<r.end.x+20
		if on: hit=i
		if e.dir=="D" and pl.ground and not busy and pl.position.x>r.position.x and pl.position.x<r.end.x and pl.at(0,4)&3==2 and not G.flag("h_drop"): G.set_flag("h_drop"); ui.hint("아래로 가는 길이다.   아래로 밀며 뛰면 내려간다." if G.touch else "아래로 가는 길이다.   {down}를 누른 채 뛰기({jump})를 누르면 내려간다.",8.0)
	if hit==null: ext_ok=true; return
	if not ext_ok or busy: return
	var e=room.d.ex[hit]; var msg=story.blocked(e)
	if msg!="": ui.hint_once("gate_"+e.gate,msg); pl.vel=Vector2.ZERO; if e.dir=="R": pl.position.x-=8
	if msg!="": return
	travel(hit)
func pair(id:String,i:int):
	"""이 문과 짝이 되는 저쪽 방의 문. 같은 두 방을 잇는 문이 여럿이면 차례로 맞춘다."""
	var e=G.rooms[id].ex[i]; var n:=0
	for j in i: if G.rooms[id].ex[j].to==e.to: n+=1
	for q in G.rooms[e.to].ex:
		if q.to==id:
			if n==0: return q
			n-=1
	return null
func travel(i:int)->void:
	trans=true; var e=room.d.ex[i]; var q=pair(room.id,i); var v:=pl.vel; pl.lock=true; pl.auto=1.0 if e.dir=="R" else -1.0 if e.dir=="L" else 0.0; await fade_to(1.0,.18); await enter(e.to,q)
	if q!=null and q.dir=="D" and pl.cling==0: pl.vel.y=-300
	if q!=null and e.dir in["L","R"]: pl.vel.x=v.x      # 달리던 빠르기 그대로 들어선다
func blink(f:Callable)->void:
	busy=true; await fade_to(1.0,.16); f.call()
	if pl: _cam(0.0,true)
	await fade_to(0.0,.22); busy=false
func shake(n:float)->void: shk=min(16.0,shk+n)
func stop(t:float)->void:
	if DisplayServer.get_name()=="headless": return
	var u:=Time.get_ticks_msec()+int(t*1000); if u<=stop_u: return
	stop_u=u; Engine.time_scale=.04; await get_tree().create_timer(t,true,false,true).timeout
	if stop_u==u: Engine.time_scale=1.0      # 겹치면 더 긴 쪽이 끝날 때 풀린다
# ---- 지도: 지나간 자리만 밝힌다
func _bw()->int: return int(ceil(room.w/10.0))
func _bh()->int: return int(ceil(room.h/8.0))
func _seen()->void:
	var s:String=G.s.seen[room.id]; var x:=int(pl.position.x/240); var y:=int((pl.position.y-30)/192); var bw:=_bw(); var bh:=_bh(); var ch:=false
	for dy in range(-1,2):
		for dx in range(-1,2):
			var i:=(y+dy)*bw+x+dx
			if x+dx>=0 and x+dx<bw and y+dy>=0 and y+dy<bh and s[i]=="0": s[i]="1"; ch=true
	if ch: G.s.seen[room.id]=s; ui.map_dirty[room.id]=1
# ---- 저장과 죽음
func rest(e:Ent)->void:
	G.s.room=room.id; G.s.x=e.position.x; G.s.y=e.position.y; pl.heal(99); pl.bar_t=0.0; slain={}; Snd.play("save"); e.spr.texture=G.tex("props/save_lamp.webp"); create_tween().tween_property(e.gl,"modulate:a",.5,.6); fx.ring(e.position-Vector2(0,100),130,Color(1,.8,.5),.7); fx.burst(e.position-Vector2(0,100),22,Color(1,.8,.5),130,"motes",1.4,30); G.save(); ui.toast("여기까지 기록했다"); if not G.s.charms.is_empty() and not G.flag("h_charm"): G.set_flag("h_charm"); ui.hint("등불 곁에서 {pause}를 누르고 부적을 고르면 갈아 낄 수 있다.",8.0)
	for f in room.foes.get_children(): if f is Foe and f.dead: f.queue_free()
func on_death()->void:
	busy=true; G.s.deaths+=1
	if G.s.coins>0: var keep:int=int(G.s.coins)/2 if G.on("purse") else 0; G.s.lost={room=room.id,x=pl.safe.x,y=pl.safe.y,coins=G.s.coins-keep}; G.s.coins=keep
	G.s.em=0; G.save(); Snd.music("",1.2); var me=pl; await wait(1.5); await fade_to(1.0,.8); await wait(.4)
	if not playing or pl!=me: return      # 그 사이 첫 화면으로 나갔다
	slain={}; G.s.hp=G.s.maxhp; busy=false; await enter(G.s.room,null)
	if G.s.lost.has("coins") and G.s.lost.coins>0: ui.hint("동전 %d개를 떨어뜨렸다. 지도에 푸른빛으로 표시된 자리에서 되찾는다."%int(G.s.lost.coins),7.0)
	pl.pose="kneel"; pl.pk=1.0; pl.lock=true; await wait(.9); if pl: pl.pose=""; pl.lock=busy
## 저장 등불로 돌아가기(막혔을 때), 기차 타기
func warp(id:String,at)->void: busy=true; await fade_to(1.0,.5); busy=false; await enter(id,null,at)
func pause(on:bool)->void: get_tree().paused=on
func fade_to_white(t:float)->void: fade.color=Color(1,1,1,0); await fade_to(1.0,t,Color(1,.985,.95))
