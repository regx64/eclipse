class_name Ent extends Node2D
## 방에 놓인 것들: 저장 등불, 역, 사람, 상점, 글, 비밀, 항아리, 문, 장치
var e:={}; var t:=""; var room; var key:=""; var spr:Sprite2D; var rig:Rig; var pr:=""; var tm:=0.0; var dr={}; var gl:Sprite2D; var bob:=0.0; var used:=false; var pose:=""; var pk:=0.0; var lift:=0.0
static func make(d:Dictionary,rm,i:int)->Ent: var n:=Ent.new(); n.e=d; n.t=d.t; n.room=rm; n.key=kof(rm.id,d,i); n.position=rm.px(d.x,d.y); return n
func _pic(n:String,an:="floor",z:=0,s:=1.0)->Sprite2D:
	var q:=Sprite2D.new(); q.texture=G.tex("props/%s.webp"%n); q.scale=Vector2.ONE*s/1.6; q.z_index=z; var h:float=q.texture.get_height()/1.6*s; q.position.y=-h/2+26*s if an=="floor" else h/2-26*s if an=="ceil" else 0.0; add_child(q); return q
## 나중에 놓은 것은 번호가 아니라 이름으로 기억한다. 예전 저장에서 그 자리 동전을 이미 가져갔어도 남아 있게
static func kof(id:String,d:Dictionary,i:int)->String:
	var k:String=str(d.get("k","")); return "%s!%s"%[id,k] if d.t=="secret" and (k.begins_with("c_") or k in["glass","knot"]) or d.t=="secret" and str(d.get("gate","")) in["gas","pogo","lift"] else "%s#%d"%[id,i]
func taken()->bool: return G.s.taken.has(key)
func take()->void: G.s.taken[key]=1
func _ready()->void:
	match t:
		"save": var lit:bool=G.s.room==room.id; spr=_pic("save_lamp" if lit else "save_lamp_off"); gl=Room.glow(self,Vector2(0,-106),230,Color(1,.78,.46),.5 if lit else .08); pr="불을 쬔다"
		"station": spr=_pic("station",  "floor",-2); Room.glow(self,Vector2(0,-76),260,Color(1,.78,.46),.3); pr="선로를 살핀다"
		"ability":
			if G.has(e.k): queue_free(); return
			gl=Room.glow(self,Vector2(0,-46),190,Color(1,.34,.30),.6); spr=_pic("shard","floor",0,1.5); pr=""
		"home": pr="집을 둘러본다"; spr=_pic("bed","floor",-3)
		"ritetable": spr=_pic("ritetable"); Room.glow(self,Vector2(0,-48),150,Color(1,.78,.46),.3)
		"wellprop": spr=_pic("well")
		"puzzle": _puzzle()
		"engine": spr=_pic("moonengine","floor",-2); pr="장치를 살핀다"
		"obsroom": pr=""
		"door":
			var shut:bool=not G.flag("open_"+e.id); dr=room.door(Rect2i(e.x,e.y-e.h+1,e.w,e.h),shut); position=Vector2((e.x+e.w*.5)*24,(e.y+1)*24); spr=_pic("irondoor"); spr.modulate.a=1.0 if shut else .28; pr="문을 살핀다" if shut else ""
		"npc": rig=Rig.make(e.k,.80); add_child(rig); pr="말을 건다"; _npc_look()
		"shop": spr=_pic("shop","floor",-2); Room.glow(self,Vector2(0,-80),250,Color(1,.78,.46),.3); rig=Rig.make("doman",.80); rig.position=Vector2(10,-2); add_child(rig); pr="도만에게 말을 건다"
		"cage": spr=_pic("cagedoor","floor",-3); if not G.flag("rescued"): rig=Rig.make("eunha",.80); rig.position=Vector2(0,-3); rig.z_index=-4; add_child(rig); pose="sit"; pr="문을 연다"
		"lever": spr=_pic("valve"); pr="손잡이를 돌린다" if not G.flag("open_inside") else ""
		"fallfloor": dr=room.door(Rect2i(e.x,e.y,e.w,e.h),not G.flag("fell")); position=Vector2((e.x+e.w*.5)*24,e.y*24); _slab()
		"steamgate":
			var on:bool=not G.flag("beat_foreman"); dr=room.door(Rect2i(e.x,e.y-8,e.w,2) if false else Rect2i(e.x,e.y-6,e.w,3),on); position=Vector2((e.x+e.w*.5)*24,(e.y-3)*24); used=not on
		"note": if taken(): queue_free(); return
		"secret": if taken(): queue_free(); return
		"jar": if taken(): queue_free(); return
		"chase","boss": pass
		"mover": _mover()
	if t=="note": spr=_pic("note"); gl=Room.glow(self,Vector2(0,-14),70,Color(1,.93,.75),.35); pr="읽는다"
	if t=="secret": spr=_pic({hp="relic",atk="shard",coin="pots"}.get(e.k,e.k)); gl=Room.glow(self,Vector2(0,-18),90,Color(1,.8,.5),.45); pr="줍는다" if e.k!="coin" else ""
	if t=="jar": spr=_pic("jar"); spr.flip_h=int(e.x)%2==0; spr.scale*=1.0+.25*float(int(e.x)%3==0)
	if t=="warm": gl=Room.glow(self,Vector2.ZERO,46,Color(1,.6,.3),.9); tm=9.0
	if t=="lost": gl=Room.glow(self,Vector2(0,-30),80,Color(.7,.8,1),.8); pr=""
	queue_redraw()
