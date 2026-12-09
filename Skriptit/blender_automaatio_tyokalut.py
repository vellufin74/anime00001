import bpy
import math
import os


def tuo_blend_objektit(tiedostopolku, kokoelman_nimi):
    """Tuo kaikki objektit ulkoisesta .blend-tiedostosta omaan kokoelmaansa."""
    if not os.path.exists(tiedostopolku):
        print(f"Virhe: Tiedostoa ei löydy: {tiedostopolku}")
        return []

    kokoelma = bpy.data.collections.get(kokoelman_nimi)
    if not kokoelma:
        kokoelma = bpy.data.collections.new(kokoelman_nimi)
        bpy.context.scene.collection.children.link(kokoelma)

    with bpy.data.libraries.load(tiedostopolku, link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)

    tuodut = []
    for obj in data_to.objects:
        if obj is not None:
            kokoelma.objects.link(obj)
            tuodut.append(obj)
    return tuodut


def valmistele_perusvartalo(vartalo_obj):
    """Poistaa VRoidin oletusalusvaatteet, pehmentää pinnan ja lisää törmäysfysiikan."""
    bpy.ops.object.select_all(action='DESELECT')
    vartalo_obj.select_set(True)
    bpy.context.view_layer.objects.active = vartalo_obj
    bpy.ops.object.shade_smooth()

    for slot in vartalo_obj.material_slots:
        mat = slot.material
        if mat and any(sana in mat.name.lower() for sana in ("innerwear", "underwear")):
            mat.blend_method = 'CLIP'
            if mat.use_nodes:
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                if bsdf and "Alpha" in bsdf.inputs:
                    bsdf.inputs["Alpha"].default_value = 0.0

    if not any(m.type == 'COLLISION' for m in vartalo_obj.modifiers):
        col = vartalo_obj.modifiers.new(name="BodyCollision", type='COLLISION')
        vartalo_obj.collision.thickness_outer = 0.002


def pue_vaate_hahmolle(vartalo_obj, armature_obj, vaate_obj, on_alusvaate=False, karvoitus_kokoelma_nimi=None):
    """Liittää vaatteen tai anatomisen osan hahmon luurankoon ja siirtää luupainot vartalolta."""
    vaate_obj.parent = armature_obj
    arm_mod = next((m for m in vaate_obj.modifiers if m.type == 'ARMATURE'), None)
    if not arm_mod:
        arm_mod = vaate_obj.modifiers.new(name="Armature", type='ARMATURE')
    arm_mod.object = armature_obj

    bpy.ops.object.select_all(action='DESELECT')
    vartalo_obj.select_set(True)
    vaate_obj.select_set(True)
    bpy.context.view_layer.objects.active = vaate_obj

    bpy.ops.object.data_transfer(
        use_reverse_transfer=True,
        data_type='VGROUP_WEIGHTS',
        vert_mapping='POLYINTERP_NEAREST',
        layers_select_src='ACTIVE',
        layers_select_dst='ACTIVE'
    )

    if on_alusvaate and karvoitus_kokoelma_nimi:
        karva_kol = bpy.data.collections.get(karvoitus_kokoelma_nimi)
        if karva_kol:
            karva_kol.hide_viewport = True
            karva_kol.hide_render = True


def kiinnita_luuhun(osa_obj, armature_obj, luun_nimi):
    """Kiinnittää jäykän asusteen tai korun suoraan tiettyyn luuhun."""
    osa_obj.parent = armature_obj
    osa_obj.parent_type = 'BONE'
    osa_obj.parent_bone = luun_nimi


def kiinnita_ihopisteeseen_vertex_parent(koru_obj, vartalo_obj):
    """Kiinnittää lävistyksen kolmeen lähimpään ihon verteksiin (Vertex Parent)."""
    mesh = vartalo_obj.data
    sijainti = koru_obj.location
    etaisyydet = [( (vartalo_obj.matrix_world @ v.co - sijainti).length, v.index ) for v in mesh.vertices]
    etaisyydet.sort(key=lambda x: x[0])
    lahimmat = [idx for _, idx in etaisyydet[:3]]

    koru_obj.parent = vartalo_obj
    koru_obj.parent_type = 'VERTEX_3'
    koru_obj.parent_vertices = lahimmat


