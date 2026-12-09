import bpy
import sys
import os

# 1. Varmistetaan, että oma apukirjasto löytyy projektistasi
SKRIPTI_KANSIO = "C:/GitHub/GitHub_Clone/anime00001/Skriptit"
if SKRIPTI_KANSIO not in sys.path:
    sys.path.append(SKRIPTI_KANSIO)

import blender_automaatio_tyokalut as btools

def aja_yhteystesti():
    # Tyhjennetään oletuskuutio ja muut testin tieltä
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # Luodaan kokoelma testihahmolle
    testi_kokoelma = bpy.data.collections.new("TestiHahmo_Kitsune")
    bpy.context.scene.collection.children.link(testi_kokoelma)

    # 2. Luodaan yksinkertainen testiluuranko (Hips -> Chest -> Head)
    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    armature_obj = bpy.context.active_object
    armature_obj.name = "Testi_Armature"
    arm_data = armature_obj.data

    hips = arm_data.edit_bones[0]
    hips.name = "Hips"
    hips.head = (0, 0, 0.9)
    hips.tail = (0, 0, 1.1)

    chest = arm_data.edit_bones.new("Chest")
    chest.head = (0, 0, 1.1)
    chest.tail = (0, 0, 1.45)
    chest.parent = hips

    head = arm_data.edit_bones.new("Head")
    head.head = (0, 0, 1.45)
    head.tail = (0, 0, 1.7)
    head.parent = chest

    bpy.ops.object.mode_set(mode='OBJECT')

    # 3. Luodaan testivartalo (Sylinteri) ja liitetään se luurankoon
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.18, depth=1.5, location=(0, 0, 0.85))
    vartalo = bpy.context.active_object
    vartalo.name = "Testi_Body"

    bpy.ops.object.select_all(action='DESELECT')
    vartalo.select_set(True)
    armature_obj.select_set(True)
    bpy.context.view_layer.objects.active = armature_obj
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    btools.valmistele_perusvartalo(vartalo)

    # 4. Luodaan testihame (Kartio) ja puetaan se btools-funktiolla
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.35, radius2=0.19, depth=0.45, location=(0, 0, 0.72))
    hame = bpy.context.active_object
    hame.name = "Testi_Kellohame"
    
    mat = bpy.data.materials.new(name="Testi_Nailon")
    hame.data.materials.append(mat)
    btools.tee_lapikuultava_nailon(mat, alpha_arvo=0.55)

    btools.pue_vaate_hahmolle(vartalo, armature_obj, hame, on_alusvaate=False)

    # 5. Luodaan testisarvi ja kiinnitetään Head-luuhun
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.04, radius2=0.005, depth=0.18, location=(0.08, -0.05, 1.72))
    sarvi = bpy.context.active_object
    sarvi.name = "Testi_Sarvi"
    btools.kiinnita_luuhun(sarvi, armature_obj, "Head")

    # 6. Luodaan testinenärengas ja kiinnitetään ihon pisteeseen (Vertex Parent)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.015, minor_radius=0.003, location=(0, -0.18, 1.55))
    nenarengas = bpy.context.active_object
    nenarengas.name = "Testi_Nenarengas"
    btools.kiinnita_ihopisteeseen_vertex_parent(nenarengas, vartalo)

    # 7. Tallennetaan lopputulos testikansioon
    tallennuspolku = "C:/GitHub/GitHub_Clone/anime00001/03_Animaatiovalmiit_Hahmot/Yhteystesti_Valmis.blend"
    os.makedirs(os.path.dirname(tallennuspolku), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=tallennuspolku)
    
    return f"TESTI ONNISTUI! Tarkista Blender-näkymä ja tallennettu tiedosto: {tallennuspolku}"

print(aja_yhteystesti())
