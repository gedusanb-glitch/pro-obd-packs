import gzip, json, os, hashlib

with open("build_packs.py", "r", encoding="utf-8") as f:
    src = f.read()

# Cargar el script actual para aprovechar COMMON_PIDS, COMMON_OBD_DTCS y las 34 marcas base
ns = {}
exec(src.split("catalog_items =")[0], ns)
brands = ns["BRANDS"]
common_pids = ns["COMMON_PIDS"]
common_dtcs = ns["COMMON_OBD_DTCS"]

# Catálogo detallado por modelo individual, años, versiones y motorizaciones
DETAILED_MODELS = {
    "nissan_infiniti": [
        {"model": "Nissan Tiida (Sedán / Hatchback)", "years": "2006-2018", "engines": ["1.6L HR16DE (Emotion/Drive)", "1.8L MR18DE (Comfort/Emotion/Premium)"]},
        {"model": "Nissan Versa / V-Drive (N17 / N18)", "years": "2012-2026", "engines": ["1.6L HR16DE Sense / Advance / Exclusive", "1.6L HR16DE Platinum CVT"]},
        {"model": "Nissan March (K13)", "years": "2011-2026", "engines": ["1.6L HR16DE Active / Sense / Advance / SR"]},
        {"model": "Nissan Sentra (B16 / B17 / B18)", "years": "2007-2026", "engines": ["2.0L MR20DE (B16)", "1.8L MRA8DE (B17 Sense/Advance/SR)", "2.0L MR20DD (B18 Sense/Advance/SR Platinum)", "1.6L Turbo NISMO"]},
        {"model": "Nissan Tsuru (B13)", "years": "1996-2017", "engines": ["1.6L GA16DNE GS I / GS II"]},
        {"model": "Nissan Altima (L32 / L33 / L34)", "years": "2007-2026", "engines": ["2.5L QR25DE Advance / Sense", "3.5L VQ35DE V6 Exclusive", "2.0L VC-Turbo KR20DDET SR"]},
        {"model": "Nissan Maxima (A35 / A36)", "years": "2009-2023", "engines": ["3.5L VQ35DE V6 SR / Platinum"]},
        {"model": "Nissan Kicks (P15 / P16)", "years": "2017-2026", "engines": ["1.6L HR16DE Sense / Advance / Exclusive", "1.2L e-POWER Híbrido", "2.0L MR20DD (2025+)"]},
        {"model": "Nissan X-Trail / Rogue (T31 / T32 / T33)", "years": "2008-2026", "engines": ["2.5L QR25DE Sense / Advance / Exclusive", "2.0L Hybrid", "1.5L VC-Turbo / e-POWER (T33)"]},
        {"model": "Nissan Qashqai / Rogue Sport", "years": "2014-2026", "engines": ["2.0L MR20DD", "1.3L DiG-T Mild Hybrid"]},
        {"model": "Nissan Murano (Z51 / Z52)", "years": "2009-2025", "engines": ["3.5L VQ35DE V6 AWD/FWD"]},
        {"model": "Nissan Pathfinder (R51 / R52 / R53)", "years": "2005-2026", "engines": ["4.0L VQ40DE V6", "3.5L VQ35DD V6 4WD"]},
        {"model": "Nissan Frontier / NP300 (D22 / D23)", "years": "2008-2026", "engines": ["2.4L KA24DE", "2.5L QR25DE Gasolina SE/LE/PRO-4X", "2.5L YD25DDTi Turbo Diésel 4x4"]},
        {"model": "Nissan Titan / Armada", "years": "2004-2026", "engines": ["5.6L VK56DE / VK56VD Endurance V8"]},
        {"model": "Nissan Urvan / NV350", "years": "2008-2026", "engines": ["2.5L QR25DE Gasolina", "2.5L YD25DDTi Diésel"]},
        {"model": "Infiniti Q50 / Q60", "years": "2014-2024", "engines": ["2.0L Turbo", "3.7L VQ37VHR V6", "3.0L VR30DDTT Twin-Turbo 300/400 Sport", "3.5L Hybrid"]},
        {"model": "Infiniti QX50 / QX55 / QX60 / QX80", "years": "2014-2026", "engines": ["2.0L VC-Turbo", "3.5L VQ35DD V6", "5.6L VK56VD V8"]}
    ],
    "jeep_fca": [
        {"model": "Jeep Grand Cherokee (WJ / WK / WK2 / WL)", "years": "1999-2026", "engines": ["4.0L PowerTech I6 / 4.7L PowerTech V8 (WJ/WK)", "3.6L Pentastar V6 (Laredo / Limited / Altitude)", "5.7L HEMI V8 (Limited / Overland / Summit)", "6.1L / 6.4L HEMI V8 SRT8", "6.2L Supercharged HEMI V8 Trackhawk", "3.0L EcoDiesel V6 Turbo", "2.0L Turbo 4xe Plug-in Hybrid (WL)"]},
        {"model": "Jeep Wrangler (TJ / JK / JL)", "years": "1997-2026", "engines": ["4.0L I6 (TJ)", "3.8L V6 (JK 2007-2011)", "3.6L Pentastar V6 (Sport / Sahara / Rubicon)", "2.0L Hurricane Turbo I4", "6.4L HEMI V8 Rubicon 392", "2.0L Turbo 4xe Hybrid"]},
        {"model": "Jeep Gladiator (JT)", "years": "2020-2026", "engines": ["3.6L Pentastar V6 Sport / Mojave / Rubicon", "3.0L EcoDiesel V6"]},
        {"model": "Jeep Compass (MK / MP)", "years": "2007-2026", "engines": ["2.0L / 2.4L World Engine CVT", "2.4L Tigershark MultiAir (Latitude/Limited/Trailhawk)", "1.3L GSE Turbo T270"]},
        {"model": "Jeep Patriot (MK)", "years": "2007-2017", "engines": ["2.0L I4 Sport", "2.4L World Engine Latitude / Limited"]},
        {"model": "Jeep Renegade (BU)", "years": "2015-2026", "engines": ["1.8L E.torQ", "2.4L Tigershark", "1.3L Turbo T270"]},
        {"model": "Jeep Cherokee (KJ / KK / KL)", "years": "2002-2023", "engines": ["3.7L PowerTech V6 (Liberty)", "2.4L Tigershark I4", "3.2L Pentastar V6 Limited / Trailhawk", "2.0L Turbo I4"]},
        {"model": "RAM 1500 / 2500 / 3500 (DS / DT)", "years": "2006-2026", "engines": ["3.6L Pentastar V6 eTorque", "5.7L HEMI V8 SLT / Bighorn / Laramie / Limited", "6.2L Supercharged HEMI TRX", "6.4L HEMI V8 Heavy Duty", "6.7L Cummins Turbo Diésel"]},
        {"model": "RAM 700 / ProMaster / ProMaster Rapid", "years": "2014-2026", "engines": ["1.3L FireFly / 1.4L Fire", "1.6L E.torQ", "3.6L Pentastar V6 (ProMaster)"]},
        {"model": "Dodge Journey / Durango", "years": "2009-2026", "engines": ["2.4L I4 SE/SXT", "3.6L Pentastar V6 GT/Citadel", "1.5L Turbo (Journey 2022+)", "5.7L / 6.4L / 6.2L HEMI V8 (Durango R/T / SRT / Hellcat)"]},
        {"model": "Dodge Charger / Challenger / Attitude / Neon", "years": "2008-2026", "engines": ["1.2L 3-Cil (Attitude)", "1.6L E.torQ (Neon)", "3.6L Pentastar V6 SXT/GT", "5.7L HEMI R/T", "6.4L HEMI Scat Pack", "6.2L Supercharged SRT Hellcat"]},
        {"model": "Chrysler 300 / Town & Country / Pacifica", "years": "2008-2026", "engines": ["3.6L Pentastar V6 Touring / Limited", "5.7L HEMI V8 300C", "3.6L Hybrid (Pacifica)"]}
    ],
    "bmw_motorrad": [
        {"model": "BMW R 1250 GS / R 1250 GS Adventure (K50 / K51)", "years": "2019-2024", "engines": ["1254cc Boxer ShiftCam (Base / Rallye / Trophy / Triple Black)"]},
        {"model": "BMW R 1300 GS / R 1300 GS Adventure", "years": "2024-2026", "engines": ["1300cc Boxer ShiftCam ASA / Manual"]},
        {"model": "BMW R 1200 GS / GSA (Aire y LC)", "years": "2004-2018", "engines": ["1170cc Boxer Aire/Aceite (2004-2012)", "1170cc Boxer Liquid Cooled (2013-2018)"]},
        {"model": "BMW S 1000 RR / S 1000 R / S 1000 XR / M 1000 RR", "years": "2010-2026", "engines": ["999cc 4-Cilindros ShiftCam"]},
        {"model": "BMW F 750 GS / F 850 GS / F 850 GSA", "years": "2018-2024", "engines": ["853cc Bicilíndrico Paralelo"]},
        {"model": "BMW F 800 GS / F 900 GS / F 900 R / F 900 XR", "years": "2008-2026", "engines": ["798cc Rotax Bicilíndrico", "895cc Bicilíndrico (2020-2026)"]},
        {"model": "BMW G 310 GS / G 310 R", "years": "2017-2026", "engines": ["313cc Monocilíndrico"]},
        {"model": "BMW R nineT / R 12 / R 18", "years": "2014-2026", "engines": ["1170cc Boxer Aire/Aceite", "1802cc Big Boxer"]}
    ]
}

