import gzip, json, os, hashlib

with open("build_packs.py", "r", encoding="utf-8-sig") as f:
    src = f.read()

ns = {}
exec(src.split("catalog_items =")[0], ns)
brands = ns["BRANDS"]
common_pids = ns["COMMON_PIDS"]
common_dtcs = ns["COMMON_OBD_DTCS"]

EXTRA = {
    "nissan_infiniti": [
        {"model": "Nissan Tiida (Sed?n / Hatchback)", "years": "2006-2018", "engines": ["1.6L HR16DE Emotion/Drive", "1.8L MR18DE Comfort/Emotion/Premium"]},
        {"model": "Nissan Versa / V-Drive (N17 / N18)", "years": "2012-2026", "engines": ["1.6L HR16DE Sense / Advance / Exclusive / Platinum"]},
        {"model": "Nissan March (K13)", "years": "2011-2026", "engines": ["1.6L HR16DE Active / Sense / Advance / SR"]},
        {"model": "Nissan Sentra (B16 / B17 / B18)", "years": "2007-2026", "engines": ["2.0L MR20DE (B16)", "1.8L MRA8DE (B17)", "2.0L MR20DD (B18)", "1.6L Turbo NISMO"]},
        {"model": "Nissan Tsuru (B13)", "years": "1996-2017", "engines": ["1.6L GA16DNE GS I / GS II"]},
        {"model": "Nissan Altima / Maxima", "years": "2007-2026", "engines": ["2.5L QR25DE", "3.5L VQ35DE V6", "2.0L VC-Turbo"]},
        {"model": "Nissan Kicks / Qashqai / X-Trail / Rogue", "years": "2008-2026", "engines": ["1.6L HR16DE", "1.2L e-POWER", "2.5L QR25DE", "1.5L VC-Turbo"]},
        {"model": "Nissan Murano / Pathfinder / Frontier / NP300 / Titan / Urvan", "years": "2004-2026", "engines": ["2.4L KA24DE", "2.5L QR25DE", "2.5L YD25DDTi Di?sel", "3.5L / 4.0L V6", "5.6L V8"]},
        {"model": "Infiniti Q50 / Q60 / QX50 / QX60 / QX80", "years": "2014-2026", "engines": ["2.0L VC-Turbo", "3.0L Twin-Turbo", "3.5L V6", "5.6L V8"]}
    ],
    "jeep_fca": [
        {"model": "Jeep Grand Cherokee (WJ / WK / WK2 / WL)", "years": "1999-2026", "engines": ["4.0L I6 / 4.7L V8", "3.6L Pentastar V6 (Laredo/Limited/Altitude)", "5.7L HEMI V8 (Overland/Summit)", "6.1L / 6.4L HEMI SRT8", "6.2L Supercharged Trackhawk", "3.0L EcoDiesel V6", "2.0L Turbo 4xe Hybrid"]},
        {"model": "Jeep Wrangler (TJ / JK / JL) / Gladiator (JT)", "years": "1997-2026", "engines": ["4.0L I6", "3.8L V6", "3.6L Pentastar V6 (Sport/Sahara/Rubicon/Mojave)", "2.0L Hurricane Turbo", "6.4L HEMI Rubicon 392", "2.0L Turbo 4xe"]},
        {"model": "Jeep Compass / Patriot / Renegade / Cherokee", "years": "2002-2026", "engines": ["1.8L E.torQ", "1.3L Turbo T270", "2.0L / 2.4L Tigershark", "3.2L Pentastar V6", "3.7L V6"]},
        {"model": "RAM 1500 / 2500 / 3500 / 700 / ProMaster", "years": "2006-2026", "engines": ["1.3L / 1.4L FireFly", "3.6L Pentastar V6 eTorque", "5.7L HEMI V8", "6.2L TRX", "6.4L HEMI HD", "6.7L Cummins Di?sel"]},
        {"model": "Dodge Journey / Durango / Charger / Challenger / Attitude / Chrysler 300 / Pacifica", "years": "2008-2026", "engines": ["1.2L 3-Cil", "1.5L Turbo", "2.4L I4", "3.6L Pentastar V6", "5.7L / 6.4L / 6.2L HEMI V8"]}
    ],
    "bmw_motorrad": [
        {"model": "BMW R 1250 GS / R 1250 GS Adventure (K50 / K51)", "years": "2019-2024", "engines": ["1254cc Boxer ShiftCam (Base / Rallye / Trophy / Triple Black)"]},
        {"model": "BMW R 1300 GS / R 1300 GS Adventure", "years": "2024-2026", "engines": ["1300cc Boxer ShiftCam (Manual / ASA)"]},
        {"model": "BMW R 1200 GS / GSA (Aire y LC)", "years": "2004-2018", "engines": ["1170cc Boxer Aire/Aceite", "1170cc Boxer Liquid Cooled"]},
        {"model": "BMW S 1000 RR / S 1000 R / S 1000 XR / M 1000 RR", "years": "2010-2026", "engines": ["999cc 4-Cilindros ShiftCam"]},
        {"model": "BMW F 750 GS / F 850 GS / F 850 GSA / F 800 GS / F 900 GS / R / XR", "years": "2008-2026", "engines": ["798cc Rotax", "853cc Bicil?ndrico", "895cc Bicil?ndrico"]},
        {"model": "BMW G 310 GS / G 310 R / R nineT / R 12 / R 18", "years": "2014-2026", "engines": ["313cc Monocil?ndrico", "1170cc Boxer", "1802cc Big Boxer"]}
    ]
}

base_url = "https://raw.githubusercontent.com/gedusanb-glitch/pro-obd-packs/main/packs"
items = []

for b in brands:
    mlist = EXTRA.get(b["id"], b["models"])
    fdtcs = dict(common_dtcs)
    fdtcs.update(b["dtcs"])
    fpids = list(common_pids) + list(b["pids"])
    pdata = {
        "schema_version": 3,
        "id": b["id"],
        "name": b["name"],
        "version": "3.1.0",
        "category": b["category"],
        "protocols": b["protocols"],
        "requires_sgw": b["sgw"],
        "models": mlist,
        "modules": b["modules"],
        "extended_pids": fpids,
        "manufacturer_dtcs": fdtcs
    }
    raw_b = json.dumps(pdata, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_b = gzip.compress(raw_b, compresslevel=9)
    fname = f"{b['id']}_v3.json.gz"
    with open(os.path.join("packs", fname), "wb") as f:
        f.write(gz_b)
    items.append({
        "id": b["id"],
        "name": b["name"],
        "category": b["category"],
        "region": b["region"],
        "version": "3.1.0",
        "size_bytes": len(gz_b),
        "model_count": len(mlist),
        "dtc_count": len(fdtcs),
        "module_count": len(b["modules"]),
        "sha256": hashlib.sha256(gz_b).hexdigest(),
        "url": f"{base_url}/{fname}"
    })

with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump({"catalog_version": "3.1.0", "updated_at": "2026-12-28", "total_packs": len(items), "packs": items}, f, ensure_ascii=False, indent=2)

print("OK_V310:", len(items))


