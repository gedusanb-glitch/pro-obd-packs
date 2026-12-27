import gzip, json, os, hashlib

GITHUB_USER = "TU_USUARIO_GITHUB"
REPO_NAME = "pro-obd-packs"
BASE_URL = f"https://githubusercontent.com{GITHUB_USER}/{REPO_NAME}/main/packs"

BRANDS = [
    {"id": "jeep_fca", "name": "Jeep / Chrysler / Dodge / RAM", "category": "auto", "region": "NA/Global", "protocols": ["ISO-15765-4 CAN (11/29-bit)", "CAN-FD", "UDS ISO-14229"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "PCM (Motor)"}, {"id": "0x7E1", "name": "TCM (Transmisión)"}, {"id": "0x760", "name": "ABS / ESP"}, {"id": "0x742", "name": "BCM (Carrocería)"}, {"id": "0x750", "name": "ORC (Airbag)"}],
     "pids": [{"pid": "221001", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}, {"pid": "221140", "name": "Presión Riel Combustible", "unit": "kPa", "formula": "(A*256+B)*10"}],
     "dtcs": {"P0456": "Fuga muy pequeña en sistema EVAP", "P0128": "Termostato refrigerante bajo temperatura", "P0520": "Sensor presión aceite motor circuito", "U0100": "Pérdida comunicación con ECM/PCM"}},

    {"id": "bmw_motorrad", "name": "BMW Motorrad (GS / S / R / F)", "category": "moto", "region": "EU/Global", "protocols": ["ISO-15765-4 CAN (11-bit)", "KWP2000", "UDS ISO-14229"], "sgw": False,
     "modules": [{"id": "0x12", "name": "BMS-K / BMS-O (Motor)"}, {"id": "0x29", "name": "ABS Pro / Integral"}, {"id": "0x72", "name": "ZFE (Electrónica Chasis)"}, {"id": "0x60", "name": "KOMBI (Tablero TFT)"}, {"id": "0x36", "name": "ESA (Suspensión Electrónica)"}],
     "pids": [{"pid": "222010", "name": "Voltaje Batería en Carga", "unit": "V", "formula": "A*0.1"}, {"pid": "222045", "name": "Ángulo Inclinación IMU", "unit": "°", "formula": "A-90"}],
     "dtcs": {"0x21F0": "Falla sensor posición mariposa acelerador", "0x5DF0": "Bomba hidráulica módulo ABS", "0xA3AD": "Falla comunicación bus CAN Kombi", "0x931A": "Circuito luz auxiliar LED / faro"}},

    {"id": "bmw_auto", "name": "BMW / MINI (Serie E / F / G)", "category": "auto", "region": "EU/Global", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS ISO-14229"], "sgw": False,
     "modules": [{"id": "0x12", "name": "DME / DDE (Motor)"}, {"id": "0x18", "name": "EGS (Transmisión ZF)"}, {"id": "0x29", "name": "DSC (Estabilidad)"}, {"id": "0x40", "name": "CAS / FEM / BDC"}],
     "pids": [{"pid": "225801", "name": "Presión Turbo Real", "unit": "mbar", "formula": "A*256+B"}],
     "dtcs": {"2AAF": "Bomba combustible plausibilidad", "29D0": "Fallo encendido cilindro 4", "480A": "Filtro partículas DPF saturado"}},

    {"id": "vag_group", "name": "Volkswagen / Audi / SEAT / Cupra", "category": "auto", "region": "EU/Global", "protocols": ["ISO-15765-4 CAN", "UDS ISO-14229", "CAN-FD"], "sgw": True,
     "modules": [{"id": "0x01", "name": "Motor (ECU)"}, {"id": "0x02", "name": "Transmisión DSG"}, {"id": "0x03", "name": "Frenos ABS"}, {"id": "0x09", "name": "Central Eléctrica BCM"}, {"id": "0x19", "name": "Gateway CAN"}],
     "pids": [{"pid": "221154", "name": "Temperatura Embrague DSG", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0299": "Baja presión sobrealimentación turbo", "P2015": "Sensor posición chapaleta colector admisión", "P17BF": "Bomba hidráulica mecatrónica DSG"}},

    {"id": "nissan_infiniti", "name": "Nissan / Infiniti", "category": "auto", "region": "JP/Global", "protocols": ["ISO-15765-4 CAN", "UDS ISO-14229"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "ECM (Motor)"}, {"id": "0x7E1", "name": "TCM (CVT)"}, {"id": "0x740", "name": "ABS"}, {"id": "0x745", "name": "IPDM / BCM"}],
     "pids": [{"pid": "221205", "name": "Temperatura Fluido CVT", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0868": "Baja presión secundaria transmisión CVT", "P0101": "Rango/rendimiento sensor MAF", "P17F0": "Judder / vibración interna CVT"}},

    {"id": "toyota_lexus", "name": "Toyota / Lexus", "category": "auto", "region": "JP/Global", "protocols": ["ISO-15765-4 CAN", "UDS ISO-14229"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECM (Motor)"}, {"id": "0x7E2", "name": "HV Control (Híbrido)"}, {"id": "0x7B0", "name": "ABS / VSC"}],
     "pids": [{"pid": "2101", "name": "Estado Carga Batería Híbrida SOC", "unit": "%", "formula": "A*100/255"}],
     "dtcs": {"P0A80": "Reemplazar paquete batería híbrida", "P0420": "Eficiencia catalizador bajo umbral B1"}},

    {"id": "gm_chevrolet", "name": "Chevrolet / GMC / Cadillac", "category": "auto", "region": "NA/Global", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECM (Motor)"}, {"id": "0x7E1", "name": "TCM (Transmisión)"}, {"id": "0x7E4", "name": "BCM"}],
     "pids": [{"pid": "221940", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P050D": "Ralentí irregular arranque en frío", "P0700": "Solicitud MIL sistema control transmisión"}},

    {"id": "ford_lincoln", "name": "Ford / Lincoln", "category": "auto", "region": "NA/Global", "protocols": ["HS-CAN", "MS-CAN", "CAN-FD", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PCM (Motor)"}, {"id": "0x760", "name": "ABS"}, {"id": "0x726", "name": "BCM"}],
     "pids": [{"pid": "221E1C", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0171": "Sistema demasiado pobre Banco 1", "P1450": "Incapacidad purgar vacío tanque combustible"}},

    {"id": "honda_acura", "name": "Honda / Acura", "category": "auto", "region": "JP/Global", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PGM-FI (Motor)"}, {"id": "0x7E1", "name": "AT / CVT"}, {"id": "0x7B0", "name": "VSA / ABS"}],
     "pids": [{"pid": "221012", "name": "Temp Fluido Transmisión", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0341": "Correlación sensor posición árbol levas A", "P0962": "Solenoide control presión A circuito bajo"}},

    {"id": "hyundai_kia", "name": "Hyundai / Kia", "category": "auto", "region": "KR/Global", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "EMS (Motor)"}, {"id": "0x7E1", "name": "TCU (Transmisión)"}, {"id": "0x7D1", "name": "ABS / ESC"}],
     "pids": [{"pid": "220105", "name": "Temp Aceite Motor", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P1326": "Detección golpeteo biela KSDS", "P0014": "Posición árbol levas B sobre-avanzada"}},

    {"id": "mercedes_benz", "name": "Mercedes-Benz", "category": "auto", "region": "EU/Global", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ME / CDI (Motor)"}, {"id": "0x7E1", "name": "VGS (7G/9G-Tronic)"}, {"id": "0x760", "name": "ESP"}],
     "pids": [{"pid": "221020", "name": "Temp Aceite Caja 7G/9G", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0717": "Sensor velocidad turbina entrada sin señal", "P229F": "Sensor NOx Banco 1 Sensor 2"}},

    {"id": "mazda", "name": "Mazda (Skyactiv)", "category": "auto", "region": "JP/Global", "protocols": ["HS-CAN", "MS-CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PCM (Skyactiv)"}, {"id": "0x760", "name": "DSC / ABS"}, {"id": "0x726", "name": "BCM"}],
     "pids": [{"pid": "221102", "name": "Presión Combustible Alta", "unit": "MPa", "formula": "(A*256+B)*0.01"}],
     "dtcs": {"P061B": "Cálculo torque interno módulo PCM", "P0401": "Flujo EGR insuficiente detectado"}},

    {"id": "renault_dacia", "name": "Renault / Dacia", "category": "auto", "region": "EU/LATAM", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "Inyección"}, {"id": "0x745", "name": "UCH (Carrocería)"}, {"id": "0x760", "name": "ABS"}],
     "pids": [{"pid": "222001", "name": "Voltaje Batería UCH", "unit": "V", "formula": "A*0.1"}],
     "dtcs": {"DF002": "Circuito sensor temperatura aire admisión", "P0380": "Circuito bujías precalentamiento"}},

    {"id": "yamaha_moto", "name": "Yamaha (MT / R / Ténéré)", "category": "moto", "region": "JP/Global", "protocols": ["ISO-15765-4 CAN (Euro 5)", "K-Line Yamaha"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECU Motor"}, {"id": "0x760", "name": "ABS / TCS"}],
     "pids": [{"pid": "220102", "name": "Apertura Puño Acelerador APS", "unit": "%", "formula": "A*100/255"}],
     "dtcs": {"P1601": "Sistema inmovilizador comunicación", "P0500": "Sensor velocidad rueda delantera ABS"}},

    {"id": "honda_moto", "name": "Honda Motocicletas (Africa Twin / CB / CBR)", "category": "moto", "region": "JP/Global", "protocols": ["ISO-15765-4 CAN (Euro 5)", "K-Line Honda"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PGM-FI Moto"}, {"id": "0x7E1", "name": "DCT (Doble Embrague)"}, {"id": "0x760", "name": "ABS"}],
     "pids": [{"pid": "221050", "name": "Presión Embrague DCT", "unit": "kPa", "formula": "A*10"}],
     "dtcs": {"P0705": "Sensor rango marchas transmisión DCT", "P0113": "Sensor temperatura aire admisión IAT alto"}}
]

catalog_items = []
for b in BRANDS:
    pack_data = {
        "schema_version": 1,
        "id": b["id"],
        "name": b["name"],
        "version": "1.0.0",
        "category": b["category"],
        "protocols": b["protocols"],
        "requires_sgw": b["sgw"],
        "modules": b["modules"],
        "extended_pids": b["pids"],
        "manufacturer_dtcs": b["dtcs"]
    }
    raw_bytes = json.dumps(pack_data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    filename = f"{b['id']}_v1.json.gz"
    filepath = os.path.join("packs", filename)
    with open(filepath, "wb") as f:
        f.write(gz_bytes)
    sha256 = hashlib.sha256(gz_bytes).hexdigest()
    catalog_items.append({
        "id": b["id"],
        "name": b["name"],
"category": b["category"],
"region": b["region"],
"version": "1.0.0",
"size_bytes": len(gz_bytes),
"dtc_count": len(b["dtcs"]),
"module_count": len(b["modules"]),
"sha256": sha256,
"url": f"{BASE_URL}/{filename}"
})
catalog = {
"catalog_version": "1.0.0",
"updated_at": "2026-12-26",
"total_packs": len(catalog_items),
"packs": catalog_items
}
with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)
print(f"OK: Generados {len(catalog_items)} paquetes comprimidos (.json.gz) y catalog.json")
