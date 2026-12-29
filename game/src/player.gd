class_name Player extends Body
## 유성현. 사람일 때는 걷고 뛰고 휘두르는 것뿐이고, 능력마다 움직임이 하나씩 는다.
const RUN:=325.0; const G0:=1700.0; const FALL:=1.4; const JV:=715.0; const DJ:=640.0; const CAP:=820.0
const COYOTE:=.165; const BUF:=.13; const CUT:=-150.0; const DODGE:=[640.0,.225,.45]; const DASH:=[1080.0,.255,.54]   # 빠르기, 시간, 다시 쓰기까지
const POGO:=620.0; const EGAIN:=11; const ECOST:=33; const FOCUS:=.95      # 찍고 튀는 빠르기, 불씨: 가득, 한 대에, 한 번 쓰는 값, 한 칸 낫는 데 걸리는 시간
var tb:=0.0; var wc:=0.0; var wcs:=0      # 벽에서 떨어진 뒤에도 잠깐 벽 뛰기를 봐주는 시간과 그 벽의 방향
var foc:=0.0; var hh:=-1.0; var fcue:=0.0; var bounced:=false
var rig:Rig; var face:=1; var coyote:=0.0; var buf:=0.0; var djump:=true; var dash_t:=0.0; var dash_cd:=0.0; var airdash:=true; var dash_v:=0.0; var cling:=0; var wj:=0.0; var wjx:=0.0
var act:=""; var act_t:=0.0; var alen:=0.0; var struck:={}; var inv:=0.0; var stun:=0.0; var dead:=false; var safe:=Vector2.ZERO; var gas_t:=0.0; var gas_n:=0; var lock:=false; var wish:=0.0; var swim:=false; var dinv:=0.0; var was_g:=true; var auto:=0.0; var pose:=""; var pk:=0.0; var trail:=[]; var buf_a:=""; var buf_at:=0.0; var glow:Sprite2D; var hidden_bar:=false; var climb_t:=0.0; var hop:=0.0; var buf_d:=0.0; var jt:=0.0; var jumping:=false; var ppos:=Vector2.ZERO; var dash0:=0.0
func _ready()->void: z_index=5; stepper=true; rig=Rig.make("father",.80); add_child(rig); glow=Room.glow(self,Vector2(0,-40),210,Color(.80,.86,1),.13); glow.z_index=-6; dress()
func dress()->void: rig.dress(int(G.s.ab),not G.flag("coat_off"),G.flag("crowbar") and not hidden_bar)
func free_()->bool: return not lock and not dead and stun<=0
## 맞고 굳어 있는 동안 누른 것도 받아 둔다
func hears()->bool: return free_() or (stun>0 and not lock and not dead and not G.m.busy)
func _physics_process(dt:float)->void:
	if room==null: return
	var ab:int=G.s.ab; var ax:=0.0; var ay:=0.0; var fr:=free_(); var he:=hears()
	if fr: ax=Input.get_axis("left","right"); ay=Input.get_axis("up","down"); ax=sign(ax) if absf(ax)>.3 else 0.0
	elif lock and auto!=0.0: ax=auto
	_ember(dt,fr)
	if foc>0: ax=0.0; ay=0.0; buf=0.0; buf_d=0.0
	ppos=position; jt+=dt; buf_d=max(0.0,buf_d-dt); wish=ax; inv=max(0.0,inv-dt); dinv=max(0.0,dinv-dt); hop=max(0.0,hop-dt); stun=max(0.0,stun-dt); dash_cd=max(0.0,dash_cd-dt); wj=max(0.0,wj-dt); buf=max(0.0,buf-dt); buf_at=max(0.0,buf_at-dt); coyote=COYOTE if ground else max(0.0,coyote-dt); lift=max(0.0,lift-dt*170)
	if stun>0 and he:      # 맞고 굳은 동안은 받아 둔 것이 닳지 않는다
		if buf>0: buf+=dt
		if buf_d>0: buf_d+=dt
		if buf_at>0: buf_at+=dt
	elif dash_t>0:      # 대시하는 동안 누른 것은 잊지 않고 끝나자마자 한다
		if buf>0: buf+=dt
		if buf_at>0: buf_at+=dt
	if he and foc<=0 and Input.is_action_just_pressed("jump"): buf=BUF
	if he and foc<=0 and Input.is_action_just_pressed("dodge"): buf_d=BUF
	if bar_t>0:
		bar_t-=dt; if bar_t<=0 and G.on("bar"): Snd.play("clank",.25,.9); G.m.fx.ring(mid(),44,Color(1,.88,.6),.35)
	var tc:=touch(); var wet:=(at(0,-34)&16)!=0; var gas:bool=(tc&32)!=0 and not ab&16
	if gas:
		gas_t+=dt; if gas_t>.6: gas_t=0.0; gas_n+=1; hurt(1,0,true)
		if gas_n>=3 and not dead: gas_n=0; vel=Vector2.ZERO; stun=.35; G.m.blink(func(): position=safe; vel=Vector2.ZERO; cling=0); G.m.ui.hint_once("gas","독한 공기다. 이 숨으로는 지나갈 수 없다.")
	else:
		gas_t=max(0.0,gas_t-dt); if gas_t<=0: gas_n=0
	if ground or cling!=0 or wet: airdash=true; djump=true
	var sp:=RUN*(1.12 if G.s.shop.has("shoes") else 1.0)*(.35 if gas else 1.0)
	# ---- 회피와 돌진
	if fr and buf_d>0 and dash_cd<=0 and not gas and (ground or coyote>0 or airdash):
		var D:Array=DASH if ab&2 else DODGE; buf_d=0.0; act=""; jumping=false
		var df:=-cling if cling!=0 else int(ax) if ax!=0 else face; wc=0.0; face=df; cling=0; dash_t=D[1]; dash0=D[1]; dash_v=df*D[0]; ran={}; dash_cd=(.38 if ab&2 and G.s.shop.has("breath") else D[2])*(.78 if G.on("shade") else 1.0); dinv=.34 if G.on("shade") else .22; Snd.play("dash",.7 if ab&2 else .4); if not ground: airdash=false
		if ab&2: G.m.fx.burst(position-Vector2(0,30),8,Color(.8,.85,1),120,"dot",.35)
	swim=false
	if dash_t>0 and buf>0 and coyote>0 and not wet and dash0-dash_t>.05:       # 대시하다 바로 뛰기
		dash_t=0.0; vel.x=clampf(dash_v,-440.0,440.0)
	if dash_t>0:
		if G.on("whistle"):
			for e in G.m.room.foes.get_children():
				if e.has_method("struck") and not ran.has(e) and e.hitbox().intersects(box().grow(6)): ran[e]=1; dinv=maxf(dinv,.16); if e.struck(4.0+1.0*G.s.atk,signi(int(dash_v)),"dash"): G.m.fx.burst(mid(),8,Color(1,.9,.7),220,"spark",.3)
		dash_t-=dt; vel=Vector2(dash_v,0); if dash_t<=0: vel.x=ax*sp if ax!=0 else dash_v*.12
	elif stun>0: vel.y=min(vel.y+G0*dt,CAP); vel.x*=pow(.05,dt)
	elif wet and ab&16:
		swim=true; cling=0; var v:=Vector2(ax,ay); vel=vel.lerp(v.limit_length(1.0)*225,min(1.0,dt*7)); if ax!=0: face=int(ax)
		var up:bool=fr and (Input.is_action_pressed("jump") or ay<-.3)
		if up and not (at(0,-48)&16): vel.y=-690.0; hop=.4; buf=0; Snd.play("splash",.5)
	elif wet or (tc&16 and at(0,-20)&16 and not ground):
		# 허파가 없으면 물에 떠 있기만 한다
		cling=0; var deep:=0.0
		for i in 4: if at(0,-20-i*12)&16: deep+=1.0
		vel.y=lerp(vel.y,(1.4-deep)*70.0,min(1.0,dt*6)); vel.x=move_toward(vel.x,ax*sp*.66,900*dt); if ax!=0: face=int(ax)
		if buf>0 and deep<=2.0: vel.y=-630.0; hop=.18; buf=0; Snd.play("splash",.6); G.m.fx.burst(position-Vector2(0,30),10,Color(.7,1,.95),180,"dot",.5,120)
	else: _dry(dt,ax,ay,sp,ab,fr)
	var vy0:=vel.y; move(dt)
	if ground and not was_g:
		rig.squat=clamp(vy0/760.0,.25,1.0)
		if vy0>330: Snd.play("land",clamp(vy0/1100,.2,.8)); G.m.fx.burst(position,int(vy0/110),Color(.6,.62,.72,.6),90,"dot",.4)
	was_g=ground
	if tc&8 and not G.m.busy:
		if act=="pogo" and not bounced and act_t<=.19 and not _mire(): _bounce(); Snd.play("clank",.55,1.5)      # 늦게 눌러도 찍은 것으로 친다
		elif act=="pogo" and bounced and vel.y<0: pass      # 튀어서 빠져나가는 중이다
		else: _spike()
	elif ground and not (tc&56) and not (at(-hw,-6)&8 or at(hw,-6)&8) and _firm(-hw+2) and _firm(hw-2): safe=position
	_attack(dt,fr,ay)
	trail.append([position,face,ground or swim,absf(vel.x),"climb" if cling!=0 else "swim" if swim else ""]); if trail.size()>90: trail.pop_front()
	_anim(dt,ax)
