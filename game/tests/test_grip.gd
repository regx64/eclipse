extends "res://tests/test_combo.gd"
## 손에 바로 붙는지: 벽에서 대시·공격·늦은 뛰기, 맞은 직후 입력, 돌아서기, 불씨 던지기, 화면 쏠림
func base(x:=60)->void:
	for q in ["up","down","heal"]: k(q,false)
	await still(); p.position=Vector2(x*24,60*24); p.vel=Vector2.ZERO; p.stun=0; p.inv=0; p.dash_cd=0; p.act=""; G.s.hp=5; G.s.em=99; await f(4)
func wall(side:=1)->void:
	await base(87 if side>0 else 73); k("right" if side>0 else "left",true); k("jump",true); await f(14); k("jump",false); await until(func(): return p.cling!=0,90); await f(3)
func _ready()->void:
	m=G.m; m.ui.skip_test=true; G.s=G.fresh()
	for q in ["began","crowbar","s4","fell","beat_lamplighter"]: G.set_flag(q)
	m.playing=true; m.busy=false; m.fade.color.a=0; await m.enter("V01",null); p=m.pl; plain(m.room)
	for y in range(30,60): m.room.fl[y*m.room.w+90]=5; m.room.fl[y*m.room.w+70]=5
	G.s.ab=1; var a:=0; var x:=0.0; var c:=0
	for s in [1,-1]:
		await wall(s); c=p.cling; x=p.position.x; await tap("dodge"); await until(func(): return p.dash_t<=0); ok(c==s and (x-p.position.x)*s>120,"벽 쪽을 누른 채 대시하면 벽에서 떨어져 나간다","%.1f칸"%((x-p.position.x)*s/24))
		for w in ["swing","thrust","heal"]:
			await wall(s); await tap(w); a=await until(func(): return p.act!="",10); ok(a>=0 and p.face==-s and p.cling==s and (p.reach().get_center().x-p.position.x)*s<0,"벽에 매달려 %s"%w,[a,p.face,p.cling]); await until(func(): return p.act==""); await f(2); ok(p.cling==s and p.face==s,"   끝나면 다시 벽을 본다")
	for e in [1,3,5,12]:
		await wall(); k("right",false); k("left",true); await until(func(): return p.cling==0); await f(e); await tap("jump"); ok((p.vel.y<-300)==(e<=5),"벽에서 떨어지고 %d프레임 뒤 뛰기"%e,"된다" if p.vel.y<-300 else "안 된다")
	await base(86); k("right",true); await f(6); k("jump",true); await until(func(): return p.cling!=0); ok(60*24-p.position.y>6.3*24,"뛰는 힘을 다 쓴 뒤에 벽에 붙는다","%.1f칸"%((60*24-p.position.y)/24))
	await base(86); k("right",true); await f(6); k("jump",true); k("up",true); await f(20); ok(p.cling!=0,"위를 누르고 있으면 바로 붙는다")
	await base(86); k("right",true); await f(6); await tap("jump",9); await tap("jump"); await f(1); ok(p.vel.x<0 and p.vel.y<-300,"올라가며 벽에 닿은 채 다시 뛰면 벽 뛰기",p.vel)
	G.s.ab=0
	for w in ["jump","dodge","swing"]:
		for e in [11,6,1]:
			await base(); p.hurt(1,-1); await until(func(): return p.stun<=e/60.0+.001); await tap(w,1); a=await until(func(): return p.jumping if w=="jump" else p.dash_t>0 if w=="dodge" else p.act=="swing",20); ok(a>=0,"맞고 굳은 동안 %s (풀리기 %d프레임 전)"%[w,e],"%d프레임 뒤"%a)
	for air in [false,true]:
		await base(); k("right",true)
		if air: k("jump",true)
		await f(20); k("right",false); k("left",true); a=await until(func(): return p.vel.x<-300); ok(a>=0 and a<=(8 if air else 6),"공중에서 돌아서기" if air else "땅에서 돌아서기","%d프레임"%a)
	await base(); k("right",true); await f(20); x=p.position.x; k("right",false); await f(12); ok(p.position.x-x<11,"손을 떼면 바로 멈춘다","%.0fpx"%(p.position.x-x))
	for h in [2,14,30]:
		await base(); k("jump",true); await f(8); k("heal",true); a=await until(func(): return p.act=="cast",10); await f(h); k("heal",false); ok(a>=0 and a<=2,"공중에서 불씨를 %d프레임 누르기"%h,"%d프레임 뒤"%a)
	await base(); k("jump",true); await f(6); await tap("swing"); await tap("heal"); a=await until(func(): return p.act=="cast",25); ok(a>=0,"치는 도중 누른 불씨","%d"%a)
	await base(); G.s.hp=2; k("heal",true); a=await until(func(): return G.s.hp>2,100); ok(a>0 and a<75,"땅에서는 그대로 회복","%d프레임"%a); k("heal",false)
	await base(); k("right",true); await f(3); k("right",false); await f(150); x=m.cpos.x; k("left",true); await f(3); k("left",false); await f(120); ok(absf(m.cpos.x-x)<20,"돌아서기만 하면 화면이 가만히 있다","%.0fpx"%absf(m.cpos.x-x))
	await base(20); k("right",true); await f(110); ok(m.cpos.x-p.position.x>50,"계속 달리면 앞을 비춘다","%.0fpx"%(m.cpos.x-p.position.x))
	print("끝 실패 ",bad); get_tree().quit(1 if bad else 0)
