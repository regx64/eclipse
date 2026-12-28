extends Node
## 싸움 장면 몇 컷을 뽑는다: --out=폴더
var m; var out:="/tmp"; var k:=0
func fr(n:int)->void: for i in n: await get_tree().physics_frame
func snap()->void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/l_%02d.png"%[out,k]); k+=1
func _ready()->void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--out="): out=a.substr(6)
	m=G.m; m.playing=true; m.busy=false; G.s=G.fresh(); for q in ["crowbar","beat_lamplighter","began"]: G.set_flag(q)
	G.s.ab=0; G.s.hp=2; G.s.em=70; G.s.coins=132; await m.enter("L05",null); await fr(420); var pl=m.pl
	var f=Foe.new(); f.key="t"; f.setup("neighbor",pl.position,m.room); m.room.foes.add_child(f); f.set_physics_process(false)
	pl.position.y-=110; pl.vel.y=200; Input.action_press("down"); await fr(2); Input.action_press("swing"); await fr(1); await snap(); await fr(3); await snap(); Input.action_release("swing"); Input.action_release("down"); await fr(5); await snap(); f.queue_free(); await fr(60)
	Input.action_press("heal"); await fr(50); await snap(); await fr(24); await snap(); Input.action_release("heal"); await fr(20)
	G.s.em=99; Input.action_press("heal"); await fr(2); Input.action_release("heal"); await fr(6); await snap()
	get_tree().quit()