func _dry(dt:float,ax:float,ay:float,sp:float,ab:int,fr:bool)->void:
	var jumped:=false
	wc=maxf(0.0,wc-dt); if ground: wc=0.0
	if cling==0 and ab&1 and not ground and wj<=0 and ax!=0 and fr and act=="":
		if room.f(int(floor((position.x+ax*(hw+3))/24)),int(floor((position.y-10)/24)))&4 and room.f(int(floor((position.x+ax*(hw+3))/24)),int(floor((position.y-34)/24)))&4 and (vel.y>-30 or ay<-.3 or (buf>0 and coyote<=0 and jt>.1)): cling=int(ax); vel=Vector2.ZERO; Snd.play("climb",.4)
	if cling!=0:
		face=cling if act=="" else -cling; wc=.13; wcs=cling; var X:=int(floor((position.x+cling*(hw+3))/24)); var lo:bool=room.f(X,int(floor((position.y-6)/24)))&4!=0; var hi:bool=room.f(X,int(floor((position.y-40)/24)))&4!=0
		vel.x=cling*30.0; vel.y=0.0
		if ay<-.3:
			vel.y=-178.0
			if not hi: vel=Vector2(cling*70.0,-420.0); hop=.4; cling=0; wj=.0; coyote=0; wc=0.0; return
		elif ay>.3: vel.y=250.0
		if vel.y!=0: climb_t+=dt; if climb_t>.24: climb_t=0; Snd.play("climb",.28)
		if not lo and not hi or (ground and ay>=0): cling=0
		elif fr and ax==-cling and buf<=0:
			wjx+=dt
			if wjx>.14: cling=0; wjx=0.0
		else: wjx=0.0
		if buf>0 and cling!=0: _walljump()
		return
	if buf>0 and wc>0 and coyote<=0 and wj<=0 and fr: _walljump(); return
	var g:=G0*(FALL if vel.y>0 else 1.0); vel.y=min(vel.y+g*dt,CAP)
	if wj<=0:
		# 멈추기와 돌아서기는 거의 바로. 대시하다 뛰어 더 빠를 때만 천천히 줄인다
		var fast:=ax!=0 and vel.x*ax>sp; var back:=ax!=0 and vel.x*ax<0
		vel.x=move_toward(vel.x,ax*sp,((3000.0 if ground else 2300.0) if fast else (10800.0 if ground else 8000.0) if back else (5400.0 if ground else 4200.0))*dt)
	if ax!=0 and (act=="" or act_t>.17) and wj<=0: face=int(ax)
	if buf>0:
		if fr and ay>.4 and ground and _on_oneway(): drop=.16; buf=0; ground=false; position.y+=2
		elif coyote>0: vel.y=-JV; jumped=true; buf=0; coyote=0; jumping=true; jt=0.0; Snd.play("jump",.45)
		elif ab&8 and djump: vel.y=-DJ; djump=false; jumped=true; buf=0; jumping=true; jt=0.0; Snd.play("djump",.6); G.m.fx.burst(position-Vector2(face*8,40),12,Color(.55,.3,.45),170,"leaf",.6); G.m.fx.ring(position-Vector2(0,20),46,Color(.9,.6,.75),.3)
	# 키를 떼면 바로 꺾인다: 살짝 누르면 낮게, 끝까지 누르면 높게
	if vel.y>=0 or hop>0: jumping=false
	if jumping and jt>=.05 and fr and not Input.is_action_pressed("jump"): vel.y=max(vel.y,CUT); jumping=false
