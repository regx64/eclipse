extends Node
## 처음부터 끝까지 이야기가 이어지는지 본다. 이동은 순간이동으로 줄이고, 장면과 조건은 실제 코드를 그대로 탄다.
## --order=claw,legs,... 로 능력 순서를, --skip=lamplighter 로 건너뛸 보스를 정한다.
var m; var st:Story; var bad:=0; var ui
func ck(n:String,v:bool)->void: print("통과  " if v else "실패  ",n); bad+=int(not v)
func f(n:int)->void: for i in n: await get_tree().physics_frame
func idle(mx:=900)->bool:
	for i in mx: await get_tree().physics_frame; if not m.busy and not m.trans and not m.stage.visible: return true
	return false
func to_npc(id:String)->void: var e=G.rooms[id].ents.filter(func(q): return q.t in ["npc","station"])[0]; await go(id,e.x-4,e.y)
func go(id:String,cx:float,cy:float)->void: await idle(); m.trans=false; await m.enter(id,null,Vector2((cx+1)*24,(cy+1)*24)); await f(20); await idle()
func ent(t:String,k:="")->Node:
	for e in m.room.ents.get_children(): if e is Ent and e.t==t and (k=="" or e.e.get("k","")==k): return e
	return null
func find(t:String,k:="")->Array:
	for id in G.rooms: for e in G.rooms[id].ents: if e.t==t and e.get("k","")==k: return [id,e]
	return []
func gain(k:String)->void:
	if k=="eye":
		await go("O01",136,209); var p=ent("puzzle"); ck("천구 장치가 있다",p!=null); for i in 6: p.turn_dial(0)
		for i in 3: p.turn_dial(1)
		await f(4); await idle(2000); ck("퍼즐로 눈을 얻는다",G.has("eye")); return
	var q:=find("ability",k); await go(q[0],q[1].x-4,q[1].y); m.pl.position.x=(q[1].x+1)*24; await f(8); await idle(2000); ck("능력 %s (%s)"%[G.AB_NAME[k],q[0]],G.has(k))
func boss(k:String)->void:
	var q:=find("boss",k); await go(q[0],q[1].x-9 if k!="mother" else q[1].a+26,q[1].y); await f(4); await idle(2000); await f(30); ck("보스 시작 "+k,m.boss!=null and m.boss.on); var hp0:int=G.s.hp; m.pl.inv=999; await f(500); var n:=0
	while m.boss!=null and is_instance_valid(m.boss) and m.boss.on and n<200: m.pl.inv=999; m.boss.gone=false; m.boss.struck(20.0,1,"swing"); n+=1; await f(3)
	await f(5); await idle(3000); ck("보스 끝 "+k,G.flag("beat_"+k)); m.pl.inv=0
func visit(id:String)->void:
	var e=G.rooms[id].ents.filter(func(q): return q.t=="shop")[0]; await go(id,e.x-3,e.y); G.s.coins=5000; ui.test_pick=0; st.shop(ent("shop")); await f(150); ui.test_pick=-1; await f(10); await idle(); ck("도만에게서 산다 "+id+" 동전 %d 곁 %s"%[G.s.coins,str((m.pl.position/24).round())],G.s.coins<5000 or st.goods().is_empty())
