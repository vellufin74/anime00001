import sys
import os
import bpy
import math
import importlib

sys.path.append("C:/GitHub/GitHub_Clone/anime00001/Skriptit")
import blender_automaatio_tyokalut as btools
importlib.reload(btools)

# 1. Avataan valmis Vaiheen 1 peruspohja
pohja_polku = "C:/GitHub/GitHub_Clone/anime00001/02_Valmiit_Perushahmot/Ihmiset/girl0001_pohja.blend"
# bpy.ops.wm.open_mainfile(filepath=pohja_polku)
# Käytetään jo auki olevaa pohjatiedostoa (ei katkaista MCP-suoritusta open_mainfile-komennolla)
if "Body" not in bpy.data.objects:
    bpy.ops.wm.open_mainfile(filepath="C:/GitHub/GitHub_Clone/anime00001/02_Valmiit_Perushahmot/Ihmiset/girl0001_pohja.blend")

vartalo = bpy.data.objects["Body"]
armature = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)

# Luodaan kokoelma vaatteille
vaate_kol = bpy.data.collections.new("Vaatteet_girl0001_Maid")
bpy.context.scene.collection.children.link(vaate_kol)

def luo_materiaali(nimi, vari, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name=nimi)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = vari
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

# Materiaalit: alusvaatteet, läpikuultava nailon, maid-mekko, valkoinen esiliina, kiiltävät kengät
mat_alusvaate = luo_materiaali("Musta_Pitsi_Alusvaate", (0.03, 0.03, 0.035, 1.0), roughness=0.55)
mat_nailon = luo_materiaali("Musta_Nailon_Sukkahousut", (0.04, 0.04, 0.045, 1.0), roughness=0.35)
btools.tee_lapikuultava_nailon(mat_nailon, alpha_arvo=0.52, vari=(0.04, 0.04, 0.045, 1.0))

mat_mekko_musta = luo_materiaali("Maid_Mekko_Musta", (0.04, 0.04, 0.05, 1.0), roughness=0.65)
mat_esiliina_valk = luo_materiaali("Maid_Esiliina_Valkoinen", (0.95, 0.95, 0.97, 1.0), roughness=0.60)
mat_kengat = luo_materiaali("Kiiltonahka_Korkokengat", (0.02, 0.02, 0.025, 1.0), roughness=0.18, metallic=0.1)

# 2. Skannataan mahdolliset valmiit .blend-vaatteet Character- ja Kirjasto-kansioista
skannattavat_kansiot = [
    "C:/GitHub/GitHub_Clone/anime0001/Character/girl001/clothes",
    "C:/GitHub/GitHub_Clone/anime00001/Character/girl0001/clothes",
    "C:/GitHub/GitHub_Clone/anime00001/Kirjasto/Alusvaatteet/Naiset",
    "C:/GitHub/GitHub_Clone/anime00001/Kirjasto/Vaatteet/Uniformut_ja_Ammattiasut",
]
tuodut_valmiit = []
for kansio in skannattavat_kansiot:
    if os.path.exists(kansio):
        for tiedosto in os.listdir(kansio):
            if tiedosto.endswith(".blend"):
                polku = os.path.join(kansio, tiedosto).replace("\\", "/")
                objektit = btools.tuo_blend_objektit(polku, "Vaatteet_girl0001_Maid")
                for o in objektit:
                    if o.type == 'MESH':
                        btools.pue_vaate_hahmolle(vartalo, armature, o, on_alusvaate=("alus" in tiedosto.lower()))
                        tuodut_valmiit.append(o.name)

