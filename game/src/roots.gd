class_name Roots extends Node2D
## 올라가는 길에 땅을 뚫고 나온 붉은 달의 뿌리. 박자에 맞춰 솟았다 들어간다.
var w:=3; var t:=0.0; var room; var spr:=[]; var up:=0.0
static func make(e,rm)->Roots:
	var n:=Roots.new(); n.room=rm; n.w=int(e.w); n.position=Vector2(e.x*24.0,(e.y+1)*24.0); n.t=float(G.hash2(e.x,e.y)%300)/100.0; n.z_index=11; return n
func _ready()->void:
	var tx:=G.tex("props/redroot.webp"); var n:int=max(1,int(round(w/3.0)))
	for i in n: var q:=Sprite2D.new(); q.texture=tx; q.centered=false; var k:=w*24.0/n/110.0*1.25; q.scale=Vector2(k/1.6*(1 if i%2==0 else -1),k/1.6); q.set_meta("x",(i+.5)*w*24.0/n); q.set_meta("k",k); add_child(q); spr.append(q)
	Room.glow(self,Vector2(w*12,-10),w*20,Color(1,.25,.22),.30)
func _physics_process(dt:float)->void:
	t+=dt; var c:=fposmod(t,3.2); var goal:=1.0 if c>1.9 and c<2.9 else .16 if c>1.35 else 0.0; up=move_toward(up,goal,dt*(8.0 if goal>.5 else 3.0))
	for q in spr: var k:float=q.get_meta("k"); var s:=signf(q.scale.x); q.position=Vector2(q.get_meta("x")-s*q.texture.get_width()/3.2*k,-(q.texture.get_height()/1.6-26)*k*(up*.96+.04)+6); q.modulate.a=clamp(up*3+.15,0,1)
	if goal>.5 and up>.55 and G.m.pl.box().grow(-3).intersects(Rect2(position.x+6,position.y-74*up,w*24-12,74*up)): G.m.pl.hurt(1,sign(G.m.pl.position.x-position.x-w*12))
