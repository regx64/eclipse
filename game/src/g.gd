extends Node
## 전역: 데이터, 진행 상태, 저장, 조작 설정
const CELL:=24.0
const AB:={claw=1,legs=2,eye=4,back=8,lungs=16,arm=32}
const AB_NAME:={claw="손톱",legs="다리",eye="눈",back="등",lungs="허파",arm="팔"}
const AB_HELP:={claw="벽 쪽으로 누르고 있으면 매달린다. 위아래로 기어오르고, 벽에서 뛸 수 있다.",legs="{dodge} 키로 짧게 돌진한다. 공중에서도 한 번 쓸 수 있다.",eye="숨은 발판과 숨은 길이 보인다.",back="공중에서 한 번 더 뛸 수 있다.",lungs="물속을 헤엄치고 독기 속을 지날 수 있다.",arm="금이 간 벽을 쳐서 부순다."}
const REGION:={village="고향 마을",lantern="등불 거리",factory="증기 공장",rail="끊긴 철로",water="물에 잠긴 구역",observatory="천문대",altar="제단",moon="붉은 달"}
const TINT:={village=Color("c6c8e8"),lantern=Color("bcd0ff"),factory=Color("f2bd94"),rail=Color("c2dcdc"),water=Color("a2ecd8"),observatory=Color("d0c2f6"),altar=Color("ddd4c0"),moon=Color("ff9c92")}
var rooms:={}; var links:=[]; var scenes:={}; var notes:={}; var props:={}; var tiles:={}; var rigs:={}
var s:={}; var slot:=0; var opt:={music=0.7,sfx=0.8,shake=1.0,full=false,keys=0}
var m   # 주 화면 (main.gd)
var _tex:={}; var booted:=false   # 웹은 사람이 눌렀을 때만 전체 화면이 된다
func _ready()->void:
	process_mode=Node.PROCESS_MODE_ALWAYS
	var w=json("world"); rooms=w.rooms; links=w.links
	scenes=json("scenes"); notes=json("notes"); props=json("props"); tiles=json("tiles"); rigs=json("rigs")
	s=fresh(); _input_map()
	if FileAccess.file_exists("user://options.json"):
		var o=JSON.parse_string(FileAccess.get_file_as_string("user://options.json"))
		if o is Dictionary: opt.merge(o,true)
	apply_opt()
func json(n:String): return JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json"%n))
func tex(p:String)->Texture2D:
	if not _tex.has(p): _tex[p]=load("res://art/"+p)
	return _tex[p]
func fresh()->Dictionary:
	return {ab=0,maxhp=5,hp=5,atk=0,coins=0,flags={},seen={},taken={},shop={},room="V01",x=0.0,y=0.0,lost={},em=0,time=0.0,deaths=0,notes=[],ver=5}
func has(a:String)->bool: return (int(s.ab)&AB[a])!=0
func ab_count()->int:
	var n:=0
	for k in AB: n+=int(has(k))
	return n
func flag(f:String)->bool: return s.flags.has(f)
func set_flag(f:String)->void: s.flags[f]=true
## 지금 할 일: [끝났는지 보는 표시, 방, 글]. 앞에서부터 아직 안 끝난 첫 줄이 지금 할 일이다
const GOALS:=[["crowbar","V15","마을 어귀의 덕순을 찾아간다"],["s4","V16","어귀 동쪽 길로 마을을 나선다"],["claw","L06","벽을 기어오를 방법을 찾는다. 등불 거리 위쪽의 장갑 가게"],["legs","F01","증기 공장으로 건너가 구두 공방을 살핀다"],
	["eye","O01","천문대 꼭대기, 관측 돔의 장치를 맞춘다"],["back","R09","끊긴 철로의 등뼈 터널로 간다"],["beat_foreman","F23","공장장의 밸브를 잠가 증기를 멈춘다"],["arm","F29","공장 맨 아래, 거인의 팔을 찾는다"],
	["beat_mother","A12","제단 가장 깊은 문 앞으로 내려간다"],["rescued","A12","문을 열고 은하를 데리고 나온다"],["truth","O01","은하와 함께 천문대 꼭대기로 올라간다"],["moonbound","O01","관측 돔의 장치를 움직여 달로 올라간다"],["ended","M01","제사가 끝날 때까지 버틴다"]]
func goal()->Array:
	for q in GOALS:
		if AB.has(q[0]):
			if not has(q[0]): return q
		elif not flag(q[0]): return q
	return GOALS[-1]
func _open(g:String)->bool:
	"""관문을 지금 지날 수 있나"""
	match g:
		"": return true
		"inside": return flag("open_inside")
		"fallplug": return flag("crowbar")
		"engine": return flag("moonbound")
		"back|lungs": return has("back") or has("lungs")
		"claw+legs": return has("claw") and has("legs")
		"eyeplug": return has("eye") and has("claw") and has("legs")
		"armplug": return has("arm")
		"armeyeplug": return has("arm") and has("eye")
		"lungs+eye": return has("lungs") and has("eye")
	return has(g)
func route(from:String,to:String):
	"""지금 몸으로 갈 수 있는 길에서, 이 방의 몇 번째 문으로 나가야 하나. 모르면 null"""
	var pv:={from:-1}; var q:=[from]; var have:=int(s.ab)
	while q.size():
		var id:String=q.pop_front()
		if id==to: return pv[id] if id!=from else null
		for i in rooms[id].ex.size():
			var e=rooms[id].ex[i]; var o=rooms[e.to]
			if pv.has(e.to) or (int(o.ab)&have)!=int(o.ab) and e.to!=to or not _open(str(e.gate)): continue
			if o.ex.any(func(x): return x.to==id and not _open(str(x.gate))): continue
			if id=="L09" and e.to=="V16" and not has("claw"): continue
			pv[e.to]=i if id==from else pv[id]; q.append(e.to)
	return null