# Apufunktio vartalon pinnasta kopioiduille vaatekerroksille
def luo_vartalokerros(nimi, z_min, z_max, paksuus, offset, materiaali, on_alusvaate=False, y_max=None):
    bpy.ops.object.select_all(action='DESELECT')
    vartalo.select_set(True)
    bpy.window_manager.active_object = vartalo
    bpy.ops.object.duplicate()
    kerros = bpy.context.active_object
    kerros.name = nimi

    # Siirretään omaan vaatekokoelmaan
    for k in list(kerros.users_collection):
        k.objects.unlink(kerros)
    vaate_kol.objects.link(kerros)

    # Poistetaan vanhat materiaalit ja laitetaan uusi vaatemateriaali
    kerros.data.materials.clear()
    kerros.data.materials.append(materiaali)

    # Leikataan pois verteksit, jotka eivät kuulu tähän vaatteeseen
    mesh = kerros.data
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')

    for v in mesh.vertices:
        valitse = not (z_min <= v.co.z <= z_max)
        if y_max is not None and v.co.y > y_max:
            valitse = True
        v.select = valitse

    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='VERT')
    bpy.ops.object.mode_set(mode='OBJECT')

    # Paksunnetaan kangas ulospäin ihosta
    sol = kerros.modifiers.new(name="KangasPaksuus", type='SOLIDIFY')
    sol.thickness = paksuus
    sol.offset = offset
    bpy.ops.object.shade_smooth()

    if armature:
        btools.pue_vaate_hahmolle(vartalo, armature, kerros, on_alusvaate=on_alusvaate, karvoitus_kokoelma_nimi="Karvoitus_girl0001")
    return kerros

