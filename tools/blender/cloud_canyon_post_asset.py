"""Reusable posthouse collection and its four interchangeable, floor-aligned parts."""

import bpy

from cloud_canyon_post_freight import make_post_freight
from cloud_canyon_posthouse import make_posthouse_shell


def make_posthouse_asset():
    house = bpy.data.collections.new("Dragon Airmail Posthouse")
    house.asset_mark()
    house.asset_data.description = "Cliffside postal station. Floor datum Z=0, frontage faces -Y."
    parts = make_posthouse_shell() + make_post_freight()
    for module in ("body", "roof", "awning", "deck"):
        members = [obj for obj in parts if obj["posthouse_part"] == module]
        assert members, f"Missing posthouse {module}"
        group = bpy.data.collections.new(f"Posthouse {module}")
        group.asset_mark()
        group.asset_data.description = f"Airmail station {module}. Shares the posthouse floor datum."
        house.children.link(group)
        pivot = bpy.data.objects.new(f"Posthouse {module}", None)
        group.objects.link(pivot)
        for obj in members:
            for previous in list(obj.users_collection):
                previous.objects.unlink(obj)
            group.objects.link(obj)
            if obj.parent is None:
                obj.parent = pivot

    instance = bpy.data.objects.new("Dragon airmail posthouse", None)
    bpy.context.collection.objects.link(instance)
    instance.instance_type = "COLLECTION"
    instance.instance_collection = house
    instance["license"] = "project-authored"
    return instance
