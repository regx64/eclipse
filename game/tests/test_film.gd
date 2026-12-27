extends Node
## 장면을 저절로 넘기며 일정 간격으로 찍는다: --scene=1,2,16,17,18 --out=폴더 --every=초
func _ready()->void:
	var a:={scene="1",out="/tmp",every="4.0",ab="63",max="99"}
	for q in OS.get_cmdline_user_args(): for k in a: if q.begins_with("--%s="%k): a[k]=q.substr(k.length()+3)
	var m=G.m; m.ui.auto=true; G.s.ab=int(a.ab); G.set_flag("coat_off"); G.set_flag("crowbar"); _snap(a); m.fade.color.a=1.0
	await m.stage.call("scene"+a.scene,m.story); print("SCENE_END ",a.scene); get_tree().quit()
func _snap(a)->void:
	# 찍을 때만 그린다. --fixed-fps 가 있어야 하고, GPU 입자를 쓰게 되면 지워야 한다.
	if OS.has_feature("web"): return   # 웹에서는 브라우저가 찍는다
	RenderingServer.render_loop_enabled=false
	for i in int(a.max):
		await get_tree().create_timer(float(a.every)-.2).timeout; RenderingServer.render_loop_enabled=true
		for k in 5: await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled=false; get_viewport().get_texture().get_image().save_png("%s/f%s_%02d.png"%[a.out,a.scene,i])