func _walljump()->void: vel=Vector2(-wcs*275.0,-JV); wj=.13; face=-wcs; cling=0; wc=0.0; buf=0; coyote=0; jumping=true; jt=0.0; Snd.play("jump",.5)
func _on_oneway()->bool:
	for dx in[-hw+1,0.0,hw-1]: if at(dx,4)&1: return false
	return true
func _firm(dx:float)->bool: var q:=at(dx,4); return q&3!=0 and not q&Room.CRUMB       # 부서지는 발판은 빼고
func _spike()->void:
	if dead: return
	if _mire() and not int(G.s.ab)&2: G.m.ui.hint_once("mire","늪이 너무 넓다. 지금 다리로는 닿지 않는다.")
	var ok:=hurt(1,0,true)
	if not dead: vel=Vector2.ZERO; stun=.35; inv=1.1; G.m.blink(func(): position=safe; vel=Vector2.ZERO; cling=0)
# ---- 쇠지렛대
func _attack(dt:float,fr:bool,ay:float)->void:
	if not G.flag("crowbar") or hidden_bar:
		if fr and not hidden_bar and Input.is_action_just_pressed("swing"): G.m.ui.hint_once("bare","빈손이다. 쓸 만한 것을 구해야 한다.")
		return
	if hears():
		for a in ["swing","thrust"]: if Input.is_action_just_pressed(a): buf_a=a; buf_at=.2
	if act=="" and buf_at>0 and fr and dash_t<=0:
		act="thrust" if buf_a=="thrust" else ("up" if ay<-.4 else "pogo" if ay>.4 and not ground and not swim and cling==0 else "swing"); act_t=0.0; alen={swing=.28,up=.28,thrust=.36,pogo=.30}[act]; struck={}; bounced=false; buf_at=0; Snd.play("thrust" if act=="thrust" else "swing",.55)
		if cling!=0: face=-cling      # 벽에 매달린 채로는 벽 반대쪽을 친다
		elif wish!=0: face=int(wish)
	if act=="": return
	if G.on("wrist"): dt*=1.35
	if act=="cast":
		act_t+=dt; if act_t>=alen: act=""
		return
	var a0:float={thrust=.11,pogo=.02}.get(act,.055); var a1:float={thrust=.24,pogo=.19}.get(act,.17); var bf:=act_t; act_t+=dt
	var R:=reach(); if bf<a0 and act_t>=a0:
		var big:=(1.12 if G.has("arm") else 1.0)*(1.2 if G.on("pole") else 1.0)
		if act=="thrust": G.m.fx.slash(position+Vector2(face*20,-38),0.0 if face>0 else PI,face,112*big,Color(.95,.97,1),"line")
		elif act=="up": G.m.fx.slash(position+Vector2(0,-46),-PI/2,face,72*big)
		elif act=="pogo": G.m.fx.slash(position+Vector2(0,-22),PI/2,-face,74*big); G.m.fx.arcs[-1].merge({by=self,o=Vector2(0,-22)})
		else: G.m.fx.slash(position+Vector2(face*4,-40),0.0 if face>0 else PI,face,80*big)
		if room.smash(R) and act!="pogo": vel.x-=face*70
	if act_t>=a0 and act_t<=a1:
		if act!="thrust" and G.m.fx.parry(R)>0 and act=="pogo": _bounce()
		if act=="pogo" and not bounced and _spikes(R): _bounce(); Snd.play("clank",.55,1.5); G.m.fx.burst(position+Vector2(0,34),7,Color(1,.9,.75),200,"spark",.3)
		var dmg:float=((7.0 if act=="thrust" else 5.0)+1.5*G.s.atk+(2.5 if G.on("lead") else 0.0))*(1.6 if G.on("glasses") and G.s.hp<=1 else 1.0)
		for e in room.foes.get_children()+room.ents.get_children():
			if e.has_method("struck") and not struck.has(e) and e.hitbox().intersects(R):
				
				struck[e]=1; var ok:bool=e.struck(dmg,face,act)
				if act=="pogo": _bounce()
				if ok:
					G.m.stop(.045); G.m.shake(3); if not act in["up","pogo"]: vel.x-=face*60
					if not (e is Foe and e.blocked): gain(EGAIN+(4 if G.on("wick") else 0))
	if act_t>=alen: act=""