func _ready()->void:
	m=G.m; st=m.story; ui=m.ui; ui.skip_test=true; var order:=["claw","legs","eye","back","lungs","arm"]; var skip:=[]; var seed_:=1
	for q in OS.get_cmdline_user_args():
		if q.begins_with("--order="): order=Array(q.substr(8).split(","))
		if q.begins_with("--skip="): skip=Array(q.substr(7).split(","))
	seed(7); G.slot=2; await m.new_game(2); ck("프롤로그 뒤 고향 마을",m.room.id=="V01" and not m.busy); ck("시작할 때 쇠지렛대 없음",not G.flag("crowbar"))
	await to_npc("V15"); await f(10); await idle(); ck("덕순에게 쇠지렛대",G.flag("crowbar"))
	await go("V16",53.5,96); await f(200); ck("바닥이 무너진다",G.flag("fell")); await f(260); ck("등불 거리로 떨어진다 (지금 %s)"%m.room.id,m.room.id=="L09")
	for i in 400: await f(1); if G.flag("s4"): break
	if not G.flag("s4"): await to_npc("L09"); await f(10)
	await idle(); ck("이수를 만난다",G.flag("s4"))
	await visit("L05"); var nab:=0
	for k in order:
		nab+=1
		if nab==4: await visit("L05")
		if k=="arm" and not G.flag("beat_foreman"): await boss("foreman"); await go("F24",90,240); ck("공장 증기 멎음",ent("steamgate").used)
		await gain(k)
	if not "lamplighter" in skip:
		await boss("lamplighter"); await go("L09",103,120); st.talk(ent("npc","isu")); await f(3); await idle(); ck("이수에게 돌아가 등불을 켠다",G.flag("s5b"))
	if not "ferryman" in skip:
		await go("W16",14,85); st.talk(ent("npc")); await f(3); await idle(); await boss("ferryman"); await go("W16",14,85); st.talk(ent("npc")); await f(3); await idle(); ck("문해 앞뒤 대화",G.flag("s10b"))
	if not "chase" in skip:
		await go("R03",24,36); st.talk(ent("npc")); await f(3); await idle(); await go("R01",440,34); ck("추격전 준비",m.chase!=null); Input.action_press("left"); await f(60); ck("추격전 시작",m.chase.on); Input.action_release("left"); m.pl.position.x=73*24; m.chase._physics_process(0.016); await f(5); await idle(2000); ck("철로 이어짐",G.flag("rail")); await go("R01",36,34); await f(30); await idle(); ck("순임 뒤 대화",G.flag("sunim2"))
		await go("V06",56,73); ui.test_pick=2; st.station(ent("station")); await f(3); await idle(2000); await f(5); ck("기차로 이동 (지금 %s)"%m.room.id,m.room.id=="F04"); ui.test_pick=-1
	await go("O02",107,30); for i in 2: st.talk(ent("npc")); await f(3); await idle()
	for id in ["L05","F10"]: await visit(id)
	for q in [["L01","clue_calendar"],["V08","clue_diary"],["W09","clue_statement"],["R13","clue_table"],["F14","log1"],["F17","log2"],["F27","log3"]]:
		var e=G.rooms[q[0]].ents.filter(func(x): return x.t=="note" and x.k==q[1])[0]; await go(q[0],e.x,e.y); st.use(ent("note",q[1])); await f(40); await idle(); ck("글 "+q[1],G.s.notes.has(q[1]))
	await go("A07",118,101); st.use(ent("lever")); await f(50); await idle(); ck("제단 안쪽 문",G.flag("open_inside"))
	await boss("mother"); ck("외투를 벗어 줌",G.flag("coat_off")); if m.room.id=="A12": pass
	else: await go("A12",30,140)
	m.pl.position=Vector2(24*24,141*24); await f(3); st.use(ent("cage")); await f(4); await idle(4000); await f(90); await idle(); ck("은하를 구한다",G.flag("rescued") and m.eun!=null)
	await to_npc("L09"); await f(20); await idle(); await to_npc("L11"); await f(20); await idle(); await to_npc("V15"); await f(20); await idle(1500); await go("O12",G.rooms.O12.ex.filter(func(e): return e.dir!="D")[0].spawn[0],G.rooms.O12.ex.filter(func(e): return e.dir!="D")[0].spawn[1]); await f(240); await idle(); ck("올라가는 길 대화 넷",G.flag("s15l") and G.flag("s15r") and G.flag("s15v") and G.flag("s15o"))
	await visit("L05")
	await go("O01",192,187); await f(10); await idle(6000); ck("관측실에서 진실을 안다",G.flag("truth") and m.room.id=="O01"); await go("O01",228,187); st.use(ent("obsroom")); await f(5); await idle()
	await go("O01",246,221); ui.test_pick=1; st.engine(ent("engine")); await f(5); await idle(6000); ui.test_pick=-1; ck("달로 올라간다 (지금 %s)"%m.room.id,m.room.id=="M04" and m.eun==null)
	await go("M01",120,238); await f(4); await idle(3000); await f(40); await idle(3000); ck("붉은 달 시작",m.boss!=null and m.boss.on)
	for p in 4:
		m.pl.inv=9999; await f(380); if m.boss and is_instance_valid(m.boss): m.boss.pg=99.0; await f(3)
	for i in 6000: await f(1); if G.flag("ended") and not m.playing and ui.titl>0: break
	ck("결말 뒤 첫 화면",G.flag("ended") and ui.titl>0); ck("날짜가 남는다",G.s.flags.has("date"))
	# 대사 빠짐 검사
	var said:={}; for s in ui.said: said[s]=1
	var miss:=0
	for sec in G.scenes: for pt in G.scenes[sec].parts: for l in pt.l: if l.has("w") and not said.has(l.w+"|"+l.t): miss+=1; print("  안 나온 대사 ",sec," ",l.w," ",l.t)
	for l in G.scenes["6"].parts[0].l: if l.k!="등" and not said.has("성현|"+l.t): miss+=1; print("  안 나온 혼잣말 ",l.k)
	print("모든 대사 중 빠진 것 ",miss); print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