func path(i:int)->String: return "user://save_%d.json"%i
func save()->void:
	var f:=FileAccess.open(path(slot),FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(s)); f.close()
func peek(i:int):
	if not FileAccess.file_exists(path(i)): return null
	var d=JSON.parse_string(FileAccess.get_file_as_string(path(i)))
	return d if d is Dictionary and d.has("ver") else null
func load_slot(i:int)->bool:
	var d=peek(i)
	if d==null: return false
	slot=i; s=fresh(); s.merge(d,true); s.ab=int(s.ab); s.coins=int(s.coins); s.hp=int(s.hp); s.maxhp=int(s.maxhp); s.atk=int(s.atk); s.em=int(s.em); _upgrade(); return true
func _upgrade()->void:
	"""예전 판에서 저장한 게임: 땅 모양이 달라졌으니 그 방의 등불 앞에서 잇고, 떨어뜨린 동전은 돌려준다"""
	if int(s.ver)>=5: return
	s.ver=5; s.x=0.0; s.y=0.0; s.coins+=int(s.lost.get("coins",0)); s.lost={}
func erase(i:int)->void: DirAccess.remove_absolute(path(i))
func save_opt()->void:
	var f:=FileAccess.open("user://options.json",FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(opt))
	apply_opt()
func apply_opt()->void:
	_input_map()
	Snd.set_vol(opt.music,opt.sfx)
	if DisplayServer.get_name()!="headless" and (booted or not OS.has_feature("web")):
		var m:=DisplayServer.WINDOW_MODE_FULLSCREEN if opt.full else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode()!=m: DisplayServer.window_set_mode(m)
# ---- 조작
const VER:="0.8판"   # 첫 화면 구석에 보인다. 새로 올릴 때마다 올린다
## 두 가지 자판 배치. 0 = 화살표식(할로우 나이트와 같다), 1 = WASD식
const KSET:=[
	{left=[KEY_LEFT],right=[KEY_RIGHT],up=[KEY_UP],down=[KEY_DOWN],jump=[KEY_Z,KEY_SPACE],swing=[KEY_X,KEY_J],thrust=[KEY_A,KEY_V],dodge=[KEY_C,KEY_SHIFT,KEY_L],heal=[KEY_S,KEY_D,KEY_Q],use=[KEY_E,KEY_ENTER],map=[KEY_TAB,KEY_M],pause=[KEY_ESCAPE,KEY_P]},
	{left=[KEY_A,KEY_LEFT],right=[KEY_D,KEY_RIGHT],up=[KEY_W,KEY_UP],down=[KEY_S,KEY_DOWN],jump=[KEY_SPACE,KEY_Z],swing=[KEY_J,KEY_X],thrust=[KEY_K,KEY_V],dodge=[KEY_L,KEY_SHIFT,KEY_C],heal=[KEY_I,KEY_F,KEY_Q],use=[KEY_E,KEY_ENTER],map=[KEY_TAB,KEY_M],pause=[KEY_ESCAPE,KEY_P]}]
const KNAMES:=[{jump="Z",swing="X",thrust="A",dodge="C",heal="S",use="위 화살표",map="Tab",pause="Esc",up="위",down="아래"},{jump="스페이스",swing="J",thrust="K",dodge="L",heal="I",use="W",map="Tab",pause="Esc",up="W",down="S"}]
var KEYS:Dictionary=KSET[0]; var KNAME:Dictionary=KNAMES[0]
const PAD:={jump=JOY_BUTTON_A,swing=JOY_BUTTON_X,thrust=JOY_BUTTON_Y,dodge=JOY_BUTTON_RIGHT_SHOULDER,heal=JOY_BUTTON_LEFT_SHOULDER,use=JOY_BUTTON_B,map=JOY_BUTTON_BACK,pause=JOY_BUTTON_START,left=JOY_BUTTON_DPAD_LEFT,right=JOY_BUTTON_DPAD_RIGHT,up=JOY_BUTTON_DPAD_UP,down=JOY_BUTTON_DPAD_DOWN}
func _input_map()->void:
	KEYS=KSET[int(opt.keys)]; KNAME=KNAMES[int(opt.keys)]
	for a in KEYS:
		if InputMap.has_action(a): InputMap.action_erase_events(a)
		else: InputMap.add_action(a,0.4)
		for k in KEYS[a]: var e:=InputEventKey.new(); e.physical_keycode=k; InputMap.action_add_event(a,e)
		var b:=InputEventJoypadButton.new(); b.button_index=PAD[a]; InputMap.action_add_event(a,b)
	for q in [["left",JOY_AXIS_LEFT_X,-1.0],["right",JOY_AXIS_LEFT_X,1.0],["up",JOY_AXIS_LEFT_Y,-1.0],["down",JOY_AXIS_LEFT_Y,1.0]]:
		var m:=InputEventJoypadMotion.new(); m.axis=q[1]; m.axis_value=q[2]; InputMap.action_add_event(q[0],m)
const KTOUCH:={jump="뛰기 단추",swing="휘두르기 단추",thrust="찌르기 단추",dodge="대시 단추",heal="불씨 단추",use="살피기 단추",map="지도 단추",pause="멈춤 단추",up="위",down="아래"}
var touch:=false   # 마지막 조작이 손가락이었나
func keys(t:String)->String: return t.replace("{dodge} 키로","{dodge}로").format(KTOUCH) if touch else t.format(KNAME)
func hash2(x:int,y:int)->int:
	var h:=(x*73856093)^(y*19349663); h=(h^(h>>13))*1274126177; return (h^(h>>16))&0x7fffffff
