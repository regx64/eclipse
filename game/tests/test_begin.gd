extends Node
## 사람이 하듯 첫 화면에서 시작해 진짜로 움직여지는지 본다. busy 같은 값은 건드리지 않는다.
var m; var bad:=0
func ck(b:bool,s:String)->void:
	if not b: bad+=1
	print("  " if b else "실패 ",s)
func w(t:float)->void: await get_tree().create_timer(t).timeout
func key(k:int,t:=.05)->void:
	for d in [true,false]: var e:=InputEventKey.new(); e.physical_keycode=k; e.pressed=d; Input.parse_input_event(e); await w(t if d else .1)
func moves(s:String)->void:
	var i:=0
	while not (m.playing and m.pl and not m.trans) and i<200: await w(.1); i+=1
	await w(1.0); var x:float=m.pl.position.x; await key(KEY_RIGHT,.6); ck(m.pl.position.x>x+30,"%s: 걷는다 %d"%[s,m.pl.position.x-x])
	var y:float=m.pl.position.y; var e:=InputEventKey.new(); e.physical_keycode=KEY_SPACE; e.pressed=true; Input.parse_input_event(e); await w(.15); ck(m.pl.position.y<y-8,s+": 뛴다"); e=e.duplicate(); e.pressed=false; Input.parse_input_event(e); await w(1.0)
	await key(KEY_ESCAPE); await w(.2); ck(m.ui.cur!=null and m.ui.cur.t=="잠시 멈춤",s+": 멈춤 메뉴"); await key(KEY_ESCAPE); await w(.3)
	await key(KEY_TAB); await w(.2); ck(m.ui.mapv!=null,s+": 지도"); await key(KEY_TAB); await w(.3); ck(not get_tree().paused,s+": 다시 움직인다")
func _ready()->void:
	get_window().size=Vector2i(1280,720); m=G.m; for i in 3: G.erase(i)
	m.title(); await w(1.0); await key(KEY_ENTER); await w(.3); await key(KEY_ENTER)
	var n:=0
	while not m.playing and n<900: await key(KEY_ENTER); n+=1
	ck(m.playing,"프롤로그가 끝난다"); var q:=0
	while not (m.ui.dlg and m.ui.dlg.w=="성현") and q<80: await w(.1); q+=1
	ck(m.ui.dlg!=null and m.ui.dlg.s.begins_with("은하가 없다"),"무슨 일이 났는지 말한다"); q=0
	while not (m.ui.dlg and m.ui.dlg.s.begins_with("어귀로 가자")) and q<20: await key(KEY_ENTER); q+=1
	ck(q<20,"어디로 갈지 말한다"); q=0
	while (m.ui.dlg or m.busy) and q<20: await key(KEY_ENTER); q+=1
	ck(not m.busy,"말이 끝나면 풀린다"); await moves("새로 하기")
	var c:=[0]; m.busy=true; var f:=func(): await m.ui.read("가","나"); m.busy=false; c[0]+=1
	f.call(); await w(.8); m.pl.ground=true; await key(KEY_ENTER); await w(.3); ck(c[0]==1 and m.ui.note_==null and not m.busy,"쪽지를 닫은 키로 다시 열리지 않는다")
	G.save(); m.title(); await w(1.0); ck(m.ui.cur.i[0].k=="c","이어 하기가 있다"); await key(KEY_ENTER); await w(.3); await key(KEY_ENTER); await moves("이어 하기")
	print("BEGIN 실패 ",bad); get_tree().quit(bad)
