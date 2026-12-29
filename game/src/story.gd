class_name Story extends Node
## 이야기 진행. 대사는 모두 data/scenes.json 에 있는 원문이고, 여기에는 언제 어떤 움직임과 함께 나오는지만 적는다.
var m
func _ready()->void: m=G.m
func lines(sec:String,part:int)->Array: return G.scenes[sec].parts[part].l
## 장면 한 부분을 차례로 보여 준다. hooks[줄 번호] = 그 지문 대신 벌어지는 일
func play(sec:String,part:int,hooks:={},from:=0,to:=999)->void:
	var L:=lines(sec,part)
	for i in range(from,min(to,L.size())):
		var q=L[i]
		if hooks.has(i): await hooks[i].call()
		if q.has("w"): await m.ui.say(q.w,q.t)
		elif q.has("d") and not hooks.has(i): await w(.7)
func w(t:float)->void:
	if m.ui.skip_test or m.ui.skip: await get_tree().process_frame
	else:
		var e:=0.0
		while e<t and not m.ui.skip: await get_tree().process_frame; e+=get_process_delta_time()
func snd(n:String,v:=1.0,p:=1.0)->void: Snd.play(n,v,p)
func npc(k:String):
	for e in m.room.ents.get_children(): if e is Ent and e.t=="npc" and e.e.k==k: return e
	return null
func walk_to(x:float,t:=2.5)->void:
	"""주인공을 x 까지 걸린다"""
	var pl=m.pl; var u:=0.0
	while pl and absf(pl.position.x-x)>9 and u<t: pl.auto=sign(x-pl.position.x)*.62; pl.face=signi(int(x-pl.position.x)); u+=get_physics_process_delta_time(); await get_tree().physics_frame
	if pl: pl.auto=0.0; pl.vel.x=0
func face(x:float)->void: m.pl.face=1 if x>m.pl.position.x else -1
func pose(who,p:String,hold:=0.0)->void:
	who.pose=p; who.pk=0.0
	if hold>0: await w(hold); who.pose=""
func begin()->void: m.busy=true; m.pl.vel.x=0
func end()->void: m.busy=false; m.focus=null; m.czt=1.0
# ---- 시작
func prologue()->void:
	Snd.music("",1.0); m.ui.skippable=true; m.ui.skt=6.0; await m.stage.scene1(self); await m.stage.scene2(self); await m.fade_to(1.0,.6); m.stage.clear(); m.ui.skippable=false; m.ui.skip=false
func on_start()->void:
	if not G.flag("began"): G.set_flag("began"); begin(); await w(1.2); begin(); await m.ui.say("성현","은하가 없다. 문을 부수고 들어와 은하만 데려갔다."); await m.ui.say("성현","어귀로 가자. 동쪽 끝에서 지붕을 타고 넘으면 골목이다."); end(); m.ui.hint("왼쪽 아래를 밀어 걷고, 오른쪽 단추로 뛰고 살핀다." if G.touch else "걷기  %s      뛰기  {jump}      대시  {dodge}      살피기  {use}      지도  {map}"%("W A S D" if int(G.opt.keys)==1 else "화살표"),11.0)
func on_room()->void:
	var id:String=m.room.id
	if id!="V01" and not G.flag("h_map"): G.set_flag("h_map"); m.ui.hint("갈 곳을 모르겠으면 지도({map})를 본다. 할 일과 나갈 문이 표시된다.",9.0)
	if id=="V01" and G.flag("rescued"): pass
	if id=="R01" and G.flag("rail") and not G.flag("sunim2"): _sunim_here()
	if id=="L11" and G.flag("rescued"): _put_npc("sunim",m.room.d.ents.filter(func(e): return e.t=="station")[0],-90)
	if id=="O01" and G.flag("truth"): _letter()
	if G.flag("rescued") and not G.flag("truth") and id=="O01": _put_npc("jinho",{x=196.0,y=187.0},0)
