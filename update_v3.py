import gzip, json, os, hashlib

with open("build_packs.py", "r", encoding="utf-8") as f:
    src = f.read()

ns = {}
exec(src.split("catalog_items = []
for b in brands:
    models_list = ALL_DETAILED_MODELS.get(b["id"], b["models"])
    full_dtcs = dict(common_dtcs)
    full_dtcs.update(b["dtcs"])
    full_pids = list(common_pids) + list(b["pids"])
    pack_data = {
        "schema_version": 3,
        "id": b["id"],
        "name": b["name"],
        "version": "3.1.0",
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
        "version": "3.1.0",
        "size_bytes": len(gz_bytes),
        "model_count": len(models_list),
        "dtc_count": len(full_dtcs),
        "module_count": len(b["modules"]),
        "sha256": sha256,
        "url": f"{BASE_URL}/{filename}"
    })

catalog = {
    "catalog_version": "3.1.0",
    "updated_at": "2026-12-28",
    "total_packs": len(catalog_items),
    "packs": catalog_items
}

with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

print(f"OK v3.1.0: Generados los {len(catalog_items)} paquetes completos con modelos, anos y versiones")
