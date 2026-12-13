import bpy
import bmesh  # pyright: ignore[reportMissingModuleSource] 

def ClearScene():
    if (bpy.context.active_object and bpy.context.active_object != "OBJECT"):
        bpy.ops.object.mode_set(mode="OBJECT")

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)

    bpy.ops.outliner.orphans_purge(do_recursive=True)

if __name__ == "__main_":
    ClearScene()