BASE_URL = "https://githubusercontent.com"
catalog_items = []

for b in brands:
    models_list = DETAILED_MODELS.get(b["id"], b["models"])
    full_dtcs = dict(common_dtcs)
    full_dtcs.update(b["dtcs"])
    full_pids = list(common_pids) + list(b["pids"])
    pack_data = {
        "schema_version": 3,
        "id": b["id"],
        "name": b["name"],
        "version": "3.0.0",
        "category": b["category"],
        "protocols": b["protocols"],
        "requires_sgw": b["sgw"],
        "models": models_list,
        "modules": b["modules"],
        "extended_pids": full_pids,
        "manufacturer_dtcs": full_dtcs
    }
    raw_bytes = json.dumps(pack_data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    filename = f"{b['id']}_v3.json.gz"
    filepath = os.path.join("packs", filename)
    with open(filepath, "wb") as f:
        f.write(gz_bytes)
    sha256 = hashlib.sha256(gz_bytes).hexdigest()
    catalog_items.append({
        "id": b["id"],
        "name": b["name"],
        "category": b["category"],
        "region": b["region"],
        "version": "3.0.0",
        "size_bytes": len(gz_bytes),
        "model_count": len(models_list),
        "dtc_count": len(full_dtcs),
        "module_count": len(b["modules"]),
        "sha256": sha256,
        "url": f"{BASE_URL}/{filename}"
    })

catalog = {
    "catalog_version": "3.0.0",
    "updated_at": "2026-12-28",
    "total_packs": len(catalog_items),
    "packs": catalog_items
}

with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

print(f"OK v3.0.0: Catalogo actualizado con modelos individuales, anos y versiones detalladas")
