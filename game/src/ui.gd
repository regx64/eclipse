class_name Ui extends CanvasLayer
## 화면 위의 모든 글과 메뉴. 한 노드의 _draw 에서 다 그린다.
const W:=1280.0; const H:=720.0; const INK:=Color(.018,.022,.036); const PALE:=Color(.90,.91,.95); const DIMC:=Color(.62,.65,.74); const GOLD:=Color(.96,.80,.52); const RED:=Color(1,.44,.40)
var cv:Control; var f:Font; var fb:Font; var hurt_t:=0.0; var em_t:=0.0; var em_v:=0.0; var coin_t:=0.0; var coin_v:=0.0; var boss=null; var bossv:=1.0; var dlg=null; var cur=null; var toasts:=[]; var hint_=null; var hinted:={}; var area=null; var voice_=null; var map_dirty:={}; var mtex:={}; var mapv=null; var pr=null; var hud:=1.0; var note_=null; var date=null; var cred=null; var titl:=0.0; var t:=0.0; var skip_test:=false; var hold:=0.0; var said:=[]; var test_pick:=-1; var auto:=false
const NAMEC:={"성현":Color(.74,.82,1),"은하":Color(1,.80,.62),"이수":Color(1,.90,.58),"덕순":Color(.86,.94,.76),"도만":Color(.94,.78,.96),"순임":Color(.72,.95,.92),"문해":Color(.66,.90,1),"진호":Color(.82,.76,1)}
var skippable:=false; var skip:=false; var skh:=0.0; var skt:=0.0; var card_=null; var goal_t:=0.0; var goal_=null   # 장면 건너뛰기, 장면 제목, 할 일
func _ready()->void:
	layer=30; process_mode=Node.PROCESS_MODE_ALWAYS; f=load("res://art/font/r.ttf"); fb=load("res://art/font/b.ttf"); cv=Control.new(); cv.set_anchors_preset(Control.PRESET_FULL_RECT); cv.mouse_filter=Control.MOUSE_FILTER_IGNORE; add_child(cv); cv.draw.connect(_paint)
# ---- 마우스와 손가락. 한 프레임만 살아 있다
var mpos:=Vector2(-99,-99); var tap:=false; var rtap:=false; var wheel:=0; var hov:=false; var drag:=Vector2.ZERO; var dragl:=0.0; var press:=false; var shut:=-1   # 창을 닫은 키가 같은 프레임에 다시 열지 않게
func _input(e:InputEvent)->void:
	if e is InputEventScreenTouch: G.touch=true
	elif e is InputEventKey:
		if e.pressed: G.touch=false
	elif e is InputEventMouseMotion:
		hov=true; mpos=e.position
		if press: drag+=e.relative; dragl+=e.relative.length()
	elif e is InputEventMouseButton:
		if e.device!=InputEvent.DEVICE_ID_EMULATION: G.touch=false
		mpos=e.position
		match e.button_index:
			MOUSE_BUTTON_LEFT:
				if e.pressed: press=not clear_() or skippable; dragl=0.0   # 놀이 중에 누른 손가락이 방금 연 메뉴를 닫지 않게
				elif press: press=false; tap=tap or dragl<24.0
			MOUSE_BUTTON_RIGHT: rtap=rtap or not e.pressed
			MOUSE_BUTTON_WHEEL_UP: wheel-=int(e.pressed)
			MOUSE_BUTTON_WHEEL_DOWN: wheel+=int(e.pressed)
func clear_()->bool: return cur==null and mapv==null and note_==null and dlg==null and date==null and cred==null
func hit(a:String)->bool: return Input.is_action_just_pressed(a)
func use_()->bool:
	"""가만히 서서 위를 눌러도 살핀다"""
	return hit("use") or (hit("up") and not _foe_near() and G.m.pl.ground and G.m.pl.act=="" and G.m.pl.dash_t<=0 and absf(G.m.pl.vel.x)<330 and not (G.m.pl.stun>0))
func _foe_near()->bool:
	"""적이 코앞이면 위 단추는 위로 치려는 것이다"""
	return G.m.room.foes.get_children().any(func(q): return q is Foe and not q.dead and q.position.distance_to(G.m.pl.position)<240)
func ok()->bool: return hit("use") or hit("jump") or hit("swing")
func back()->bool: return hit("pause") or hit("dodge") or hit("thrust")
func close()->void: cur=null; mapv=null; note_=null; titl=0.0
func frame()->Signal: return get_tree().process_frame
# ---- 글줄 나누기
func lay(s:String,fo:Font,sz:int,w:float)->Array:
	var out:=[]
	for para in s.split("\n"):
		var ln:=""
		for wd in para.split(" "):
			var n:=wd if ln=="" else ln+" "+wd
			if fo.get_string_size(n,0,-1,sz).x>w and ln!="": out.append(ln); ln=wd
			else: ln=n
		out.append(ln)
	return out
func tx(s:String,x:float,y:float,sz:=22,c:=PALE,al:=0,fo=null,sh:=true)->void:
	var F:Font=fo if fo else f; var w:=F.get_string_size(s,0,-1,sz).x; var X:=x-(w/2 if al==1 else w if al==2 else 0.0)
	if sh: cv.draw_string_outline(F,Vector2(X,y),s,0,-1,sz,5,Color(INK.r,INK.g,INK.b,c.a*.75))
	cv.draw_string(F,Vector2(X,y),s,0,-1,sz,c)
# ---- 대화
func say(who:String,s:String)->void:
	if skip_test: said.append(who+"|"+s); return
	dlg={w=who,l=lay(s,f,25,820),n=0.0,k=0.0,done=false,s=s}; var tot:=0; for q in dlg.l: tot+=q.length()
	await frame(); var ty:=0
	while true:
		if skip: break
		var dt:=get_process_delta_time(); dlg.k=min(1.0,dlg.k+dt*6); dlg.n+=dt*34
		if int(dlg.n)/3!=ty and dlg.n<tot: ty=int(dlg.n)/3; Snd.play("type",.13,1.0 if who!="은하" and who!="이수" and who!="문해" else 1.25)
		if dlg.n>=tot: dlg.done=true
		if auto and dlg.done and dlg.n>tot+22: break
		if ok() or tap:
			if dlg.done: break
			dlg.n=tot+1.0
		await frame()
	Snd.play("page",.25); dlg=null; shut=Engine.get_process_frames()
func card(a:String,b:String,d:=2.6)->void:
	"""검은 화면 한가운데 뜨는 장면 제목"""
	if skip_test: said.append("자막|"+a+" "+b); return
	card_=[a,b,d,d]
	while card_!=null and card_[2]>0 and not skip:
		if (ok() or tap) and card_[3]-card_[2]>.5: card_[2]=min(card_[2],.3)
		await frame(); card_[2]-=get_process_delta_time()
	card_=null
func voice(who:String,s:String,d:=5.5)->void:
	if skip_test: said.append(who+"|"+s)
	voice_={w=who,l=lay(s,f,26,900),t=d,d=d}
func toast(s:String)->void:
	toasts=toasts.filter(func(q): return q[0]!=s); toasts.append([s,3.2])
	if toasts.size()>3: toasts.pop_front()