def tee_lapikuultava_nailon(materiaali, alpha_arvo=0.45, vari=(0.05, 0.05, 0.05, 1.0)):
    """Muuttaa materiaalin läpikuultavaksi nailoniksi (yhteensopiva Blender 4.2 / 5.3 Eevee Nextin kanssa)."""
    if hasattr(materiaali, "blend_method"):
        materiaali.blend_method = 'BLEND'
    materiaali.use_nodes = True
    bsdf = materiaali.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = vari
        bsdf.inputs["Alpha"].default_value = alpha_arvo
        bsdf.inputs["Roughness"].default_value = 0.35



def lisaa_vaatefysiikka(hame_obj, pin_group_nimi="Pin_Waist", tuulen_voimakkuus=0):
    """Lisää hameelle kangasfysiikan (Cloth) vyötärökiinnityksellä."""
    cloth = hame_obj.modifiers.new(name="Cloth", type='CLOTH')
    cloth.settings.quality = 5
    cloth.settings.mass = 0.25
    if pin_group_nimi in hame_obj.vertex_groups:
        cloth.settings.vertex_group_mass = pin_group_nimi
    cloth.collision_settings.use_self_collision = True
    cloth.collision_settings.distance_min = 0.002


def viimeistele_aikuinen_anatomia_ja_iho(vartalo_obj, kasvot_obj=None, tallennuspolku=None, esikatselupolku=None):
    """Asettaa 18+ metatiedon, yhdistää kasvojen ja vartalon ihonsävyn sekä viimeistelee anatomiset yksityiskohdat."""
    bpy.context.scene["Ikäraja"] = "18+"

    # 1. Vartalon yhtenäinen lämmin ihonsävy + reunavarjostus
    iho_mat = bpy.data.materials.new(name="Body_Skin_3D")
    iho_mat.use_nodes = True
    nt = iho_mat.node_tree
    nt.nodes.clear()

    out_node = nt.nodes.new(type='ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new(type='ShaderNodeBsdfPrincipled')
    bsdf.inputs["Roughness"].default_value = 0.62
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.20

    lw = nt.nodes.new(type='ShaderNodeLayerWeight')
    lw.inputs["Blend"].default_value = 0.35
    mix = nt.nodes.new(type='ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (0.80, 0.54, 0.43, 1.0)
    mix.inputs["B"].default_value = (0.60, 0.36, 0.28, 1.0)

    nt.links.new(lw.outputs["Facing"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    for i, slot in enumerate(vartalo_obj.material_slots):
        if slot.material and slot.material.name == "Nails":
            continue
        vartalo_obj.material_slots[i].material = iho_mat

    # 2. Sävytetään kasvojen iho vastaamaan täsmälleen vartalon ihonsävyä (säilytetään poskipuna/varjot)
    if kasvot_obj:
        for slot in kasvot_obj.material_slots:
            mat = slot.material
            if mat and "skin" in mat.name.lower() and mat.use_nodes:
                f_nt = mat.node_tree
                ihon_kuva = next((n.image for n in f_nt.nodes if n.type == 'TEX_IMAGE' and n.image), None)
                f_nt.nodes.clear()
                f_out = f_nt.nodes.new(type='ShaderNodeOutputMaterial')
                f_bsdf = f_nt.nodes.new(type='ShaderNodeBsdfPrincipled')
                f_bsdf.inputs["Roughness"].default_value = 0.78
                if "Specular IOR Level" in f_bsdf.inputs:
                    f_bsdf.inputs["Specular IOR Level"].default_value = 0.12
                f_nt.links.new(f_bsdf.outputs["BSDF"], f_out.inputs["Surface"])

                if ihon_kuva:
                    f_tex = f_nt.nodes.new(type='ShaderNodeTexImage')
                    f_tex.image = ihon_kuva
                    f_tint = f_nt.nodes.new(type='ShaderNodeMix')
                    f_tint.data_type = 'RGBA'
                    f_tint.blend_type = 'MULTIPLY'
                    f_tint.inputs["Factor"].default_value = 0.85
                    f_tint.inputs["B"].default_value = (0.85, 0.62, 0.52, 1.0)
                    f_nt.links.new(f_tex.outputs["Color"], f_tint.inputs["A"])
                    f_nt.links.new(f_tint.outputs["Result"], f_bsdf.inputs["Base Color"])
                else:
                    f_bsdf.inputs["Base Color"].default_value = (0.80, 0.54, 0.43, 1.0)

    # 3. Anatomisten yksityiskohtien sävy
    yksityiskohta_mat = bpy.data.materials.new(name="Anatomia_Yksityiskohdat")
    yksityiskohta_mat.use_nodes = True
    y_bsdf = yksityiskohta_mat.node_tree.nodes.get("Principled BSDF")
    if y_bsdf:
        y_bsdf.inputs["Base Color"].default_value = (0.68, 0.40, 0.35, 1.0)
        y_bsdf.inputs["Roughness"].default_value = 0.55

    for obj in list(bpy.data.objects):
        if obj.name.startswith("Anatomia_Osa_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    armature = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    mesh = vartalo_obj.data

    # 4. Pehmeät, luonnolliset rintojen areolat ja matalat nipukat
    for puoli, merkki in [("Vasen", 1.0), ("Oikea", -1.0)]:
        etu_pisteet = [
            v.co for v in mesh.vertices
            if 1.23 <= v.co.z <= 1.29 and 0.055 <= merkki * v.co.x <= 0.085 and v.co.y < -0.05
        ]
        if etu_pisteet:
            kx = sum(p.x for p in etu_pisteet) / len(etu_pisteet)
            ky = min(p.y for p in etu_pisteet)
            kz = sum(p.z for p in etu_pisteet) / len(etu_pisteet)

            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.015, location=(kx, ky + 0.0025, kz))
            areola = bpy.context.active_object
            areola.name = f"Anatomia_Osa_Areola_{puoli}"
            areola.scale = (1.15, 0.25, 1.15)
            bpy.ops.object.transform_apply(scale=True)
            bpy.ops.object.shade_smooth()
            areola.data.materials.append(yksityiskohta_mat)

            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.0038, location=(kx, ky - 0.0018, kz))
            nipukka = bpy.context.active_object
            nipukka.name = f"Anatomia_Osa_Nipukka_{puoli}"
            nipukka.scale = (1.0, 0.85, 1.0)
            bpy.ops.object.transform_apply(scale=True)
            bpy.ops.object.shade_smooth()
            nipukka.data.materials.append(yksityiskohta_mat)

            if armature:
                pue_vaate_hahmolle(vartalo_obj, armature, areola, on_alusvaate=False)
                pue_vaate_hahmolle(vartalo_obj, armature, nipukka, on_alusvaate=False)

    # 5. Alakerran sijainti tiiviisti ihon myötäisesti (takapää ylös ihoon +28° kulmalla)
    haarovali_pisteet = [v.co for v in mesh.vertices if abs(v.co.x) <= 0.012 and -0.03 <= v.co.y <= 0.03 and 0.85 <= v.co.z <= 0.94]
    crotch_z = min((p.z for p in haarovali_pisteet), default=0.875)

    for puoli, merkki in [("Vasen", 1.0), ("Oikea", -1.0)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.010, location=(merkki * 0.0044, -0.008, crotch_z + 0.018))
        labia = bpy.context.active_object
        labia.name = f"Anatomia_Osa_Lantio_{puoli}"
        labia.scale = (0.45, 1.65, 0.42)
        labia.rotation_euler = (math.radians(28), 0, 0)  # Nousee taaksepäin haarovälin kaarta pitkin ihoon
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        bpy.ops.object.shade_smooth()
        labia.data.materials.append(yksityiskohta_mat)

        if armature:
            pue_vaate_hahmolle(vartalo_obj, armature, labia, on_alusvaate=False)



    # 6. Tallennus ja esikatselurenderöinti
    if tallennuspolku:
        bpy.ops.wm.save_as_mainfile(filepath=tallennuspolku)

    if esikatselupolku:
        bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
        bpy.context.scene.render.filepath = esikatselupolku
        bpy.ops.render.render(write_still=True)
