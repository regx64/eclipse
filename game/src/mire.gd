class_name Mire extends Node2D
## 검은 늪의 겉: 느린 물결, 발판보다 높이 자란 가느다란 줄기, 부풀었다 터지는 거품
var n:=1; var t:=0.0; var acc:=0.0
func _process(dt:float)->void:
	t+=dt; acc+=dt
	if acc<.04 or G.m==null or absf(G.m.cpos.x-global_position.x-n*12)>n*12+760 or absf(G.m.cpos.y-global_position.y)>460: return
	acc=0.0; queue_redraw()
func _y(x:float)->float: return sin(x*.045+t*1.1)*2.0+sin(x*.11-t*.7)*1.1+7.0
func _draw()->void:
	var w:=n*24.0; var top:=PackedVector2Array(); var ink:=Color(.012,.014,.024)
	for i in range(0,n*3+1): top.append(Vector2(i*8.0,_y(i*8.0)))
	var body:=top.duplicate(); body.append(Vector2(w,49)); body.append(Vector2(0,49)); draw_colored_polygon(body,ink)
	for i in int(w/13.0):      # 줄기
		var x:=7.0+i*13.0+sin(i*4.1)*4.0; var h:=(30.0+absf(sin(i*2.7))*14.0) if x>20.0 and x<w-20.0 else 9.0+absf(sin(i*2.7))*5.0; var s:=sin(t*.9+i*1.3)*4.0; var dir:=1.0 if sin(i*7.3)>0 else -1.0; var p:=PackedVector2Array(); var b:=_y(x)+3.0
		for k in 8:
			var u:=k/7.0; p.append(Vector2(x+s*u*u+dir*sin(u*2.6)*5.0*u,b-h*u+(6.0*(u-.72) if u>.72 else 0.0)))
		draw_polyline(p,Color(.70,.77,.92,.30),2.6,true); draw_polyline(p,ink,1.7,true)
	draw_polyline(top,Color(.70,.77,.92,.55),1.3,true)
	for i in maxi(2,n/3):      # 거품
		var c:=fposmod(t*.35+i*.37,1.0); var x:=fposmod(i*83.0+floorf(t*.35+i*.37)*47.0,w-24.0)+12.0; var r:=c*5.5
		if c<.9: draw_circle(Vector2(x,_y(x)),r,ink); draw_arc(Vector2(x,_y(x)),r,PI,TAU,9,Color(.70,.77,.92,.5*c),1.1,true)
		else: draw_arc(Vector2(x,_y(x)-3.0),6.0+(c-.9)*60.0,PI*1.1,TAU-.3,9,Color(.70,.77,.92,(1.0-c)*4.0),1.0,true)
	for i in n/2: var x:=i*48.0+18.0+sin(t*.3+i)*8.0; draw_line(Vector2(x,_y(x)+7.0),Vector2(x+13.0+sin(i*3.0)*5.0,_y(x)+7.0),Color(.70,.77,.92,.16),1.0,true)
