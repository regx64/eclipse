extends Node
## 등불 저장, 죽음, 잃은 동전 되찾기, 저장 파일 다시 읽기
var m; var bad:=0
func ck(n:String,v:bool)->void: print("통과  " if v else "실패  ",n); bad+=int(not v)
func f(n:int)->void:
	for i in n: await get_tree().physics_frame
func _ready()->void:
	m=G.m; G.slot=2; G.s=G.fresh(); m.ui.skip_test=true; m.playing=true; m.busy=false
	for q in ["began","crowbar","fell","s4"]: G.set_flag(q)
	var n:=0; var lamp=null; var other:=""
	for id in G.rooms:
		for e in G.rooms[id].ents:
			if e.t=="save":
				n+=1
				if id=="L09": lamp=e
	ck("저장 등불 17곳 (잰 값 %d)"%n,n==17)
	if lamp==null:
		for id in G.rooms:
			for e in G.rooms[id].ents:
				if e.t=="save" and other=="": other=id; lamp=e
	else: other="L09"
	await m.enter(other,null,Vector2((lamp.x+1)*24,(lamp.y+1)*24)); await f(20)
	var en=null
	for e in m.room.ents.get_children():
		if e is Ent and e.t=="save": en=e
	G.s.coins=120; G.s.hp=2; m.rest(en); await f(10); ck("쉬면 체력이 찬다",int(G.s.hp)==int(G.s.maxhp)); ck("저장 파일이 생긴다",G.peek(2)!=null and int(G.peek(2).coins)==120)
	G.s.coins=300; await m.enter("L10",G.rooms["L10"].ex[0]); await f(40); var where:String=m.room.id; var at:Vector2=m.pl.safe; m.fx.coins=[]
	m.pl.inv=0; for i in 9: m.pl.inv=0; m.pl.stun=0; m.pl.hurt(1,1,true)
	ck("체력이 다하면 죽는다",m.pl.dead); await f(400)
	ck("마지막 등불에서 깬다 (지금 %s)"%m.room.id,m.room.id==other); ck("동전을 잃는다",int(G.s.coins)==0); ck("잃은 자리를 안다",G.s.lost.get("room","")==where); ck("체력이 찼다",int(G.s.hp)==int(G.s.maxhp))
	G.s.ab=5; G.set_flag("probe"); G.s.notes.append("clue_diary"); G.save(); var keep:=JSON.stringify(G.s); G.s=G.fresh(); ck("다시 읽는다",G.load_slot(2)); ck("읽은 내용이 같다",G.flag("probe") and int(G.s.ab)==5 and G.s.notes==["clue_diary"] and int(G.s.lost.coins)==300)
	await m.enter(where,null,at); await f(150); ck("그 자리에서 동전을 되찾는다 (%d)"%int(G.s.coins),int(G.s.coins)==300 and G.s.lost.is_empty())
	# 땅 모양이 다르던 예전 판(ver 1)의 저장: 등불 앞에서 잇고, 능력과 진행은 그대로, 떨어뜨린 동전은 돌아온다
	var old:=G.fresh(); old.ver=1; old.room=other; old.x=30.0; old.y=30.0; old.ab=3; old.coins=50; old.lost={room="L10",x=10.0,y=10.0,coins=70}; old.flags={began=true,crowbar=true,fell=true,s4=true}; old.seen={}; old.seen[other]="1"
	G.s=old; G.save(); G.s=G.fresh(); ck("예전 저장을 읽는다",G.load_slot(2)); await m.enter(G.s.room,null); await f(60)
	ck("등불 앞에서 잇는다",m.pl.position.distance_to(Vector2((lamp.x+1)*24,(lamp.y+1)*24))<60 and m.pl.ground); ck("능력과 동전이 남는다",int(G.s.ab)==3 and G.flag("fell") and int(G.s.coins)==120 and G.s.lost.is_empty() and int(G.s.ver)==3)
	G.erase(2); print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
