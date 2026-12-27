extends Node
## 동작이 실제로 재생되는지 잰다: 상태마다 맞는 자세가 나오고, 앉은 뒤 돌아오고, 디딘 발이 미끄러지지 않는다
var m; var bad:=0
func f(n:int)->void:
	for i in n: await get_tree().physics_frame
func k(c:int,d:bool)->void: var e:=InputEventKey.new(); e.physical_keycode=c; e.pressed=d; Input.parse_input_event(e)
func ok(b:bool,t:String)->void:
	print("통과 " if b else "실패 ",t); bad+=int(not b)
func sees(c:int,want:String,n:int)->bool:
	k(c,true); var r:=false
	for i in n: await f(1); r=r or m.pl.rig.key==want
	k(c,false); await f(40); return r
## 발목 자리(방 좌표)
func foot(n:String)->Vector2:
	var r:Rig=m.pl.rig; var p:Dictionary=r.parts[r.idx[n]]; var A:float=-p.y*Rig.ANK; var g:Vector3=r.bend[n]; var q:Vector2=Vector2(p.x,p.y)+r.off[n]+Vector2(0,A*.5).rotated(g.x)+Vector2(0,A*.5).rotated(g.y); return m.pl.position+Vector2(q.x*r.sz*r.face,q.y*r.sz)
func _ready()->void:
	m=G.m; G.s=G.fresh(); m.playing=true
	for q in ["began","crowbar","s4","fell"]: G.set_flag(q)
	G.s.room="V01"; await m.enter("V01",null); m.busy=false; await f(60); var pl=m.pl; var lamp=null
	for e in m.room.ents.get_children(): if e is Ent and e.t=="save": lamp=e
	ok(pl.rig.key=="","가만히 서기")
	ok(await sees(KEY_X,"swing",6),"휘두르기"); ok(await sees(KEY_A,"thrust",6),"찌르기"); ok(await sees(KEY_Z,"air",10),"뛰기"); ok(await sees(KEY_C,"dodge",6),"대시")
	k(KEY_RIGHT,true); await f(30); ok(pl.rig.key=="walk","걷기"); var slip:=[]; var steps:=0; var last:={}
	for i in 90:
		await f(1); steps+=int(pl.rig.up0!=last.get("u",pl.rig.up0)); last.u=pl.rig.up0
		for n in ["legF","legB"]:
			var q:=foot(n); if last.has(n) and absf(q.y-last[n].y)<.15 and absf(pl.position.y-q.y)<5.5: slip.append(absf(q.x-last[n].x)*60)
			last[n]=q
	k(KEY_RIGHT,false); slip.sort(); ok(slip.size()>20 and slip[slip.size()/2]<40,"디딘 발의 미끄러짐 %.0f px/s (몸 325), 표본 %d"%[slip[slip.size()/2] if slip.size() else -1.0,slip.size()]); ok(steps>=6,"1.5초에 %d걸음"%steps)
	pl.position=lamp.position+Vector2(30,0); await f(20); k(KEY_UP,true); await f(3); k(KEY_UP,false); await f(20); ok(pl.rig.key=="kneel" and pl.rig.off.body.y>8,"등불 앞에 앉기"); await f(60)
	ok(pl.rig.key=="" and absf(pl.rig.off.body.y)<3,"다시 일어서기"); k(KEY_LEFT,true); await f(20); ok(pl.rig.key=="walk" and pl.rig.scale.x<0,"일어선 뒤 왼쪽으로 걷기"); k(KEY_LEFT,false)
	print("동작 시험: 실패 ",bad); get_tree().quit(bad)
