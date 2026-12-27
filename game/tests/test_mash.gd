extends Node
## 오프닝을 여러 버릇으로 넘긴 뒤 바로 움직여지는지: --how=0..5
var m
func w(t:float)->void: await get_tree().create_timer(t).timeout
func k(c:int,d:bool)->void: var e:=InputEventKey.new(); e.physical_keycode=c; e.pressed=d; Input.parse_input_event(e)
func tapk(c:int,t:=.05)->void: k(c,true); await w(t); k(c,false); await w(.05)
func clk()->void:
	for d in [true,false]: var e:=InputEventMouseButton.new(); e.position=Vector2(640,300); e.button_index=1; e.pressed=d; Input.parse_input_event(e); await w(.05)
func _ready()->void:
	get_window().size=Vector2i(1280,720); m=G.m; for i in 3: G.erase(i)
	var how:=0; for a in OS.get_cmdline_user_args(): if a.begins_with("--how="): how=int(a.substr(6))
	m.title(); await w(1.0); await tapk(KEY_ENTER); await w(.3); await tapk(KEY_ENTER); var n:=0
	if how==1: k(KEY_RIGHT,true)
	while not m.playing and n<1500:
		n+=1
		match how:
			0,1,4: await tapk(KEY_ENTER)
			2: await tapk(KEY_SPACE)
			3: await clk()
			5: await tapk([KEY_ENTER,KEY_SPACE,KEY_X,KEY_ESCAPE,KEY_TAB,KEY_E,KEY_C][n%7])
	# 방에 들어온 뒤에도 한동안 계속 누른다
	for i in 25:
		if how==3: await clk()
		else: await tapk(KEY_E if how==4 else KEY_SPACE if how==2 else KEY_ENTER)
	var x:float=m.pl.position.x; if how!=1: k(KEY_RIGHT,true)
	await w(1.0); print("how ",how," 이동 ",snapped(m.pl.position.x-x,1)," x ",snapped(m.pl.position.x,1)," busy ",m.busy," lock ",m.pl.lock," pose '",m.pl.pose,"' paused ",get_tree().paused," cur ",m.ui.cur!=null," map ",m.ui.mapv!=null," note ",m.ui.note_!=null," dlg ",m.ui.dlg!=null," ts ",Engine.time_scale," n ",n); get_tree().quit()
