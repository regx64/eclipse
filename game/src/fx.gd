class_name Fx extends Node2D
## 입자, 베기 자국, 떨어진 동전, 날아가는 것(탄), 바닥 불
var P:=[]; var arcs:=[]; var coins:=[]; var shots:=[]; var mine:=[]; var add_:Node2D
func _ready()->void:
	z_index=20; add_=Node2D.new(); add_child(add_); var m:=CanvasItemMaterial.new(); m.blend_mode=CanvasItemMaterial.BLEND_MODE_ADD; add_.material=m; add_.draw.connect(_draw_add)
func clear()->void:
	# 아직 날아오던 동전은 방을 나가도 잃지 않는다
	for q in coins: G.s.coins+=q.n
	P=[]; arcs=[]; coins=[]; shots=[]; mine=[]
func burst(at:Vector2,n:int,c:Color,sp:=150.0,kind:="dot",life:=.6,up:=0.0)->void:
	if P.size()>420: return
	for i in n:
		var a:=randf()*TAU; var v:=Vector2(cos(a),sin(a))*sp*randf_range(.3,1.0)-Vector2(0,up); P.append({p=at+v*.02,v=v,c=c,k=kind,t=life*randf_range(.6,1.1),l=life,r=randf_range(1.6,4.2),a=randf()*TAU})
func slash(at:Vector2,ang:float,flip:int,r:float,c:=Color(.92,.95,1.0),kind:="arc")->void: arcs.append({p=at,a=ang,f=flip,r=r,t=0.0,c=c,k=kind})
func ring(at:Vector2,r:float,c:Color,l:=.4)->void: arcs.append({p=at,a=0.0,f=1,r=r,t=0.0,c=c,k="ring",l=l})
func coin(at:Vector2,n:int)->void:
	while n>0:
		var q:=10 if n>=30 else 5 if n>=10 else 1; n-=q; coins.append({p=at+Vector2(randf_range(-6,6),-8),v=Vector2(randf_range(-150,150),randf_range(-330,-160)),n=q,t=0.0})
## 탄: kind = ember coal ink spark thorn wave fire steam rock shard beam
func shot(at:Vector2,v:Vector2,kind:String,life:=4.0,grav:=0.0,r:=9.0)->Dictionary: var q:={p=at,v=v,k=kind,t=life,l=life,g=grav,r=r,a=randf()*TAU,hit=true}; shots.append(q); return q
func _process(dt:float)->void:
	if get_tree().paused: return
	for i in range(P.size()-1,-1,-1):
		var q=P[i]; q.t-=dt; q.p+=q.v*dt; q.v*=pow(.12,dt) if q.k!="rock" else 1.0; q.a+=dt*4
		if q.k=="rock": q.v.y+=760*dt
		if q.k=="fire" or q.k=="motes": q.v.y-=60*dt
		if q.t<=0: P.remove_at(i)
	for i in range(arcs.size()-1,-1,-1):
		arcs[i].t+=dt
		if arcs[i].has("by") and is_instance_valid(arcs[i].by): arcs[i].p=arcs[i].by.position+arcs[i].o
		if arcs[i].t>arcs[i].get("l",.17): arcs.remove_at(i)
	var m=G.m; var rm=m.room; var pl=m.pl
	if rm and pl:
		var mg:float=230.0 if G.s.shop.has("magnet") else 74.0
		for i in range(coins.size()-1,-1,-1):
			var q=coins[i]; q.t+=dt; var to:Vector2=pl.mid()-q.p
			if q.t>.45 and to.length()<mg and not pl.dead: q.v=q.v.lerp(to.normalized()*620,min(1.0,dt*9)); q.p+=q.v*dt
			else:
				q.v.y+=900*dt; var n:Vector2=q.p+q.v*dt
				if rm.f(int(n.x/24),int((q.p.y)/24))&1: q.v.x*=-.5; n.x=q.p.x
				if rm.f(int(n.x/24),int((n.y+5)/24))&3 and q.v.y>0: n.y=floor((n.y+5)/24)*24-5; q.v.y*=-.35; q.v.x*=.6
				elif rm.f(int(n.x/24),int((n.y-5)/24))&1 and q.v.y<0: q.v.y=0; n.y=q.p.y
				q.p=n
			if q.t>.3 and to.length()<30 and not pl.dead: G.s.coins+=q.n; Snd.play("coin",.45,1.0,.12); burst(q.p,3,Color(1,.86,.5),70,"spark",.3); m.ui.coin_t=1.0; coins.remove_at(i)
		_shots(dt,rm,pl); _mine(dt,rm)
	queue_redraw(); add_.queue_redraw()
