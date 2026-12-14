"""Export the three Eastbank house designs at their doorstep origins for town streets."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_canyon_carpentry import WOOD, block, timber
from cloud_canyon_rock import RockMesh
from cloud_canyon_village_houses import bakery, cottage, weaver, window
from export_playable_village import pack_model, simplify


def place_wall(house, panel, x, y, nx, ny):
    """Turn a front-facing wall detail towards its lane or yard."""
    indices = house.ring([(x - u*ny - v*nx, y + u*nx - v*ny, h)
                          for u, v, h in panel.vertices])
    for face, color in zip(panel.faces, panel.colors):
        house.face([indices[i] for i in face], color[:3])


def finish_elevations(house, kind):
    # A flying player sees the side and yard elevations before the front door.
    # Use the same shaped shutters, sills and lintels as the original street front.
    rear = RockMesh()
    for u in (-.96, .96):
        window(rear, u, 0, 3.0 if kind == "weaver" else 1.12, .70, .91, u < 0)
    if kind == "weaver":
        window(rear, 0, 0, 4.94, .60, .64)
        place_wall(house, rear, 0, 1.69, 0, 1)
        side = RockMesh()
        window(side, -.66, 0, 2.92, .81, .90, True)
        window(side, .83, 0, 2.92, .59, .90)
        place_wall(house, side, 2.10, 0, 1, 0)
        return
    cx = -.60 if kind == "bakery" else 0
    place_wall(house, rear, cx, 1.68 if kind == "bakery" else 1.62, 0, 1)
    half_length = 2.03 if kind == "bakery" else 2.36
    for direction in (-1, 1):
        gable = RockMesh()
        if kind == "cottage" or direction < 0:  # Keep the outside oven and chimney free.
            window(gable, -.05, 0, 1.08, .87, .93, True)
        block(gable, 0, -.04, 2.65, 3.10, .105, .13, WOOD)
        window(gable, 0, 0, 2.96, .49, .51)
        for side in (-1, 1):
            timber(gable, (side*1.06, -.06, 2.77), (side*.46, -.06, 3.34), .105, .11, WOOD)
        place_wall(house, gable, cx + direction * half_length, 0, direction, 0)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    target = root / "src/game/world/models/village-homes.glb"
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for kind, design in (("cottage", cottage), ("weaver", weaver), ("bakery", bakery)):
        house = design()
        finish_elevations(house, kind)
        home = house.finish(kind)
        simplify(home, .63)
        home.data.validate()
        home.data.update()
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_yup=True,
                              export_animations=False, export_lights=False, export_cameras=False,
                              export_vertex_color="MATERIAL", export_all_vertex_colors=False)
    target.write_bytes(pack_model(target.read_bytes(), 512))
