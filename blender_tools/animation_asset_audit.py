
import bpy
from collections import defaultdict


def section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def get_bone_animation(action):
    result = defaultdict(list)

    if not action:
        return result

    for curve in action.fcurves:
        path = curve.data_path

        if 'pose.bones["' not in path:
            continue

        bone_name = path.split('pose.bones["')[1].split('"]')[0]
        result[bone_name].append(curve)

    return result


def audit_scene():
    scene = bpy.context.scene

    section("SCENE CONFIGURATION")

    print("Scene:", scene.name)
    print("Frame range:", scene.frame_start, "-", scene.frame_end)
    print("FPS:", scene.render.fps)
    print("Resolution:",
          scene.render.resolution_x, "x", scene.render.resolution_y)
    print("Render engine:", scene.render.engine)
    print("Unit system:", scene.unit_settings.system)

    if scene.frame_start == scene.frame_end:
        print("INFO: Scene playback range is currently a single frame.")


def audit_armatures():
    section("ARMATURE AND ANIMATION AUDIT")

    for obj in bpy.data.objects:
        if obj.type != "ARMATURE":
            continue

        action = (
            obj.animation_data.action
            if obj.animation_data else None
        )

        bone_animation = get_bone_animation(action)

        animated = [
            bone.name for bone in obj.data.bones
            if bone.name in bone_animation
        ]

        unanimated = [
            bone.name for bone in obj.data.bones
            if bone.name not in bone_animation
        ]

        total_keyframes = sum(
            len(curve.keyframe_points)
            for curve in action.fcurves
        ) if action else 0

        print("\nArmature:", obj.name)
        print("Total bones:", len(obj.data.bones))
        print("Animated bones:", len(animated))
        print("Bones without animation curves:", len(unanimated))
        print("Object scale:", tuple(round(v, 4) for v in obj.scale))
        print("Active action:", action.name if action else "None")
        print("Total action keyframes:", total_keyframes)

        if action:
            print(
                "Action frame range:",
                round(action.frame_range[0], 2),
                "-",
                round(action.frame_range[1], 2)
            )

        print("STATUS:", "PASS" if action and animated else "WARNING")

        if unanimated:
            print("INFO: Unanimated bones:", ", ".join(unanimated))


def audit_mesh_bindings():
    section("MESH-TO-ARMATURE AND WEIGHT AUDIT")

    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue

        print("\nMesh:", obj.name)
        print("Vertices:", len(obj.data.vertices))
        print("Vertex groups:", len(obj.vertex_groups))

        modifiers = [
            mod for mod in obj.modifiers
            if mod.type == "ARMATURE"
        ]

        if not modifiers:
            print("INFO: No armature modifier; may be a non-character mesh.")
            continue

        for mod in modifiers:
            target = mod.object

            print("Modifier:", mod.name)
            print("Target:", target.name if target else "None")

            if not target or target.type != "ARMATURE":
                print("STATUS: WARNING - Invalid armature target")
                continue

            bones = {bone.name for bone in target.data.bones}
            groups = {group.name for group in obj.vertex_groups}

            matching = bones & groups
            missing = bones - groups
            extra = groups - bones

            print("Matching groups:", len(matching))
            print("Bones without groups:", len(missing))
            print("Extra groups:", len(extra))

            if missing:
                print("Missing:", ", ".join(sorted(missing)))

            if extra:
                print("Extra:", ", ".join(sorted(extra)))

            group_usage = {
                group.index: 0 for group in obj.vertex_groups
            }

            for vertex in obj.data.vertices:
                for assignment in vertex.groups:
                    if assignment.weight > 0:
                        group_usage[assignment.group] += 1

            weighted_groups = sum(
                count > 0 for count in group_usage.values()
            )

            zero_weight_groups = sum(
                count == 0 for count in group_usage.values()
            )

            print("Groups with nonzero weights:", weighted_groups)
            print("Groups with zero weights:", zero_weight_groups)

            for group in obj.vertex_groups:
                if group_usage[group.index] == 0:
                    print("ZERO WEIGHT:", group.name)

            target_matches = (
                mod.object is not None
                and mod.object.type == "ARMATURE"
            )
            passed = (
                      target_matches
                      and len(extra) == 0
                      and weighted_groups == len(obj.vertex_groups)
            )

            print(
                "STATUS:",
                "PASS - Mesh binding and weight assignments"
                if passed else "WARNING - Review mesh binding or weights"
            )
            if missing:
                print(
                    "INFO: Structural bones without vertex groups:",
                    len(missing)
                )


def main():
    print("\nSYNDATA-FIT ANIMATION ASSET AUDIT")
    print("Automated read-only technical inspection")

    audit_scene()
    audit_armatures()
    audit_mesh_bindings()

    section("AUDIT COMPLETE")
    print("No Blender scene, animation, mesh, or weight modifications.")
    print("Note: PASS confirms structural checks, not visual deformation.")


if __name__ == "__main__":
    main()