func _shots(dt:float,rm,pl)->void:
	var pb:Rect2=pl.box().grow(-5)
	for i in range(shots.size()-1,-1,-1):
		var q=shots[i]; q.t-=dt; q.v.y+=q.g*dt; q.v.x+=q.get("ax",0.0)*dt; q.p+=q.v*dt; q.a+=dt*6; var dead:bool=q.t<=0
		var hb:=Rect2(q.p-Vector2(q.r,q.r),Vector2(q.r,q.r)*2)
		match q.k:
			"fire": hb=Rect2(q.p.x-q.r,q.p.y-30,q.r*2,30); q.v=Vector2.ZERO; if randf()<dt*14: burst(q.p+Vector2(randf_range(-q.r,q.r),-6),1,Color(1,.62,.25),40,"fire",.5,30)
			"steam": hb=Rect2(q.p.x-q.r,q.p.y-q.get("h",190.0),q.r*2,q.get("h",190.0)); q.hit=q.t<q.l-.55; if q.hit and randf()<dt*40: burst(q.p+Vector2(randf_range(-q.r,q.r)*.6,0),1,Color(.9,.86,.8),60,"dot",.6,380)
			"wave": hb=Rect2(q.p.x-q.r,q.p.y-q.get("h",34.0),q.r*2,q.get("h",34.0)); if randf()<dt*40: burst(q.p,1,q.get("c",Color(.8,.8,.9)),120,"rock",.4,120)
			"thorn": hb=Rect2(q.p.x-q.r,q.p.y-q.get("h",80.0),q.r*2,q.get("h",80.0)); q.hit=q.t<q.l-.6
			"beam": hb=Rect2(q.p.x-q.r,q.p.y-q.get("h",700.0),q.r*2,q.get("h",700.0)); q.hit=q.t<q.l-.9 and q.t>.15
		if q.k in["wave"]:
			if rm.f(int((q.p.x+sign(q.v.x)*q.r)/24),int((q.p.y-12)/24))&1 or not rm.f(int(q.p.x/24),int((q.p.y+6)/24))&3: dead=true
		elif not q.k in["fire","steam","thorn","beam","shard"] and rm.f(int(q.p.x/24),int(q.p.y/24))&1:
			dead=true; burst(q.p,5,Color(1,.7,.35) if q.k in["ember","coal"] else Color(.6,.6,.8),130,"spark",.35)
			if q.get("ignite",false) and q.v.y>0: shot(Vector2(q.p.x,floor(q.p.y/24)*24),Vector2.ZERO,"fire",2.4,0,20)
		if q.hit and hb.intersects(pb) and pl.hurt(1,sign(pl.position.x-q.p.x) if absf(pl.position.x-q.p.x)>2 else -pl.face): dead=dead or not q.k in["fire","steam","thorn","beam","wave"]
		if dead: shots.remove_at(i)
func parry(r:Rect2)->int:
	"""휘두르기로 작은 탄을 쳐서 없앤다"""
	var n:=0
	for i in range(shots.size()-1,-1,-1):
		var q=shots[i]; if q.k in["ember","coal","ink","spark","rock","disc"] and r.has_point(q.p): burst(q.p,7,Color(1,.86,.6),200,"spark",.35); Snd.play("clank",.5,1.3); shots.remove_at(i); n+=1
	return n
## 내가 던진 불씨
func bolt(at:Vector2,d:int,dmg:float)->void: mine.append({p=at,d=d,dmg=dmg,t=.75,hit={}})
func _mine(dt:float,rm)->void:
	for i in range(mine.size()-1,-1,-1):
		var q=mine[i]; q.t-=dt; q.p.x+=q.d*860.0*dt; var hb:=Rect2(q.p-Vector2(30,20),Vector2(60,40)); burst(q.p-Vector2(q.d*18,randf_range(-10,10)),1,Color(1,.6,.24),50,"fire",.45,20)
		for e in rm.foes.get_children(): if e.has_method("struck") and not q.hit.has(e) and e.hitbox().intersects(hb): q.hit[e]=1; if e.struck(q.dmg,q.d,"fire"): burst(q.p,14,Color(1,.7,.35),240,"spark",.4); G.m.stop(.04)
		parry(hb)
		if q.t<=0 or rm.f(int(q.p.x/24),int(q.p.y/24))&1: burst(q.p,16,Color(1,.66,.3),220,"spark",.45); Snd.play("fire",.5,1.3); mine.remove_at(i)