func hint(s:String,d:=6.0)->void: hint_=[G.keys(s),d,d]
func hint_once(k:String,s:String)->void:
	if not hinted.has(k) or t-hinted[k]>25.0: hinted[k]=t; hint(s,5.0)
func enter_room(d:Dictionary,old:String)->void:
	# 지역 이름은 그 지역에 처음 들어갔을 때만 크게 뜬다
	var big:bool=old!=d.region and not G.flag("been_"+d.region); G.set_flag("been_"+d.region); var l:=3.2 if big else 2.2; area=[d.name,G.REGION[d.region] if big else "",l,l]; goal_t=7.0
func read(ti:String,s:String)->void:
	if skip_test: said.append("글|"+s); return
	note_={t=ti,l=lay(s.replace(" / ","\n"),f,24,640),k=0.0}; Snd.play("page",.7); await frame(); await frame()
	while true:
		note_.k=min(1.0,note_.k+get_process_delta_time()*4)
		if note_.k>=1.0 and (ok() or back() or tap or rtap): break
		await frame()
	note_=null; shut=Engine.get_process_frames(); Snd.play("page",.4,.8)
# ---- 고르기: items = [{t 글, d 설명, p 오른쪽 글, off 못 고름}]
func pick(ti:String,items:Array,o:={})->int:
	if skip_test: return test_pick
	cur={t=ti,i=items,s=o.get("sel",0),o=o,k=0.0}; await frame(); await frame(); var rep:=0.0; var acc:=0.0
	while cur!=null:
		var dt:=get_process_delta_time(); cur.k=min(1.0,cur.k+dt*5); var n:int=cur.i.size(); var d:=int(hit("down"))-int(hit("up"))
		if Input.is_action_pressed("down") or Input.is_action_pressed("up"):
			rep+=dt
			if rep>.42: rep-=.09; d=1 if Input.is_action_pressed("down") else -1
		else: rep=0.0
		if wheel!=0: d=signi(wheel)
		if n>11 and press: acc+=drag.y; if absf(acc)>30: d=-int(sign(acc)); acc=0.0
		if d!=0: cur.s=posmod(cur.s+d,n); Snd.play("menu",.4)
		var at:=-1; var go:=false; var out:=rtap
		if hov or tap: for i in n: if _row(i).has_point(mpos): at=i
		if at>=0 and at!=cur.s and (tap or n<=11): cur.s=at; Snd.play("menu",.4)
		if tap:
			if at<0: out=not o.get("title",false) and not _prect().has_point(mpos)
			elif o.has("side") and cur.i[at].has("p"):
				var x:float=_prect().end.x-52-f.get_string_size(cur.i[at].p,0,-1,20).x
				if mpos.x>x-30: o.side.call(at,1 if mpos.x>(x+_prect().end.x-52)/2 else -1); Snd.play("menu",.4)
			else: go=true
		if o.has("side"):
			var e:=int(hit("right"))-int(hit("left")); if e!=0: o.side.call(cur.s,e); Snd.play("menu",.4)
		if ok() or go:
			if cur.i[cur.s].get("off",false): Snd.play("clank",.3,.8)
			else: Snd.play("ok",.6); var r:int=cur.s; cur=null; await frame(); return r
		elif (back() or out) and not o.get("must",false): Snd.play("menu",.4,.8); cur=null; await frame(); return -1
		await frame()
	return -1
# ---- 첫 화면
func _prect()->Rect2: var h:float=184.0+mini(cur.i.size(),11)*42; return Rect2(W/2-370,H/2-h/2,740,h)
func _row(i:int)->Rect2:
	if cur.o.get("title",false): return Rect2(W/2-190,470+i*42-30,380,42)
	var n:int=cur.i.size(); var vis:=mini(n,11); var j:=i-clampi(cur.s-5,0,maxi(0,n-vis)); var r:=_prect()
	return Rect2(r.position.x+28,r.position.y+77+j*42,r.size.x-56,42) if j>=0 and j<vis else Rect2()
func open_title()->void:
	titl=.01; hud=0.0
	while titl>0:
		var any=null; for i in 3: if G.peek(i)!=null: any=i
		var it:=[]; if any!=null: it.append({t="이어 하기",k="c"})
		it.append_array([{t="새로 하기",k="n"},{t="설정",k="o"},{t="만든 이들",k="m"}]); if not OS.has_feature("web"): it.append({t="끝내기",k="q"})
		var r:int=await pick("",it,{must=true,title=true})
		if r<0: return
		match it[r].k:
			"c": var s:int=await slots(false); if s>=0: G.m.continue_game(s); return
			"n":
				var s:int=await slots(true); if s<0: continue
				if G.peek(s)!=null and (await pick("이 자리의 기록을 지우고 새로 시작할까요?",[{t="아니요"},{t="지우고 시작한다"}]))!=1: continue
				G.m.new_game(s); return
			"o": await options()
			"m": await credits(false)
			"q": get_tree().quit()
func slots(fresh:bool)->int:
	var it:=[]
	for i in 3:
		var d=G.peek(i); if d==null: it.append({t="%d.  비어 있음"%(i+1),off=not fresh}); continue
		var n:=0; for k in G.AB: n+=int((int(d.ab)&G.AB[k])!=0)
		it.append({t="%d.  %s"%[i+1,G.rooms[d.room].name],p="%d시간 %02d분"%[int(d.time)/3600,int(d.time)/60%60],d="%s   변한 곳 %d   방 %d / 151%s"%[G.REGION[G.rooms[d.room].region],n,d.seen.size(),"   끝까지 봄" if d.flags.has("ended") else ""]})
	return await pick("어느 자리에 기록할까요" if fresh else "어느 기록을 이을까요",it)
func options()->void:
	var bar:=func(v): return "■".repeat(int(round(v*10)))+"□".repeat(10-int(round(v*10)))
	var mk:=func(): return [{t="음악",p=bar.call(G.opt.music)},{t="효과음",p=bar.call(G.opt.sfx)},{t="화면 흔들림",p=bar.call(G.opt.shake)},{t="전체 화면",p="켬" if G.opt.full else "끔"},{t="자판 배치",p=["화살표식","WASD식"][int(G.opt.keys)]},{t="조작 보기"},{t="돌아가기"}]
	var side:=func(i,e):
		if i<3: var k:String=["music","sfx","shake"][i]; G.opt[k]=clamp(snappedf(G.opt[k]+e*.1,.1),0.0,1.0)
		elif i==3: G.opt.full=not G.opt.full
		elif i==4: G.opt.keys=1-int(G.opt.keys)
		G.save_opt(); cur.i=mk.call()
	var s:=0
	if OS.has_feature("web"): G.opt.full=DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN
	while true:
		s=await pick("설정",mk.call(),{side=side,sel=s,foot="왼쪽과 오른쪽으로 조절하거나 막대를 누른다"})
		if s<0 or s==6: return
		if s==3: G.opt.full=not G.opt.full; G.save_opt()
		if s==4: G.opt.keys=1-int(G.opt.keys); G.save_opt()
		if s==5: await controls()
