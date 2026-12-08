import bpy
from bpy_extras.object_utils import world_to_camera_view

scene = bpy.context.scene

armature = bpy.data.objects["Armature.001"]
camera = bpy.data.objects["Jogging_Camera_Test"]

scene.camera = camera
scene.frame_set(1)
bpy.context.view_layer.update()

depsgraph = bpy.context.evaluated_depsgraph_get()
evaluated_armature = armature.evaluated_get(depsgraph)

print("\n===== CORRECTED JOGGING PROJECTION =====")

# Head uses the bone tail, matching our annotation mapping.
# Neck uses the bone head.

for bone_name, endpoint in [
    ("mixamorig:Head", "tail"),
    ("mixamorig:Neck", "head"),
]:

    bone = evaluated_armature.pose.bones[bone_name]

    if endpoint == "tail":
        world_position = evaluated_armature.matrix_world @ bone.tail
    else:
        world_position = evaluated_armature.matrix_world @ bone.head

    projected = world_to_camera_view(
        scene,
        camera,
        world_position
    )

    print("\nBone:", bone_name)
    print("3D:", tuple(round(v, 6) for v in world_position))
    print("2D:", (
        round(projected.x, 6),
        round(1 - projected.y, 6)
    ))
    print("Depth:", round(projected.z, 6))