func reach()->Rect2:
	var b:=(1.12 if G.has("arm") else 1.0)*(1.2 if G.on("pole") else 1.0)
	match act:
		"thrust": return Rect2(position.x+(8 if face>0 else -8-106*b),position.y-54,106*b,32)
		"up": return Rect2(position.x-44*b,position.y-138,88*b,84)
		"pogo": return Rect2(position.x-36*b,position.y-34,72*b,34+48*b)
	return Rect2(position.x+(-6 if face>0 else 6-90*b),position.y-82,90*b,82)
## 내려찍은 것이 무엇이든 맞으면 튀어 오르고, 공중에서 쓰는 힘이 모두 돌아온다
func _bounce()->void:
	if bounced: return
	bounced=true; vel.y=-POGO*(1.2 if G.on("spring") else 1.0); airdash=true; djump=true; jumping=false; coyote=0; dinv=maxf(dinv,.10)
func _mire()->bool:
	for dx in [-hw,0.0,hw]: for dy in [-4.0,12.0]: if room.k(int((position.x+dx)/24),int((position.y+dy)/24)) in [10,11]: return true
	return false
func _spikes(r:Rect2)->bool:
	for cy in range(int(position.y/24),int(r.end.y/24)+1): for cx in range(int(r.position.x/24)+1,int(r.end.x/24)): if room.f(cx,cy)&8 and room.k(cx,cy)<10: return true
	return false
