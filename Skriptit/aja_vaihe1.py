import sys
import bpy
import math
import importlib

sys.path.append("C:/GitHub/GitHub_Clone/anime00001/Skriptit")
import blender_automaatio_tyokalut as btools
importlib.reload(btools)

for obj in list(bpy.context.scene.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

bpy.ops.import_scene.gltf(filepath="C:/GitHub/GitHub_Clone/anime00001/01_VRoid_Raakamallit/girl0001/girl0001.vrm")

if "glTF_not_exported" in bpy.data.collections:
    bpy.data.collections["glTF_not_exported"].hide_viewport = True
    bpy.data.collections["glTF_not_exported"].hide_render = True

bpy.ops.object.shade_smooth()
btools.valmistele_perusvartalo(bpy.data.objects["Body"])

# 1. Kokovartalokuva (85 mm muotokuvakamera + 180 W sivuvalo)
bpy.ops.object.camera_add(location=(0, -4.2, 0.92), rotation=(math.radians(90), 0, 0))
cam = bpy.context.active_object
cam.data.lens = 85
bpy.context.scene.camera = cam

bpy.ops.object.light_add(type='AREA', location=(1.6, -1.6, 1.9), rotation=(math.radians(60), 0, math.radians(45)))
light = bpy.context.active_object
light.data.energy = 180
light.data.size = 1.5

btools.viimeistele_aikuinen_anatomia_ja_iho(
    bpy.data.objects["Body"],
    bpy.data.objects.get("Face"),
    None,
    "C:/GitHub/GitHub_Clone/anime00001/esikatselu_vaihe1_korjattu.png"
)

# 2. Lähikuva jyrkästi alaviistosta + pehmeä sivuvalo (ei ylivalota)
cam.location = (0.14, -0.55, 0.28)
cam.rotation_euler = (math.radians(132), 0, math.radians(14))
cam.data.lens = 70

bpy.ops.object.light_add(type='AREA', location=(0.45, -0.55, 0.25), rotation=(math.radians(125), 0, math.radians(40)))
alavalo = bpy.context.active_object
alavalo.data.energy = 35
alavalo.data.size = 0.8

bpy.context.scene.render.filepath = "C:/GitHub/GitHub_Clone/anime00001/esikatselu_nivuset.png"
bpy.ops.render.render(write_still=True)


# 3. Siivotaan väliaikaiset kamerat ja valot ja tallennetaan puhdas peruspohja
bpy.data.objects.remove(cam, do_unlink=True)
bpy.data.objects.remove(light, do_unlink=True)
bpy.data.objects.remove(alavalo, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath="C:/GitHub/GitHub_Clone/anime00001/02_Valmiit_Perushahmot/Ihmiset/girl0001_pohja.blend")
