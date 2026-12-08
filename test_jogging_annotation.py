
import bpy
import json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

# ==========================================
# SYNDATA-FIT
# JOGGING - SINGLE FRAME ANNOTATION TEST
# CORRECTED BONE COORDINATES V2
# ==========================================

ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = ROOT / "jogging"
IMAGE_FOLDER = ACTION_FOLDER / "images"

OUTPUT_FOLDER = (
    ACTION_FOLDER / "annotations_camera_test_v2_test"
)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

FRAME = 1

ARMATURE_NAME = "Armature.001"
CAMERA_NAME = "Jogging_Camera_Test"

# ==========================================
# 17 KEYPOINT DEFINITIONS
# ==========================================

KEYPOINTS = {
    "head": ("mixamorig:Head", "tail"),
    "neck": ("mixamorig:Neck", "head"),

    "left_shoulder": ("mixamorig:LeftArm", "head"),
    "right_shoulder": ("mixamorig:RightArm", "head"),

    "left_elbow": ("mixamorig:LeftForeArm", "head"),
    "right_elbow": ("mixamorig:RightForeArm", "head"),

    "left_wrist": ("mixamorig:LeftHand", "head"),
    "right_wrist": ("mixamorig:RightHand", "head"),

    "left_hip": ("mixamorig:LeftUpLeg", "head"),
    "right_hip": ("mixamorig:RightUpLeg", "head"),

    "left_knee": ("mixamorig:LeftLeg", "head"),
    "right_knee": ("mixamorig:RightLeg", "head"),

    "left_ankle": ("mixamorig:LeftFoot", "head"),
    "right_ankle": ("mixamorig:RightFoot", "head"),

    "left_toe": ("mixamorig:LeftToeBase", "tail"),
    "right_toe": ("mixamorig:RightToeBase", "tail"),

    "hips": ("mixamorig:Hips", "head"),
}

# ==========================================
# CHECK BLENDER OBJECTS
# ==========================================

scene = bpy.context.scene

armature = bpy.data.objects.get(ARMATURE_NAME)
camera = bpy.data.objects.get(CAMERA_NAME)

if armature is None:
    raise RuntimeError(
        f"Armature not found: {ARMATURE_NAME}"
    )

if camera is None:
    raise RuntimeError(
        f"Camera not found: {CAMERA_NAME}"
    )

if not armature.animation_data:
    raise RuntimeError(
        "Jogging armature has no animation data."
    )

if not armature.animation_data.action:
    raise RuntimeError(
        "Jogging armature has no active action."
    )

# ==========================================
# CHECK IMAGE
# ==========================================

image_path = IMAGE_FOLDER / f"frame_{FRAME:04d}.png"

if not image_path.exists():
    raise FileNotFoundError(
        f"Image not found: {image_path}"
    )

# ==========================================
# CHECK REQUIRED BONES
# ==========================================

for keypoint, (bone_name, endpoint) in KEYPOINTS.items():

    if bone_name not in armature.data.bones:
        raise RuntimeError(
            f"Missing bone for {keypoint}: {bone_name}"
        )

# ==========================================
# SET CAMERA AND FRAME
# ==========================================

scene.camera = camera

scene.frame_set(FRAME)
bpy.context.view_layer.update()

depsgraph = bpy.context.evaluated_depsgraph_get()

evaluated_armature = armature.evaluated_get(
    depsgraph
)

# ==========================================
# GENERATE KEYPOINT ANNOTATIONS
# ==========================================

joints = {}

for keypoint, (bone_name, endpoint) in KEYPOINTS.items():

    evaluated_bone = (
        evaluated_armature.pose.bones[bone_name]
    )

    # CORRECTED WORLD COORDINATES:
    # Evaluated bone endpoints are already in armature space.

    if endpoint == "head":

        world_position = (
            evaluated_armature.matrix_world
            @ evaluated_bone.head
        )

    elif endpoint == "tail":

        world_position = (
            evaluated_armature.matrix_world
            @ evaluated_bone.tail
        )

    else:
        raise ValueError(
            f"Unknown endpoint: {endpoint}"
        )

    # --------------------------------------
    # PROJECT 3D POSITION INTO CAMERA SPACE
    # --------------------------------------

    projected = world_to_camera_view(
        scene,
        camera,
        world_position
    )

    x = float(projected.x)
    y = float(1.0 - projected.y)
    z = float(projected.z)

    # --------------------------------------
    # CHECK WHETHER POINT IS INSIDE FRAME
    # --------------------------------------

    in_frame = (
        z > 0
        and 0 <= x <= 1
        and 0 <= y <= 1
    )

    # --------------------------------------
    # STORE KEYPOINT
    # --------------------------------------

    joints[keypoint] = {
        "3d": [
            round(float(world_position.x), 6),
            round(float(world_position.y), 6),
            round(float(world_position.z), 6),
        ],

        "2d": [
            round(x, 6),
            round(y, 6),
        ],

        "in_frame": bool(in_frame),
    }

# ==========================================
# CREATE ANNOTATION JSON
# ==========================================

annotation = {
    "frame": FRAME,
    "action": "jogging",
    "joints": joints,
}

# ==========================================
# SAVE JSON
# ==========================================

output_path = (
    OUTPUT_FOLDER / f"frame_{FRAME:04d}.json"
)

with output_path.open(
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        annotation,
        file,
        indent=4
    )

# ==========================================
# VALIDATION SUMMARY
# ==========================================

visible_count = sum(
    1 for joint in joints.values()
    if joint["in_frame"]
)

outside_count = len(joints) - visible_count

print("\n========== JOGGING FRAME TEST ==========")

print("Frame:", FRAME)
print("Action:", "jogging")
print("Armature:", armature.name)
print("Camera:", camera.name)
print("Camera Lens:", camera.data.lens)

print("----------------------------------------")

print("Total Keypoints:", len(joints))
print("Visible Keypoints:", visible_count)
print("Outside Frame:", outside_count)

print("----------------------------------------")

for name, joint in joints.items():

    print(
        name,
        "| 2D:",
        joint["2d"],
        "| In Frame:",
        joint["in_frame"]
    )

print("----------------------------------------")

print("Saved:", output_path)

print("========================================")