func _slab()->void:
	if not dr.shut: return
	var P=G.tiles.parts; var o:=Ops.new(); o.z_index=14; add_child(o); spr=Sprite2D.new(); add_child(spr); spr.reparent(o) if false else null
	o.add(Room.glow_tex(),Rect2(-e.w*12.0,0,e.w*24,e.h*24),Rect2(63,63,2,2),Color(.02,.024,.04)); for i in int(e.w/3): var r=P["floor3"][i%4]; o.add(G.tex("tiles/%s.webp"%room.region),Rect2(-e.w*12.0+i*72,-16,72,48),Rect2(r[0]*1.5,r[1]*1.5,72*1.5,48*1.5))
	set_meta("slab",o)
func _npc_look()->void:
	visible=true
	if e.k=="jinho" and G.flag("rescued"): visible=false; pr=""
	if e.k=="deoksun": rig.turn(-1)
func hitbox()->Rect2:
	if t=="jar" or (t=="secret" and e.k=="coin"): return Rect2(position.x-15,position.y-34,30,34) if not used else Rect2(-9999,-9999,1,1)
	return Rect2(-9999,-9999,1,1)
func struck(_d,_f,_h)->bool:
	if used: return false
	used=true; take(); Snd.play("jar",.7); G.m.fx.burst(position-Vector2(0,16),12,Color(.20,.24,.36),200,"rock",.7,120)
	if t=="secret":      # 막다른 곳에 그냥 놓인 것은 조금, 벽 뒤에 숨은 것은 많이
		if e.gate=="": G.m.fx.coin(position-Vector2(0,16),10+int(G.hash2(e.x,e.y))%11)
		else: G.m.fx.coin(position-Vector2(0,16),60+int(G.hash2(e.x,e.y))%50); G.m.ui.toast("숨겨 둔 동전 항아리")
	elif G.hash2(e.x,e.y)%3: G.m.fx.coin(position-Vector2(0,16),1+G.hash2(e.x,e.y)%4)
	queue_free(); return false
func near(pl)->bool:
	var r:float={shop=110.0,station=130.0,engine=100.0,cage=80.0,door=60.0,puzzle=0.0,home=80.0}.get(t,54.0); return absf(pl.position.x-position.x)<r and absf(pl.position.y-position.y)<72 and pr!="" and visible
