import bpy

TESTS = [
    {
        "name": "Walking",
        "armature": "Armature",
        "mesh": "geometry_0.001",
        "action": "Armature|mixamo.com|Layer0",
        "frames": [1, 13, 26],
    },
    {
        "name": "Jogging",
        "armature": "Armature.001",
        "mesh": "geometry_0",
        "action": "Armature.001|mixamo.com|Layer0",
        "frames": [1, 16, 32],
    },
    {
        "name": "Jumping Jacks",
        "armature": "Armature.002",
        "mesh": "geometry_0.002",
        "action": "Jumping_Jacks_30F",
        "frames": [1, 17, 33],
    },
]


def validate_deformation(test, scene):
    armature = bpy.data.objects.get(test["armature"])
    mesh = bpy.data.objects.get(test["mesh"])

    if armature is None or mesh is None:
        raise RuntimeError(
            f'{test["name"]}: armature or mesh not found'
        )

    animation_data = armature.animation_data
    if not animation_data or not animation_data.action:
        raise RuntimeError(
            f'{test["name"]}: no active animation action'
        )

    if animation_data.action.name != test["action"]:
        raise RuntimeError(
            f'{test["name"]}: unexpected action '
            f'"{animation_data.action.name}"'
        )

    modifier = next(
        (item for item in mesh.modifiers if item.type == "ARMATURE"),
        None
    )

    if modifier is None or modifier.object != armature:
        raise RuntimeError(
            f'{test["name"]}: armature modifier target mismatch'
        )

    base_vertices = mesh.data.vertices
    if not base_vertices:
        raise RuntimeError(f'{test["name"]}: mesh has no vertices')

    print(f'\n--- {test["name"]} ---')
    print("Armature:", armature.name)
    print("Mesh:", mesh.name)
    print("Action:", animation_data.action.name)
    print("Base vertices:", len(base_vertices))

    results = []

    for frame in test["frames"]:
        scene.frame_set(frame)

        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated_obj = mesh.evaluated_get(depsgraph)
        evaluated_mesh = evaluated_obj.to_mesh()

        try:
            if len(evaluated_mesh.vertices) != len(base_vertices):
                raise RuntimeError(
                    f'{test["name"]}, frame {frame}: vertex count mismatch'
                )

            displacements = [
                (original.co - evaluated.co).length
                for original, evaluated in zip(
                    base_vertices, evaluated_mesh.vertices
                )
            ]

            changed = sum(value > 1e-6 for value in displacements)
            total = len(displacements)
            percentage = changed / total * 100.0

            result = changed > 0
            results.append(result)

            print(f"\nFrame: {frame}")
            print(f"Changed vertices: {changed}/{total}")
            print(f"Changed percentage: {percentage:.2f}%")
            print(f"Maximum displacement: {max(displacements):.8f}")
            print(
                "Average displacement: "
                f"{sum(displacements) / total:.8f}"
            )
            print("Status:", "PASS" if result else "WARNING")

        finally:
            evaluated_obj.to_mesh_clear()

    passed = all(results)
    print(
        f'\n{test["name"]} result:',
        "PASS" if passed else "WARNING"
    )
    return passed


def main():
    scene = bpy.context.scene
    original_frame = scene.frame_current
    overall_results = []

    print("\n========== SYNDATA-FIT DEFORMATION VALIDATION ==========")
    print("Read-only evaluation; no rendering or file saving.")

    try:
        for test in TESTS:
            result = validate_deformation(test, scene)
            overall_results.append((test["name"], result))

    finally:
        scene.frame_set(original_frame)

    print("\n========== FINAL SUMMARY ==========")

    for name, passed in overall_results:
        print(f'{name}: {"PASS" if passed else "WARNING"}')

    print("Original scene frame restored:", scene.frame_current)
    print("No Blender project data was intentionally modified.")
    print("No file was saved.")
    print("\n========== VALIDATION COMPLETE ==========")


if __name__ == "__main__":
    main()