func controls()->void:
	if G.touch: await read("조작","왼쪽 아래를 밀면 그쪽으로 걷는다. 벽과 물에서는 위아래로도 움직인다.\n아래로 밀며 뛰면 발판에서 내려간다.\n위로 밀며 휘두르면 위를 친다.\n오른쪽 단추로 뛰고, 휘두르고, 찌르고, 대시하고, 살핀다.\n공중에서 아래로 밀며 휘두르면 아래를 찍고 튀어 오른다.\n대시는 공중에서도 한 번 쓸 수 있다.\n불씨 단추를 누르고 있으면 몸이 낫고, 짧게 누르면 불씨를 던진다.\n오른쪽 위에 지도와 멈춤이 있다.\n \n글과 메뉴는 화면을 누르면 넘어간다."); return
	var a:=["화살표","Z 또는 스페이스","X 또는 J","A 또는 V","C 또는 Shift","S","위 화살표, E, Enter"] if int(G.opt.keys)==0 else ["W A S D","스페이스 또는 Z","J 또는 X","K 또는 V","L 또는 Shift","I 또는 F","W, E, Enter"]
	await read("조작","걷기   %s\n뛰기   %s     (짧게 누르면 낮게, 길게 누르면 높게)\n발판에서 내려가기   아래를 누르고 뛰기\n휘두르기   %s     (위를 누르면 위로, 공중에서 아래를 누르면 내려찍기)\n찌르기   %s\n대시   %s     (공중에서도 한 번. 땅을 밟거나 무언가를 내려찍으면 다시 쓸 수 있다)\n불씨   %s     (누르고 있으면 회복, 짧게 누르면 던지기)\n살피기, 말 걸기   %s\n지도   Tab 또는 M\n멈춤   Esc 또는 P\n \n게임패드도 쓸 수 있다. A 뛰기, X 휘두르기, Y 찌르기, RB 대시, LB 불씨, B 살피기\n자판 배치는 설정에서 바꾼다."%a)
func pause_menu()->void:
	G.m.pause(true); var s:=0
	while true:
		s=await pick("잠시 멈춤",[{t="계속하기"},{t="지도"},{t="모은 글"},{t="몸의 변화"},{t="부적",p="%d / %d"%[G.s.charms.size(),G.CHARM.size()]},{t="설정"},{t="마지막 등불로 돌아가기",d="가진 동전은 그대로다. 길이 막혔을 때 쓴다.",off=G.m.busy or (G.m.boss and G.m.boss.on)},{t="첫 화면으로",d="마지막으로 저장된 곳에서 이어진다."}],{sel=s,foot="할 일   "+G.goal()[2]})
		match s:
			-1,0: G.m.pause(false); return
			1: await map()
			2: await library()
			3: await body_()
			4: await charms()
			5: await options()
			6: G.m.pause(false); G.m.slain={}; G.m.warp(G.s.room,null); return
			7: G.save(); G.m.pause(false); await G.m.fade_to(1.0,.5); G.m.title(); return
func body_()->void:
	var it:=[]; for k in G.AB: if G.has(k): it.append({t=G.AB_NAME[k],d=G.keys(G.AB_HELP[k]),p="변했다"})
	if it.size()<6: it.append({t="아직 사람인 곳  %d"%(6-it.size()) if it.size()>0 else "아직 사람 그대로다",d="",off=true})
	while (await pick("몸의 변화",it,{sel=0}))>=0: pass
## 부적: 등불 곁에서만 묶고 푼다
func at_lamp()->bool: return G.m.room.ents.get_children().any(func(e): return e is Ent and e.t=="save" and e.position.distance_to(G.m.pl.position)<150)
func charms()->void:
	var s:=0
	while true:
		var it:=[]; var lamp:=at_lamp(); var room:int=G.s.knots-G.knots_used()
		for k in G.CHARM:
			var q:Array=G.CHARM[k]; var own:bool=G.s.charms.has(k); var w:bool=G.on(k);
			it.append({t=q[0],k=k,d=q[2]+("" if lamp else "   (등불 곁에서만 갈아 낀다)"),p="묶음" if w else "",kn=[q[1],w],ic="c_"+k} if own else {t="?",k="",d="아직 얻지 못했다.",p="",off=true})
		s=await pick("부적    매듭 %d / %d"%[G.knots_used(),G.s.knots],it,{sel=s}); if s<0: return
		var c:String=it[s].k
		if not lamp: Snd.play("clank",.3,.8); toast("등불 곁에서만 갈아 낄 수 있다")
		elif G.on(c): G.s.worn.erase(c); G.save()
		elif G.CHARM[c][1]<=room: G.s.worn.append(c); Snd.play("ok",.7,1.3); G.save()
		else: Snd.play("clank",.3,.8); toast("매듭이 모자란다")
func library()->void:
	if G.s.notes.is_empty(): await read("모은 글","아직 주운 글이 없다."); return
	var s:=0
	while true:
		var it=G.s.notes.map(func(k): return {t=G.notes[k].title,p={clue="단서",log="일지"}.get(G.notes[k].kind,"")} if G.notes.has(k) else {t="진호의 편지"}); s=await pick("모은 글",it,{sel=s}); if s<0: return
		var k:String=G.s.notes[s]
		if G.notes.has(k): await read(G.notes[k].title,G.notes[k].text)
		else: await read("진호의 편지","\n".join(G.scenes.letter.parts[0].l.map(func(q): return q.t)))
# ---- 지도
func _mroom(id:String)->Texture2D:
	if mtex.has(id) and not map_dirty.has(id): return mtex[id]
	map_dirty.erase(id); var r=G.rooms[id]; var w:=int(r.w); var h:=int(r.h); var g:=Marshalls.base64_to_raw(r.g).decompress(w*h,FileAccess.COMPRESSION_DEFLATE); var W2:=(w+1)/2; var H2:=(h+1)/2; var im:=Image.create(W2+2,H2+2,false,Image.FORMAT_RGBA8); var s:String=G.s.seen[id]; var bw:=int(ceil(w/10.0)); var c:Color=G.TINT[r.region]; var asc:bool=G.flag("rescued") and r.asc.size()>0
	if asc: c=Color(1,.48,.44)
	var fillc:=Color(c.r*.34,c.g*.36,c.b*.42,.92); var plat:=Color(c.r*.62,c.g*.64,c.b*.70,1); var wat:=Color(c.r*.25,c.g*.45,c.b*.55,.92); var eye:bool=G.has("eye")
	var solid:=func(x:int,y:int)->bool:
		if x<0 or y<0 or x>=w or y>=h: return false
		var v:=g[y*w+x]&15; return v==1 or v==8 or v==4 or (v==6 and not eye)
	for y in H2:
		for x in W2:
			var cx:=x*2; var cy:=y*2
			if s[min(cy/8,int(ceil(h/8.0))-1)*bw+min(cx/10,bw-1)]=="0": continue
			if solid.call(cx,cy):
				for q in [Vector2i(2,0),Vector2i(-2,0),Vector2i(0,2),Vector2i(0,-2)]:
					if cx+q.x>=0 and cx+q.x<w and cy+q.y>=0 and cy+q.y<h and not solid.call(cx+q.x,cy+q.y): im.set_pixel(x+1,y+1,c); break
			else: var v:=g[cy*w+cx]; var v2:=g[min(cy+1,h-1)*w+cx]&15; im.set_pixel(x+1,y+1,plat if (v&15)==2 or v2==2 else wat if v&0x10 else fillc)
	mtex[id]=ImageTexture.create_from_image(im); return mtex[id]