# ---- 불씨: 때려서 모으고, 누르고 있으면 몸을 데우고, 짧게 누르면 던진다
func gain(n:int)->void:
	var o:int=G.s.em; G.s.em=mini(G.emax(),o+n); G.m.ui.em_t=1.0
	if o<ECOST and G.s.em>=ECOST and G.s.hp<G.s.maxhp and not G.flag("h_heal"): G.set_flag("h_heal"); G.m.ui.hint("불씨가 모였다.   땅에 서서 {heal}를 누르고 있으면 몸이 한 칸 낫는다.",9.0)
func _ember(dt:float,fr:bool)->void:
	if not fr or not G.flag("crowbar") or hidden_bar: foc=0.0; hh=-1.0; tb=0.0; return
	if Input.is_action_just_pressed("heal"):
		hh=0.0
		if not ground or cling!=0: tb=.3      # 공중에서는 누르는 즉시 던진다. 치는 중이면 끝나자마자
	elif hh>=0 and not Input.is_action_pressed("heal"):
		if hh<=.18 and foc<=0: tb=.3
		hh=-1.0
	if tb>0:
		tb-=dt; if _throw(): tb=0.0; hh=-1.0
	if hh>=0 and Input.is_action_pressed("heal"):
		hh+=dt
		if hh>.18 and ground and act=="" and dash_t<=0 and cling==0 and not swim:
			if G.s.em<ECOST:
				if foc<=0: G.m.ui.hint_once("noem","불씨가 모자란다. 적을 때리면 모인다."); G.m.ui.em_t=1.0; hh=-1.0
				foc=0.0; return
			if G.s.hp>=G.s.maxhp: foc=0.0; return
			if foc==0: Snd.play("focus",.55)
			foc+=dt; vel.x=move_toward(vel.x,0.0,dt*2600); fcue-=dt
			if fcue<=0: fcue=.045; var a:=randf()*TAU; var o:=Vector2(cos(a),sin(a))*randf_range(50,90); G.m.fx.P.append({p=mid()+o,v=-o*3.4,c=Color(1,.72,.38),k="motes",t=.34,l=.34,r=3.4,a=0.0})
			if foc>=(.60 if G.on("quilt") else FOCUS): foc=.001; G.s.em-=ECOST; heal(1); Snd.play("fire",.7,1.25); G.m.fx.ring(mid(),84,Color(1,.78,.46),.45); G.m.fx.burst(mid(),18,Color(1,.72,.38),190,"motes",.8,40); G.m.ui.em_t=1.0
			return
	foc=0.0
