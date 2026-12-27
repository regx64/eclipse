extends Node
func _ready()->void: print("BOOT_OK"); await get_tree().process_frame; get_tree().quit()