func map()->void:
	var r=G.m.room; var p:=Vector2(r.d.ox+G.m.pl.position.x/24,r.d.oy+G.m.pl.position.y/24); mapv={c=p,z=2.2,p=p,k=0.0,g=G.goal(),x=G.route(G.m.room.id,G.goal()[1])}; Snd.play("page",.6); await frame(); await frame()
	while mapv!=null:
		var dt:=get_process_delta_time(); mapv.k=min(1.0,mapv.k+dt*5); mapv.c+=Vector2(Input.get_axis("left","right"),Input.get_axis("up","down"))*dt*620/mapv.z
		if hit("swing"): mapv.z=min(4.4,mapv.z*1.4)
		if hit("thrust"): mapv.z=max(.36,mapv.z/1.4)
		if press: mapv.c-=drag/mapv.z
		if wheel!=0: mapv.z=clamp(mapv.z*pow(1.2,-wheel),.36,4.4)
		if tap and mpos.y>H-64:
			if mpos.x>W*.72: break
			elif mpos.x>W*.5: mapv.z=max(.36,mapv.z/1.4)
			elif mpos.x>W*.3: mapv.z=min(4.4,mapv.z*1.4)
		if tap and mpos.y>94 and mpos.y<H-64: _pin((mpos-Vector2(W,H)/2)/mapv.z+mapv.c)
		elif hit("heal"): _pin(mapv.c)
		if hit("map") or hit("pause") or hit("use") or hit("dodge") or hit("jump") or rtap: break
		await frame()
	mapv=null; shut=Engine.get_process_frames(); Snd.play("page",.4,.8)
## 지도에 직접 찍는 표시. 같은 자리를 다시 누르면 모양이 바뀌고, 셋을 다 돌면 지워진다
const PINC:=[Color(.95,.42,.36),Color(.50,.78,.98),Color(.98,.86,.50)]
func _pin(p:Vector2)->void:
	for q in G.s.pins:
		if Vector2(q[0],q[1]).distance_to(p)*mapv.z>20: continue
		q[2]=int(q[2])+1
		if q[2]>=PINC.size(): G.s.pins.erase(q); Snd.play("page",.3,1.3)
		else: Snd.play("menu",.4,1.0+.15*q[2])
		return
	if G.s.pins.size()>=60: Snd.play("clank",.3,.8); return
	G.s.pins.append([snappedf(p.x,.1),snappedf(p.y,.1),0]); Snd.play("ok",.5,1.3)
func _map()->void:
	var k:float=mapv.k; cv.draw_rect(Rect2(0,0,W,H),Color(.012,.015,.027,.94*k)); var z:float=mapv.z; var c:Vector2=mapv.c; var cen:={}; var nm:=[]; var here:String=G.m.room.id
	for id in G.s.seen:
		var r=G.rooms[id]; var R:=Rect2(W/2+(r.ox-c.x-2)*z,H/2+(r.oy-c.y-2)*z,(int(r.w+1)/2+2)*2*z,(int(r.h+1)/2+2)*2*z)
		if not cen.has(r.region): cen[r.region]=[Vector2.ZERO,0]
		cen[r.region][0]+=Vector2(r.ox+r.w/2,r.oy+r.h/2); cen[r.region][1]+=1
		if not R.intersects(Rect2(0,0,W,H)): continue
		cv.draw_texture_rect(_mroom(id),R,false,Color(1,1,1,k)); var s:String=G.s.seen[id]; var bw:=int(ceil(r.w/10.0))
		if z>.8:
			for e in r.ents:
				if e.t in["save","station","shop"] and s[int(e.y)/8*bw+int(e.x)/10]=="1": _icon(e.t,Vector2(W/2+(r.ox+e.x+1-c.x)*z,H/2+(r.oy+e.y-2-c.y)*z),clamp(z*.42,.7,1.3))
		if z>=1.5: nm.append([id==here,r.name,R])
		for i in r.ex.size():
			var e=r.ex[i]; var to_:Vector2={L=Vector2(-1,0),R=Vector2(1,0),U=Vector2(0,-1),D=Vector2(0,1)}[e.dir]; var ec:=Vector2(e.rect[0]+e.rect[2]*.5,e.rect[1]+e.rect[3]*.5); var q:=Vector2(W/2+(r.ox+ec.x-c.x)*z,H/2+(r.oy+ec.y-c.y)*z)
			if id==here and mapv.x!=null and int(mapv.x)==i: _way(q+to_*(8+3*sin(t*5)),to_,GOLD,9.0)
			elif not G.s.seen.has(e.to) and s[clampi(int(ec.y)/8,0,int(ceil(r.h/8.0))-1)*bw+clampi(int(ec.x)/10,0,bw-1)]=="1": _way(q+to_*5,to_,PALE,6.0)      # 아직 안 가 본 문
	nm.sort_custom(func(a,b): return a[0] and not b[0]); var used:=[]
	for q in nm:
		var sz:=17 if q[0] else 15; var nw:=f.get_string_size(q[1],0,-1,sz).x; var o:Vector2=q[2].get_center(); var nr:=Rect2(o.x-nw/2-4,o.y-14,nw+8,22)
		if (nw>q[2].size.x*1.15 and not q[0]) or used.any(func(u): return u.intersects(nr)): continue
		used.append(nr); tx(q[1],o.x,o.y+3,sz,Color(PALE,(1.0 if q[0] else .85)*k),1)
	if z<1.5: for g in cen: var q:Vector2=(cen[g][0]/cen[g][1]-c)*z+Vector2(W,H)/2; tx(G.REGION[g],q.x,q.y,26 if z>.6 else 22,Color(G.TINT[g],k),1,fb)
	if G.s.lost.has("room"): var r=G.rooms[G.s.lost.room]; var q:=Vector2(W/2+(r.ox+G.s.lost.x/24-c.x)*z,H/2+(r.oy+G.s.lost.y/24-c.y)*z); cv.draw_texture_rect(Room.glow_tex(),Rect2(q-Vector2(13,13),Vector2(26,26)),false,Color(.7,.84,1,.95))
	for q in G.s.pins:
		var o:=Vector2(W,H)/2+(Vector2(q[0],q[1])-c)*z; var pc:=Color(PINC[int(q[2])],k); cv.draw_circle(o,2.6,Color(INK,k)); cv.draw_line(o,o-Vector2(0,13),Color(INK,k),4.2,true); cv.draw_line(o,o-Vector2(0,13),pc,1.8,true); var u:=o-Vector2(0,20); cv.draw_circle(u,10.5,Color(INK,k)); cv.draw_arc(u,9,0,TAU,24,pc,1.6,true)
		match int(q[2]):
			0: cv.draw_line(u-Vector2(3.6,3.6),u+Vector2(3.6,3.6),pc,2.0,true); cv.draw_line(u-Vector2(3.6,-3.6),u+Vector2(3.6,-3.6),pc,2.0,true)
			1: tx("?",u.x,u.y+5.5,15,pc,1,fb,false)
			_: cv.draw_colored_polygon(PackedVector2Array([u-Vector2(0,5.4),u+Vector2(5,0),u+Vector2(0,5.4),u-Vector2(5,0)]),pc)
	if not G.touch: for d in [Vector2(1,0),Vector2(-1,0),Vector2(0,1),Vector2(0,-1)]: cv.draw_line(Vector2(W,H)/2+d*5,Vector2(W,H)/2+d*11,Color(PALE,.7*k),1.4,true)
	var pp:Vector2=(mapv.p-c)*z+Vector2(W,H)/2; var b:=6+1.5*sin(t*5); cv.draw_circle(pp,b+3,INK); cv.draw_circle(pp,b,Color(1,1,1)); cv.draw_arc(pp,b+7,0,TAU,24,Color(1,1,1,.5),1.5,true)
	var gr=G.rooms[mapv.g[1]]; var gp:=Vector2(W/2+(gr.ox+gr.w*.5-c.x)*z,H/2+(gr.oy+gr.h*.5-c.y)*z); var gi:=Vector2(clampf(gp.x,40,W-40),clampf(gp.y,96,H-84)); cv.draw_arc(gi,12+2*sin(t*4),0,TAU,28,Color(GOLD,k),2.2,true); cv.draw_circle(gi,4,Color(GOLD,k))
	if gi!=gp: _way(gi+(gp-gi).normalized()*24,(gp-gi).normalized(),GOLD,7.0)
	cv.draw_rect(Rect2(0,58,W,34),Color(INK,.94)); tx("할 일   "+mapv.g[2],40,81,18,GOLD); tx("빈 화살표  안 가 본 문      금빛  할 일로 가는 문",W-40,81,16,DIMC,2)
	cv.draw_rect(Rect2(0,0,W,58),Color(INK,.96)); tx("지도",40,40,28,PALE,0,fb); tx("지나온 방 %d / 151"%G.s.seen.size(),W-40,38,20,DIMC,2); cv.draw_rect(Rect2(0,H-44,W,44),Color(INK,.96)); for q in ([["끌어서 움직이고 눌러서 표시",.16],["크게",.40],["작게",.60],["닫기",.84]] if G.touch else [["%s, 끌기로 움직인다"%("W A S D" if int(G.opt.keys)==1 else "화살표"),.14],["크게  "+G.KNAME.swing,.38],["작게  "+G.KNAME.thrust,.53],["표시  "+G.KNAME.heal+", 누르기",.71],["닫기  Tab",.89]]): tx(q[0],W*q[1],H-16,18,DIMC if q[1]<.2 else PALE,1)
