extends Node
## 전역: 데이터, 진행 상태, 저장, 조작 설정
const CELL:=24.0
const AB:={claw=1,legs=2,eye=4,back=8,lungs=16,arm=32}
const AB_NAME:={claw="손톱",legs="다리",eye="눈",back="등",lungs="허파",arm="팔"}
const AB_HELP:={claw="벽 쪽으로 누르고 있으면 매달린다. 위아래로 기어오르고, 벽에서 뛸 수 있다.",legs="{dodge} 키로 짧게 돌진한다. 공중에서도 한 번 쓸 수 있다.",eye="숨은 발판과 숨은 길이 보인다.",back="공중에서 한 번 더 뛸 수 있다.",lungs="물속을 헤엄치고 독기 속을 지날 수 있다.",arm="금이 간 벽을 쳐서 부순다."}
const REGION:={village="고향 마을",lantern="등불 거리",factory="증기 공장",rail="끊긴 철로",water="물에 잠긴 구역",observatory="천문대",altar="제단",moon="붉은 달"}
const TINT:={village=Color("c6c8e8"),lantern=Color("bcd0ff"),factory=Color("f2bd94"),rail=Color("c2dcdc"),water=Color("a2ecd8"),observatory=Color("d0c2f6"),altar=Color("ddd4c0"),moon=Color("ff9c92")}
var rooms:={}; var links:=[]; var scenes:={}; var notes:={}; var props:={}; var tiles:={}; var rigs:={}
var s:={}; var slot:=0; var opt:={music=0.7,sfx=0.8,shake=1.0,full=false}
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
	return {ab=0,maxhp=5,hp=5,atk=0,coins=0,flags={},seen={},taken={},shop={},room="V01",x=0.0,y=0.0,lost={},time=0.0,deaths=0,notes=[],ver=1}
func has(a:String)->bool: return (int(s.ab)&AB[a])!=0
func ab_count()->int:
	var n:=0
	for k in AB: n+=int(has(k))
	return n
func flag(f:String)->bool: return s.flags.has(f)
func set_flag(f:String)->void: s.flags[f]=true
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
	slot=i; s=fresh(); s.merge(d,true); s.ab=int(s.ab); s.coins=int(s.coins); s.hp=int(s.hp); s.maxhp=int(s.maxhp); s.atk=int(s.atk); return true
func erase(i:int)->void: DirAccess.remove_absolute(path(i))
func save_opt()->void:
	var f:=FileAccess.open("user://options.json",FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(opt))
	apply_opt()
func apply_opt()->void:
	Snd.set_vol(opt.music,opt.sfx)
	if DisplayServer.get_name()!="headless" and (booted or not OS.has_feature("web")):
		var m:=DisplayServer.WINDOW_MODE_FULLSCREEN if opt.full else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode()!=m: DisplayServer.window_set_mode(m)
# ---- 조작
const VER:="0.3판"   # 첫 화면 구석에 보인다. 새로 올릴 때마다 올린다
const KEYS:={left=[KEY_LEFT,KEY_A],right=[KEY_RIGHT,KEY_D],up=[KEY_UP,KEY_W],down=[KEY_DOWN,KEY_S],jump=[KEY_SPACE,KEY_Z],swing=[KEY_X,KEY_J],thrust=[KEY_C,KEY_K],dodge=[KEY_SHIFT,KEY_L],use=[KEY_E,KEY_ENTER],map=[KEY_TAB,KEY_M],pause=[KEY_ESCAPE,KEY_P]}
const PAD:={jump=JOY_BUTTON_A,swing=JOY_BUTTON_X,thrust=JOY_BUTTON_Y,dodge=JOY_BUTTON_RIGHT_SHOULDER,use=JOY_BUTTON_B,map=JOY_BUTTON_BACK,pause=JOY_BUTTON_START,left=JOY_BUTTON_DPAD_LEFT,right=JOY_BUTTON_DPAD_RIGHT,up=JOY_BUTTON_DPAD_UP,down=JOY_BUTTON_DPAD_DOWN}
const KNAME:={jump="스페이스",swing="X",thrust="C",dodge="Shift",use="E",map="Tab",pause="Esc",up="위",down="아래"}
func _input_map()->void:
	for a in KEYS:
		if not InputMap.has_action(a): InputMap.add_action(a,0.4)
		for k in KEYS[a]: var e:=InputEventKey.new(); e.physical_keycode=k; InputMap.action_add_event(a,e)
		var b:=InputEventJoypadButton.new(); b.button_index=PAD[a]; InputMap.action_add_event(a,b)
	for q in [["left",JOY_AXIS_LEFT_X,-1.0],["right",JOY_AXIS_LEFT_X,1.0],["up",JOY_AXIS_LEFT_Y,-1.0],["down",JOY_AXIS_LEFT_Y,1.0]]:
		var m:=InputEventJoypadMotion.new(); m.axis=q[1]; m.axis_value=q[2]; InputMap.action_add_event(q[0],m)
const KTOUCH:={jump="뛰기 단추",swing="휘두르기 단추",thrust="찌르기 단추",dodge="피하기 단추",use="살피기 단추",map="지도 단추",pause="멈춤 단추",up="위",down="아래"}
var touch:=false   # 마지막 조작이 손가락이었나
func keys(t:String)->String: return t.replace("{dodge} 키로","{dodge}로").format(KTOUCH) if touch else t.format(KNAME)
func hash2(x:int,y:int)->int:
	var h:=(x*73856093)^(y*19349663); h=(h^(h>>13))*1274126177; return (h^(h>>16))&0x7fffffff