func _physics_process(dt:float)->void:
	bob+=dt; var pl=G.m.pl
	if pl==null: return
	if rig and t!="cage":
		if pose!="": pk=min(1.0,pk+dt*1.6)
		rig.walk(dt,0,false,0,pose,pk); if absf(pl.position.x-position.x)<360 and pose=="" and not G.m.busy: rig.turn(1 if pl.position.x>position.x+rig.position.x else -1)
	elif rig: rig.walk(dt,0,false,0,pose,1.0)
	match t:
		"ability":
			if spr==null: return   # 이미 얻은 능력
			spr.position.y=-70+sin(bob*1.8)*7; gl.modulate.a=.5+.16*sin(bob*2.6); if randf()<dt*7: G.m.fx.burst(position+Vector2(randf_range(-30,30),-10),1,Color(1,.4,.34),20,"motes",1.4,30)
			if not used and pl.box().intersects(Rect2(position.x-26,position.y-90,52,90)) and not G.m.busy and pl.ground: used=true; G.m.story.morph(self)
		"note","secret": if spr and (t=="note" or e.k!="coin"): spr.position.y+=sin(bob*2.2)*.12
		"warm":
			tm-=dt; var to:Vector2=pl.mid()-position; position+=to.normalized()*dt*(60 if to.length()>150 else 260); gl.modulate.a=min(1.0,tm)*(.7+.2*sin(bob*9))
			if to.length()<26: pl.heal(1); Snd.play("fire",.5,1.4); G.m.fx.burst(position,10,Color(1,.7,.4),120,"motes",.8,40); queue_free()
			elif tm<=0: queue_free()
		"lost":
			gl.position.y=-34+sin(bob*2)*6; if randf()<dt*9: G.m.fx.burst(position+Vector2(randf_range(-14,14),-24),1,Color(.7,.82,1),30,"motes",1.2,30)
			if pl.box().has_point(position-Vector2(0,20)) or pl.position.distance_to(position)<34: G.s.coins+=int(G.s.lost.coins); G.m.ui.coin_t=1.5; G.m.fx.burst(position-Vector2(0,24),26,Color(1,.86,.5),200,"spark",.8); G.s.lost={}; Snd.play("ok"); G.m.ui.toast("떨어뜨린 동전을 되찾았다"); queue_free()
		"fallfloor":
			if dr.shut and G.flag("crowbar") and pl.ground and absf(pl.position.x-position.x)<e.w*12-4 and absf(pl.position.y-position.y)<5 and not used: used=true; G.m.story.collapse(self)
		"steamgate":
			if not used:
				if randf()<dt*60: G.m.fx.burst(position+Vector2(randf_range(-e.w*11,e.w*11),30),1,Color(1,.9,.78),50,"dot",.8,330)
				if absf(pl.position.x-position.x)<140 and absf(pl.position.y-position.y)<170: G.m.ui.hint_once("steam","끓는 증기가 길을 막고 있다. 어딘가에서 보일러를 꺼야 한다.")
		"npc": G.m.story.npc_auto(self,pl)
		"puzzle": _puzzle_step(dt,pl)
		"boss": pass
		"mover": if not mv.is_empty(): _slide(dt,pl)
	if t=="secret" and str(e.get("gate",""))=="pogo" and absf(pl.position.x-position.x)<900 and absf(pl.position.y-position.y)<110 and G.flag("crowbar"): G.m.ui.hint_once("pogo","가시도 찍으면 튄다.   공중에서 {down}를 누른 채 {swing}")
## 움직이는 발판: 두 끝 사이를 오간다. 끝에서 잠깐 선다. 아래에서는 뚫고 올라갈 수 있다
var mv:={}
func _mover()->void:
	var a:=position; var b:Vector2=room.px(e.x2,e.y2)
	spr=Sprite2D.new(); spr.texture=G.tex("props/mover.webp"); spr.scale=Vector2.ONE/1.6; spr.z_index=2; add_child(spr); var L:=a.distance_to(b); mv={a=a,b=b,p=a,d=Vector2.ZERO,hw=48.0,l=L,t=0.0}; room.movers.append(mv)
	var ln:=Node2D.new(); ln.z_index=-3; add_child(ln); ln.draw.connect(func():
		var q:=b-a; var n:=q.normalized().orthogonal()*3.0; var c:=Color(.02,.024,.04,.85); var hi:=Color(.80,.68,.42,.30)
		for s in [-1,1]: ln.draw_line(n*s+Vector2(0,10),q+n*s+Vector2(0,10),c,2.4,true)
		for i in int(L/16)+1: ln.draw_circle(q*(i*16.0/L)+Vector2(0,10),1.5,hi)
		for z in [Vector2.ZERO,q]: ln.draw_circle(z+Vector2(0,10),7,c); ln.draw_arc(z+Vector2(0,10),7,0,TAU,20,hi,1.6,true))
func _slide(dt:float,_pl)->void:
	var hold:=.7; var go:float=mv.l/105.0+.5; mv.t=fposmod(mv.t+dt,(hold+go)*2); var u:float=mv.t; var k:=0.0
	if u<hold: k=0.0
	elif u<hold+go: k=smoothstep(0.0,1.0,(u-hold)/go)*.5+(u-hold)/go*.5
	elif u<hold*2+go: k=1.0
	else: k=1.0-(smoothstep(0.0,1.0,(u-hold*2-go)/go)*.5+(u-hold*2-go)/go*.5)
	var p:Vector2=mv.a.lerp(mv.b,k); mv.d=p-mv.p; mv.p=p; spr.position=p-position+Vector2(0,9)