func _way(p:Vector2,d:Vector2,c:Color,r:float)->void:
	"""한쪽을 가리키는 작은 세모"""
	var n:=Vector2(-d.y,d.x); var q:=PackedVector2Array([p+d*r,p-d*r*.5+n*r*.8,p-d*r*.5-n*r*.8]); cv.draw_circle(p,r+4,Color(INK,.7))
	if c==GOLD: cv.draw_colored_polygon(q,c)
	else: q.append(q[0]); cv.draw_polyline(q,c,1.6,true)
func _icon(n:String,p:Vector2,s:float)->void:
	cv.draw_circle(p,9*s,INK)
	match n:
		"save": cv.draw_circle(p,5.5*s,GOLD); cv.draw_arc(p,8*s,0,TAU,20,GOLD,1.2,true)
		"station": cv.draw_rect(Rect2(p-Vector2(5,5)*s,Vector2(10,7)*s),Color(.72,.95,.92)); cv.draw_circle(p+Vector2(-3,4)*s,2*s,Color(.72,.95,.92)); cv.draw_circle(p+Vector2(3,4)*s,2*s,Color(.72,.95,.92))
		"shop": cv.draw_colored_polygon(PackedVector2Array([p+Vector2(-7,3)*s,p+Vector2(0,-6)*s,p+Vector2(7,3)*s]),Color(.94,.78,.96))
# ---- 날짜 적기
func ask_date()->Array:
	var au:=0.0; if skip_test: return [1,1]
	date={v=[1,1],s=0,k=0.0}
	await frame(); await frame()
	while true:
		date.k=min(1.0,date.k+get_process_delta_time()*2); var d:=int(hit("up"))-int(hit("down")); var e:=int(hit("right"))-int(hit("left"))
		if e!=0: date.s=clampi(date.s+e,0,1); Snd.play("menu",.4)
		if d!=0: date.v[date.s]=posmod(date.v[date.s]-1+d,12 if date.s==0 else 30)+1; Snd.play("dial",.3,1.4)
		au+=get_process_delta_time()
		if auto and au>4.0: break
		if tap and date.k>=1.0:
			if mpos.y>H/2+90: break
			for i in 2: if absf(mpos.x-(W/2-119+i*210))<90: date.s=i; date.v[i]=posmod(date.v[i]-1+(1 if mpos.y<H/2 else -1),12 if i==0 else 30)+1; Snd.play("dial",.3,1.4)
		if ok() and date.k>=1.0:
			if date.s==0: date.s=1; Snd.play("menu",.4)
			else: break
		await frame()
	Snd.play("page"); var r:Array=date.v; date=null; return r
# ---- 끝맺음
func credits(end:bool)->void:
	if skip_test: return
	var L:=[["Eclipse",40,GOLD],["",20,PALE],["기획과 이야기",20,DIMC],["regx64",26,PALE],["",20,PALE],["코드, 그림, 지도",20,DIMC],["Claude",26,PALE],["",30,PALE],["음악",20,DIMC],["모든 곡은 퍼블릭 도메인 녹음(Musopen)이다",20,PALE],["",14,PALE]]
	var seen:={}
	for ln in FileAccess.get_file_as_string("res://audio/MUSIC_RIGHTS.md").split("\n"):
		if ln.begins_with("| mus/"): var c:=ln.split("|"); var s:=c[3].strip_edges().get_slice(" (",0)+", "+c[4].strip_edges().replace("♭","b"); if not seen.has(s): seen[s]=1; L.append([s,18,PALE])
	L.append_array([["",30,PALE],["글꼴",20,DIMC],["고운바탕 (SIL Open Font License 1.1)",20,PALE],["",14,PALE],["엔진",20,DIMC],["Godot Engine (MIT License)",20,PALE]])
	if end: L.append_array([["",60,PALE],["이 이야기를 끝까지 지켜봐 주셔서 고맙습니다.",24,PALE]])
	cred={l=L,y=0.0,k=0.0,h=0.0}; for q in L: cred.h+=q[1]*1.9
	await frame(); await frame()
	while cred.y<cred.h+(H*.5 if end else H*.9):
		var dt:=get_process_delta_time(); cred.k=min(1.0,cred.k+dt); cred.y+=dt*(46 if not Input.is_action_pressed("jump") else 260)
		if back() or tap or rtap or (ok() and not hit("jump")): break
		await frame()
	cred=null
