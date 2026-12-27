class_name Ops extends Node2D
## 그림 조각을 모아 한 번에 그리는 노드. 화면 밖이면 엔진이 통째로 건너뛴다.
var ops:=[]
func add(t:Texture2D,rect:Rect2,src:Rect2,mod:=Color.WHITE)->void: ops.append([t,rect,src,mod])
func _draw()->void:
	for o in ops: draw_texture_rect_region(o[0],o[1],o[2],o[3])
