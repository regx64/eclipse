extends Node
## 주인공 동작을 가까이에서 연속으로 찍는다. --out=폴더 --ab=능력 --only=walk,rest
var m; var D:=""; var only:=[]
func opt(k_:String,d:String)->String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--%s="%k_): return a.split("=",true,1)[1]
	return d
func f(n:int)->void:
	for i in n: await get_tree().physics_frame
func k(c:int,d:bool)->void: var e:=InputEventKey.new(); e.physical_keycode=c; e.pressed=d; Input.parse_input_event(e)
func strip(name_:String,n:int,step:int)->void:
	var o:=Image.create(n*160,200,false,Image.FORMAT_RGB8)
	for i in n:
		await f(step); await RenderingServer.frame_post_draw; var g:=get_viewport().get_texture().get_image(); g.convert(Image.FORMAT_RGB8)
		var p:Vector2=get_viewport().get_canvas_transform()*m.pl.position*(Vector2(g.get_size())/Vector2(1280,720)); o.blit_rect(g,Rect2i(int(p.x)-80,int(p.y)-150,160,200),Vector2i(i*160,0))
	o.save_png(D+"/"+name_+".png")
func want(n:String)->bool: return only.is_empty() or n in only
func _ready()->void:
	D=opt("out","/tmp"); only=Array(opt("only","").split(",",false))
	m=G.m; get_window().size=Vector2i(1280,720); G.s=G.fresh(); G.s.ab=int(opt("ab","0")); m.playing=true; m.fade.color.a=0
	for q in ["began","crowbar","s4","fell"]: G.set_flag(q)
	G.s.room="V01"; await m.enter("V01",null); m.busy=false; await f(60)
	var lamp=null
	for e in m.room.ents.get_children(): if e is Ent and e.t=="save": lamp=e
	if want("walk"): k(KEY_RIGHT,true); await f(20); await strip("walk",12,2); k(KEY_RIGHT,false); await strip("stop",6,2); await f(20)
	if want("swing"): k(KEY_X,true); await strip("swing",10,2); k(KEY_X,false); await f(20)
	if want("up"): k(KEY_UP,true); k(KEY_X,true); await strip("up",10,2); k(KEY_X,false); k(KEY_UP,false); await f(20)
	if want("thrust"): k(KEY_A,true); await strip("thrust",12,2); k(KEY_A,false); await f(20)
	if want("jump"): k(KEY_Z,true); await strip("jump",12,4); k(KEY_Z,false); await f(20)
	if want("turn"): k(KEY_LEFT,true); await strip("turn",8,1); k(KEY_LEFT,false); await f(20); k(KEY_RIGHT,true); await f(3); k(KEY_RIGHT,false); await f(20)
	if want("dash"): k(KEY_RIGHT,true); k(KEY_C,true); await strip("dash",12,2); k(KEY_C,false); k(KEY_RIGHT,false); await f(20)
	if want("rest"): m.pl.position=lamp.position+Vector2(30,0); await f(20); k(KEY_UP,true); await f(3); k(KEY_UP,false); await strip("rest",12,6)
	if want("rest2"): k(KEY_RIGHT,true); await strip("rest2",8,3); k(KEY_RIGHT,false)
	get_tree().quit()