# ---- 매 프레임
func _process(dt:float)->void:
	t+=dt; var m=G.m; var play:bool=m!=null and m.playing and m.pl!=null and not m.stage.visible; hud=move_toward(hud,1.0 if play and not m.busy and dlg==null else .0,dt*4); hurt_t=max(0.0,hurt_t-dt*1.8); coin_t=max(0.0,coin_t-dt); em_t=max(0.0,em_t-dt); em_v=lerp(em_v,float(G.s.em),min(1.0,dt*8)); coin_v=lerp(coin_v,float(G.s.coins),min(1.0,dt*9))
	if boss!=null: bossv=lerp(bossv,float(boss[1]),min(1.0,dt*6))
	else: bossv=1.0
	for i in range(toasts.size()-1,-1,-1): toasts[i][1]-=dt; if toasts[i][1]<=0: toasts.remove_at(i)
	if hint_: hint_[1]-=dt; if hint_[1]<=0: hint_=null
	if area: area[2]-=dt; if area[2]<=0: area=null
	if voice_: voice_.t-=dt; if voice_.t<=0: voice_=null
	if skippable:
		skt=max(0.0,skt-dt*.5); var dn:=Input.is_action_pressed("pause") or (G.touch and press); skh=skh+dt if dn else 0.0
		if dn: skt=2.0
		if skh>.8 and not skip: skip=true; skippable=false; Snd.play("page",.5)
	else: skh=0.0
	if play:
		goal_t=max(0.0,goal_t-dt*float(hud>.9)); var g:=G.goal()
		if goal_==null or goal_[0]!=g[0]: goal_t=7.0
		goal_=g
	pr=null
	if play and not m.busy and cur==null and mapv==null and note_==null and dlg==null and not get_tree().paused and not m.pl.dead and not m.trans and Engine.get_process_frames()!=shut:
		if not (m.boss and m.boss.on):
			var best=null; var bd:=9e9
			for e in m.room.ents.get_children():
				if not (e is Ent): continue
				if e.t=="puzzle":
					var i:int=e.puzzle_near(m.pl); if i>=0: pr=[e.position+Vector2(e.LX[i],-96),["해 원판을 돌린다","달 원판을 돌린다","교점을 돌린다"][i]]; if use_(): e.turn_dial(i)
				elif e.near(m.pl): var d:float=absf(e.position.x-m.pl.position.x); if d<bd: bd=d; best=e
			if best!=null and pr==null: pr=[best.position+Vector2(0,{save=-150,station=-160,shop=-150,npc=-100,engine=-200,door=-160,cage=-150}.get(best.t,-58)),best.pr]; if use_() and m.pl.ground: best.use()
		if hit("pause"): pause_menu()
		elif hit("map"): m.pause(true); map_()
	tap=false; rtap=false; wheel=0; hov=false; drag=Vector2.ZERO; cv.queue_redraw()
func map_()->void: await map(); G.m.pause(false)
func _paint()->void:
	if titl>0: _title()
	if hud>0.01 and G.m.pl: _hud()
	if boss!=null and hud>.01: _bossbar()
	if area and cur==null and mapv==null: _area()
	if voice_: var a:float=clamp(min(voice_.t,(voice_.d-voice_.t)*2),0,1); for i in voice_.l.size(): tx(voice_.l[i],W/2,66+i*36,28,Color(1,.94,.86,a),1,fb)
	if pr and hud>.3 and dlg==null and not (area and area[1]!="" and area[2]>.8): _prompt()
	var y:=150.0
	for q in toasts if cur==null else []: var a:float=clamp(min(q[1]*2,(3.2-q[1])*4),0,1); tx(q[0],W/2,y,21,Color(GOLD,a),1); y+=32
	if hint_ and dlg==null and cur==null: var a:float=clamp(min(hint_[1]*2,(hint_[2]-hint_[1])*4),0,1); var ls:=lay(hint_[0],f,20,860); for i in ls.size(): tx(ls[i],W/2,H-(64 if boss==null else 112)+(i-ls.size()+1)*28,20,Color(PALE,a),1)
	if date: _date()
	if mapv: _map()
	if cur:
		_menu(); y=44.0
		for q in toasts: tx(q[0],W/2,y,21,Color(GOLD,clamp(q[1]*2,0,1)),1); y+=30
	if note_: _note()
	if dlg: _dlg()
	if cred: _cred()
	if card_: var a:float=clamp(min(card_[2]*2.2,(card_[3]-card_[2])*2.2),0,1); tx(card_[0],W/2,H*.47,40,Color(PALE,a),1,fb,false); tx(card_[1],W/2,H*.47+44,21,Color(DIMC,a),1,null,false)
	if skippable and skt>0:
		var a:=clampf(skt,0,1)*.8; tx("화면을 누르고 있으면 건너뛴다" if G.touch else "Esc를 누르고 있으면 건너뛴다",W-66,40,17,Color(DIMC,a),2); cv.draw_arc(Vector2(W-44,34),9,0,TAU,24,Color(DIMC,a*.4),2.0,true)
		if skh>0: cv.draw_arc(Vector2(W-44,34),9,-PI/2,-PI/2+TAU*minf(1.0,skh/.8),24,GOLD,2.6,true)
	if hurt_t>0: for i in 4: cv.draw_rect(Rect2(i*7,i*7,W-i*14,H-i*14),Color(.8,.05,.08,hurt_t*.16*(4-i)/4),false,16)
func _hud()->void:
	var a:=hud; var n:int=G.s.maxhp; var x0:=50.0
	if G.flag("crowbar"): x0=104.0; _lamp(Vector2(50,52),a)
	for i in n:
		var p:=Vector2(x0+i*33,48); var on:bool=i<G.s.hp; cv.draw_circle(p,13,Color(INK,.8*a)); cv.draw_arc(p,13,0,TAU,28,Color(.80,.84,.95,(.85 if on else .30)*a),1.6,true)
		if on:
			var u:=1.0+.06*sin(t*3+i); var fl:PackedVector2Array=[]; for j in 13: var g:=j/12.0*TAU; fl.append(p+Vector2(sin(g)*6.2*(1.0-.5*max(0.0,cos(g))),-cos(g)*8.4*u+1.5))
			cv.draw_texture_rect(Room.glow_tex(),Rect2(p-Vector2(24,24),Vector2(48,48)),false,Color(1,.7,.35,.33*a)); cv.draw_colored_polygon(fl,Color(1,.84,.56,a) if G.s.hp>1 else Color(1,.45,.38,a*(.65+.35*sin(t*7))))
	cv.draw_texture_rect(G.tex("props/coin.webp"),Rect2(x0-28,60,56,56),false,Color(1,1,1,a)); tx(str(int(round(coin_v))),x0+26,96,23,Color(GOLD if coin_t>0 else PALE,a),0,fb)
	if goal_ and boss==null and not (G.m.chase and G.m.chase.on) and goal_t>0 and not (area and area[1]!=""):
		var ga:=a*clampf(minf(goal_t,(7.0-goal_t)*2.0),0,1); tx(goal_[2],W-40,96 if G.touch else 50,19,Color(PALE,ga*.95),2); tx("할 일",W-40-f.get_string_size(goal_[2],0,-1,19).x-14,96 if G.touch else 50,16,Color(GOLD,ga),2)
