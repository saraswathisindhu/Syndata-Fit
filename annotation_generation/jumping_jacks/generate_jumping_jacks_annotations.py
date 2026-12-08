
import bpy
import json
import os
from bpy_extras.object_utils import world_to_camera_view

# ==========================================
# SYNDATA-FIT: JUMPING JACKS ANNOTATIONS
# ==========================================

scene = bpy.context.scene

# Correct Jumping Jacks objects
armature = bpy.data.objects.get("Armature.002")
camera = bpy.data.objects.get("JumpingJacks_Camera")

if armature is None:
    raise RuntimeError("Armature.002 not found")

if camera is None:
    raise RuntimeError("JumpingJacks_Camera not found")

if camera.animation_data:
    raise RuntimeError("JumpingJacks_Camera must remain static")

# Output folder
output_dir = (
    r"C:\Users\sindu\OneDrive\Desktop\New folder"
    r"\Syndata_Output\jumping_jacks\annotations_static_camera_generated"
)

os.makedirs(output_dir, exist_ok=True)

# 17 body keypoints and corresponding Mixamo bones
joint_map = {
    "nose": "mixamorig:Head",
    "neck": "mixamorig:Neck",
    "left_shoulder": "mixamorig:LeftArm",
    "right_shoulder": "mixamorig:RightArm",
    "left_elbow": "mixamorig:LeftForeArm",
    "right_elbow": "mixamorig:RightForeArm",
    "left_wrist": "mixamorig:LeftHand",
    "right_wrist": "mixamorig:RightHand",
    "left_hip": "mixamorig:LeftUpLeg",
    "right_hip": "mixamorig:RightUpLeg",
    "left_knee": "mixamorig:LeftLeg",
    "right_knee": "mixamorig:RightLeg",
    "left_ankle": "mixamorig:LeftFoot",
    "right_ankle": "mixamorig:RightFoot",
    "pelvis": "mixamorig:Hips",
    "left_toe": "mixamorig:LeftToeBase",
    "right_toe": "mixamorig:RightToeBase"
}

# Check all required bones before generating
missing = [
    bone for bone in joint_map.values()
    if armature.pose.bones.get(bone) is None
]

if missing:
    raise RuntimeError("Missing bones: " + str(missing))

# Use the static camera
scene.camera = camera

# Image dimensions
render = scene.render
width = render.resolution_x * render.resolution_percentage / 100
height = render.resolution_y * render.resolution_percentage / 100

# Save original frame
original_frame = scene.frame_current

print("\n===== JUMPING JACKS JSON GENERATION =====")
print("Armature:", armature.name)
print("Camera:", camera.name)
print("Output:", output_dir)

for frame in range(1, 101):

    scene.frame_set(frame)
    bpy.context.view_layer.update()

    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated_armature = armature.evaluated_get(depsgraph)
    evaluated_camera = camera.evaluated_get(depsgraph)

    joints = {}

    for joint_name, bone_name in joint_map.items():

        pose_bone = evaluated_armature.pose.bones[bone_name]

        # Bone head in world coordinates
        world_position = (
            evaluated_armature.matrix_world @ pose_bone.head
        )

        # Project into camera coordinates
        projected = world_to_camera_view(
            scene,
            evaluated_camera,
            world_position
        )

        x = float(projected.x)
        y = float(1.0 - projected.y)
        z = float(projected.z)

        in_frame = (
            projected.z > 0
            and 0.0 <= x <= 1.0
            and 0.0 <= y <= 1.0
        )

        joints[joint_name] = {
            "3d": [
                round(float(world_position.x), 6),
                round(float(world_position.y), 6),
                round(float(world_position.z), 6)
            ],
            "2d": [
                round(x, 6),
                round(y, 6)
            ],
            "in_frame": bool(in_frame)
        }

    annotation = {
        "frame": frame,
        "action": "jumping_jacks",
        "keypoints": joints
    }

    filename = f"frame_{frame:04d}.json"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w") as file:
        json.dump(annotation, file, indent=4)

    if frame % 10 == 0:
        print(f"Generated frame {frame}/100")

# Restore original timeline frame
scene.frame_set(original_frame)
bpy.context.view_layer.update()

print("\n===== GENERATION COMPLETE =====")
print("JSON files generated:", len([
    f for f in os.listdir(output_dir)
    if f.endswith(".json")
]))
print("Output folder:", output_dir)
print("================================")