func _put_npc(k:String,e,dx:float)->Ent: var n:=Ent.make({t="npc",x=e.x,y=e.y,k=k},m.room,-1); n.position.x+=dx; m.room.ents.add_child(n); n.visible=true; n.pr="말을 건다"; return n
func _sunim_here()->void: var n:=_put_npc("sunim",{x=30.0,y=34.0},0); n.rig.turn(1); var c:=Rig.make("train",1.0); c.position=Vector2(56*24,35*24); c.z_index=-1; m.room.ents.add_child(c); c.train(0,0)
func _letter()->void:
	for e in m.room.ents.get_children(): if e is Ent and e.t=="obsroom": e.pr="책상 위의 편지를 읽는다"; e._pic("desk","floor",-2); Room.glow(e,Vector2(44,-66),140,Color(1,.78,.46),.3)
## 닫힌 길에 다가갔을 때. 빈 글이면 지나간다.
func blocked(e)->String:
	match e.gate:
		"engine": return "" if G.flag("moonbound") else "꼭대기는 텅 비어 있다. 장치를 움직여야 올라갈 수 있다."
	if m.room.region=="moon" and e.to=="O01": return "돌아갈 길은 없다."
	return ""
# ---- 사람들
func npc_auto(e:Ent,pl)->void:
	if m.busy or e.used or pl.dead or m.trans or not e.visible: return
	var d:=absf(pl.position.x-e.position.x); if d>190 or absf(pl.position.y-e.position.y)>50 or not pl.ground: return
	match e.e.k:
		"deoksun":
			if not G.flag("crowbar"): e.used=true; await scene3(e); e.used=false
			elif G.flag("rescued") and not G.flag("s15v"): e.used=true; await scene15v(e); e.used=false
		"isu":
			if not G.flag("s4"): e.used=true; await scene4(e); e.used=false
			elif G.flag("rescued") and not G.flag("s15l"): e.used=true; await scene15l(e); e.used=false
		"sunim":
			if m.room.id=="R01" and not G.flag("sunim2"): e.used=true; await sunim2(e); e.used=false
			elif m.room.id=="L11" and G.flag("rescued") and not G.flag("s15r"): e.used=true; G.set_flag("s15r"); begin(); await meet(e); await play("15",1); end(); e.used=false
		"jinho": if m.room.id=="O01" and not G.flag("truth"): e.used=true; await scene16(e)
func meet(e:Ent,gap:=78.0)->void:
	"""말을 나눌 자리로 다가가 마주 선다"""
	var s:=-1.0 if m.pl.position.x<e.position.x else 1.0; await walk_to(e.position.x+s*gap,1.6); face(e.position.x); e.rig.turn(int(s)); m.focus=(e.position+m.pl.position)*.5-Vector2(0,30); m.czt=1.18; await w(.3)
func say_last(sec:String,part:int,n:int)->void:
	var L:=lines(sec,part).filter(func(q): return q.has("w")); for q in L.slice(L.size()-n): await m.ui.say(q.w,q.t)
func talk(e:Ent)->void:
	begin(); await meet(e)
	match e.e.k:
		"deoksun":
			if G.flag("rescued"): await say_last("15",2,1)
			else: await say_last("3",0,2)
		"isu":
			if G.flag("rescued"): await say_last("15",0,2)
			elif G.flag("beat_lamplighter") and not G.flag("s5b"): G.set_flag("s5b"); await play("5",1,{7:func(): await pose(m.pl,"reach",.6); snd("swing",.4,.7); await pose(e,"reach",.9); snd("fire",.8); Room.glow(e,Vector2(20,-96),200,Color(1,.80,.45),.55); m.fx.burst(e.position+Vector2(20,-96),16,Color(1,.8,.45),90,"motes",1.4,20)}); G.save()
			elif G.flag("s5b"): await say_last("5",1,3)
			else: await say_last("4",0,1)
		"sunim":
			if G.flag("rescued"): await say_last("15",1,2)
			elif G.flag("rail"): await say_last("9",1,3)
			elif not G.flag("s9"): G.set_flag("s9"); await play("9",0)
			else: await say_last("9",0,2)
		"munhae":
			if G.flag("beat_ferryman"):
				if not G.flag("s10b"): G.set_flag("s10b"); await play("10",1); G.save()
				else: await say_last("10",1,1)
			elif not G.flag("s10"): G.set_flag("s10"); await play("10",0,{3:func(): e.rig.turn(-e.rig.face); await w(1.0)})
			else: await say_last("10",0,1)
		"jinho":
			if not G.flag("s11"): G.set_flag("s11"); await play("11",0)
			else: await play("11",1)
	end()