## 불씨를 담는 등. 셋으로 나뉜 눈금 하나가 한 번 쓸 만큼이다
func _lamp(p:Vector2,a:float)->void:
	var R:=23.0; var u:=clampf(em_v/99.0,0,1); var xt:int=(G.emax()-99)/33
	for i in xt: var q:=p+Vector2((i-(xt-1)*.5)*9.5,R+11); cv.draw_circle(q,4.4,Color(INK,.8*a)); cv.draw_circle(q,3.0,Color(1,.74,.40,a) if G.s.em>=132+i*33 else Color(.45,.47,.58,.7*a))
	var rdy:bool=G.s.em>=33; cv.draw_circle(p,R+3,Color(INK,.82*a))
	if u>.005:
		if rdy: cv.draw_texture_rect(Room.glow_tex(),Rect2(p-Vector2(46,46),Vector2(92,92)),false,Color(1,.62,.28,(.30+.06*sin(t*3)+.3*em_t)*a))
		var y:=int(R-2.0*R*u); var c:=Color(1,.74,.40,.95*a) if rdy else Color(.72,.46,.30,.8*a)
		for i in range(maxi(y,-22),22): var w:=sqrt((R-1.2)*(R-1.2)-i*i); cv.draw_rect(Rect2(p.x-w,p.y+i,w*2,1.05),Color(c,c.a*(.45+.3*sin(t*4)*.5 if i==y else 1.0)))
	for i in [1,2]: var yy:float=R-2.0*R*i/3.0; var w:=sqrt(R*R-yy*yy); for d in [-1,1]: cv.draw_line(p+Vector2(d*w,yy),p+Vector2(d*(w-6),yy),Color(.02,.024,.04,.9*a),1.6)
	cv.draw_arc(p,R+1,0,TAU,40,Color(1,.86,.6,.95*a) if rdy else Color(.80,.84,.95,.6*a),1.8,true); cv.draw_line(p+Vector2(-8,-R-5),p+Vector2(8,-R-5),Color(.80,.84,.95,.7*a),2.0,true); cv.draw_arc(p+Vector2(0,-R-6),5,PI,TAU,12,Color(.80,.84,.95,.7*a),1.6,true)
func _bossbar()->void:
	var a:=hud; var w:=620.0; var x:=W/2-w/2; var y:=H-52.0; tx(boss[0],W/2,y-14,21,Color(PALE,a),1,fb); cv.draw_rect(Rect2(x-3,y-3,w+6,12),Color(INK,.85*a)); cv.draw_rect(Rect2(x,y,w*bossv,6),Color(1,1,1,.5*a)); cv.draw_rect(Rect2(x,y,w*boss[1],6),Color(.92,.36,.33,a) if not boss.size()>2 else Color(1,.86,.62,a)); cv.draw_line(Vector2(x-14,y+3),Vector2(x-3,y+3),Color(PALE,a),1.5); cv.draw_line(Vector2(x+w+3,y+3),Vector2(x+w+14,y+3),Color(PALE,a),1.5)
func _area()->void:
	var a:float=clamp(min(area[2],(area[3]-area[2])*1.6),0,1)
	if area[1]!="": tx(area[1],W/2,H*.30,36,Color(PALE,a),1,fb); var l:=170*ease(clamp((area[3]-area[2])*1.2,0,1),.4); cv.draw_line(Vector2(W/2-l,H*.30+22),Vector2(W/2+l,H*.30+22),Color(PALE,a*.7),1.4,true); tx(area[0],W/2,H*.30+50,20,Color(PALE,a*.85),1)
	else: tx(area[0],W-44,H-40,22,Color(PALE,a*.85),2)
func _prompt()->void:
	var q:Vector2=G.m.get_viewport().get_canvas_transform()*pr[0]; q.x=clamp(q.x,120,W-120); q.y=clamp(q.y,90,H-60); var s:String=pr[1]; var w:=f.get_string_size(s,0,-1,19).x+34; cv.draw_rect(Rect2(q.x-w/2-10,q.y-22,w+20,32),Color(INK,.72)); cv.draw_rect(Rect2(q.x-w/2-4,q.y-17,22,22),Color(PALE,.9)); if G.touch: cv.draw_circle(Vector2(q.x-w/2+7,q.y-6),5,INK)
	elif int(G.opt.keys)==1: tx("W",q.x-w/2+7,q.y,15,INK,1,fb,false)
	else: var ar:=Vector2(q.x-w/2+7,q.y-6); cv.draw_line(ar+Vector2(0,7),ar+Vector2(0,-5),INK,2.4,true); cv.draw_polyline([ar+Vector2(-5,-1),ar+Vector2(0,-7),ar+Vector2(5,-1)],INK,2.4,true)
	tx(s,q.x-w/2+28,q.y+1,19,PALE)
func _panel(r:Rect2,a:=1.0)->void:
	cv.draw_rect(r,Color(INK,.93*a)); cv.draw_rect(r.grow(-7),Color(.74,.78,.90,.30*a),false,1.2)
	for q in [r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)]: var d:Vector2=(r.get_center()-q).sign(); var p:Vector2=q+d*7; cv.draw_colored_polygon(PackedVector2Array([p+Vector2(0,-5),p+Vector2(5,0),p+Vector2(0,5),p+Vector2(-5,0)]),Color(GOLD,.9*a))
func _dlg()->void:
	var k:float=ease(dlg.k,.4); var h=88.0+dlg.l.size()*38; var r:=Rect2(180,H-36-h+(1-k)*20,W-360,h); _panel(r,k); var c:Color=NAMEC.get(dlg.w,PALE); var y:=r.position.y+42
	if dlg.w!="": tx(dlg.w,r.position.x+46,y,22,Color(c,k),0,fb); cv.draw_line(Vector2(r.position.x+46,y+11),Vector2(r.position.x+150,y+11),Color(c,.5*k),1.2)
	var n:=int(dlg.n); y+=44
	for l in dlg.l: if n>0: tx(l.substr(0,n),r.position.x+46,y,25,Color(PALE,k)); n-=l.length(); y+=38
	if dlg.done: var p:=Vector2(r.end.x-38,r.end.y-26+3*sin(t*5)); cv.draw_colored_polygon(PackedVector2Array([p+Vector2(-7,-4),p+Vector2(7,-4),p+Vector2(0,6)]),GOLD)
func _note()->void:
	var k:float=ease(note_.k,.4); var h:float=150+note_.l.size()*37; cv.draw_rect(Rect2(0,0,W,H),Color(0,0,.01,.5*k)); var r:=Rect2(W/2-390,H/2-h/2+(1-k)*24,780,h); cv.draw_rect(r,Color(.87,.84,.76,.97*k)); cv.draw_rect(r.grow(-9),Color(.36,.32,.28,.6*k),false,1.4); var ic:=Color(.10,.09,.12,k); tx(note_.t,W/2,r.position.y+58,26,ic,1,fb,false); cv.draw_line(Vector2(W/2-60,r.position.y+74),Vector2(W/2+60,r.position.y+74),Color(.36,.32,.28,.7*k),1.2)
	for i in note_.l.size(): tx(note_.l[i],W/2-320,r.position.y+120+i*37,24,ic,0,null,false)
