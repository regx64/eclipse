class_name Pad extends CanvasLayer
## 손가락으로 할 때 나오는 화면 단추. 왼쪽은 방향, 오른쪽은 동작.
const B:={jump=[Vector2(1165,600),62.0,"뛰기"],swing=[Vector2(1020,642),54.0,"휘두르기"],thrust=[Vector2(1045,512),50.0,"찌르기"],dodge=[Vector2(1185,455),50.0,"대시"],heal=[Vector2(1072,392),44.0,"불씨"],use=[Vector2(890,612),50.0,"살피기"],map=[Vector2(1140,50),36.0,"지도"],pause=[Vector2(1228,50),36.0,"멈춤"]}
const HOME:=Vector2(175,565); const DIRS:=["left","right","up","down"]
var cv:Control; var at:={}; var held:={}; var sid:=-1; var org:=HOME; var dir:=Vector2.ZERO; var a:=0.0
func _ready()->void:
	layer=31; process_mode=Node.PROCESS_MODE_ALWAYS; cv=Control.new(); cv.set_anchors_preset(Control.PRESET_FULL_RECT); cv.mouse_filter=Control.MOUSE_FILTER_IGNORE; add_child(cv); cv.draw.connect(_paint)
func live()->bool:
	var m=G.m; return G.touch and m.playing and m.pl!=null and not m.stage.visible and not m.busy and m.ui.clear_() and not get_tree().paused
func _input(e:InputEvent)->void:
	if e is InputEventScreenTouch:
		G.touch=true
		if not e.pressed:
			at.erase(e.index)
			if e.index==sid: sid=-1; dir=Vector2.ZERO
		elif live():
			var k:=""; var bd:=1.35
			for n in B: var d:float=e.position.distance_to(B[n][0])/B[n][1]; if d<bd: bd=d; k=n
			if k!="": at[e.index]=k
			elif sid<0 and e.position.x<560 and e.position.y>200: sid=e.index; org=e.position; dir=Vector2.ZERO
		_press()
	elif e is InputEventScreenDrag and e.index==sid:
		dir=e.position-org
		if dir.length()>90: org=e.position-dir.normalized()*90; dir=e.position-org
		_press()
func want()->Dictionary:
	var w:={}; if not live(): return w
	for i in at: w[at[i]]=1
	if dir.x<-22: w.left=1
	if dir.x>22: w.right=1
	if absf(dir.y)>38 and absf(dir.y)>absf(dir.x)*.5: w["up" if dir.y<0 else "down"]=1
	return w
func _press()->void:
	for k in want(): if not held.has(k): held[k]=Engine.get_process_frames(); Input.action_press(k)
func _process(dt:float)->void:
	var w:=want(); _press()
	# 아주 짧게 눌러도 놓치지 않도록 몇 프레임은 눌린 채로 둔다
	for k in held.keys(): if not w.has(k) and Engine.get_process_frames()-held[k]>=3: held.erase(k); Input.action_release(k)
	a=move_toward(a,1.0 if live() else 0.0,dt*6); cv.visible=a>0; cv.queue_redraw()
func _paint()->void:
	var c:=Color(.80,.84,.95); var o:=org if sid>=0 else HOME
	cv.draw_circle(o,92,Color(.02,.024,.04,.34*a)); cv.draw_arc(o,92,0,TAU,48,Color(c,.42*a),1.6,true); cv.draw_circle(o+dir,36,Color(c,.30*a))
	for i in 4: var v:=Vector2.RIGHT.rotated(i*PI/2); var p:=o+v*72; var n:=v.orthogonal()*8; cv.draw_colored_polygon(PackedVector2Array([p+v*9,p+n,p-n]),Color(c,.55*a))
	for k in B:
		var q=B[k]; var on:bool=held.has(k); var l:=a*(.45 if k=="use" and G.m.ui.pr==null else 1.0); cv.draw_circle(q[0],q[1],Color(.96,.80,.52,.34*l) if on else Color(.02,.024,.04,.40*l)); cv.draw_arc(q[0],q[1],0,TAU,40,Color(c,.55*l),1.6,true)
		var f:Font=G.m.ui.f; var w:=f.get_string_size(q[2],0,-1,19).x; cv.draw_string(f,q[0]+Vector2(-w/2,7),q[2],0,-1,19,Color(.93,.94,.98,.92*l))