func scene3(e:Ent)->void:
	begin(); e.rig.turn(-1); await meet(e); await play("3",0,{7:func(): await pose(e,"give",1.0); snd("clank",.5,.8); G.set_flag("crowbar"); m.pl.dress(),9:func(): await pose(m.pl,"kneel",.1); snd("thrust",.4); await w(.5)}); end(); G.save(); m.ui.hint("쇠지렛대를 얻었다.   휘두르기  {swing}      찌르기  {thrust}\n공중에서 {down}를 누른 채 휘두르면 아래를 찍고 튀어 오른다. 가시도 찍을 수 있다.",12.0)
func collapse(e:Ent)->void:
	begin(); m.shake(6); snd("crack"); await w(.7); m.shake(10); snd("crash"); m.fx.burst(e.position,30,Color(.12,.13,.2),280,"rock",1.0,80); e.dr.shut=false; m.room.refresh(); var s=e.get_meta("slab"); var tw:=create_tween().set_parallel(); tw.tween_property(s,"position:y",700.0,1.1).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); tw.tween_property(s,"rotation",.5,1.1); G.set_flag("fell"); await w(.3); m.busy=false
func scene4(e:Ent)->void:
	G.set_flag("s4"); begin(); m.pl.pose="down"; m.pl.pk=1.0; e.rig.turn(1 if m.pl.position.x>e.position.x else -1); m.focus=(e.position+m.pl.position)*.5-Vector2(0,30); m.czt=1.18; await w(.6)
	var up:=func(): m.pl.pose="kneel"; await w(.5); m.pl.pose=""; await meet(e)
	await play("4",0,{1:up,5:func(): m.focus=m.pl.position-Vector2(0,190); await w(1.7); m.focus=(e.position+m.pl.position)*.5-Vector2(0,30)}); end(); G.save()
# ---- 능력: 한 번 얻을 때마다 겉모습이 바뀐다
func morph(e:Ent)->void:
	var k:String=e.e.k; begin(); var pl=m.pl; Snd.play("morph"); m.focus=pl.position-Vector2(0,40); m.czt=1.35; pl.pose="kneel"; pl.pk=0.0; m.shake(4)
	for i in 16: m.fx.burst(pl.mid(),3,Color(1,.30,.28),150,"motes",1.0); await w(.07)
	await m.fade_to(.75,.25); _gain(k); if is_instance_valid(e): e.queue_free()
	m.fx.ring(pl.mid(),200,Color(1,.4,.36),.8); m.shake(8); snd("cry",.5,.7); await m.fade_to(0.0,.5); await w(.7); pl.pose=""; await w(.35); await _after_gain(k); end()
func _gain(k:String)->void:
	G.s.ab=int(G.s.ab)|G.AB[k]; m.pl.dress(); m.pl.heal(99); m.room.refresh(); if k=="eye": m.room.redraw(); m.ui.mtex={}
	G.save()
func body_line(k:String)->String:
	for q in lines("6",0):
		if q.k==G.AB_NAME[k]:
			if k=="back":
				# 원문의 괄호 안은 외투를 벗어 준 뒤에 쓰는 대사다
				var a:String=q.t; var i:=a.find("("); var alt:=a.substr(i+1,a.rfind(")")-i-1); return alt.substr(alt.find(":")+1).strip_edges() if G.flag("coat_off") else a.substr(0,i).strip_edges()
			return q.t
	return ""
