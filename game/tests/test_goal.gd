extends Node
## 할 일 표시가 끝까지 길을 가리키는지, 프롤로그를 건너뛸 수 있는지 본다
var m; var bad:=0
func ck(b:bool,s:String)->void:
	if not b: bad+=1
	print("통과  " if b else "실패  ",s)
func w(t:float)->void: await get_tree().create_timer(t).timeout
func key(c:int,d:bool)->void: var e:=InputEventKey.new(); e.physical_keycode=c; e.pressed=d; Input.parse_input_event(e); await w(.05)
func follow(from:String,to:String)->String:
	"""화살표만 따라간다. 닿은 방을 돌려준다"""
	var at:=from
	for i in 160:
		if at==to: return at
		var d=G.route(at,to); if d==null: return at
		at=G.rooms[at].ex[int(d)].to
	return at
func _ready()->void:
	m=G.m; G.s=G.fresh(); var at:="V01"
	for q in G.GOALS:
		ck(G.goal()[0]==q[0],"차례 "+q[2]); var e:=follow(at,q[1]); ck(e==q[1],"%s에서 %s까지 (닿은 곳 %s)"%[at,q[1],e]); at=q[1]
		if G.AB.has(q[0]): G.s.ab=int(G.s.ab)|G.AB[q[0]]
		else: G.set_flag(q[0])
		if q[0]=="crowbar": G.set_flag("fell")
		if q[0]=="s4": at="L09"
	G.erase(1); m.title(); await w(.5); m.ui.close(); m.new_game(1); await w(4.0); ck(m.stage.visible and not m.playing,"프롤로그가 나온다")
	await key(KEY_ESCAPE,true); await w(1.1); await key(KEY_ESCAPE,false); var n:=0
	while not m.playing and n<40: await w(.1); n+=1
	ck(m.playing and n<25,"Esc를 누르고 있으면 건너뛴다 %.1f초"%(n*.1)); n=0
	while m.ui.dlg==null and n<40: await w(.1); n+=1
	ck(m.ui.dlg!=null and m.ui.cur==null and not m.ui.skip,"첫마디가 나온다"); n=0
	while (m.ui.dlg or m.busy) and n<40: await key(KEY_ENTER,true); await key(KEY_ENTER,false); n+=1
	ck(not m.busy and m.fade.color.a<.05 and not m.stage.visible,"풀려 있고 화면이 밝다 busy %s fade %.2f 무대 %s n %d"%[m.busy,m.fade.color.a,m.stage.visible,n]); ck(m.room.foes.get_child_count()==0,"빈손일 때 적이 없다")
	print("GOAL 실패 ",bad); get_tree().quit(bad)