func _throw()->bool:
	"""등불지기에게서 얻은 불. 앞으로 곧게 나가며 지나는 적을 모두 태운다"""
	if not G.flag("beat_lamplighter") or act!="" or dash_t>0 or swim: return false
	var cost:=22 if G.on("star") else ECOST
	if G.s.em<cost: G.m.ui.hint_once("noem","불씨가 모자란다. 적을 때리면 모인다."); G.m.ui.em_t=1.0; return true
	G.s.em-=cost; G.m.ui.em_t=1.0; act="cast"; act_t=0.0; alen=.28; struck={}; jumping=false
	if cling!=0: face=-cling
	elif wish!=0: face=int(wish)
	vel=Vector2.ZERO if cling!=0 else Vector2(-face*110,minf(vel.y,0.0))
	G.m.fx.bolt(position+Vector2(face*26,-42),face,(15.0+3.0*G.s.atk)*(1.5 if G.on("sulfur") else 1.0)); Snd.play("bolt",.8); G.m.shake(3); return true
## 빗장 부적: 스무 초에 한 번 대신 맞는다
var bar_t:=0.0; var ran:={}
func hurt(n:int,dir:float,raw:=false)->bool:
	if dead or ((inv>0 or dinv>0) and not raw) or G.m.busy or G.m.trans: return false
	if G.on("bar") and bar_t<=0 and not raw: bar_t=20.0; inv=1.0; vel=Vector2(dir*200,-160); Snd.play("clank",.9,.7); G.m.stop(.06); G.m.shake(5); G.m.fx.ring(mid(),70,Color(1,.88,.6),.4); G.m.fx.burst(mid(),16,Color(1,.86,.55),240,"spark",.45); return true
	G.s.hp-=n; inv=1.75 if G.on("shell") else 1.15; if G.on("ash"): gain(16)
	Snd.play("hurt",.8); G.m.stop(.09); G.m.shake(8); G.m.ui.hurt_t=1.0; G.m.fx.burst(mid(),10,Color(.06,.06,.09),200,"dot",.6); act=""; cling=0; dash_t=0; foc=0.0; hh=-1.0
	if not raw: stun=.20; vel=Vector2(dir*250,-230)
	if G.s.hp<=0: G.s.hp=0; die()
	return true
func die()->void: dead=true; vel=Vector2(0,-120); Snd.play("die"); G.m.on_death()
func heal(n:int)->void: G.s.hp=min(G.s.hp+n,G.s.maxhp)
## 물리는 1초에 60번만 돈다. 그 사이를 이어 그려서 떨리지 않게 한다
func vis()->Vector2: return position if ppos.distance_squared_to(position)>3600.0 or get_tree().paused else ppos.lerp(position,Engine.get_physics_interpolation_fraction())
func _process(_d:float)->void: rig.position=vis()-position+Vector2(0,lift)
func _anim(dt:float,_ax:float)->void:
	rig.turn(face); var sp:float=clamp(absf(vel.x)/RUN,0,1.2); var g:bool=ground or coyote>COYOTE-.04
	if dead: pk=min(1.0,pk+dt*1.6); rig.walk(dt,0,false,0,"down",ease(pk,.5))
	elif pose!="": rig.walk(dt,0,false,0,pose,smoothstep(0.0,1.0,pk)); pk+=dt*2.6
	elif stun>0: rig.walk(dt,0,false,0,"hurt",0)
	elif dash_t>0:
		rig.walk(dt,0,false,0,"dash" if G.has("legs") else "dodge",0)
		if G.has("legs") and Engine.get_physics_frames()%2==0: G.m.fx.burst(mid(),1,Color(.10,.11,.2,.8),30,"dot",.25)
	elif foc>0: rig.walk(dt,0,false,0,"focus",clampf(foc*4.0,0,1))
	elif act!="": rig.walk(dt,sp if g and sp>.2 else 0.0,not g,vel.y,act,act_t/alen)
	elif cling!=0:
		if vel.y!=0: rig.ph+=dt*9.0
		rig.walk(dt,0,false,0,"climb",0)
	elif swim: rig.walk(dt,0,false,0,"swim",0)
	elif not g: rig.walk(dt,0,true,vel.y)
	else: rig.walk(dt,sp if absf(vel.x)>12 else 0.0)
	if ground and rig.step and rig.key=="walk": Snd.play({factory="step_m",rail="step_m",water="step_w",village="step_g"}.get(room.region,"step"),.17,1.0,.12)
	rig.step=false
	rig.modulate.a=1.0 if inv<=0 or dead or G.m.busy or fmod(inv,.16)>.06 else .35; rig.flash(clamp(stun*4,0,.7) if stun>0 and pose=="" else 0.0)
