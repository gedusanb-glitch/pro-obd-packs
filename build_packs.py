import gzip, json, os, hashlib

GITHUB_USER = "gedusanb-glitch"
REPO_NAME = "pro-obd-packs"
DOMAIN = "raw." + "githubusercontent.com"
BASE_URL = f"https://{DOMAIN}/{GITHUB_USER}/{REPO_NAME}/main/packs"

COMMON_OBD_DTCS = {
    "P0101": "Sensor flujo masa aire (MAF) rango/rendimiento",
    "P0113": "Sensor temperatura aire admisión (IAT) señal alta",
    "P0118": "Sensor temperatura refrigerante (ECT) señal alta",
    "P0128": "Termostato refrigerante bajo temperatura regulación",
    "P0131": "Sensor oxígeno B1S1 voltaje bajo",
    "P0171": "Sistema demasiado pobre (Banco 1)",
    "P0172": "Sistema demasiado rico (Banco 1)",
    "P0234": "Condición sobrepresión turbocompresor",
    "P0299": "Baja presión sobrealimentación turbo",
    "P0300": "Fallo de encendido aleatorio / múltiples cilindros",
    "P0301": "Fallo de encendido detectado cilindro 1",
    "P0335": "Circuito sensor posición cigüeñal (CKP)",
    "P0340": "Circuito sensor posición árbol levas (CMP)",
    "P0401": "Flujo recirculación gases escape (EGR) insuficiente",
    "P0420": "Eficiencia sistema catalizador bajo umbral (Banco 1)",
    "P0442": "Fuga pequeña sistema control emisiones EVAP",
    "P0455": "Fuga grande sistema control emisiones EVAP",
    "P0500": "Sensor velocidad vehículo (VSS)",
    "P0562": "Voltaje sistema alimentación bajo",
    "P0700": "Solicitud MIL sistema control transmisión (TCM)",
    "U0100": "Pérdida comunicación con ECM/PCM",
    "U0101": "Pérdida comunicación con módulo transmisión TCM",
    "U0121": "Pérdida comunicación con módulo frenos ABS",
    "U0140": "Pérdida comunicación con módulo carrocería BCM"
}