func _draw()->void:
	for q in P:
		var a:float=clamp(q.t/q.l,0,1); var c:=Color(q.c.r,q.c.g,q.c.b,q.c.a*a)
		match q.k:
			"rock": draw_set_transform(q.p,q.a); draw_colored_polygon(PackedVector2Array([Vector2(-q.r,-q.r*.6),Vector2(q.r*.7,-q.r),Vector2(q.r,q.r*.5),Vector2(-q.r*.4,q.r)]),c); draw_set_transform(Vector2.ZERO)
			"spark","fire","motes": pass
			"leaf": draw_set_transform(q.p,q.a); draw_colored_polygon(PackedVector2Array([Vector2(-q.r*2,0),Vector2(0,-q.r*.6),Vector2(q.r*2,0),Vector2(0,q.r*.6)]),c); draw_set_transform(Vector2.ZERO)
			_: draw_circle(q.p,q.r*(1.6-a*.6),c)
	for q in coins: draw_texture_rect(G.tex("props/coin.webp"),Rect2(q.p-Vector2(34,34)*(.8 if q.n<5 else 1.0 if q.n<10 else 1.25)*.62,Vector2(68,68)*(.8 if q.n<5 else 1.0 if q.n<10 else 1.25)*.62),false)
	for q in shots:
		match q.k:
			"disc": draw_set_transform(q.p,q.a*3.0,Vector2(1,.72)); draw_circle(Vector2.ZERO,q.r+3,Color(.05,.05,.07)); draw_circle(Vector2.ZERO,q.r,Color(.85,.88,.85)); draw_circle(Vector2.ZERO,q.r*.7,Color(.80,.27,.24)); draw_rect(Rect2(-q.r*.9,-2.4,q.r*1.8,4.8),Color(.95,.92,.88)); draw_set_transform(Vector2.ZERO)
			"coal","rock": draw_set_transform(q.p,q.a); draw_colored_polygon(PackedVector2Array([Vector2(-q.r,-q.r*.5),Vector2(-.2*q.r,-q.r),Vector2(q.r,-q.r*.4),Vector2(q.r*.7,q.r*.8),Vector2(-q.r*.6,q.r)]),Color(.05,.04,.05)); draw_polyline(PackedVector2Array([Vector2(-q.r,-q.r*.5),Vector2(-.2*q.r,-q.r),Vector2(q.r,-q.r*.4)]),Color(1,.7,.45) if q.k=="coal" else Color(.75,.75,.85),1.6,true); draw_set_transform(Vector2.ZERO)
			"ink": draw_circle(q.p,q.r+1.5,Color(.03,.03,.05)); draw_circle(q.p-Vector2(2,2),q.r*.35,Color(.8,.74,1))
			"wave":
				var hh:float=q.get("h",34.0); var s:float=sign(q.v.x); var o:PackedVector2Array=[]; for i in 9: var u:=i/8.0; o.append(q.p+Vector2((u-.5)*2*q.r-s*0,-hh*pow(sin(u*PI),.7)*(1.0+.25*sin(q.a*3+i))))
				o.append(q.p+Vector2(q.r,2)); o.append(q.p+Vector2(-q.r,2)); draw_colored_polygon(o,Color(.04,.045,.07)); draw_polyline(o.slice(0,9),q.get("c",Color(.85,.9,1)),2.0,true)
			"thorn":
				var u:float=clamp((q.l-.6-q.t)/.12,0,1)*clamp(q.t/.25,0,1); var hh:float=q.get("h",80.0)
				if q.t>q.l-.6: draw_line(q.p+Vector2(-q.r,-1),q.p+Vector2(q.r,-1),Color(1,.4,.36,.5+.4*sin(q.a*5)),3)
				else:
					for j in 3: var x:float=q.p.x+(j-1)*q.r*.62; var y:float=hh*u*(1.0 if j==1 else .72); draw_colored_polygon(PackedVector2Array([Vector2(x-7,q.p.y),Vector2(x+(j-1)*5,q.p.y-y),Vector2(x+7,q.p.y)]),Color(.16,.03,.05)); draw_line(Vector2(x-5,q.p.y),Vector2(x+(j-1)*5,q.p.y-y),Color(1,.5,.46),1.6,true)
			"shard": draw_set_transform(q.p,q.v.angle()+PI/2); draw_colored_polygon(PackedVector2Array([Vector2(0,-q.r*2.1),Vector2(q.r*.8,0),Vector2(0,q.r*1.3),Vector2(-q.r*.8,0)]),Color(.5,.08,.13)); draw_line(Vector2(0,-q.r*2),Vector2(0,q.r),Color(1,.7,.62),1.5,true); draw_set_transform(Vector2.ZERO)
	for q in arcs:
		if q.k=="arc":
			var u:float=q.t/.17; var o:PackedVector2Array=[]; var ii:PackedVector2Array=[]
			for i in 15: var v:=i/14.0; var a:float=q.a+q.f*lerp(-1.25,1.0,v*min(1.0,u*2.4+.25)); var dd:=Vector2(cos(a),sin(a)); o.append(q.p+dd*q.r); ii.append(q.p+dd*(q.r-(4+22*sin(v*PI))*(1.0-u*.7)))
			ii.reverse(); var c:=Color(q.c.r,q.c.g,q.c.b,(1.0-u)*.92); for i in 14: draw_colored_polygon(PackedVector2Array([o[i],o[i+1],ii[13-i],ii[14-i]]) if o[i].distance_squared_to(ii[14-i])>.2 else PackedVector2Array([o[i],o[i+1],ii[13-i]]),c)
		elif q.k=="line": var u:float=q.t/.17; var dd:=Vector2(cos(q.a),sin(q.a)); var n:=dd.orthogonal()*6*(1.0-u); draw_colored_polygon(PackedVector2Array([q.p+dd*q.r*(u*.5),q.p+dd*q.r*.6+n,q.p+dd*q.r*(1.0+u*.15),q.p+dd*q.r*.6-n]),Color(q.c.r,q.c.g,q.c.b,(1-u)*.95))
		elif q.k=="ring": var u:float=q.t/q.l; draw_arc(q.p,q.r*ease(u,.4),0,TAU,48,Color(q.c.r,q.c.g,q.c.b,1.0-u),3.5*(1.0-u)+.6,true)