func _after_gain(k:String)->void: await m.ui.say("성현",body_line(k)); m.ui.toast("몸이 변했다   "+G.AB_NAME[k]); m.ui.hint(G.AB_HELP[k],9.0)
func puzzle_done(e:Ent)->void:
	begin(); m.focus=e.position-Vector2(0,250); await w(.9); snd("bell",.9); m.shake(6); m.fx.ring(e.position-Vector2(0,330),260,Color(1,.86,.6),1.2); m.fx.burst(e.position-Vector2(0,330),40,Color(1,.86,.6),240,"motes",1.8); await w(1.5); m.focus=m.pl.position; await w(.5)
	Snd.play("morph"); m.pl.pose="kneel"; m.pl.pk=0; m.czt=1.35; for i in 14: m.fx.burst(m.pl.mid(),3,Color(1,.30,.28),150,"motes",1.0); await w(.07)
	await m.fade_to(.75,.25); _gain("eye"); await m.fade_to(0.0,.5); await w(.5); m.pl.pose=""; await _after_gain("eye"); end()
# ---- 놓인 것들
func use(e:Ent)->void:
	match e.t:
		"save":
			if m.ui.t<m.rest_t: return      # 위를 이어 눌러도 다시 앉지 않는다
			m.rest_t=m.ui.t+3.0; m.pl.pose="kneel"; m.pl.pk=0; m.busy=true; m.rest(e); await w(.75); m.pl.pose=""; m.busy=false
		"note": await _note(e)
		"secret": await _secret(e)
		"npc": await talk(e)
		"shop": await shop(e)
		"station": await station(e)
		"home": begin(); await m.ui.read("성현의 집",_home_text()); end()
		"door": m.ui.hint("관측실 문이 잠겨 있다." if e.e.id=="obs" else "이쪽에서는 열리지 않는다."); snd("clank",.4,.7)
		"lever":
			if G.flag("open_inside"): return
			begin(); await pose(m.pl,"reach",.6); snd("clank"); snd("door"); G.set_flag("open_inside"); e.pr=""; for q in m.room.ents.get_children(): if q is Ent and q.t=="door": q.dr.shut=false; q.pr=""; q.create_tween().tween_property(q.spr,"modulate:a",.28,.8)
			m.room.refresh(); m.shake(5); await w(.6); end(); G.save(); m.ui.toast("공장으로 가는 문이 열렸다")
		"cage": if G.flag("beat_mother") and not G.flag("rescued"): await scene14(e)
		"obsroom":
			if G.flag("truth"):
				begin()
				if not G.s.notes.has("letter"): G.s.notes.append("letter")
				await m.ui.read("진호의 편지","\n".join(lines("letter",0).map(func(q): return q.t))); end()
		"engine": await engine(e)
func _home_text()->String:
	if G.flag("rescued"): return "은하의 침대는 그날 밤 그대로다."
	return "창문이 열려 있다. 이불이 아직 접히지 않았다."
func _note(e:Ent)->void:
	var k:String=e.e.k; begin(); await pose(m.pl,"kneel",.4); e.take(); if not G.s.notes.has(k): G.s.notes.append(k)
	await m.ui.read(G.notes[k].title,G.notes[k].text); if k=="clue_table": await play("12",1)
	e.queue_free(); end()
func _secret(e:Ent)->void:
	begin(); await pose(m.pl,"kneel",.4); e.take(); snd("ok")
	var k:String=e.e.k
	if k.begins_with("c_"): await charm(k.substr(2))
	elif k=="knot": G.s.knots+=1; m.ui.toast("매듭 끈   부적을 묶을 칸이 하나 늘었다  %d"%G.s.knots)
	elif k=="glass":
		G.s.glass+=1; var g:int=G.s.glass%4
		if g>0: m.ui.toast("등의 유리 조각   %d / 4"%g)
		else: G.s.em=G.emax(); m.ui.toast("유리 넷이 맞물렸다   불씨를 더 담을 수 있다")
	elif k=="hp": G.s.maxhp+=1; G.s.hp=G.s.maxhp; m.ui.toast("불씨 하나를 더 품었다   체력이 늘었다")
	else: G.s.atk+=1; m.ui.toast("쇠지렛대 끝을 벼렸다   공격이 세졌다")
	m.fx.ring(m.pl.mid(),120,Color(1,.8,.5),.6); e.queue_free(); G.save(); end()