BRANDS = [
    {"id": "jeep_fca", "name": "Jeep / Chrysler / Dodge / RAM", "category": "auto", "region": "MX/US/CA", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS ISO-14229"], "sgw": True,
     "models": [
         {"model": "Jeep Grand Cherokee (WK2 / WL)", "years": "2011-2026", "engines": ["3.6L Pentastar V6", "5.7L HEMI V8", "3.0L EcoDiesel"]},
         {"model": "Jeep Wrangler (JK / JL)", "years": "2007-2026", "engines": ["3.6L V6", "2.0L Turbo", "3.8L V6"]},
         {"model": "Jeep Compass / Patriot / Renegade", "years": "2010-2026", "engines": ["2.4L Tigershark", "1.3L Turbo"]},
         {"model": "RAM 1500 / 2500 / 700 / ProMaster", "years": "2010-2026", "engines": ["5.7L HEMI", "3.6L V6 eTorque", "6.7L Cummins"]},
         {"model": "Dodge Journey / Charger / Challenger / Attitude", "years": "2010-2026", "engines": ["2.4L", "3.6L Pentastar", "6.4L HEMI"]}
     ],
     "modules": [{"id": "0x7E0", "name": "PCM Motor"}, {"id": "0x7E1", "name": "TCM Transmisión ZF"}, {"id": "0x760", "name": "ABS / ESP"}, {"id": "0x742", "name": "BCM Carrocería"}, {"id": "0x750", "name": "ORC Airbag"}, {"id": "0x716", "name": "RFH Hub Llave"}, {"id": "0x762", "name": "EPS Dirección"}],
     "pids": [{"pid": "221001", "name": "Temp Aceite Transmisión ZF", "unit": "°C", "formula": "A-40"}, {"pid": "221140", "name": "Presión Riel Combustible", "unit": "kPa", "formula": "(A*256+B)*10"}, {"pid": "221912", "name": "Estado Desbloqueo SGW", "unit": "flag", "formula": "A"}, {"pid": "222015", "name": "Voltaje Batería Auxiliar Start/Stop", "unit": "V", "formula": "A*0.1"}],
     "dtcs": {"P0456": "Fuga muy pequeña EVAP (0.020 pulg)", "P0520": "Sensor presión aceite motor circuito", "P06DD": "Bomba aceite doble etapa atascada en baja", "P1DB6": "Rendimiento sensor rango transmisión", "P219A": "Desbalance relación aire/combustible B1", "B105C": "Actuador compuerta mezcla aire A/C", "C0044": "Sensor presión cilindro maestro frenos"}},

    {"id": "gm_chevrolet", "name": "Chevrolet / GMC / Buick / Cadillac", "category": "auto", "region": "MX/US/CA", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS"], "sgw": False,
     "models": [
         {"model": "Chevrolet Aveo / Onix / Cavalier / Beat", "years": "2012-2026", "engines": ["1.5L", "1.0L Turbo", "1.3L"]},
         {"model": "Chevrolet Silverado / Cheyenne / Tahoe / Suburban", "years": "2010-2026", "engines": ["5.3L EcoTec3 V8", "6.2L V8", "2.7L TurboMax"]},
         {"model": "Chevrolet Tracker / Equinox / Traverse / Trax", "years": "2013-2026", "engines": ["1.2L Turbo", "1.5L Turbo", "3.6L V6"]},
         {"model": "GMC Sierra / Terrain / Yukon / Acadia", "years": "2010-2026", "engines": ["5.3L V8", "6.2L V8", "3.0L Duramax"]}
     ],
     "modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM Transmisión"}, {"id": "0x7E4", "name": "BCM Carrocería"}, {"id": "0x760", "name": "EBCM Frenos ABS"}, {"id": "0x752", "name": "SDM Airbag"}, {"id": "0x720", "name": "IPC Tablero"}],
     "pids": [{"pid": "221940", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}, {"pid": "221150", "name": "Presión Aceite Motor", "unit": "kPa", "formula": "A*4"}, {"pid": "222810", "name": "Desactivación Cilindros AFM/DFM", "unit": "flag", "formula": "A"}],
     "dtcs": {"P050D": "Ralentí irregular arranque en frío", "P069E": "Módulo control bomba combustible solicitó MIL", "P2635": "Bajo flujo bomba combustible", "P0711": "Sensor temp fluido transmisión rendimiento", "U0073": "Bus comunicación módulo control desactivado", "C0561": "Sistema desactivado información inválida"}},

    {"id": "ford_lincoln", "name": "Ford / Lincoln", "category": "auto", "region": "MX/US/CA", "protocols": ["HS-CAN", "MS-CAN", "CAN-FD", "UDS"], "sgw": False,
     "models": [
         {"model": "Ford Lobo / F-150 / F-250 Super Duty", "years": "2010-2026", "engines": ["3.5L EcoBoost", "5.0L Coyote V8", "6.7L PowerStroke"]},
         {"model": "Ford Ranger / Maverick / Bronco / Bronco Sport", "years": "2012-2026", "engines": ["2.3L EcoBoost", "2.0L EcoBoost", "2.5L Hybrid"]},
         {"model": "Ford Escape / Edge / Explorer / Expedition", "years": "2010-2026", "engines": ["2.0L EcoBoost", "2.3L EcoBoost", "3.0L V6"]},
         {"model": "Ford Figo / Fiesta / Focus / Mustang", "years": "2011-2026", "engines": ["1.5L", "1.6L Ti-VCT", "2.0L GDI", "5.0L V8"]}
     ],
     "modules": [{"id": "0x7E0", "name": "PCM Motor"}, {"id": "0x760", "name": "ABS Estabilidad"}, {"id": "0x726", "name": "BCM Carrocería"}, {"id": "0x737", "name": "RCM Airbag"}, {"id": "0x730", "name": "PSCM Dirección"}, {"id": "0x7A6", "name": "APIM SYNC"}],
     "pids": [{"pid": "221E1C", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}, {"pid": "22033E", "name": "Presión Diferencial DPF", "unit": "kPa", "formula": "(A*256+B)*0.01"}],
     "dtcs": {"P1450": "Incapacidad purgar vacío tanque combustible", "P2196": "Señal sensor O2 atascada rica B1S1", "P0741": "Embrague convertidor par atascado apagado", "U0422": "Datos inválidos recibidos de BCM", "B10F1": "Interruptor encendido llave en cilindro"}},

    {"id": "nissan_infiniti", "name": "Nissan / Infiniti", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
     "models": [
         {"model": "Nissan Versa / March / V-Drive / Sentra", "years": "2011-2026", "engines": ["1.6L HR16DE", "2.0L MR20DD"]},
         {"model": "Nissan NP300 / Frontier / Urvan", "years": "2010-2026", "engines": ["2.5L QR25DE", "2.5L YD25 Diésel"]},
         {"model": "Nissan Kicks / X-Trail / Qashqai / Pathfinder", "years": "2012-2026", "engines": ["1.6L", "2.5L PR25DD", "1.5L VC-Turbo e-POWER"]},
         {"model": "Infiniti Q50 / QX50 / QX60 / QX80", "years": "2014-2026", "engines": ["3.0L Twin-Turbo", "2.0L VC-Turbo", "5.6L V8"]}
     ],
     "modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM Transmisión CVT"}, {"id": "0x740", "name": "ABS / VDC"}, {"id": "0x745", "name": "IPDM E/R"}, {"id": "0x742", "name": "BCM Carrocería"}, {"id": "0x752", "name": "Airbag SRS"}],
     "pids": [{"pid": "221205", "name": "Temp Fluido CVT", "unit": "°C", "formula": "A-40"}, {"pid": "221210", "name": "Presión Línea Primaria CVT", "unit": "MPa", "formula": "A*0.05"}, {"pid": "221230", "name": "Contador Deterioro Aceite CVT", "unit": "pts", "formula": "A*256+B"}],
     "dtcs": {"P0868": "Baja presión secundaria transmisión CVT", "P17F0": "Judder / vibración interna cadena CVT", "P17F1": "Inspección válvula control CVT requerida", "P0776": "Solenoide control presión B rendimiento", "B2604": "Interruptor PNP / bloqueo dirección"}},

    {"id": "vag_group", "name": "Volkswagen / Audi / SEAT / Cupra / Skoda", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS", "CAN-FD"], "sgw": True,
     "models": [
         {"model": "VW Jetta / Vento / Virtus / Polo / Golf / GTI", "years": "2010-2026", "engines": ["1.6L MSI", "1.4L TSI", "2.0L TSI EA888", "2.5L 5-Cil"]},
         {"model": "VW Tiguan / Taos / Teramont / Nivus / Saveiro", "years": "2011-2026", "engines": ["1.4L TSI", "2.0L TSI", "1.0L TSI"]},
         {"model": "Audi A1 / A3 / A4 / Q3 / Q5 / Q7", "years": "2010-2026", "engines": ["1.4L TFSI", "2.0L TFSI", "3.0L V6 TFSI"]},
         {"model": "SEAT Ibiza / León / Arona / Ateca / Cupra Formentor", "years": "2011-2026", "engines": ["1.6L", "1.4L TSI", "2.0L TSI 310hp"]}
     ],
     "modules": [{"id": "0x01", "name": "01 - Motor ECU"}, {"id": "0x02", "name": "02 - Transmisión DSG/Tiptronic"}, {"id": "0x03", "name": "03 - Frenos ABS/ESP"}, {"id": "0x09", "name": "09 - Central Eléctrica BCM"}, {"id": "0x15", "name": "15 - Airbag"}, {"id": "0x17", "name": "17 - Cuadro Instrumentos"}, {"id": "0x19", "name": "19 - Gateway CAN"}],
     "pids": [{"pid": "221154", "name": "Temp Embrague DSG K1/K2", "unit": "°C", "formula": "A-40"}, {"pid": "222040", "name": "Presión Riel TSI Alta", "unit": "bar", "formula": "A*256+B"}],
     "dtcs": {"P2015": "Sensor posición chapaleta colector admisión", "P17BF": "Bomba hidráulica mecatrónica DSG protección juego", "P189C": "Limitación funcionamiento por caída presión DSG", "P0016": "Correlación cigüeñal/árbol levas B1S1", "01314": "Módulo control motor sin comunicación"}},