func _gl(p:Vector2,r:float,c:Color)->void: add_.draw_texture_rect(Room.glow_tex(),Rect2(p-Vector2(r,r),Vector2(r,r)*2),false,c)
func _draw_add()->void:
	for q in P:
		if q.k in["spark","fire","motes"]: var a:float=clamp(q.t/q.l,0,1); _gl(q.p,q.r*(3.4 if q.k!="fire" else 5.0)*(.5+a*.5),Color(q.c.r,q.c.g,q.c.b,a))
	for q in coins: _gl(q.p,17,Color(1,.8,.4,.3))
	for q in mine: var u:=minf(1.0,q.t*5.0); _gl(q.p,86,Color(1,.45,.16,.55*u)); _gl(q.p,40,Color(1,.72,.34,.95*u)); _gl(q.p+Vector2(q.d*8,0),19,Color(1,1,.86,u)); for j in 4: _gl(q.p-Vector2(q.d*(16+j*15),sin(q.t*40+j)*4),30-j*5,Color(1,.5,.2,(.6-j*.12)*u))
	for q in shots:
		match q.k:
			"ember": _gl(q.p,q.r*3.6,Color(1,.55,.2,.9)); _gl(q.p,q.r*1.5,Color(1,.95,.7,1))
			"spark": _gl(q.p,q.r*3,Color(.8,.9,1,.9)); _gl(q.p,q.r*1.3,Color(1,1,1,1))
			"coal": _gl(q.p,q.r*2.6,Color(1,.4,.15,.5))
			"fire": var a:float=clamp(q.t*2,0,1); for i in 3: _gl(q.p+Vector2((i-1)*q.r*.7,-10-6*sin(q.a*2+i)),26,Color(1,.5,.18,.75*a)); _gl(q.p+Vector2(0,-6),16,Color(1,.9,.6,a))
			"steam":
				if q.hit: for i in 7: _gl(q.p+Vector2(sin(q.a+i)*6,-i*q.get("h",190.0)/7.0-14),q.r*1.9,Color(.95,.86,.74,.34*clamp(q.t*3,0,1)))
				else: _gl(q.p,q.r*1.6,Color(1,.6,.3,.35+.25*sin(q.a*4)))
			"thorn": _gl(q.p,q.r*2.2,Color(1,.2,.2,.35))
			"shard": _gl(q.p,q.r*2.6,Color(1,.3,.26,.45))
			"beam":
				var hh:float=q.get("h",700.0)
				if q.hit: add_.draw_rect(Rect2(q.p.x-q.r*.55,q.p.y-hh,q.r*1.1,hh),Color(1,.75,.6,.8)); add_.draw_rect(Rect2(q.p.x-q.r,q.p.y-hh,q.r*2,hh),Color(1,.25,.2,.45)); _gl(q.p,q.r*4,Color(1,.4,.3,.7))
				else: add_.draw_rect(Rect2(q.p.x-1.5,q.p.y-hh,3,hh),Color(1,.3,.26,.25+.55*(1.0-clamp((q.t-(q.l-.9))/.9,0,1))))