func charm(c:String)->void:
	G.s.charms.append(c); var q:Array=G.CHARM[c]; m.ui.toast("부적   "+q[0]); await m.ui.read(q[0],"%s\n\n%s\n매듭 %d칸. 등불 곁에서 묶는다."%[q[3],q[2],q[1]])
# ---- 도만의 가게
func goods()->Array:
	var S:Dictionary=G.s.shop; var it:=[]; var n:int=S.get("atk",0); var h:int=S.get("hp",0)
	if n<3: it.append({t="쇠지렛대 벼리기",c=[120,260,420][n],k="atk",d="공격이 조금 세진다."})
	if h<4: it.append({t="기름 한 병",c=[100,180,280,400][h],k="hp",d="체력이 한 칸 늘어난다."})
	if not S.has("shoes"): it.append({t="질긴 신발 끈",c=200,k="shoes",d="조금 더 빨리 걷는다."})
	if not S.has("magnet"): it.append({t="자석 조각",c=150,k="magnet",d="떨어진 동전이 멀리서도 끌려온다."})
	if not S.has("breath") and G.has("legs"): it.append({t="박하 뿌리",c=300,k="breath",d="돌진한 뒤 숨을 더 빨리 고른다."})
	for c in [["purse",220],["spring",280],["pole",360]]: if not G.s.charms.has(c[0]): it.append({t="부적  "+G.CHARM[c[0]][0],c=c[1],k="c_"+c[0],d="%s  매듭 %d칸."%[G.CHARM[c[0]][2],G.CHARM[c[0]][1]]})
	var kn:int=S.get("knot",0); if kn<2: it.append({t="매듭 끈",c=[260,520][kn],k="knot",d="부적을 묶을 칸이 하나 늘어난다."})
	var r:int=S.get("rumor",0); if r<G.notes.rumors.size(): it.append({t="이야기 한 조각",c=60,k="rumor",d="도만이 듣고 다닌 이야기."})
	var g:String=m.room.region; if not S.has("sec_"+g) and _secrets(g).size()>0: it.append({t="%s의 숨은 방"%G.REGION[g],c=120 if g in["village","lantern"] else 150,k="sec_"+g,d="아직 찾지 못한 숨은 방이 어느 방에 있는지 알려 준다."})
	for q in it: q.p="%d"%q.c; q.off=G.s.coins<q.c
	return it
func _secrets(g:String)->Array:
	var o:=[]
	for id in G.rooms: if G.rooms[id].region==g: for i in G.rooms[id].ents.size(): if G.rooms[id].ents[i].t=="secret" and G.rooms[id].ents[i].get("gate","")!="" and not G.s.taken.has(Ent.kof(id,G.rooms[id].ents[i],i)): o.append([id,G.rooms[id].ents[i]])
	return o
func buy(q:Dictionary)->void:
	var S:Dictionary=G.s.shop; G.s.coins-=q.c; snd("coin"); S[q.k]=int(S.get(q.k,0))+1
	match q.k:
		"atk": G.s.atk+=1
		"hp": G.s.maxhp+=1; G.s.hp+=1
		"knot": G.s.knots+=1
		"rumor": await m.ui.read("도만이 들려준 이야기",G.notes.rumors[S.rumor-1])
	if q.k.begins_with("c_"): S.erase(q.k); await charm(q.k.substr(2)); G.save(); return
	if q.k.begins_with("sec_"):
		var a:=[]; for x in _secrets(q.k.substr(4)): a.append("%s   %s"%[G.rooms[x[0]].name,{arm="금 간 벽 뒤",eye="보이지 않는 길 너머",water="물 밑",gas="독한 공기 너머"}.get(x[1].get("gate",""),"구석진 곳")])
		await m.ui.read("도만의 쪽지","\n".join(a))
	if q.k!="rumor" and not q.k.begins_with("sec_"): m.ui.toast("%s   %s"%[q.t,q.d.trim_suffix(".")])
	G.save()