func _menu()->void:
	var o=cur.o; var k:float=ease(cur.k,.4); var n:int=cur.i.size()
	if o.get("title",false):
		for i in n: var s:bool=i==cur.s; tx(cur.i[i].t,W/2,470+i*42,26 if s else 23,Color(GOLD if s else Color(.75,.78,.86),k),1); if s: for d in [-1,1]: var w:=f.get_string_size(cur.i[i].t,0,-1,26).x/2+26+3*sin(t*4); cv.draw_circle(Vector2(W/2+d*w,461+i*42),3,GOLD)
		return
	var vis:=min(n,11); var top:=clampi(cur.s-5,0,max(0,n-vis)); var h=120.0+vis*42+64; var r:=Rect2(W/2-370,H/2-h/2,740,h); cv.draw_rect(Rect2(0,0,W,H),Color(0,0,.01,.55*k)); _panel(r,k); tx(cur.t,W/2,r.position.y+54,26,Color(PALE,k),1,fb)
	if o.has("coins"): tx("동전 %d"%G.s.coins,r.end.x-40,r.position.y+54,20,Color(GOLD,k),2)
	for j in vis:
		var i:int=top+j; var q=cur.i[i]; var y=r.position.y+108+j*42; var s:bool=i==cur.s; var c:=Color(.42,.44,.52) if q.get("off",false) else PALE
		if s: cv.draw_rect(Rect2(r.position.x+28,y-29,r.size.x-56,40),Color(.60,.68,.95,.14*k)); cv.draw_rect(Rect2(r.position.x+28,y-29,3,40),Color(GOLD,k))
		if q.has("ic"): var it:=G.tex("props/%s.webp"%q.ic); var iz:=Vector2(it.get_size())/1.6*.62; cv.draw_texture_rect(it,Rect2(Vector2(r.position.x+66,y-8)-iz*.5,iz),false,Color(1,1,1,k))
		if q.has("kn"): for e in q.kn[0]: var hp:=Vector2(r.end.x-62-e*17,y-8); cv.draw_circle(hp,5.5,Color(INK,k)); cv.draw_arc(hp,5.5,0,TAU,18,Color(GOLD,k),1.5,true); if q.kn[1]: cv.draw_circle(hp,3.4,Color(GOLD,k))
		tx(q.t,r.position.x+(92 if q.has("ic") else 52),y,22,Color(c,k)); tx(str(q.get("p","")),r.end.x-(128 if q.has("kn") else 52),y,20,Color(GOLD if not q.get("off",false) else c,k),2)
	if n>vis: tx("%d / %d"%[cur.s+1,n],r.end.x-40,r.end.y-24,16,Color(DIMC,k),2)
	var ds:=lay(str(cur.i[cur.s].get("d",o.get("foot",""))),f,18,650); for i in ds.size(): tx(ds[i],W/2,r.end.y-46+i*24,18,Color(DIMC,k),1)
func _title()->void:
	titl=min(1.0,titl+get_process_delta_time()*.6); var a:=titl; cv.draw_rect(Rect2(0,0,W,H),Color(.01,.012,.022)); cv.draw_texture_rect(G.tex("bg/observatory_sky.webp"),Rect2(0,0,W,H),false,Color(.62,.55,.72,a)); var c:=Vector2(W/2,232); var r:=118.0
	for i in 5: cv.draw_texture_rect(Room.glow_tex(),Rect2(c-Vector2.ONE*(r*(1.7+i*.5)),Vector2.ONE*2*(r*(1.7+i*.5))),false,Color(1,.72,.45,.16*a))
	for i in 60: var g:=i*TAU/60+.013*t; var l:=r+16+22*absf(sin(i*2.7+t*.5)); cv.draw_line(c+Vector2.from_angle(g)*r,c+Vector2.from_angle(g)*l,Color(1,.86,.66,.20*a),2.2,true)
	cv.draw_circle(c,r+2.5,Color(1,.90,.76,a),true,-1,true); cv.draw_circle(c,r,Color(.016,.018,.032),true,-1,true)
	var vt:=G.tex("bg/village_mid.webp"); var vs:=vt.get_size(); var q:=.66; var hh:=1420.0*vs.y*(1.0-q)/vs.x; cv.draw_polygon(PackedVector2Array([Vector2(0,H-hh-190),Vector2(W,H-hh-190),Vector2(W,H-hh+6),Vector2(0,H-hh+6)]),PackedColorArray([Color(0.062,0.060,0.138,0),Color(0.062,0.060,0.138,0),Color(0.062,0.060,0.138,0.757*a),Color(0.062,0.060,0.138,0.757*a)])); cv.draw_texture_rect_region(vt,Rect2(-70-20*sin(t*.05),H-hh+6,1420,hh),Rect2(0,vs.y*q,vs.x,vs.y*(1.0-q)),Color(.30,.27,.40,a)); tx("Eclipse",W/2,c.y+22,64,Color(PALE,a),1,fb)
	if cur and cur.o.get("title",false): tx("잘못 짚은 날짜가 달을 붉게 물들였다",W/2,404,19,Color(PALE,a*.85),1); tx("누르거나, 화살표와 Enter로 고른다",W/2,H-26,17,Color(PALE,a*.75),1); tx(G.VER,W-24,H-26,16,Color(PALE,a*.75),2)
func _date()->void:
	var k:float=ease(date.k,.4); var r:=Rect2(W/2-300,H/2-160,600,300); cv.draw_rect(Rect2(0,0,W,H),Color(0,0,.01,.35*k)); cv.draw_rect(r,Color(.87,.84,.76,.97*k)); cv.draw_rect(r.grow(-9),Color(.36,.32,.28,.6*k),false,1.4); var ic:=Color(.10,.09,.12,k); tx("관측 기록",W/2,r.position.y+52,24,ic,1,fb,false)
	for i in 2:
		var x:=W/2-105+i*210; var s:bool=i==date.s; tx(str(date.v[i]),x-14,r.position.y+178,64,ic if s else Color(ic,.55*k),1,fb,false); tx(["월","일"][i],x+52,r.position.y+176,28,ic,1,null,false)
		if s: for d in [-1,1]: var p:=Vector2(x-14,r.position.y+(98 if d<0 else 204)); cv.draw_colored_polygon(PackedVector2Array([p+Vector2(-10,0),p+Vector2(10,0),p+Vector2(0,10*d)]),Color(.62,.20,.18,k))
	tx("숫자 위아래를 눌러 고르고  여기를 눌러 적는다" if G.touch else "위아래로 고르고  E 로 적는다",W/2,r.end.y-28,17,Color(.3,.27,.26,k),1,null,false)
func _cred()->void:
	cv.draw_rect(Rect2(0,0,W,H),Color(.012,.015,.027,cred.k)); var y:float=H*.72-cred.y
	for q in cred.l: y+=q[1]*1.9; if y>-40 and y<H+50 and q[0]!="": tx(q[0],W/2,y,q[1],Color(q[2],clamp(min(y/90,(H-y)/90),0,1)*cred.k),1,fb if q[1]>=24 else null)
