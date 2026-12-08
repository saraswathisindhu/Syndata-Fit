
import bpy
import json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

# =====================================================
# JOGGING ANNOTATION GENERATOR - CAMERA TEST
# =====================================================

DATASET = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

OUTPUT_FOLDER = DATASET / "jogging" / "side_lighting" / "annotations"
ARMATURE_NAME = "Armature"
CAMERA_NAME = "Jogging_Camera_Test"

START_FRAME = 1
END_FRAME = 30

# =====================================================
# OBJECT CHECK
# =====================================================

armature = bpy.data.objects.get(ARMATURE_NAME)
camera = bpy.data.objects.get(CAMERA_NAME)

if armature is None:
    raise Exception("Armature not found: " + ARMATURE_NAME)

if camera is None:
    raise Exception("Camera not found: " + CAMERA_NAME)

if armature.type != "ARMATURE":
    raise Exception("Selected Armature object is not an armature")

if camera.type != "CAMERA":
    raise Exception("Selected camera object is not a camera")

scene = bpy.context.scene

# =====================================================
# 17 KEYPOINT MAPPING
# =====================================================

joint_map = {
    "head": "mixamorig:Head",
    "neck": "mixamorig:Neck",

    # Shoulder positions use upper-arm bone heads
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

    "left_toe": "mixamorig:LeftToeBase",
    "right_toe": "mixamorig:RightToeBase",

    "hips": "mixamorig:Hips"
}

# =====================================================
# CHECK ALL REQUIRED BONES BEFORE GENERATING
# =====================================================

missing_bones = []

for joint_name, bone_name in joint_map.items():
    if armature.pose.bones.get(bone_name) is None:
        missing_bones.append(bone_name)

if missing_bones:
    print("\nMISSING BONES:")
    for bone in missing_bones:
        print(bone)

    raise Exception(
        "Annotation generation stopped. Check missing bone names."
    )

print("Armature:", armature.name)
print("Camera:", camera.name)
print("Required bones:", len(joint_map))
print("All required bones found.")

# =====================================================
# OUTPUT FOLDER
# =====================================================

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# =====================================================
# GENERATE ANNOTATIONS
# =====================================================

original_camera = scene.camera
original_frame = scene.frame_current

try:
    scene.camera = camera

    for frame_number in range(START_FRAME, END_FRAME + 1):

        scene.frame_set(frame_number)

        depsgraph = bpy.context.evaluated_depsgraph_get()

        evaluated_armature = armature.evaluated_get(depsgraph)
        evaluated_camera = camera.evaluated_get(depsgraph)

        joints = {}

        for joint_name, bone_name in joint_map.items():

            pose_bone = evaluated_armature.pose.bones.get(
                bone_name
            )

            # Evaluated bone head in world coordinates
            world_position = (
                evaluated_armature.matrix_world
                @ pose_bone.head
            )

            # Project world position through Jogging camera
            projected = world_to_camera_view(
                scene,
                evaluated_camera,
                world_position
            )

            x = projected.x
            y = 1.0 - projected.y

            in_frame = (
                projected.z > 0
                and 0.0 <= x <= 1.0
                and 0.0 <= y <= 1.0
            )

            joints[joint_name] = {
                "3d": [
                    round(world_position.x, 6),
                    round(world_position.y, 6),
                    round(world_position.z, 6)
                ],
                "2d": [
                    round(x, 6),
                    round(y, 6)
                ],
                "in_frame": in_frame
            }

        annotation = {
            "frame": frame_number,
            "action": "jogging",
            "joints": joints
        }

        output_file = (
            OUTPUT_FOLDER
            / f"frame_{frame_number:04d}.json"
        )

        with open(output_file, "w") as file:
            json.dump(annotation, file, indent=4)

        print(
            f"Frame {frame_number:03d}/100 saved"
        )

finally:
    scene.camera = original_camera
    scene.frame_set(original_frame)

print("\n===================================")
print("JOGGING ANNOTATIONS COMPLETED")
print("Total frames:", END_FRAME - START_FRAME + 1)
print("Keypoints per frame:", len(joint_map))
print("Output:", OUTPUT_FOLDER)
print("===================================")