{"id": "toyota_lexus", "name": "Toyota / Lexus", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [
{"model": "Toyota Corolla / Camry / Yaris / Prius", "years": "2010-2026", "engines": ["1.8L Hybrid", "2.0L Dynamic Force", "2.5L Hybrid"]},
{"model": "Toyota Hilux / Tacoma / Tundra / 4Runner", "years": "2010-2026", "engines": ["2.7L 2TR-FE", "2.8L Turbo Diésel", "3.5L V6", "2.4L i-FORCE MAX"]},
{"model": "Toyota RAV4 / Highlander / Sienna / Avanza / Raize", "years": "2010-2026", "engines": ["2.5L A25A", "1.5L", "1.0L Turbo"]},
{"model": "Lexus NX / RX / UX / ES / LX", "years": "2014-2026", "engines": ["2.5L Hybrid", "2.4L Turbo", "3.5L V6"]}
],
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E2", "name": "HV Control Híbrido"}, {"id": "0x7B0", "name": "ABS / VSC / TRAC"}, {"id": "0x750", "name": "SRS Airbag"}, {"id": "0x7C0", "name": "Combination Meter"}],
"pids": [{"pid": "2101", "name": "SOC Batería Híbrida", "unit": "%", "formula": "A*100/255"}, {"pid": "2121", "name": "Temp Inversor Híbrido MG1/MG2", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0A80": "Reemplazar paquete batería híbrida HV", "P0A93": "Rendimiento sistema enfriamiento inversor", "P261B": "Bomba refrigerante B circuito control", "C1201": "Falla sistema control motor (VSC desactivado)"}},
{"id": "honda_acura", "name": "Honda / Acura", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [
{"model": "Honda Civic / Accord / City / Fit", "years": "2010-2026", "engines": ["1.5L VTEC Turbo", "2.0L i-VTEC", "1.5L L15"]},
{"model": "Honda CR-V / HR-V / BR-V / Pilot / Odyssey", "years": "2010-2026", "engines": ["1.5L Turbo", "2.0L", "3.5L V6 EarthDreams"]},
{"model": "Acura ILX / TLX / RDX / MDX / Integra", "years": "2013-2026", "engines": ["2.0L Turbo", "3.0L V6 Turbo", "3.5L V6"]}
],
"modules": [{"id": "0x7E0", "name": "PGM-FI Motor"}, {"id": "0x7E1", "name": "TCM CVT / 10AT"}, {"id": "0x7B0", "name": "VSA / ABS"}, {"id": "0x750", "name": "SRS Airbag"}, {"id": "0x730", "name": "EPS Dirección"}],
"pids": [{"pid": "221012", "name": "Temp Fluido CVT/AT", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0341": "Correlación sensor posición árbol levas A", "P0962": "Solenoide control presión A circuito bajo", "P2646": "Sistema actuador balancines VTEC B1", "U0416": "Datos inválidos recibidos de VSA"}},
{"id": "mazda", "name": "Mazda (Skyactiv)", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["HS-CAN", "MS-CAN", "UDS"], "sgw": False,
"models": [
{"model": "Mazda 2 / Mazda 3 / Mazda 6 / MX-5", "years": "2011-2026", "engines": ["1.5L Skyactiv-G", "2.0L Skyactiv-G", "2.5L Turbo"]},
{"model": "Mazda CX-3 / CX-30 / CX-5 / CX-50 / CX-9 / CX-90", "years": "2013-2026", "engines": ["2.0L", "2.5L Skyactiv-G", "2.5L Turbo", "3.3L Inline-6 MHEV"]}
],
"modules": [{"id": "0x7E0", "name": "PCM Skyactiv"}, {"id": "0x760", "name": "DSC / ABS"}, {"id": "0x726", "name": "BCM Carrocería"}, {"id": "0x720", "name": "IC Tablero"}],
"pids": [{"pid": "221102", "name": "Presión Combustible Alta GDI", "unit": "MPa", "formula": "(A*256+B)*0.01"}],
"dtcs": {"P061B": "Cálculo torque interno módulo PCM", "P0171": "Sistema demasiado pobre (sensor MAF/inyectores)", "U0401": "Datos inválidos recibidos de ECM/PCM"}},
{"id": "hyundai_kia_genesis", "name": "Hyundai / Kia / Genesis", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [
{"model": "Hyundai Grand i10 / Accent / Elantra / Sonata", "years": "2014-2026", "engines": ["1.2L", "1.6L Gamma", "2.0L Nu", "1.6L Turbo"]},
{"model": "Hyundai Creta / Tucson / Santa Fe / Palisade", "years": "2015-2026", "engines": ["1.5L", "2.0L", "2.5L Theta III", "1.6L Hybrid"]},
{"model": "Kia Rio / K3 / Forte / K5 / Soul / Seltos / Sportage / Sorento", "years": "2015-2026", "engines": ["1.6L", "2.0L", "2.5L GDI", "1.6L T-GDI"]}
],
"modules": [{"id": "0x7E0", "name": "EMS Motor"}, {"id": "0x7E1", "name": "TCU Transmisión IVT/DCT"}, {"id": "0x7D1", "name": "ABS / ESC"}, {"id": "0x742", "name": "BCM / TPMS"}],
"pids": [{"pid": "220105", "name": "Temp Aceite Motor", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P1326": "Detección golpeteo biela KSDS", "P0014": "Posición árbol levas B sobre-avanzada", "P0730": "Relación marchas incorrecta IVT"}},
{"id": "bmw_mini", "name": "BMW / MINI (Serie E / F / G)", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
"models": [
{"model": "BMW Serie 1 / Serie 2 / Serie 3 / Serie 4 / Serie 5", "years": "2008-2026", "engines": ["B38 1.5T", "B48 2.0T", "B58 3.0T", "N20/N55"]},
{"model": "BMW X1 / X3 / X4 / X5 / X6 / X7", "years": "2009-2026", "engines": ["B48 2.0T", "B58 3.0T", "S63 V8"]},
{"model": "MINI Cooper / Countryman / Clubman (R56 / F56 / U25)", "years": "2008-2026", "engines": ["1.5L TwinPower", "2.0L JCW"]}
],
"modules": [{"id": "0x12", "name": "DME / DDE Motor"}, {"id": "0x18", "name": "EGS Transmisión ZF 8HP"}, {"id": "0x29", "name": "DSC Estabilidad"}, {"id": "0x40", "name": "FEM / BDC Carrocería"}, {"id": "0x60", "name": "KOMBI"}],
"pids": [{"pid": "225801", "name": "Presión Sobrealimentación Turbo", "unit": "mbar", "formula": "A*256+B"}],
"dtcs": {"2AAF": "Bomba combustible plausibilidad", "29D0": "Fallo encendido cilindro 4", "118001": "Mezcla demasiado pobre DME", "120308": "Presión carga demasiado baja"}},
{"id": "mercedes_smart", "name": "Mercedes-Benz / Smart", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
"models": [
{"model": "Mercedes Clase A / CLA / Clase C / Clase E / Clase S", "years": "2010-2026", "engines": ["M260 2.0T", "M264 2.0T", "M256 3.0T", "OM654 Diésel"]},
{"model": "Mercedes GLA / GLB / GLC / GLE / GLS / Sprinter", "years": "2010-2026", "engines": ["2.0L Turbo", "3.0L EQ Boost", "2.1L/3.0L CDI"]}
],
"modules": [{"id": "0x7E0", "name": "ME / CDI Motor"}, {"id": "0x7E1", "name": "VGS 7G/9G-Tronic"}, {"id": "0x760", "name": "ESP Frenos"}, {"id": "0x742", "name": "SAM Delantero/Trasero"}],
"pids": [{"pid": "221020", "name": "Temp Aceite Caja 7G/9G-Tronic", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0717": "Sensor velocidad turbina entrada Y3/8n1", "P229F": "Sensor NOx Banco 1 Sensor 2", "P0087": "Presión riel combustible demasiado baja"}},
{"id": "porsche", "name": "Porsche", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": True,
"models": [{"model": "Porsche Cayenne / Macan / 911 / Panamera / Taycan", "years": "2010-2026", "engines": ["2.0T", "2.9L V6 Twin-Turbo", "3.0L V6", "4.0L V8"]}],
"modules": [{"id": "0x01", "name": "DME Motor"}, {"id": "0x02", "name": "PDK / Tiptronic"}, {"id": "0x03", "name": "PSM Estabilidad"}],
"pids": [{"pid": "221160", "name": "Temp Aceite Embrague PDK", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P1731": "Sensor desplazamiento horquilla PDK", "P0430": "Eficiencia catalizador B2"}},
{"id": "renault_dacia", "name": "Renault / Dacia", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
"models": [
{"model": "Renault Kwid / Stepway / Logan / Sandero / Duster / Oroch", "years": "2012-2026", "engines": ["1.0L SCe", "1.6L H4M", "1.3L Turbo TCe", "2.0L F4R"]},
{"model": "Renault Koleos / Captur / Arkana / Kangoo / Megane", "years": "2012-2026", "engines": ["2.5L", "1.3L TCe", "1.5L dCi"]}
],
"modules": [{"id": "0x7E0", "name": "Inyección EMS"}, {"id": "0x745", "name": "UCH Carrocería"}, {"id": "0x760", "name": "ABS / ESC"}, {"id": "0x752", "name": "Airbag"}],
"pids": [{"pid": "222001", "name": "Voltaje Batería UCH", "unit": "V", "formula": "A*0.1"}],
"dtcs": {"DF002": "Circuito sensor temp aire admisión", "DF053": "Función regulación presión riel", "P0380": "Circuito bujías precalentamiento"}},
{"id": "peugeot_citroen_opel", "name": "Peugeot / Citroën / Opel / DS (Stellantis EU)", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
"models": [
{"model": "Peugeot 208 / 301 / 2008 / 3008 / 5008 / Rifter / Partner", "years": "2012-2026", "engines": ["1.2L PureTech", "1.6L THP", "1.6L HDi Diésel"]},
{"model": "Opel Corsa / Astra / Crossland / Grandland / Mokka", "years": "2015-2026", "engines": ["1.2L Turbo", "1.5L Diésel"]},
{"model": "Citroën C3 / C4 / C5 Aircross / Berlingo", "years": "2012-2026", "engines": ["1.2L PureTech", "1.6L HDi"]}
],
"modules": [{"id": "0x7E0", "name": "CMM Motor"}, {"id": "0x745", "name": "BSI Central Carrocería"}, {"id": "0x760", "name": "ABS / ESP"}],
"pids": [{"pid": "222101", "name": "Presión Turbo PureTech/HDi", "unit": "mbar", "formula": "A*256+B"}],
"dtcs": {"P1336": "Fallos combustión múltiples cilindros", "P0087": "Presión riel combustible demasiado baja", "P20E8": "Presión sistema AdBlue/Urea demasiado baja"}},
{"id": "fiat_alfa_romeo", "name": "Fiat / Alfa Romeo / Maserati", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": True,
"models": [
{"model": "Fiat Mobi / Uno / Argo / Pulse / Fastback / Ducato / 500", "years": "2012-2026", "engines": ["1.0L Firefly", "1.3L Firefly", "1.0L T200 Turbo", "2.3L MultiJet"]},
{"model": "Alfa Romeo Giulia / Stelvio / Tonale", "years": "2016-2026", "engines": ["2.0L Turbo", "2.9L V6 Quadrifoglio", "1.3L PHEV"]}
],
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x742", "name": "BCM Carrocería"}, {"id": "0x760", "name": "ABS / ESC"}],
"pids": [{"pid": "221008", "name": "Temp Aceite Actuador MultiAir", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P1061": "Solenoide válvula admisión cilindro 1", "P0236": "Sensor presión sobrealimentación"}},
{"id": "suzuki", "name": "Suzuki", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "KWP2000"], "sgw": False,
"models": [{"model": "Suzuki Swift / Ignis / Baleno / Ertiga / Vitara / Jimny / Grand Vitara", "years": "2011-2026", "engines": ["1.2L DualJet", "1.4L BoosterJet", "1.5L K15B"]}],
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM"}, {"id": "0x760", "name": "ABS / ESP"}],
"pids": [{"pid": "221004", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0135": "Calefactor sensor O2 B1S1", "P0443": "Válvula purga EVAP"}},
{"id": "mitsubishi", "name": "Mitsubishi", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "Mitsubishi Mirage G4 / Lancer / Outlander / ASX / L200 / Montero Sport", "years": "2011-2026", "engines": ["1.2L 3A92", "2.0L", "2.4L MIVEC", "2.4L Diésel"]}],
"modules": [{"id": "0x7E0", "name": "MPI / GDI Motor"}, {"id": "0x7E1", "name": "CVT / AT"}, {"id": "0x760", "name": "ASC / ABS"}],
"pids": [{"pid": "221010", "name": "Temp Aceite CVT", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0746": "Solenoide control presión A", "P0170": "Ajuste combustible Banco 1"}},
{"id": "subaru", "name": "Subaru", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "Subaru Impreza / WRX / Crosstrek (XV) / Forester / Outback", "years": "2011-2026", "engines": ["2.0L Boxer", "2.5L Boxer", "2.4L Turbo"]}],
"modules": [{"id": "0x7E0", "name": "ECM Boxer"}, {"id": "0x7E1", "name": "TCM Lineartronic"}, {"id": "0x7B0", "name": "VDC / ABS"}],
"pids": [{"pid": "221018", "name": "Temp Fluido Lineartronic", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P2764": "Solenoide embrague convertidor par", "P0021": "Posición árbol levas A B2"}},
{"id": "volvo_polestar", "name": "Volvo / Polestar", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
"models": [{"model": "Volvo XC40 / XC60 / XC90 / S60 / V60 / EX30", "years": "2011-2026", "engines": ["2.0L Drive-E T5/T6/B5", "T8 Recharge PHEV"]}],
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCM Geartronic"}, {"id": "0x726", "name": "CEM Central"}],
"pids": [{"pid": "221030", "name": "Temp Aceite Caja Aisin", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0106": "Sensor presión absoluta colector MAP", "P2187": "Sistema demasiado pobre ralentí"}},
{"id": "land_rover_jaguar", "name": "Land Rover / Jaguar", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "DoIP", "UDS"], "sgw": False,
"models": [{"model": "Range Rover / Evoque / Velar / Defender / Discovery / Jaguar F-Pace / XE", "years": "2011-2026", "engines": ["2.0L Ingenium", "3.0L Inline-6 MHEV", "5.0L V8"]}],
"modules": [{"id": "0x7E0", "name": "PCM Ingenium"}, {"id": "0x7E1", "name": "TCM ZF"}, {"id": "0x726", "name": "BCM"}],
"pids": [{"pid": "220305", "name": "Altura Suspensión Neumática", "unit": "mm", "formula": "A-100"}],
"dtcs": {"P0089": "Regulador presión combustible", "C1A20": "Presión galería suspensión neumática lenta"}},
{"id": "tesla", "name": "Tesla (Model 3 / Y / S / X)", "category": "auto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "Tesla Model 3 / Model Y / Model S / Model X / Cybertruck", "years": "2014-2026", "engines": ["RWD LFP", "Long Range Dual Motor", "Plaid"]}],
"modules": [{"id": "0x7E0", "name": "BMS Batería HV"}, {"id": "0x7E1", "name": "Drive Inverter"}, {"id": "0x742", "name": "VCFRONT / VCRIGHT"}],
"pids": [{"pid": "220101", "name": "SOC Batería Alta Tensión", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"BMS_a035": "Aislamiento bajo sistema alto voltaje", "DI_a138": "Temp inversor tracción elevada"}},
{"id": "mg_saic", "name": "MG Motor (SAIC)", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "MG5 / MG3 / MG GT / ZS / HS / RX5 / RX8 / MG4 EV", "years": "2020-2026", "engines": ["1.5L NSE", "1.5L Turbo", "2.0L Turbo", "EV"]}],
"modules": [{"id": "0x7E0", "name": "EMS Motor"}, {"id": "0x7E1", "name": "TCM DCT/CVT"}, {"id": "0x742", "name": "BCM"}, {"id": "0x760", "name": "SCS / ABS"}],
"pids": [{"pid": "221005", "name": "Temp Embrague DCT", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0300": "Fallo encendido aleatorio", "U0121": "Pérdida comunicación módulo ABS"}},
{"id": "byd", "name": "BYD (Eléctricos e Híbridos DM-i)", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "CAN-FD", "UDS"], "sgw": False,
"models": [{"model": "BYD Dolphin / Dolphin Mini / Seal / King / Song Plus DM-i / Yuan Plus / Han", "years": "2022-2026", "engines": ["Blade EV", "1.5L DM-i Super Hybrid"]}],
"modules": [{"id": "0x7E0", "name": "BMS Blade Battery"}, {"id": "0x7E1", "name": "MCU Motor EV"}, {"id": "0x742", "name": "BCM"}],
"pids": [{"pid": "220201", "name": "SOC Batería Blade", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"P1A01": "Desbalance voltaje celda batería HV", "U0111": "Pérdida comunicación BMS"}},
{"id": "chirey_omoda_jaecoo", "name": "Chirey / Chery / Omoda / Jaecoo", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "Chirey Tiggo 2 Pro / Tiggo 4 Pro / Tiggo 7 Pro / Tiggo 8 Pro / Omoda C5 / O5 / Jaecoo 7", "years": "2022-2026", "engines": ["1.5L Turbo", "1.6L TGDI", "2.0L TGDI"]}],
"modules": [{"id": "0x7E0", "name": "EMS Acteco"}, {"id": "0x7E1", "name": "TCM CVT/DCT"}, {"id": "0x742", "name": "BCM"}],
"pids": [{"pid": "221015", "name": "Temp Aceite Transmisión", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0172": "Sistema demasiado rico B1", "P0705": "Sensor rango transmisión"}},
{"id": "jac_gwm_geely", "name": "JAC / GWM (Haval/Ora) / Geely / Changan", "category": "auto", "region": "MX/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "JAC Sei4 / J7 / Frison T8 / GWM Haval H6 / Jolion / Ora 03 / Geely Coolray / Starray / Changan CS35 / CS55", "years": "2019-2026", "engines": ["1.5L Turbo", "2.0L Turbo", "EV"]}],
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x7E1", "name": "TCU"}, {"id": "0x760", "name": "ESP / ABS"}],
"pids": [{"pid": "221009", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0234": "Condición sobrepresión turbo", "U0101": "Pérdida comunicación TCM"}},
# --- MOTOCICLETAS ---
{"id": "bmw_motorrad", "name": "BMW Motorrad (GS / S / R / F)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "KWP2000", "UDS"], "sgw": False,
"models": [{"model": "R 1200 GS / R 1250 GS / GSA / R 1300 GS / S 1000 RR / XR / F 750 GS / F 850 GS / F 900 GS / G 310 GS", "years": "2010-2026", "engines": ["Boxer 1250/1300 ShiftCam", "999cc 4-Cil", "853cc/895cc Twin", "313cc"]}],
"modules": [{"id": "0x12", "name": "BMS-K / BMS-O Motor"}, {"id": "0x29", "name": "ABS Pro"}, {"id": "0x72", "name": "ZFE Electrónica Chasis"}, {"id": "0x60", "name": "KOMBI Pantalla TFT"}, {"id": "0x36", "name": "ESA Suspensión Electrónica"}],
"pids": [{"pid": "222010", "name": "Voltaje Batería Carga", "unit": "V", "formula": "A*0.1"}, {"pid": "222045", "name": "Ángulo Inclinación IMU", "unit": "°", "formula": "A-90"}],
"dtcs": {"0x21F0": "Sensor posición mariposa acelerador", "0x5DF0": "Bomba hidráulica módulo ABS", "0xA3AD": "Falla comunicación CAN Kombi", "0x931A": "Circuito luz auxiliar LED"}},
{"id": "yamaha_moto", "name": "Yamaha Motocicletas (MT / R / Ténéré)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "K-Line Yamaha"], "sgw": False,
"models": [{"model": "MT-03 / MT-07 / MT-09 / MT-10 / YZF-R3 / R6 / R7 / R1 / Ténéré 700 / Tracer 9", "years": "2015-2026", "engines": ["CP2 689cc", "CP3 890cc", "CP4 998cc", "321cc"]}],
"modules": [{"id": "0x7E0", "name": "ECU Motor"}, {"id": "0x760", "name": "ABS / TCS"}],
"pids": [{"pid": "220102", "name": "Apertura Puño Acelerador", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"P1601": "Comunicación inmovilizador", "P0500": "Sensor velocidad rueda ABS"}},
{"id": "honda_moto", "name": "Honda Motocicletas (Africa Twin / CB / CBR)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "K-Line Honda"], "sgw": False,
"models": [{"model": "CRF1100L Africa Twin / Transalp 750 / CB500X / CB650R / CBR600RR / CBR1000RR-R / Gold Wing", "years": "2015-2026", "engines": ["1084cc Twin DCT", "755cc", "649cc 4-Cil", "999cc"]}],
"modules": [{"id": "0x7E0", "name": "PGM-FI Moto"}, {"id": "0x7E1", "name": "DCT Doble Embrague"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "221050", "name": "Presión Embrague DCT", "unit": "kPa", "formula": "A*10"}],
"dtcs": {"P0705": "Sensor marchas transmisión DCT", "P0113": "Sensor IAT voltaje alto"}},
{"id": "kawasaki_moto", "name": "Kawasaki (Ninja / Z / Versys / KLR)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "KDS Kawasaki"], "sgw": False,
"models": [{"model": "Ninja 400 / 500 / 650 / ZX-6R / ZX-10R / Z650 / Z900 / Versys 650 / 1000 / KLR 650", "years": "2015-2026", "engines": ["399cc/451cc", "649cc", "948cc", "998cc"]}],
"modules": [{"id": "0x7E0", "name": "ECU Motor"}, {"id": "0x760", "name": "KIBS ABS"}],
"pids": [{"pid": "220111", "name": "Posición Sub-mariposa", "unit": "%", "formula": "A*100/255"}],
"dtcs": {"P0120": "Sensor posición mariposa principal", "P0201": "Circuito inyector cilindro 1"}},
{"id": "suzuki_moto", "name": "Suzuki Motocicletas (V-Strom / GSX-R / Hayabusa)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN Euro 5", "SDS Suzuki"], "sgw": False,
"models": [{"model": "V-Strom 650 / 800DE / 1050 / GSX-S750 / GSX-8S / GSX-R1000 / Hayabusa", "years": "2015-2026", "engines": ["645cc V-Twin", "776cc Twin", "1037cc", "1340cc"]}],
"modules": [{"id": "0x7E0", "name": "ECM Moto"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "220105", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"C12": "Sensor posición cigüeñal CKP", "C28": "Actuador válvula secundaria STVA"}},
{"id": "ducati", "name": "Ducati (Multistrada / Panigale / Monster)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "Multistrada V2 / V4 / Panigale V2 / V4 / Monster / Scrambler / DesertX", "years": "2014-2026", "engines": ["Testastretta 937cc", "V4 Granturismo 1158cc", "Desmosedici Stradale"]}],
"modules": [{"id": "0x7E0", "name": "ECU Bosch/Continental"}, {"id": "0x760", "name": "ABS Cornering"}, {"id": "0x742", "name": "BBS Chasis"}],
"pids": [{"pid": "221010", "name": "Temp Aceite Motor", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0105": "Sensor presión MAP cilindro horizontal", "U0140": "Pérdida comunicación BBS"}},
{"id": "triumph", "name": "Triumph (Tiger / Street Triple / Bonneville)", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "Tiger 660 / 850 / 900 / 1200 / Street Triple 765 / Speed Triple 1200 / Bonneville T120", "years": "2015-2026", "engines": ["660cc Triple", "888cc T-Plane", "1160cc", "1200cc Twin"]}],
"modules": [{"id": "0x7E0", "name": "ECM Moto"}, {"id": "0x760", "name": "ABS"}, {"id": "0x60", "name": "Instrumentos TFT"}],
"pids": [{"pid": "221002", "name": "Voltaje Batería", "unit": "V", "formula": "A*0.1"}],
"dtcs": {"P1508": "Desequilibrio sensores MAP cilindros", "P0606": "Procesador interno ECM"}},
{"id": "ktm_husqvarna", "name": "KTM / Husqvarna / GasGas", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN", "UDS"], "sgw": False,
"models": [{"model": "KTM 390 / 790 / 890 / 1290 Super Adventure / Duke / Husqvarna Norden 901 / Svartpilen 401", "years": "2015-2026", "engines": ["373cc/399cc", "799cc/889cc LC8c", "1301cc LC8"]}],
"modules": [{"id": "0x7E0", "name": "ECU Keihin/Bosch"}, {"id": "0x760", "name": "ABS MSC"}],
"pids": [{"pid": "221014", "name": "Temp Refrigerante", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0122": "Sensor TPS1 voltaje bajo", "P0261": "Inyector cilindro 1 circuito bajo"}},
{"id": "harley_indian", "name": "Harley-Davidson / Indian Motorcycle", "category": "moto", "region": "MX/US/CA/EU", "protocols": ["ISO-15765-4 CAN (HDLAN)", "J1850 VPW"], "sgw": False,
"models": [{"model": "Sportster S / Pan America 1250 / Softail / Street Glide / Road Glide / Indian Scout / Chief / Challenger", "years": "2011-2026", "engines": ["Milwaukee-Eight 107/114/117", "Revolution Max 1250", "Thunderstroke 116"]}],
"modules": [{"id": "0x7E0", "name": "ECM Motor"}, {"id": "0x742", "name": "BCM Carrocería"}, {"id": "0x760", "name": "ABS"}],
"pids": [{"pid": "221020", "name": "Temp Cabeza Cilindro ET", "unit": "°C", "formula": "A-40"}],
"dtcs": {"P0131": "Sensor O2 delantero mezcla pobre", "B2112": "Salida accesorios sobrecarga BCM"}}
]
if "COMMON_PIDS" not in globals():
    COMMON_PIDS = [
        {"pid": "010C", "name": "RPM Motor", "unit": "rpm", "formula": "(A*256+B)/4"},
        {"pid": "010D", "name": "Velocidad Vehículo", "unit": "km/h", "formula": "A"},
        {"pid": "0105", "name": "Temperatura Refrigerante", "unit": "°C", "formula": "A-40"},
        {"pid": "0104", "name": "Carga Calculada Motor", "unit": "%", "formula": "A*100/255"},
        {"pid": "0142", "name": "Voltaje Módulo Control", "unit": "V", "formula": "(A*256+B)/1000"}
    ]
if "COMMON_OBD_DTCS" not in globals():
    COMMON_OBD_DTCS = {
        "P0300": "Fallo encendido aleatorio múltiples cilindros",
        "P0171": "Sistema demasiado pobre Banco 1",
        "P0172": "Sistema demasiado rico Banco 1",
        "P0420": "Eficiencia sistema catalizador bajo umbral B1",
        "P0118": "Señal alta circuito temperatura refrigerante ECT",
        "P0122": "Señal baja circuito posición mariposa TPS",
        "P0500": "Falla circuito sensor velocidad vehículo VSS",
        "U0100": "Pérdida comunicación con ECM/PCM"
    }

catalog_items = []
for b in BRANDS:
    full_dtcs = dict(COMMON_OBD_DTCS)
    full_dtcs.update(b["dtcs"])
    full_pids = list(COMMON_PIDS) + list(b["pids"])
    pack_data = {
        "schema_version": 2,
        "id": b["id"],
        "name": b["name"],
        "version": "2.0.0",
        "category": b["category"],
        "protocols": b["protocols"],
        "requires_sgw": b["sgw"],
        "models": b["models"],
        "modules": b["modules"],
        "extended_pids": full_pids,
        "manufacturer_dtcs": full_dtcs
    }
    raw_bytes = json.dumps(pack_data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    filename = f"{b['id']}_v2.json.gz"
    filepath = os.path.join("packs", filename)
    with open(filepath, "wb") as f:
        f.write(gz_bytes)
    sha256 = hashlib.sha256(gz_bytes).hexdigest()
    catalog_items.append({
        "id": b["id"],
        "name": b["name"],
        "category": b["category"],
        "region": b["region"],
        "version": "2.0.0",
        "size_bytes": len(gz_bytes),
        "model_count": len(b["models"]),
        "dtc_count": len(full_dtcs),
        "module_count": len(b["modules"]),
        "sha256": sha256,
        "url": f"{BASE_URL}/{filename}"
    })

catalog = {
    "catalog_version": "2.0.0",
    "updated_at": "2026-12-28",
    "total_packs": len(catalog_items),
    "packs": catalog_items
}

with open("catalog.json", "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

print(f"OK v2.0.0: Generados {len(catalog_items)} paquetes enriquecidos con modelos, años, motores y ~30 DTCs c/u")

