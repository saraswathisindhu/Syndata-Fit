import bpy
import json
from pathlib import Path

scene = bpy.context.scene

report = {
    "scene": {
        "name": scene.name,
        "frame_start": scene.frame_start,
        "frame_end": scene.frame_end,
        "fps": scene.render.fps,
        "resolution": [
            scene.render.resolution_x,
            scene.render.resolution_y
        ],
        "render_engine": scene.render.engine
    },
    "armatures": [],
    "cameras": [],
    "lights": [],
    "actions": []
}

print("\n========== SYNDATA-FIT ANIMATION ASSET INSPECTION ==========")

print("\nSCENE SETTINGS")
print(json.dumps(report["scene"], indent=4))

print("\nARMATURES AND ANIMATED CHANNELS")

for obj in bpy.data.objects:
    if obj.type != "ARMATURE":
        continue

    armature_data = {
        "name": obj.name,
        "bone_count": len(obj.data.bones),
        "bones": [bone.name for bone in obj.data.bones],
        "active_action": None,
        "animated_channels": []
    }

    animation_data = obj.animation_data

    if animation_data and animation_data.action:
        action = animation_data.action
        armature_data["active_action"] = action.name

        try:
            for curve in action.fcurves:
                data_path = curve.data_path

                if "pose.bones[" not in data_path:
                    continue

                channel = {
                    "data_path": data_path,
                    "array_index": curve.array_index,
                    "keyframe_count": len(curve.keyframe_points)
                }

                armature_data["animated_channels"].append(channel)

        except AttributeError:
            print("Legacy F-curve access unavailable:", action.name)

    report["armatures"].append(armature_data)

    print(
        obj.name,
        "| Bones:", armature_data["bone_count"],
        "| Action:", armature_data["active_action"],
        "| Animated channels:",
        len(armature_data["animated_channels"])
    )

print("\nCAMERAS")

for obj in bpy.data.objects:
    if obj.type == "CAMERA":
        camera = {
            "name": obj.name,
            "lens": obj.data.lens,
            "location": list(obj.location),
            "active": scene.camera == obj
        }
        report["cameras"].append(camera)
        print(camera)

print("\nLIGHTS")

for obj in bpy.data.objects:
    if obj.type == "LIGHT":
        light = {
            "name": obj.name,
            "type": obj.data.type,
            "energy": obj.data.energy,
            "location": list(obj.location)
        }
        report["lights"].append(light)
        print(light)

print("\nANIMATION ACTIONS")

for action in bpy.data.actions:
    action_info = {
        "name": action.name,
        "frame_start": float(action.frame_range[0]),
        "frame_end": float(action.frame_range[1])
    }

    try:
        action_info["fcurve_count"] = len(action.fcurves)
        action_info["keyframe_count"] = sum(
            len(curve.keyframe_points)
            for curve in action.fcurves
        )
    except AttributeError:
        action_info["fcurve_count"] = None
        action_info["keyframe_count"] = None

    report["actions"].append(action_info)
    print(action_info)

print("\n========== INSPECTION SUMMARY ==========")
print("Armatures:", len(report["armatures"]))
print("Cameras:", len(report["cameras"]))
print("Lights:", len(report["lights"]))
print("Actions:", len(report["actions"]))

print("\nInspection completed. No scene or dataset changes made.")