func use()->void: G.m.story.use(self)
# ---- 천구 장치: 원판 셋. 해=달=교점이 한 줄에 서면(그믐) 풀린다
var dial:=[0,0,0]; var show_:=[0.0,0.0,0.0]; var levers:=[]; var done:=false
const LX:=[-150,0,150]
func _puzzle()->void:
	done=G.has("eye"); dial=[2,8,5] if not done else [0,0,0]; show_=[float(dial[0]),float(dial[1]),float(dial[2])]; spr=_pic("orrery","floor",-2,1.9); gl=Room.glow(self,Vector2(0,-150),260,Color(.9,.84,1),.25)
	for i in 3: var q:=_pic("valve","floor",0,.95); q.position.x=LX[i]
func puzzle_near(pl)->int:
	if done or absf(pl.position.y-position.y)>60: return -1
	for i in 3: if absf(pl.position.x-position.x-LX[i])<44: return i
	return -1
func turn_dial(i:int)->void:
	Snd.play("dial",.8); G.m.shake(2)
	if i==0: dial[0]+=1; dial[2]-=1
	elif i==1: dial[1]+=1; dial[0]+=1
	else: dial[2]+=1
	var a:Array=dial.map(func(x): return posmod(x,12))
	if a[0]==a[1] and a[1]==a[2]: done=true; G.m.story.puzzle_done(self)
	elif posmod(a[0]-a[1],12)==6 and posmod(a[0]-a[2],6)==0: G.m.ui.hint_once("fullmoon","해와 달이 마주 서자 장치가 붉게 달아올랐다."); Snd.play("cry",.3,.5)
func _puzzle_step(dt:float,pl)->void:
	if not done and pl.ground and absf(pl.position.x-position.x)<240 and absf(pl.position.y-position.y)<40: G.m.ui.hint_once("orrery","받침에 글씨가 새겨져 있다. 해와 달과 교점이 한 줄에 서는 날, 눈이 열린다.")
	for i in 3: show_[i]=lerp(show_[i],float(dial[i]),min(1.0,dt*7))
	var full:bool=posmod(dial[0]-dial[1],12)==6; gl.modulate=gl.modulate.lerp(Color(1,.3,.26,.55) if full else Color(1,.94,.7,.75) if done else Color(.9,.84,1,.25),dt*3); queue_redraw()
func _draw()->void:
	if t!="puzzle": return
	var c:=Vector2(0,-330); var col:=[Color(1,.82,.42),Color(.86,.88,1),Color(.82,.60,.95)]; var R:=[128.0,98.0,68.0]
	draw_circle(c,150,Color(.03,.03,.07,.86)); draw_arc(c,150,0,TAU,64,Color(.85,.72,.45,.9),2.5,true); draw_arc(c,146,0,TAU,64,Color(.85,.72,.45,.4),1,true)
	for i in 12: var a:=i*TAU/12-PI/2; draw_line(c+Vector2.from_angle(a)*140,c+Vector2.from_angle(a)*(148 if i%3 else 136),Color(.85,.72,.45,.8),1.6,true)
	for i in 3:
		draw_arc(c,R[i],0,TAU,56,Color(col[i],.45),1.4,true); var a:float=show_[i]*TAU/12-PI/2; var p=c+Vector2.from_angle(a)*R[i]; draw_line(c,p,Color(col[i],.35),1.2,true); draw_circle(p,15 if i<2 else 9,Color(.03,.03,.06)); draw_circle(p,12 if i<2 else 7,col[i])
		if i==1: draw_circle(p+Vector2(4,-2),9,Color(.10,.10,.2)) if posmod(dial[0]-dial[1],12)!=6 else draw_circle(p,12,Color(1,.36,.3))
		if i==2: draw_arc(p,11,0,TAU,20,col[i],1.4,true)
	draw_circle(c,9,Color(.85,.72,.45)); draw_circle(c,5,Color(.03,.03,.06)); draw_line(Vector2(0,-180),Vector2(0,-140),Color(.05,.05,.08),5)
	for i in 3: draw_circle(Vector2(LX[i],-74),8,Color(.03,.03,.06)); draw_circle(Vector2(LX[i],-74),5.5,col[i])
