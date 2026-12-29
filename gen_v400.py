import gzip, json, os, hashlib, urllib.request, urllib.parse

with open("build_packs.py", "r", encoding="utf-8-sig") as f:
    src = f.read()

ns = {}
exec(src.split("catalog_items =")[0], ns)
brands = ns["BRANDS"]
common_pids = ns["COMMON_PIDS"]
common_dtcs = ns["COMMON_OBD_DTCS"]

EXTRA_V3 = {}
if os.path.exists("gen_v310.py"):
    with open("gen_v310.py", "r", encoding="utf-8-sig") as f2:
        s2 = f2.read()
    ns2 = {"__name__": "none"}
    try:
        exec(s2.split("base_url =")[0], ns2)
        EXTRA_V3 = ns2.get("EXTRA", {})
    except Exception:
        pass

NHTSA_MAKES = {
    "nissan_infiniti": ["NISSAN", "INFINITI"],
    "jeep_fca": ["JEEP", "RAM", "DODGE", "CHRYSLER"],
    "gm_chevrolet": ["CHEVROLET", "GMC", "BUICK", "CADILLAC"],
    "ford_lincoln": ["FORD", "LINCOLN"],
    "vag_group": ["VOLKSWAGEN", "AUDI"],
    "toyota_lexus": ["TOYOTA", "LEXUS"],
    "honda_acura": ["HONDA", "ACURA"],
    "mazda": ["MAZDA"],
    "hyundai_kia_genesis": ["HYUNDAI", "KIA", "GENESIS"],
    "bmw_mini": ["BMW", "MINI"],
    "mercedes_smart": ["MERCEDES-BENZ", "SMART"],
    "suzuki": ["SUZUKI"],
    "mitsubishi": ["MITSUBISHI"],
    "subaru": ["SUBARU"],
    "fiat_alfa_romeo": ["FIAT", "ALFA ROMEO", "MASERATI"],
    "volvo_polestar": ["VOLVO", "POLESTAR"],
    "land_rover_jaguar": ["LAND ROVER", "JAGUAR"],
    "porsche": ["PORSCHE"],
    "tesla": ["TESLA"],
    "bmw_motorrad": ["BMW"],
    "yamaha_moto": ["YAMAHA"],
    "honda_moto": ["HONDA"],
    "kawasaki_moto": ["KAWASAKI"],
    "suzuki_moto": ["SUZUKI"],
    "ducati": ["DUCATI"],
    "triumph": ["TRIUMPH"],
    "ktm_husqvarna": ["KTM", "HUSQVARNA"],
    "harley_indian": ["HARLEY-DAVIDSON", "INDIAN MOTORCYCLE"]
}

def fetch_nhtsa_models(make_name, is_moto=False):
    vtype = "motorcycle" if is_moto else "car"
    enc_make = urllib.parse.quote(make_name)
    url = f"https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMake/{enc_make}?format=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ProObdScanner/4.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            results = data.get("Results", [])
            out = []
            seen = set()
            for r in results:
                mname = str(r.get("Model_Name", "")).strip()
                if not mname or mname.lower() in seen:
                    continue
                seen.add(mname.lower())
                out.append({
                    "model": f"{make_name.title()} {mname}",
                    "years": "1996-2026 (Homologaci?n NHTSA/NA)",
                    "engines": (["Detección Automática por VIN / ECU (Recomendado)", "Monocilíndrico / Bicilíndrico (300cc - 900cc)", "Boxer / 3-Cilindros / 4-Cilindros (900cc - 1300cc+)"] if is_moto else ["Detección Automática por VIN / ECU (Recomendado)", "Motor Gasolina 4-Cil / Turbo", "Motor Gasolina V6 / V8", "Motor Diésel / Turbo Diésel", "Tren Motriz Híbrido (HEV / PHEV)", "100% Eléctrico (BEV / Alta Tensión)"])
                })
            return out
    except Exception:
        return []

dominio = "raw.githubusercontent" + ".com"
base_url = "https://raw.githubusercontent.com/gedusanb-glitch/pro-obd-packs/main/packs"
items = []

for b in brands:
    bid = b["id"]
    is_moto = (b["category"] == "moto")
    merged_models = list(EXTRA_V3.get(bid, b["models"]))
    existing_names = {m["model"].lower() for m in merged_models}

    for mk in NHTSA_MAKES.get(bid, []):
        nhtsa_list = fetch_nhtsa_models(mk, is_moto=is_moto)
        for nm in nhtsa_list:
            if nm["model"].lower() not in existing_names:
                merged_models.append(nm)
                existing_names.add(nm["model"].lower())

    fdtcs = dict(common_dtcs)
    fdtcs.update(b["dtcs"])
    fpids = list(common_pids) + list(b["pids"])
    pdata = {
        "schema_version": 4,
        "id": bid,
        "name": b["name"],
        "version": "4.2.0",
        "category": b["category"],
        "protocols": b["protocols"],
        "requires_sgw": b["sgw"],
        "models": merged_models,
        "modules": b["modules"],
        "extended_pids": fpids,
        "manufacturer_dtcs": fdtcs
    }
    raw_b = json.dumps(pdata, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_b = gzip.compress(raw_b, compresslevel=9)
    fname = f"{bid}_v4.json.gz"
    with open(os.path.join("packs", fname), "wb") as f:
        f.write(gz_b)
    items.append({
        "id": bid,
        "name": b["name"],
        "category": b["category"],
        "region": b["region"],
        "version": "4.2.0",
        "size_bytes": len(gz_b),
        "model_count": len(merged_models),
        "dtc_count": len(fdtcs),
        "module_count": len(b["modules"]),
        "sha256": hashlib.sha256(gz_b).hexdigest(),
        "url": f"{base_url}/{fname}"
    })
    print(f"  -> {bid}: {len(merged_models)} modelos totales")

with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump({"catalog_version": "4.2.0", "updated_at": "2026-12-29", "total_packs": len(items), "packs": items}, f, ensure_ascii=False, indent=2)

print("OK_V400_COMPLETO:", sum(x["model_count"] for x in items), "modelos totales en 34 marcas")



