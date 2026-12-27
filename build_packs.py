import gzip, json, os, hashlib

GITHUB_USER = "gedusanb-glitch"
REPO_NAME = "pro-obd-packs"
BASE_URL = f"https://raw.githubusercontent.com/{GITHUB_USER}/{REPO_NAME}/main/packs"

BRANDS = [
    # --- NORTEAMÉRICA / MÉXICO / EE.UU. / CANADÁ ---
    {"id": "jeep_fca", "name": "Jeep / Chrysler / Dodge / RAM", "category": "auto", "region": "MX/US/CA", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS ISO-14229"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "PCM Motor"}, {"id": "0x7E1", "name": "TCM Transmisión"}, {"id": "0x760", "name": "ABS/ESP"}, {"id": "0x742", "name": "BCM"}, {"id": "0x750", "name": "ORC Airbag"}],
     "pids": [{"pid": "221001", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}, {"pid": "221140", "name": "Presión Riel Combustible", "unit": "kPa", "formula": "(A*256+B)*10"}],
     "dtcs": {"P0456": "Fuga muy pequeña EVAP", "P0128": "Termostato bajo temperatura", "P0520": "Sensor presión aceite", "U0100": "Pérdida comunicación ECM"}},

    {"id": "gm_chevrolet", "name": "Chevrolet / GMC / Buick / Cadillac", "category": "auto", "region": "MX/US/CA", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM Transmisión"}, {"id": "0x7E4", "name": "BCM Carrocería"}, {"id": "0x760", "name": "EBCM ABS"}],
     "pids": [{"pid": "221940", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P050D": "Ralentí irregular arranque en frío", "P0700": "Solicitud MIL control transmisión", "U0073": "Bus comunicación módulo control desactivado"}},

    {"id": "ford_lincoln", "name": "Ford / Lincoln", "category": "auto", "region": "MX/US/CA", "protocols": ["HS-CAN", "MS-CAN", "CAN-FD", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PCM Motor"}, {"id": "0x760", "name": "ABS"}, {"id": "0x726", "name": "BCM"}, {"id": "0x737", "name": "RCM Airbag"}],
     "pids": [{"pid": "221E1C", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0171": "Sistema demasiado pobre Banco 1", "P1450": "Incapacidad purgar vacío tanque"}},

    {"id": "tesla", "name": "Tesla (Model 3 / Y / S / X)", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN (Adaptador)", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "BMS Batería Alta Tensión"}, {"id": "0x7E1", "name": "Drive Inverter"}, {"id": "0x742", "name": "VCFRONT / VCRIGHT"}],
     "pids": [{"pid": "220101", "name": "Estado Carga Batería HV", "unit": "%", "formula": "A*100/255"}],
     "dtcs": {"BMS_a035": "Aislamiento bajo sistema alto voltaje", "DI_a138": "Temperatura inversor tracción elevada"}},

    # --- JAPÓN / COREA (ALTA PRESENCIA MX/US/CA/EU) ---
    {"id": "nissan_infiniti", "name": "Nissan / Infiniti", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM CVT"}, {"id": "0x740", "name": "ABS"}, {"id": "0x745", "name": "IPDM/BCM"}],
     "pids": [{"pid": "221205", "name": "Temp Fluido CVT", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0868": "Baja presión secundaria CVT", "P17F0": "Judder interno transmisión CVT", "P0101": "Rango/rendimiento sensor MAF"}},

    {"id": "toyota_lexus", "name": "Toyota / Lexus", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E2", "name": "HV Control Híbrido"}, {"id": "0x7B0", "name": "ABS/VSC"}],
     "pids": [{"pid": "2101", "name": "SOC Batería Híbrida", "unit": "%", "formula": "A*100/255"}],
     "dtcs": {"P0A80": "Reemplazar paquete batería híbrida", "P0420": "Eficiencia catalizador bajo umbral"}},

    {"id": "honda_acura", "name": "Honda / Acura", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PGM-FI Motor"}, {"id": "0x7E1", "name": "AT/CVT"}, {"id": "0x7B0", "name": "VSA/ABS"}],
     "pids": [{"pid": "221012", "name": "Temp Fluido Transmisión", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0341": "Correlación sensor árbol levas A", "P0962": "Solenoide presión A circuito bajo"}},

    {"id": "mazda", "name": "Mazda (Skyactiv)", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["HS-CAN", "MS-CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "PCM Skyactiv"}, {"id": "0x760", "name": "DSC/ABS"}, {"id": "0x726", "name": "BCM"}],
     "pids": [{"pid": "221102", "name": "Presión Combustible Alta", "unit": "MPa", "formula": "(A*256+B)*0.01"}],
     "dtcs": {"P061B": "Cálculo torque interno PCM", "P0401": "Flujo EGR insuficiente"}},

    {"id": "hyundai_kia_genesis", "name": "Hyundai / Kia / Genesis", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "EMS Motor"}, {"id": "0x7E1", "name": "TCU Transmisión"}, {"id": "0x7D1", "name": "ABS/ESC"}],
     "pids": [{"pid": "220105", "name": "Temp Aceite Motor", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P1326": "Detección golpeteo biela KSDS", "P0014": "Árbol levas B sobre-avanzado"}},

    {"id": "suzuki", "name": "Suzuki", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "KWP2000"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM"}, {"id": "0x760", "name": "ABS/ESP"}],
     "pids": [{"pid": "221004", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0135": "Calefactor sensor O2 B1S1", "P0443": "Válvula purga EVAP"}},

    {"id": "mitsubishi", "name": "Mitsubishi", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "MPI/GDI Motor"}, {"id": "0x7E1", "name": "CVT/AT"}, {"id": "0x760", "name": "ASC/ABS"}],
     "pids": [{"pid": "221010", "name": "Temp Aceite CVT", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0746": "Solenoide control presión A", "P0170": "Ajuste combustible Banco 1"}},

    {"id": "subaru", "name": "Subaru", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ECM Boxer"}, {"id": "0x7E1", "name": "TCM Lineartronic"}, {"id": "0x7B0", "name": "VDC/ABS"}],
     "pids": [{"pid": "221018", "name": "Temp Fluido Lineartronic", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P2764": "Solenoide embrague convertidor par", "P0021": "Posición árbol levas A B2"}},

    # --- EUROPA (ALEMANIA, FRANCIA, ITALIA, REINO UNIDO, SUECIA) ---
    {"id": "vag_group", "name": "Volkswagen / Audi / SEAT / Cupra / Skoda", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS", "CAN-FD"], "sgw": True,
     "modules": [{"id": "0x01", "name": "Motor ECU"}, {"id": "0x02", "name": "Transmisión DSG"}, {"id": "0x03", "name": "Frenos ABS"}, {"id": "0x09", "name": "BCM"}, {"id": "0x19", "name": "Gateway CAN"}],
     "pids": [{"pid": "221154", "name": "Temp Embrague DSG", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0299": "Baja presión turbo", "P2015": "Sensor chapaleta admisión", "P17BF": "Bomba hidráulica DSG"}},

    {"id": "bmw_mini", "name": "BMW / MINI (Serie E / F / G)", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
     "modules": [{"id": "0x12", "name": "DME/DDE Motor"}, {"id": "0x18", "name": "EGS Transmisión ZF"}, {"id": "0x29", "name": "DSC"}, {"id": "0x40", "name": "FEM/BDC"}],
     "pids": [{"pid": "225801", "name": "Presión Turbo Real", "unit": "mbar", "formula": "A*256+B"}],
     "dtcs": {"2AAF": "Bomba combustible plausibilidad", "29D0": "Fallo encendido cilindro 4"}},

    {"id": "mercedes_smart", "name": "Mercedes-Benz / Smart", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
     "modules": [{"id": "0x7E0", "name": "ME/CDI Motor"}, {"id": "0x7E1", "name": "VGS 7G/9G-Tronic"}, {"id": "0x760", "name": "ESP"}],
     "pids": [{"pid": "221020", "name": "Temp Aceite Caja 7G/9G", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P0717": "Sensor velocidad turbina entrada", "P229F": "Sensor NOx Banco 1 Sensor 2"}},

    {"id": "porsche", "name": "Porsche", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": True,
     "modules": [{"id": "0x01", "name": "DME Motor"}, {"id": "0x02", "name": "PDK Transmisión"}, {"id": "0x03", "name": "PSM Estabilidad"}],
     "pids": [{"pid": "221160", "name": "Temp Aceite PDK", "unit": "°C", "formula": "A-40"}],
     "dtcs": {"P1731": "Sensor desplazamiento horquilla PDK", "P0430": "Eficiencia catalizador B2"}},

    {"id": "renault_dacia", "name": "Renault / Dacia", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "Inyección"}, {"id": "0x745", "name": "UCH Carrocería"}, {"id": "0x760", "name": "ABS"}],
     "pids": [{"pid": "222001", "name": "Voltaje Batería UCH", "unit": "V", "formula": "A*0.1"}],
     "dtcs": {"DF002": "Sensor temp aire admisión", "P0380": "Circuito precalentamiento"}},

    {"id": "peugeot_citroen_opel", "name": "Peugeot / Citroën / Opel / DS (Stellantis EU)", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
     "modules": [{"id": "0x7E0", "name": "CMM Motor"}, {"id": "0x745", "name": "BSI Carrocería"}, {"id": "0x760", "name": "ABS/ESP"}],
     "pids": [{"pid": "222101", "name": "Presión Turbo PureTech/HDi", "unit": "mbar", "formula": "A*256+B"}],
"dtcs": {"P1336": "Fallos combustión múltiples cilindros", "P0087": "Presión riel combustible demasiado baja"}},
{"id": "fiat_alfa_romeo", "name": "Fiat / Alfa Romeo / Maserati", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
"modules": [{"id": "0x7E0", "name": "ECM MultiAir"}, {"id": "0x742", "name": "BCM"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "221008", "name": "Temp Aceite Actuador MultiAir", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P1061": "Solenoide válvula admisión cilindro 1", "P0236": "Sensor presión sobrealimentación"}},
{"id": "volvo_polestar", "name": "Volvo / Polestar", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM Geartronic"}, {"id": "0x726", "name": "CEM Central"}],
"pids": [{"pid": "221030", "name": "Temp Aceite Caja Aisin", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0106": "Sensor presión absoluta colector MAP", "P2187": "Sistema demasiado pobre ralentí"}},
{"id": "land_rover_jaguar", "name": "Land Rover / Jaguar", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "PCM Ingenium"}, {"id": "0x7E1", "name": "TCM ZF"}, {"id": "0x726", "name": "BCM"}],
"pids": [{"pid": "220305", "name": "Altura Suspensión Neumática", "unit": "mm", "formula": "A-100"}],
"dtcs": {"P0089": "Regulador presión combustible", "C1A20": "Presión galería suspensión neumática lenta"}},
# --- MARCAS CHINAS CON FUERTE PRESENCIA EN MÉXICO Y EUROPA ---
{"id": "mg_saic", "name": "MG Motor (SAIC)", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "EMS Motor"}, {"id": "0x7E1", "name": "TCM DCT/CVT"}, {"id": "0x742", "name": "BCM"}, {"id": "0x760", "name": "SCS/ABS"}],
"pids": [{"pid": "221005", "name": "Temp Embrague DCT", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0300": "Fallo encendido aleatorio", "U0121": "Pérdida comunicación módulo ABS"}},
{"id": "byd", "name": "BYD (Eléctricos e Híbridos DM-i)", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "BMS Blade Battery"}, {"id": "0x7E1", "name": "MCU Control Motor EV"}, {"id": "0x742", "name": "BCM"}],
"pids": [{"pid": "220201", "name": "SOC Batería Blade", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"P1A01": "Desbalance voltaje celda batería HV", "U0111": "Pérdida comunicación BMS"}},
{"id": "chirey_omoda_jaecoo", "name": "Chirey / Chery / Omoda / Jaecoo", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "EMS Acteco"}, {"id": "0x7E1", "name": "TCM CVT/DCT"}, {"id": "0x742", "name": "BCM"}],
"pids": [{"pid": "221015", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0172": "Sistema demasiado rico Banco 1", "P0705": "Sensor rango transmisión"}},
{"id": "jac_gwm_geely", "name": "JAC / GWM (Haval/Ora) / Geely / Changan", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCU"}, {"id": "0x760", "name": "ESP/ABS"}],
"pids": [{"pid": "221009", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0234": "Condición sobrepresión turbo", "U0101": "Pérdida comunicación TCM"}},
# --- MOTOCICLETAS (MÉXICO, EE.UU., CANADÁ Y EUROPA) ---
{"id": "bmw_motorrad", "name": "BMW Motorrad (GS / S / R / F)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "KWP2000", "UDS"], "sgw": False,
"modules": [{"id": "0x12", "name": "BMS-K/BMS-O Motor"}, {"id": "0x29", "name": "ABS Pro"}, {"id": "0x72", "name": "ZFE Chasis"}, {"id": "0x60", "name": "KOMBI TFT"}, {"id": "0x36", "name": "ESA Suspensión"}],
"pids": [{"pid": "222010", "name": "Voltaje Batería Carga", "unit": "V", "formula": "A*0.1"}],
"dtcs": {"0x21F0": "Sensor posición mariposa", "0x5DF0": "Bomba hidráulica ABS", "0x931A": "Circuito luz auxiliar LED"}},
{"id": "yamaha_moto", "name": "Yamaha Motocicletas (MT / R / Ténéré)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "K-Line Yamaha"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECU Motor"}, {"id": "0x760", "name": "ABS/TCS"}],
"pids": [{"pid": "220102", "name": "Apertura Puño Acelerador", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"P1601": "Comunicación inmovilizador", "P0500": "Sensor velocidad rueda ABS"}},
{"id": "honda_moto", "name": "Honda Motocicletas (Africa Twin / CB / CBR)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "K-Line Honda"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "PGM-FI Moto"}, {"id": "0x7E1", "name": "DCT Doble Embrague"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "221050", "name": "Presión Embrague DCT", "unit": "kPa", "formula": "A*10"}],
"dtcs": {"P0705": "Sensor marchas transmisión DCT", "P0113": "Sensor IAT voltaje alto"}},
{"id": "kawasaki_moto", "name": "Kawasaki (Ninja / Z / Versys / KLR)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "KDS Kawasaki"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECU Motor"}, {"id": "0x760", "name": "KIBS ABS"}],
"pids": [{"pid": "220111", "name": "Posición Sub-mariposa", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"P0120": "Sensor posición mariposa principal", "P0201": "Circuito inyector cilindro 1"}},
{"id": "suzuki_moto", "name": "Suzuki Motocicletas (V-Strom / GSX-R / Hayabusa)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "SDS Suzuki"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECM Moto"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "220105", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"C12": "Sensor posición cigüeñal CKP", "C28": "Actuador válvula secundaria STVA"}},
{"id": "ducati", "name": "Ducati (Multistrada / Panigale / Monster)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECU Bosch/Continental"}, {"id": "0x760", "name": "ABS Cornering"}, {"id": "0x742", "name": "BBS Chasis"}],
"pids": [{"pid": "221010", "name": "Temp Aceite Motor", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0105": "Sensor presión MAP cilindro horizontal", "U0140": "Pérdida comunicación BBS"}},
{"id": "triumph", "name": "Triumph (Tiger / Street Triple / Bonneville)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECM Moto"}, {"id": "0x760", "name": "ABS"}, {"id": "0x60", "name": "Instrumentos TFT"}],
"pids": [{"pid": "221002", "name": "Voltaje Batería", "unit": "V", "formula": "A*0.1"}],
"dtcs": {"P1508": "Desequilibrio sensores MAP cilindros", "P0606": "Procesador interno ECM"}},
{"id": "ktm_husqvarna", "name": "KTM / Husqvarna / GasGas", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECU Keihin/Bosch"}, {"id": "0x760", "name": "ABS MSC"}],
"pids": [{"pid": "221014", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0122": "Sensor TPS1 voltaje bajo", "P0261": "Inyector cilindro 1 circuito bajo"}},
{"id": "harley_indian", "name": "Harley-Davidson / Indian Motorcycle", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN (HDLAN)", "J1850 VPW"], "sgw": False,
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x742", "name": "BCM Carrocería"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "221020", "name": "Temp Cabeza Cilindro ET", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0131": "Sensor O2 delantero mezcla pobre", "B2112": "Salida accesorios sobrecarga BCM"}}
]
catalog_items = []
for b in BRANDS:
    pack_data = {
        "schema_version": 1,
        "id": b["id"],
        "name": b["name"],
        "version": "1.1.0",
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
        "version": "1.1.0",
        "size_bytes": len(gz_bytes),
        "dtc_count": len(b["dtcs"]),
        "module_count": len(b["modules"]),
        "sha256": sha256,
        "url": f"{BASE_URL}/{filename}"
    })

catalog = {
    "catalog_version": "1.1.0",
    "updated_at": "2026-12-26",
    "total_packs": len(catalog_items),
    "packs": catalog_items
}

with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

print(f"OK: Generados {len(catalog_items)} paquetes comprimidos (.json.gz) y catalog.json")


