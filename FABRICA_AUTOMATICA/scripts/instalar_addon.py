import bpy, sys
p = sys.argv[sys.argv.index("--")+1]
bpy.ops.preferences.addon_install(filepath=p, overwrite=True)
bpy.ops.preferences.addon_enable(module="blender_mcp_addon")
bpy.ops.wm.save_userpref()
print("ADDON", [a for a in bpy.context.preferences.addons.keys() if "mcp" in a])
