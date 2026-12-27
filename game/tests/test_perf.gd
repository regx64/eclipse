extends Node
## 프레임당 스크립트 시간을 재고, 무엇을 끄면 얼마나 줄어드는지 본다: --room=F23 --boss
func ms(n:int)->float:
	var a:=Time.get_ticks_usec()
	for i in n: await get_tree().process_frame
	return (Time.get_ticks_usec()-a)/1000.0/n
func _ready()->void:
	var m=G.m; var id:="M01"; m.ui.skip_test=true; m.playing=true; m.busy=false; G.s.ab=63; G.s.maxhp=9; G.s.hp=9
	for q in OS.get_cmdline_user_args(): if q.begins_with("--room="): id=q.substr(7)
	for f in ["began","crowbar","s4","fell","rescued","moonbound","met_moon","met_foreman","met_ferryman"]: G.set_flag(f)
	var e=null
	for x in G.rooms[id].ents: if x.t=="boss": e=x
	if e: await m.enter(id,null,Vector2((e.x-8)*24,(e.y+1)*24))
	else: await m.enter(id,G.rooms[id].ex[0])
	await ms(240); print(id," 전체 ",snappedf(await ms(120),.01),"ms  소품 ",m.room.get_child_count()," 적 ",m.room.foes.get_child_count()," 입자 ",m.fx.P.size())
	for pr in [["주인공",m.pl],["보스",m.boss],["fx",m.fx],["개체",m.room.ents],["적",m.room.foes],["방",m.room],["ui",m.ui],["이야기",m.story]]:
		if pr[1]==null: continue
		pr[1].process_mode=Node.PROCESS_MODE_DISABLED; var v:bool=pr[1].visible if "visible" in pr[1] else true
		if "visible" in pr[1]: pr[1].visible=false
		print("  ",pr[0]," 끔 → ",snappedf(await ms(120),.01)); pr[1].process_mode=Node.PROCESS_MODE_INHERIT
		if "visible" in pr[1]: pr[1].visible=v
	get_tree().quit()