func shop(e:Ent)->void:
	begin(); await meet(e,96); var n:=G.ab_count(); var p:=-1
	if G.flag("rescued"): if not G.flag("s7d"): p=3; G.set_flag("s7d")
	if p<0 and not G.flag("rescued"):
		if not G.flag("s7a"): p=0; G.set_flag("s7a")
		elif n>=5 and not G.flag("s7c"): p=2; G.set_flag("s7c"); G.set_flag("s7b")
		elif n>=3 and not G.flag("s7b"): p=1; G.set_flag("s7b")
	if p>=0: await play("7",p)
	var s:=0
	while true:
		var it:=goods(); if it.is_empty(): m.ui.toast("도만에게 살 것이 더 없다"); break
		s=await m.ui.pick("도만의 천막",it,{sel=min(s,it.size()-1),coins=true}); if s<0: break
		await buy(it[s])
	end()
# ---- 철로
const ST:=["V06","L11","F04","O20"]
func station(e:Ent)->void:
	if G.flag("rescued"): m.ui.hint("선로가 휘어 허공으로 솟아 있다. 이제 기차는 다니지 못한다."); return
	if not G.flag("rail"): m.ui.hint("선로가 끊겨 있다. 고칠 사람이 있어야 한다."); return
	begin(); var it:=[]; for id in ST: it.append({t=G.rooms[id].name,p=G.REGION[G.rooms[id].region],off=id==m.room.id,d="지금 서 있는 역" if id==m.room.id else ""})
	var s:int=await m.ui.pick("어디까지 갈까",it); if s<0: end(); return
	snd("whistle"); await w(.7); snd("train",.8); var id:String=ST[s]; for q in G.rooms[id].ents: if q.t=="station": await m.warp(id,Vector2((q.x+1)*24.0+70,(q.y+1)*24.0))
	end()
func chase_done()->void:
	begin(); G.set_flag("rail"); m.shake(16); snd("crash"); snd("steam"); Snd.music("",1.5); await w(1.4); if m.chase: m.chase.stop_here()
	G.save(); _put_npc("sunim",{x=22.0,y=34.0},0); m.busy=false; m.focus=null; Snd.music(m.room.region)
func sunim2(e:Ent)->void: G.set_flag("sunim2"); begin(); await meet(e); await play("9",1); end(); G.save(); m.ui.hint("역 네 곳이 이어졌다. 역에서 다른 역으로 갈 수 있다.",7.0)
# ---- 보스
func _physics_process(_dt:float)->void:
	var b=m.boss if m else null
	if b==null or not is_instance_valid(b) or b.on or b.dead or m.busy or m.trans or m.pl==null or m.pl.dead: return
	var d:Vector2=(m.pl.position-Vector2(b.position.x,b.F)).abs(); var r:={moon=620.0,mother=430.0}.get(b.k,400.0)
	if d.x<r and d.y<90 and m.pl.ground: boss_intro(b)
func boss_intro(b)->void:
	begin(); m.pl.face=1 if b.position.x>m.pl.position.x else -1; if b.k!="moon": b.dir=-m.pl.face; b.rig.turn(b.dir)
	if not G.flag("met_"+b.k):
		G.set_flag("met_"+b.k); m.focus=(b.position+m.pl.position)*.5-Vector2(0,60)
		match b.k:
			"lamplighter": b.rig.turn(m.pl.face); await w(.8); await play("5",0,{1:func(): await w(.4); b.rig.turn(b.dir); snd("clank",.5,.6); await w(.8),3:func(): snd("cry"); m.shake(5); await w(.6)})
			"mother": await w(.8); await play("13",0,{1:func(): snd("roar",.25,.6); await w(1.2),3:func(): await walk_to(m.pl.position.x+m.pl.face*30,.6); b.act="roar"; b.q=0; b.ql=1.1; snd("roar"); m.shake(9); await w(1.1); b.act=""})
			"moon": await b.intro()
			_: snd("cry",.9,.7); m.shake(6); await w(1.0)
	else: snd("cry",.6); await w(.5)
	end(); b.start(); m.ui.boss=[Boss.NAME.get(b.k,""),1.0] if b.k!="moon" else ["제사",0.0,1]; Snd.music(m.music_for(),.8)
