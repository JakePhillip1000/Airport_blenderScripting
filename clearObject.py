import bpy

def ClearScene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)

    bpy.data.orphans_purge(do_recursive=True)

if __name__ == "__main_":
    ClearScene()
