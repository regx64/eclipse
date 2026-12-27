extends Node
## 마우스와 손가락만으로 메뉴, 대화, 화면 단추가 되는지 본다
var m; var bad:=0
func ck(b:bool,s:String)->void:
	if not b: bad+=1
	print("  " if b else "실패 ",s)
func fr(n:int)->void: for i in n: await get_tree().process_frame
func mv(p:Vector2)->void: var e:=InputEventMouseMotion.new(); e.position=p; e.global_position=p; Input.parse_input_event(e); await fr(2)
func clk(p:Vector2,b:=MOUSE_BUTTON_LEFT)->void:
	await mv(p)
	for d in [true,false]: var e:=InputEventMouseButton.new(); e.position=p; e.global_position=p; e.button_index=b; e.pressed=d; Input.parse_input_event(e); await fr(2)
	await fr(4)
func th(i:int,p:Vector2,d:bool)->void: var e:=InputEventScreenTouch.new(); e.index=i; e.position=p; e.pressed=d; Input.parse_input_event(e); await fr(2)
func dr(i:int,p:Vector2)->void: var e:=InputEventScreenDrag.new(); e.index=i; e.position=p; Input.parse_input_event(e); await fr(2)
func _ready()->void:
	get_window().size=Vector2i(1280,720); m=G.m; var u=m.ui; m.title(); await fr(10)
	await mv(Vector2(640,503)); ck(u.cur.s==1,"가리키면 고른 줄이 바뀐다"); await clk(Vector2(640,503)); ck(u.cur!=null and u.cur.t=="설정","설정을 누르면 열린다")
	var v:float=G.opt.music; await clk(Vector2(945,u._row(0).get_center().y)); ck(not is_equal_approx(G.opt.music,v),"막대를 누르면 소리가 바뀐다"); G.opt.music=v; G.save_opt()
	await clk(Vector2(40,40)); ck(u.cur.o.get("title",false),"바깥을 누르면 닫힌다"); await clk(Vector2(640,461)); ck(u.cur.t.begins_with("어느 자리"),"새로 하기가 열린다")
	await clk(Vector2(640,300),MOUSE_BUTTON_RIGHT); ck(u.cur.o.get("title",false),"오른쪽 단추로 닫힌다"); u.close(); await fr(6)
	var dn:=[0]; var f:=func(): await u.say("성현","한 줄 말해 본다."); dn[0]=1
	f.call(); await fr(3); await clk(Vector2(600,300)); ck(dn[0]==0 and u.dlg.done,"누르면 글이 다 나온다"); await clk(Vector2(600,300)); ck(dn[0]==1,"한 번 더 누르면 넘어간다")
	G.set_flag("began"); m.playing=true; m.busy=false; m.fade.color.a=0; await m.enter("V01",null); await get_tree().create_timer(1.0).timeout; m.busy=false
	var x:float=m.pl.position.x; await th(0,Vector2(175,565),true); await dr(0,Vector2(245,565)); ck(Input.is_action_pressed("right"),"왼쪽을 밀면 오른쪽으로 간다"); await get_tree().create_timer(.4).timeout; ck(m.pl.position.x>x+20,"실제로 걷는다 %d"%(m.pl.position.x-x))
	var y:float=m.pl.position.y; await th(1,Pad.B.jump[0],true); await get_tree().create_timer(.15).timeout; ck(m.pl.position.y<y-8,"걸으면서 뛴다"); await th(1,Pad.B.jump[0],false); await th(0,Vector2(245,565),false); await fr(5); ck(not Input.is_action_pressed("right") and not Input.is_action_pressed("jump"),"손을 떼면 멈춘다")
	await get_tree().create_timer(.8).timeout; await th(0,Pad.B.map[0],true); await th(0,Pad.B.map[0],false); await fr(4); ck(u.mapv!=null,"지도 단추"); await clk(Vector2(1075,700)); ck(u.mapv==null and not get_tree().paused,"지도 닫기")
	await fr(5); await th(0,Pad.B.pause[0],true); await th(0,Pad.B.pause[0],false); await fr(4); ck(u.cur!=null and u.cur.t=="잠시 멈춤","멈춤 단추"); if u.cur: await clk(u._row(0).get_center()); ck(u.cur==null and not get_tree().paused,"계속하기")
	print("MOUSE 실패 ",bad); get_tree().quit(bad)