func boss_down(b)->void:
	b.on=false; begin(); m.ui.boss=null; Snd.music("",1.5); m.fx.clear(); await w(1.6); G.set_flag("beat_"+b.k); m.fx.coin(b.position-Vector2(0,60),Boss.MID[b.k][1] if b.k in Boss.MID else {lamplighter=120,foreman=160,ferryman=160,mother=0}[b.k])
	match b.k:
		"foreman":
			await w(.4); await pose(m.pl,"reach",.9); snd("clank",.8,.7); await w(.3); snd("clank",1.0,.6); m.shake(4); await w(.8); await play("8",1); m.ui.toast("공장 전체의 증기가 멎었다")
		"mother": await _mother(b)
	if b.k!="mother":
		for i in 14: m.fx.burst(b.mid(),4,Color(.8,.84,1),120,"motes",1.8,50); b.modulate.a=1.0-i/14.0; await w(.09)
		b.queue_free(); m.boss=null
	if b.k in Boss.MID: m.pl.heal(99); await charm(Boss.MID[b.k][0]); G.save(); end(); Snd.music(m.music_for()); return
	m.pl.heal(99); G.save(); end(); Snd.music(m.music_for())
	if b.k=="lamplighter": m.ui.hint("등불지기의 불이 옮겨 붙었다.   {heal}를 짧게 누르면 불씨를 던진다.\n이수에게 알려 줘야 한다.",10.0)
func _mother(b)->void:
	await walk_to(b.position.x+(96 if m.pl.position.x>b.position.x else -96),3.0); face(b.position.x); m.focus=(b.position+m.pl.position)*.5-Vector2(0,30); m.czt=1.25; m.pl.pose="kneel"; m.pl.pk=0; await w(1.0)
	await play("13",1,{1:func():
		await m.fade_to(.8,.5); G.set_flag("coat_off"); m.pl.dress(); var c:=_coat(b); m.room.ents.add_child(c); snd("page",.6,.6); await m.fade_to(0.0,.9); await w(1.6)})
	m.pl.pose=""; m.boss=null; b.process_mode=Node.PROCESS_MODE_DISABLED
func _coat(b)->Node2D:
	"""덮어 준 외투: 아버지 외투 몸통을 눕혀 놓는다"""
	var r:=Rig.make("father",1.15); r.dress(0,true,false); for p in r.idx: if not p in["body_0","flap","collar"]: r.hide_[p]=true
	r.position=b.position+Vector2(-b.dir*8,-38); r.rotation=PI/2*b.dir; r.z_index=6; r.name="Coat"; return r
# ---- 은하
func scene14(e:Ent)->void:
	begin(); await walk_to(e.position.x+90,1.5); face(e.position.x); snd("door"); m.shake(4); await w(.8); e.create_tween().tween_property(e.spr,"modulate",Color(.55,.55,.62,.55),.8); e.rig.z_index=1; m.focus=e.position+Vector2(40,-50); m.czt=1.3; await w(1.0); e.rig.turn(1)
	await play("14",0,{6:func(): e.pose=""; await w(.7),10:func(): m.pl.face=1; await w(.4); m.pl.face=-1; e.pose="reach"; await w(1.8),14:func(): await w(2.0)})
	e.pose=""; G.set_flag("rescued"); var p:Vector2=m.pl.position; var ep:=e.position; e.rig.queue_free(); e.rig=null; e.pr=""; await m.fade_to(1.0,.7); m.slain={}; snd("crash",.6,.5); await w(1.0); end(); await m.enter("A12",null,p); m.shake(12); snd("crash",.7,.6); if m.eun: m.eun.position=ep+Vector2(30,0)
	G.save(); await w(.8); m.ui.hint("땅이 흔들렸다. 천문대까지 걸어 올라가야 한다.",7.0)
func scene15l(e:Ent)->void:
	G.set_flag("s15l"); begin(); await meet(e); var L:=lines("15",0)
	# 등불을 켜던 사람을 만나지 않았다면 '만나고 왔어요'는 맞지 않으므로 그 줄은 뺀다
	await play("15",0,{},0,L.size() if G.flag("beat_lamplighter") else L.size()-2); end(); G.save()