# 3. Kerrospukeutuminen (jos valmiita .blend-vaatteita ei ollut vielä kansioissa, rakennetaan koko asukokonaisuus)
if not tuodut_valmiit:
    # Kerros 1: Mustat alusvaatteet (yläosa + alaosa)
    luo_vartalokerros("Alusvaate_Rintaliivit", 1.19, 1.32, 0.0035, 1.0, mat_alusvaate, on_alusvaate=True, y_max=0.04)
    luo_vartalokerros("Alusvaate_Alushousut", 0.86, 0.99, 0.0035, 1.0, mat_alusvaate, on_alusvaate=True)

    # Kerros 2: Läpikuultavat mustat nailonsukkahousut (varpaista vyötärölle)
    luo_vartalokerros("Nailon_Sukkahousut", 0.02, 1.01, 0.0018, 1.0, mat_nailon, on_alusvaate=False)

    # Kerros 3: Anime-Maid-asun yläosa (korsetti / liivi vyötäröltä hartioille)
    luo_vartalokerros("Maid_Ylaosa", 0.96, 1.39, 0.006, 1.2, mat_mekko_musta, on_alusvaate=False)

    # Kerros 4: Kellomainen Maid-hame + valkoinen esiliina (Z = 0.56 - 0.99)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.34, radius2=0.145, depth=0.43, location=(0, 0.01, 0.775))
    hame = bpy.context.active_object
    hame.name = "Maid_Hame"
    for k in list(hame.users_collection):
        k.objects.unlink(hame)
    vaate_kol.objects.link(hame)

    # Poistetaan kartion ylä- ja alapohja, jotta siitä tulee avoin hame
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in hame.data.polygons:
        if abs(p.normal.z) > 0.8:
            p.select = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='FACE')
    bpy.ops.object.mode_set(mode='OBJECT')

    sol_h = hame.modifiers.new(name="HamePaksuus", type='SOLIDIFY')
    sol_h.thickness = 0.004
    bpy.ops.object.shade_smooth()
    hame.data.materials.append(mat_mekko_musta)
    if armature:
        btools.pue_vaate_hahmolle(vartalo, armature, hame, on_alusvaate=False)

    # Valkoinen esiliina hameen etupuolelle
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.16, depth=0.38, location=(0, -0.015, 0.78))
    esiliina = bpy.context.active_object
    esiliina.name = "Maid_Esiliina"
    for k in list(esiliina.users_collection):
        k.objects.unlink(esiliina)
    vaate_kol.objects.link(esiliina)

    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='VERT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in esiliina.data.vertices:
        # Jätetään vain etupuolen kaari (Y < -0.04) ja poistetaan ylä-/alapohja
        if v.co.y > -0.04 or abs(v.co.z) > 0.185:
            v.select = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='VERT')
    bpy.ops.object.mode_set(mode='OBJECT')

    esiliina.scale = (1.1, 1.35, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    sol_e = esiliina.modifiers.new(name="EsiliinaPaksuus", type='SOLIDIFY')
    sol_e.thickness = 0.004
    bpy.ops.object.shade_smooth()
    esiliina.data.materials.append(mat_esiliina_valk)
    if armature:
        btools.pue_vaate_hahmolle(vartalo, armature, esiliina, on_alusvaate=False)

    # Kerros 5: Valkoinen maid-panta pään päälle (kiinnitetään Head-luuhun)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.115, minor_radius=0.016, location=(0, 0.01, 1.56), rotation=(math.radians(75), 0, 0))
    panta = bpy.context.active_object
    panta.name = "Maid_Paapanta"
    for k in list(panta.users_collection):
        k.objects.unlink(panta)
    vaate_kol.objects.link(panta)
    bpy.ops.object.shade_smooth()
    panta.data.materials.append(mat_esiliina_valk)
    if armature:
        paa_luu = next((b.name for b in armature.data.bones if "head" in b.name.lower()), None)
        if paa_luu:
            btools.kiinnita_luuhun(panta, armature, paa_luu)

    # Kerros 6: Mustat korkokengät jalkoihin
    for puoli, merkki in [("Vasen", 1.0), ("Oikea", -1.0)]:
        jalka_pisteet = [v.co for v in vartalo.data.vertices if v.co.z <= 0.08 and merkki * v.co.x > 0.02]
        if jalka_pisteet:
            jx = sum(p.x for p in jalka_pisteet) / len(jalka_pisteet)
            jy = sum(p.y for p in jalka_pisteet) / len(jalka_pisteet)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(jx, jy - 0.015, 0.032))
            kenka = bpy.context.active_object
            kenka.name = f"Korkokenka_{puoli}"
            kenka.scale = (0.075, 0.19, 0.055)
            bpy.ops.object.transform_apply(scale=True)
            sub_k = kenka.modifiers.new(name="Pehmennys", type='SUBSURF')
            sub_k.levels = 2
            bpy.ops.object.shade_smooth()
            kenka.data.materials.append(mat_kengat)
            for k in list(kenka.users_collection):
                k.objects.unlink(kenka)
            vaate_kol.objects.link(kenka)
            if armature:
                btools.pue_vaate_hahmolle(vartalo, armature, kenka, on_alusvaate=False)

# 4. Esikatselurenderöinti (85 mm muotokuvakamera) ja valmiin hahmon tallennus
bpy.ops.object.camera_add(location=(0, -4.2, 0.92), rotation=(math.radians(90), 0, 0))
cam = bpy.context.active_object
cam.data.lens = 85
bpy.context.scene.camera = cam

bpy.ops.object.light_add(type='AREA', location=(1.6, -1.6, 1.9), rotation=(math.radians(60), 0, math.radians(45)))
light = bpy.context.active_object
light.data.energy = 200
light.data.size = 1.5

bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
bpy.context.scene.render.filepath = "C:/GitHub/GitHub_Clone/anime00001/esikatselu_vaihe2.png"
bpy.ops.render.render(write_still=True)

bpy.data.objects.remove(cam, do_unlink=True)
bpy.data.objects.remove(light, do_unlink=True)
os.makedirs("C:/GitHub/GitHub_Clone/anime00001/03_Animaatiovalmiit_Hahmot", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath="C:/GitHub/GitHub_Clone/anime00001/03_Animaatiovalmiit_Hahmot/girl0001_maid.blend")
print("Vaihe 2 valmis! Tallennettu polkuun 03_Animaatiovalmiit_Hahmot/girl0001_maid.blend")
