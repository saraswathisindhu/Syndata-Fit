
import bpy
import json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

# ==========================================
# SYNDATA-FIT
# JOGGING - 100 FRAME ANNOTATION GENERATOR
# CORRECTED BONE COORDINATES V2
# ==========================================

ROOT = Path(
    r"C:\Users\sindu\OneDrive\Desktop\New folder\Syndata_Output"
)

ACTION_FOLDER = ROOT / "jogging"
IMAGE_FOLDER = ACTION_FOLDER / "images"

OUTPUT_FOLDER = (
    ACTION_FOLDER / "annotations_camera_test_v2"
)

TOTAL_FRAMES = 100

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
# INITIAL VALIDATION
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
    raise RuntimeError("Armature has no animation data.")

if not armature.animation_data.action:
    raise RuntimeError("Armature has no active action.")

# Check all required bones
for keypoint, (bone_name, endpoint) in KEYPOINTS.items():

    if bone_name not in armature.data.bones:
        raise RuntimeError(
            f"Missing bone for {keypoint}: {bone_name}"
        )

# Check all 100 source images before writing anything
missing_images = []

for frame in range(1, TOTAL_FRAMES + 1):

    image_path = IMAGE_FOLDER / f"frame_{frame:04d}.png"

    if not image_path.exists():
        missing_images.append(str(image_path))

if missing_images:
    raise RuntimeError(
        "Missing source images:\n" +
        "\n".join(missing_images)
    )

# Protect against accidental overwriting
if OUTPUT_FOLDER.exists() and any(OUTPUT_FOLDER.iterdir()):
    raise RuntimeError(
        f"Output folder is not empty: {OUTPUT_FOLDER}\n"
        "Choose a new output folder rather than overwriting annotations."
    )

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==========================================
# SET CAMERA
# ==========================================

scene.camera = camera

print("\n========== SYNDATA-FIT JOGGING ==========")
print("Armature:", armature.name)
print("Action:", armature.animation_data.action.name)
print("Camera:", camera.name)
print("Camera lens:", camera.data.lens)
print("Frames:", TOTAL_FRAMES)
print("Keypoints per frame:", len(KEYPOINTS))
print("Output:", OUTPUT_FOLDER)
print("-----------------------------------------")

# ==========================================
# GENERATE ANNOTATIONS
# ==========================================

total_visible = 0
total_outside = 0
frames_with_outside_points = []

for frame in range(1, TOTAL_FRAMES + 1):

    scene.frame_set(frame)
    bpy.context.view_layer.update()

    depsgraph = bpy.context.evaluated_depsgraph_get()

    evaluated_armature = armature.evaluated_get(
        depsgraph
    )

    joints = {}

    for keypoint, (bone_name, endpoint) in KEYPOINTS.items():

        evaluated_bone = (
            evaluated_armature.pose.bones[bone_name]
        )

        # Correct evaluated animated bone coordinates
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

        projected = world_to_camera_view(
            scene,
            camera,
            world_position
        )

        x = float(projected.x)
        y = float(1.0 - projected.y)
        z = float(projected.z)

        in_frame = (
            z > 0
            and 0 <= x <= 1
            and 0 <= y <= 1
        )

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

    # Frame visibility summary
    visible_count = sum(
        1 for joint in joints.values()
        if joint["in_frame"]
    )

    outside_count = len(joints) - visible_count

    total_visible += visible_count
    total_outside += outside_count

    if outside_count > 0:
        frames_with_outside_points.append(
            {
                "frame": frame,
                "visible": visible_count,
                "outside": outside_count,
            }
        )

    # Preserve jogging JSON structure
    annotation = {
        "frame": frame,
        "action": "jogging",
        "joints": joints,
    }

    output_path = (
        OUTPUT_FOLDER / f"frame_{frame:04d}.json"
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

    if frame % 10 == 0 or frame == 1:
        print(
            f"Frame {frame:03d}/{TOTAL_FRAMES} | "
            f"Visible: {visible_count}/17 | "
            f"Outside: {outside_count}"
        )

# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n========== GENERATION COMPLETE ==========")

print("Total frames:", TOTAL_FRAMES)
print("Total JSON files:", len(list(OUTPUT_FOLDER.glob("*.json"))))
print("Keypoints per frame:", len(KEYPOINTS))
print("Total visible keypoints:", total_visible)
print("Total outside-frame keypoints:", total_outside)

if frames_with_outside_points:

    print("\nFrames with outside-frame keypoints:")

    for item in frames_with_outside_points:
        print(item)

else:
    print("\nAll 17 keypoints are inside every frame.")

print("\nOutput folder:", OUTPUT_FOLDER)
print("=========================================")
