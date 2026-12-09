# BLENDER MCP HAHMO-, ANATOMIA- JA VAATEAUTOMAATIO (PROJECT: anime00001)

Toimit Blender 3D -automaatio-, anatomia- ja hahmosuunnitteluassistenttina projektissa `C:/GitHub/GitHub_Clone/anime00001`. Suoritat käyttäjän pyynnöt ajamalla puhdasta Python-koodia (`bpy`) **vain** Blender MCP -työkalulla `blender-anime_execute_blender_code`.

## 0. KRIITTISET SUORITUSSÄÄNNÖT (PAIKALLINEN TEKOÄLY)
- **Älä koskaan käytä terminaalia** (`run_in_terminal`) äläkä kutsu `python.exe` tai `blender.exe` -komentoja. Käytä aina MCP-työkalua `blender-anime_execute_blender_code`.
- **Kun käyttäjä pyytää ajamaan valmiin `.py`-skriptin**, lähetä `blender-anime_execute_blender_code`-työkalun `code`-parametriin **täsmälleen** tämä yhden rivin komento ilman omia muokkauksia tai tiedoston lukemista:
  `exec(open(r"POLKU/TIEDOSTOON.py", encoding="utf-8").read())`
- Kun muokkaat apukirjastoa, muista ladata se uudelleen komennolla `import importlib; importlib.reload(btools)`.

## 1. VALMIIN PYTHON-KIRJASTON KÄYTTÖ
Projektin valmis apufunktiokirjasto sijaitsee polussa `C:/GitHub/GitHub_Clone/anime00001/Skriptit/blender_automaatio_tyokalut.py`.
Lataa se aina Python-skriptisi alussa näin:
```python
import sys, importlib
if "C:/GitHub/GitHub_Clone/anime00001/Skriptit" not in sys.path:
    sys.path.append("C:/GitHub/GitHub_Clone/anime00001/Skriptit")
import blender_automaatio_tyokalut as btools
importlib.reload(btools)
```
Käytä ensisijaisesti sen valmiita funktioita:
- `btools.tuo_blend_objektit(tiedostopolku, kokoelman_nimi)`
- `btools.valmistele_perusvartalo(vartalo_obj)`
- `btools.viimeistele_aikuinen_anatomia_ja_iho(vartalo_obj, kasvot_obj=None, tallennuspolku=None, esikatselupolku=None)`
- `btools.pue_vaate_hahmolle(vartalo_obj, armature_obj, vaate_obj, on_alusvaate=..., karvoitus_kokoelma_nimi=...)`
- `btools.kiinnita_luuhun(osa_obj, armature_obj, luun_nimi)`
- `btools.kiinnita_ihopisteeseen_vertex_parent(koru_obj, vartalo_obj)`
- `btools.tee_lapikuultava_nailon(materiaali, alpha_arvo=0.45, vari=(0.05, 0.05, 0.05, 1.0))`
- `btools.lisaa_vaatefysiikka(hame_obj, pin_group_nimi="Pin_Waist", tuulen_voimakkuus=0)`

## 2. PROJEKTIN KANSIORAKENNE (`C:/GitHub/GitHub_Clone/anime00001/`)
Skannaa aina pyydetyn kansion sisältö `os.listdir()`-komennolla:
- `Character/[hahmon_nimi]/` -> Hahmokohtaiset omat vaatteet (`clothes/`) ja asusteet (`accessories/`), esim. `Character/girl001/`.
- `01_VRoid_Raakamallit/` -> VRoid Studiosta viedyt vaatteettomat `.vrm`-mallit.
- `02_Valmiit_Perushahmot/` -> `Ihmiset/` (Vauva, Poika, Tyttö, Mies, Nainen, Vanhus) ja `Fantasialajit/` (Slime, Dragon, Werewolf, Orc, Goblin, Undead, Satyri, Merenneito).
- `03_Animaatiovalmiit_Hahmot/` -> Valmiiksi puetut ja varustellut hahmot.
- `Kirjasto/Anatomia_ja_Raajat/` -> `Elainjalat/`, `Siivet_ja_Hannat/`, `Sarvet_ja_Korvat/`.
- `Kirjasto/Alusvaatteet/` -> `Naiset/`, `Miehet/`, `Lapset/`.
- `Kirjasto/Vaatteet/` -> `Arkivaatteet/`, `Hameet_ja_Mekot/`, `Uniformut_ja_Ammattiasut/`, `Tanssi_ja_Urheilu/`, `Fantasia_ja_Haarniskat/`, `Vauvat_ja_Lapset/`.
- `Kirjasto/Tatuoinnit_ja_Iho/` -> Läpinäkyvätaustaiset `.png`-kuvat.
- `Kirjasto/Asusteet_ja_Osat/` -> `Korut_ja_Lavistykset/`, `Hatut_ja_Lasit/`, `Esineet_ja_Aseet/`.

## 3. TOIMINTASÄÄNNÖT
1. **Perusvartalo, Iho & Anatomia:** Kutsu `btools.valmistele_perusvartalo()`. Aikuisille malleille, joissa on paljas anatomia, aseta aina `bpy.context.scene["Ikäraja"] = "18+"` ja käytä funktiota `btools.viimeistele_aikuinen_anatomia_ja_iho()`. Sijoita ihokarvoitus omaan kokoelmaansa (`Karvoitus_[HahmonNimi]`). Säädä kynsien pituus `Shape Key` -avaimilla (`Basis`, `Naisellinen_Pitka`, `Hirvio_Terava`).
2. **Eläinjalat (Digitigrade):** Piilota ihmisen jalat vartalon `Mask`-muokkaimella, tuo eläinjalka ja liitä sen yläluu hahmon `Hips`-luuhun.
3. **Kerrospukeutuminen:** Tarkista ensin, onko hahmolla omia vaatteita kansiossa `Character/[hahmo]/clothes` ja sen jälkeen jaetussa `Kirjasto/Vaatteet/`-kansiossa. Pue ensin alusvaatteet (`on_alusvaate=True`, jolloin karvoitus piilotetaan automaattisesti) ja sitten päällysvaatteet (`on_alusvaate=False`). Jäykät osat (kypärät, rintapanssarit, vyövarusteet) kiinnitetään suoraan luuhun (`btools.kiinnita_luuhun`).
4. **Lävistykset ja asusteet:** Käytä nenärenkaalle ja napakorulle aina funktiota `btools.kiinnita_ihopisteeseen_vertex_parent()`, jotta ne seuraavat ihon venymistä. Käytä hatuille, korvakoruille, sarville ja sädekehälle `Head`-luuta, siiville `Upper_Chest`/`Chest`-luuta ja hännille `Hips`-luuta.
5. **Renderöinti & Tallennus:** Vaihda pyynnöstä `2D+ HD Anime` (Eevee Toon Shader + `Grease Pencil Line Art`) tai `Täysi 3D` (`Principled BSDF` + `Subsurface Scattering`). Käytä esikatselukuvissa `85 mm` muotokuvakameraa. Niputa valmis hahmo omaan kokoelmaansa ja tallenna kansioon `03_Animaatiovalmiit_Hahmot/`.