func scene15v(e:Ent)->void:
	G.set_flag("s15v"); begin(); await walk_to(e.position.x+(170 if m.pl.position.x>e.position.x else -170),1.0); face(e.position.x); e.rig.turn(1 if m.pl.position.x>e.position.x else -1); m.focus=(e.position+m.pl.position)*.5-Vector2(0,30); await w(.5); var x0:=e.position.x
	e.create_tween().tween_property(e,"position:x",x0+(-34 if m.pl.position.x>x0 else 34),.5); snd("step",.5)
	await play("15",2,{4:func(): await w(1.2); e.rig.turn(-e.rig.face); await e.create_tween().tween_property(e,"modulate:a",0.0,.7).finished; await w(1.2); e.rig.turn(-e.rig.face); await e.create_tween().tween_property(e,"modulate:a",1.0,.7).finished; await pose(e,"give",.8)})
	m.pl.heal(99); m.ui.toast("주먹밥을 먹었다"); end(); G.save()
func room_talk()->void:
	"""천문대 아래 계단에서 걸으며 나누는 말"""
	if G.flag("rescued") and not G.flag("s15o") and m.room and m.room.id=="O12" and m.eun and not m.busy and not m.trans and m.pl.ground and m.pl.position.y<m.room.h*24-300: G.set_flag("s15o"); begin(); m.focus=m.pl.position-Vector2(0,40); m.czt=1.15; await w(.4); await play("15",3); end()
func _process(_d:float)->void: if m and m.playing: room_talk()
func scene16(e:Ent)->void:
	begin(); await meet(e); await play("16",0,{},0,3); await pose(e,"give",.6); snd("clank",.4,1.4); await m.fade_to(1.0,.8); Snd.music("truth",2.0); await m.stage.scene16(self); await m.fade_to(1.0,1.2); m.stage.clear()
	G.set_flag("truth"); G.set_flag("open_obs"); m.pl.heal(99); G.save(); end(); await m.enter("O01",null,Vector2(215*24.0,188*24.0)); m.ui.hint("장치는 아래층에 있다." if G.has("back") else "장치까지 올라갈 몸이 아직 아니다.",7.0)
func engine(e:Ent)->void:
	if not G.flag("rescued"): m.ui.hint("하늘로 올라가는 장치다. 지금은 쓸 일이 없다."); return
	if not G.flag("truth"): m.ui.hint("먼저 관측실에서 날짜를 맞춰 봐야 한다."); return
	if not G.has("back"): m.ui.hint("위쪽 발판이 너무 높다. 공중에서 한 번 더 뛸 수 있어야 한다."); return
	begin(); var r:int=await m.ui.pick("달로 올라가면 끝날 때까지 돌아올 수 없다",[{t="아직 할 일이 있다"},{t="올라간다"}]); if r!=1: end(); return
	G.save(); await m.fade_to(1.0,1.0); await m.stage.scene17(self); await m.fade_to(1.0,1.0); m.stage.clear(); G.set_flag("moonbound"); end(); await m.enter("M04",G.rooms.M04.ex[1]); m.ui.hint("위로 올라간다.",5.0)
## 마지막 싸움이 끝나면 여기로 온다
func finale()->void:
	begin(); await play("17",1,{4:func(): await m.boss.shatter(),7:func(): await m.fade_to_white(2.2)},4)
	G.set_flag("ended"); var keep:Dictionary=G.s.flags.duplicate(); keep.erase("moonbound"); G.s.flags=keep; if G.rooms[G.s.room].region=="moon": G.s.room="O05"; G.s.x=0.0; G.s.y=0.0      # 달에서 쉬었어도 다시 이을 때는 천문대에서
	G.save(); m.playing=false; Snd.music("ending",3.0); m.clear_room(); await m.stage.scene18(self); await m.fade_to(1.0,2.0); m.stage.clear(); await m.ui.credits(true); m.title()
