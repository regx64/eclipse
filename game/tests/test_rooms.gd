extends Node
## 모든 방을 모든 문으로 들어가 본다. 벽에 끼지 않는지, 바로 다른 방으로 튕겨 나가지 않는지, 오류가 없는지 본다. --part=i/n 으로 나눠 돌린다.
func _ready()->void:
	var m=G.m; var pi:=0; var pn:=1; var bad:=0; var n:=0; var asc:=false
	for q in OS.get_cmdline_user_args():
		if q.begins_with("--part="): pi=int(q.substr(7).get_slice("/",0)); pn=int(q.get_slice("/",1))
		if q=="--asc": asc=true
	var ids:=G.rooms.keys(); ids.sort()
	for i in ids.size():
		if i%pn!=pi: continue
		var id:String=ids[i]
		if asc and G.rooms[id].asc.is_empty(): continue
		for e in G.rooms[id].ex:
			G.s=G.fresh(); G.s.ab=63; G.s.maxhp=99; G.s.hp=99; for f in ["began","crowbar","s4","fell"]+(["rescued","coat_off","s15v","s15l","s15r","s15o","beat_mother"] if asc else []): G.set_flag(f)
			m.playing=true; m.busy=false; m.ui.skip_test=true; m.trans=false; await m.enter(id,e); n+=1; var w:=""; var p0:Vector2=m.pl.position
			if m.pl._solid_col(p0.x-12,p0.y-60,p0.y-2) or m.pl._solid_col(p0.x+12,p0.y-60,p0.y-2): w="벽에 낌"
			var got:=false; for k in 60:
				await get_tree().physics_frame
				if m.room.id!=id: w="튕겨 나감 -> "+m.room.id; break
			if w=="" and m.pl.position.y>m.room.h*24: w="떨어짐"
			if w!="": bad+=1; print("실패 ",id," 문 ",e.to," ",e.dir,"  ",w,"  ",(p0/24).round())
	print("방 문 ",n," 실패 ",bad); get_tree().quit(1 if bad else 0)
