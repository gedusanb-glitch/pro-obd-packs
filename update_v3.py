import gzip, json, os, hashlib

with open("build_packs.py", "r", encoding="utf-8") as f:
    src = f.read()

ns = {}
exec(src.split("catalog_items =")[0], ns)
brands = ns["BRANDS"]
common_pids = ns["COMMON_PIDS"]
common_dtcs = ns["COMMON_OBD_DTCS"]

ALL_DETAILED_MODELS = {
    "nissan_infiniti": [
        {"model": "Nissan Tiida (Sedán / Hatchback)", "years": "2006-2018", "engines": ["1.6L HR16DE Emotion/Drive", "1.8L MR18DE Comfort/Emotion/Premium"]},
        {"model": "Nissan Versa / V-Drive (N17 / N18)", "years": "2012-2026", "engines": ["1.6L HR16DE Sense / Advance / Exclusive / Platinum"]},
        {"model": "Nissan March (K13)", "years": "2011-2026", "engines": ["1.6L HR16DE Active / Sense / Advance / SR"]},
        {"model": "Nissan Sentra (B16 / B17 / B18)", "years": "2007-2026", "engines": ["2.0L MR20DE (B16)", "1.8L MRA8DE (B17)", "2.0L MR20DD (B18)", "1.6L Turbo NISMO"]},
        {"model": "Nissan Tsuru (B13)", "years": "1996-2017", "engines": ["1.6L GA16DNE GS I / GS II"]},
        {"model": "Nissan Altima / Maxima", "years": "2007-2026", "engines": ["2.5L QR25DE", "3.5L VQ35DE V6", "2.0L VC-Turbo"]},
        {"model": "Nissan Kicks / Qashqai", "years": "2014-2026", "engines": ["1.6L HR16DE", "1.2L e-POWER", "2.0L MR20DD"]},
        {"model": "Nissan X-Trail / Rogue / Murano / Pathfinder", "years": "2005-2026", "engines": ["2.5L QR25DE", "1.5L VC-Turbo / e-POWER", "3.5L VQ35DD V6", "4.0L VQ40DE"]},
        {"model": "Nissan Frontier / NP300 / Titan / Urvan", "years": "2004-2026", "engines": ["2.4L KA24DE", "2.5L QR25DE", "2.5L YD25DDTi Diésel", "5.6L VK56 V8"]},
        {"model": "Infiniti Q50 / Q60 / QX50 / QX60 / QX80", "years": "2014-2026", "engines": ["2.0L VC-Turbo", "3.0L VR30DDTT Twin-Turbo", "3.5L V6", "5.6L V8"]}
    ],
    "jeep_fca": [
        {"model": "Jeep Grand Cherokee (WJ / WK / WK2 / WL)", "years": "1999-2026", "engines": ["4.0L I6 / 4.7L V8", "3.6L Pentastar V6 (Laredo/Limited/Altitude)", "5.7L HEMI V8 (Overland/Summit)", "6.1L / 6.4L HEMI SRT8", "6.2L Supercharged Trackhawk", "3.0L EcoDiesel V6", "2.0L Turbo 4xe Hybrid"]},
        {"model": "Jeep Wrangler (TJ / JK / JL) / Gladiator (JT)", "years": "1997-2026", "engines": ["4.0L I6", "3.8L V6", "3.6L Pentastar V6 (Sport/Sahara/Rubicon/Mojave)", "2.0L Hurricane Turbo", "6.4L HEMI Rubicon 392", "2.0L Turbo 4xe"]},
        {"model": "Jeep Compass / Patriot / Renegade / Cherokee", "years": "2002-2026", "engines": ["1.8L E.torQ", "1.3L Turbo T270", "2.0L / 2.4L Tigershark", "3.2L Pentastar V6", "3.7L V6"]},
        {"model": "RAM 1500 / 2500 / 3500 / 700 / ProMaster", "years": "2006-2026", "engines": ["1.3L / 1.4L FireFly", "3.6L Pentastar V6 eTorque", "5.7L HEMI V8", "6.2L TRX", "6.4L HEMI HD", "6.7L Cummins Diésel"]},
        {"model": "Dodge Journey / Durango / Charger / Challenger / Attitude", "years": "2008-2026", "engines": ["1.2L 3-Cil", "1.5L Turbo", "2.4L I4", "3.6L Pentastar V6", "5.7L / 6.4L / 6.2L HEMI V8"]},
        {"model": "Chrysler 300 / Town & Country / Pacifica", "years": "2008-2026", "engines": ["3.6L Pentastar V6", "5.7L HEMI V8", "3.6L Hybrid"]}
    ],
    "gm_chevrolet": [
        {"model": "Chevrolet Aveo / Sail / Cavalier / Onix", "years": "2008-2026", "engines": ["1.5L / 1.6L E-TEC II", "1.0L / 1.2L Turbo (Onix)", "1.3L / 1.5L (Cavalier)"]},
        {"model": "Chevrolet Beat / Spark / Matiz", "years": "2004-2022", "engines": ["1.0L S-TEC", "1.2L B12D1", "1.4L LV7 Ecotec"]},
        {"model": "Chevrolet Cruze / Sonic / Trax / Tracker", "years": "2010-2026", "engines": ["1.6L / 1.8L Ecotec", "1.4L Turbo Ecotec", "1.2L Turbo (Tracker/Trax)"]},
        {"model": "Chevrolet Malibu / Camaro / Corvette", "years": "2008-2026", "engines": ["1.5L / 2.0L Turbo", "3.6L V6", "6.2L LT1 / LT4 / LT6 V8"]},
        {"model": "Chevrolet Equinox / Blazer / Traverse / Captiva", "years": "2008-2026", "engines": ["1.5L Turbo", "2.0L Turbo", "3.6L V6"]},
        {"model": "Chevrolet Silverado / Cheyenne / Tahoe / Suburban / Colorado", "years": "2004-2026", "engines": ["2.7L TurboMax", "4.3L V6", "5.3L EcoTec3 V8", "6.2L V8", "3.0L Duramax Diésel"]},
        {"model": "GMC Sierra / Yukon / Terrain / Acadia / Cadillac Escalade", "years": "2007-2026", "engines": ["1.5L / 2.0L Turbo", "3.6L V6", "5.3L / 6.2L V8", "3.0L Duramax"]}
    ],
    "ford_lincoln": [
        {"model": "Ford Fiesta / Figo / Focus / Fusion", "years": "2008-2021", "engines": ["1.5L / 1.6L Sigma Ti-VCT", "1.0L / 1.5L / 2.0L EcoBoost", "2.0L / 2.5L Duratec", "2.0L Hybrid"]},
        {"model": "Ford Mustang (S197 / S550 / S650)", "years": "2005-2026", "engines": ["2.3L EcoBoost", "3.7L / 4.0L V6", "4.6L / 5.0L Coyote V8 GT", "5.2L Voodoo/Predator Shelby"]},
        {"model": "Ford Escape / Territory / Edge / Explorer / Expedition", "years": "2008-2026", "engines": ["1.5L / 1.8L / 2.0L / 2.3L EcoBoost", "2.5L Hybrid", "3.0L / 3.5L EcoBoost V6"]},
        {"model": "Ford Lobo / F-150 / Super Duty F-250 / Ranger / Maverick", "years": "2004-2026", "engines": ["2.0L / 2.3L EcoBoost", "2.7L / 3.5L EcoBoost V6", "3.5L PowerBoost Hybrid", "5.0L Coyote V8", "6.7L PowerStroke Diésel"]},
        {"model": "Ford Bronco / Bronco Sport / Transit", "years": "2015-2026", "engines": ["1.5L / 2.0L / 2.3L / 2.7L / 3.0L EcoBoost", "2.2L / 3.2L TDCi Diésel"]},
        {"model": "Lincoln Navigator / Aviator / Nautilus / Corsair", "years": "2010-2026", "engines": ["2.0L / 2.3L / 3.0L / 3.5L Twin-Turbo"]}
    ],
    "vag_group": [
        {"model": "VW Jetta / Bora / Vento / Virtus / Polo", "years": "2005-2026", "engines": ["1.6L MSI", "1.0L / 1.4L TSI Turbo", "2.0L Aspirado", "2.5L 5-Cilindros", "2.0L TSI GLI"]},
        {"model": "VW Golf / GTI / Golf R / Beetle", "years": "2006-2026", "engines": ["1.4L TSI", "2.5L 5-Cil", "2.0L TSI GTI / R", "2.0L TDI Diésel"]},
        {"model": "VW Tiguan / Taos / Nivus / T-Cross / Teramont (Atlas)", "years": "2009-2026", "engines": ["1.0L / 1.4L / 2.0L TSI Turbo", "3.6L VR6"]},
        {"model": "VW Amarok / Saveiro / Crafter / Transporter", "years": "2010-2026", "engines": ["1.6L MSI", "2.0L TDI / BiTDI Diésel", "3.0L V6 TDI"]},
        {"model": "Audi A1 / A3 / A4 / A5 / A6 / Q2 / Q3 / Q5 / Q7 / Q8", "years": "2008-2026", "engines": ["1.4L / 1.5L / 1.8L / 2.0L TFSI", "2.5L TFSI RS3", "3.0L V6 TFSI / TDI"]},
        {"model": "SEAT Ibiza / León / Arona / Ateca / Tarraco / Cupra Formentor", "years": "2008-2026", "engines": ["1.6L MPI", "1.0L / 1.4L / 1.5L / 2.0L TSI (FR / Cupra 310hp)"]}
    ],
    "toyota_lexus": [
        {"model": "Toyota Yaris / Corolla / Camry / Prius", "years": "2006-2026", "engines": ["1.5L 1NZ-FE / 2NR-FE", "1.8L / 2.0L Dynamic Force", "1.8L / 2.0L Hybrid Synergy", "2.5L / 3.5L V6"]},
        {"model": "Toyota RAV4 / C-HR / Corolla Cross / Highlander / Sienna", "years": "2006-2026", "engines": ["2.0L / 2.5L Gasolina y Hybrid", "2.4L Turbo", "3.5L V6"]},
        {"model": "Toyota Hilux / Tacoma / Tundra / 4Runner / Land Cruiser / Hiace", "years": "2005-2026", "engines": ["2.7L 2TR-FE", "2.8L 1GD-FTV Turbo Diésel", "3.5L / 4.0L V6", "2.4L / 3.4L i-FORCE MAX Hybrid"]},
        {"model": "Lexus IS / ES / NX / RX / GX / LX", "years": "2012-2026", "engines": ["2.0L Turbo", "2.5L / 3.5L Hybrid", "3.4L V6 Twin-Turbo"]}
    ],
    "honda_acura": [
        {"model": "Honda City / Fit / Civic / Accord / Insight", "years": "2006-2026", "engines": ["1.5L i-VTEC", "1.5L VTEC Turbo", "1.8L / 2.0L i-VTEC", "2.0L Hybrid e:HEV", "2.0L Turbo Type R"]},
        {"model": "Honda HR-V / BR-V / CR-V / Passport / Pilot / Odyssey", "years": "2007-2026", "engines": ["1.5L / 1.8L / 2.0L / 2.4L i-VTEC", "1.5L Turbo", "2.0L Hybrid", "3.5L V6 VTEC"]},
        {"model": "Acura ILX / Integra / TLX / RDX / MDX", "years": "2013-2026", "engines": ["1.5L / 2.0L VTEC Turbo", "2.4L", "3.0L Turbo Type S / 3.5L V6"]}
    ],
    "mazda": [
        {"model": "Mazda 2 / Mazda 3 / Mazda 6 / MX-5 Miata", "years": "2008-2026", "engines": ["1.5L Skyactiv-G", "2.0L Skyactiv-G", "2.5L Skyactiv-G Aspirado / 2.5L Dynamic Pressure Turbo"]},
        {"model": "Mazda CX-3 / CX-30 / CX-5 / CX-50 / CX-7 / CX-9 / CX-90", "years": "2008-2026", "engines": ["2.0L / 2.5L Skyactiv-G", "2.3L DISI Turbo (CX-7)", "2.5L Turbo", "3.3L e-Skyactiv Turbo Inline-6"]}
    ],
    "hyundai_kia_genesis": [
        {"model": "Hyundai Grand i10 / Accent / Elantra / Sonata / HB20", "years": "2014-2026", "engines": ["1.2L Kappa", "1.6L Gamma / Smartstream", "2.0L Nu / Turbo N"]},
        {"model": "Hyundai Creta / Tucson / Santa Fe / Palisade / Starex", "years": "2014-2026", "engines": ["1.5L / 1.6L Turbo", "2.0L / 2.4L / 2.5L GDI", "3.8L V6", "2.2L CRDi Diésel"]},
        {"model": "Kia Rio / Forte / K3 / K5 / Soul / Stinger", "years": "2015-2026", "engines": ["1.6L MPI / Turbo GT", "2.0L Atkinson", "3.3L Twin-Turbo V6"]},
        {"model": "Kia Seltos / Niro / Sportage / Sorento / Telluride", "years": "2016-2026", "engines": ["1.4L / 1.5L / 1.6L Turbo", "1.6L Hybrid", "2.0L / 2.5L / 3.8L V6"]}
    ],
    "bmw_mini": [
        {"model": "BMW Serie 1 / Serie 2 / Serie 3 / Serie 4 (E90/F30/G20)", "years": "2006-2026", "engines": ["1.5L B38 3-Cil", "2.0L N20 / B48 TwinPower Turbo", "3.0L N54 / N55 / B58 Inline-6", "3.0L S55 / S58 M3/M4"]},
        {"model": "BMW Serie 5 / Serie 7 / X1 / X3 / X4 / X5 / X6 / X7", "years": "2007-2026", "engines": ["2.0L B48 / xDrive30e PHEV", "3.0L B58 / B57 Diésel", "4.4L N63 / S63 / S68 V8 Twin-Turbo"]},
        {"model": "MINI Cooper / Countryman / Clubman (R56 / F56 / U25)", "years": "2007-2026", "engines": ["1.5L B38 Turbo", "1.6L Prince Turbo", "2.0L B48 Cooper S / JCW"]}
    ],
    "mercedes_smart": [
        {"model": "Mercedes-Benz Clase A / CLA / GLA / GLB (W176 / W177)", "years": "2013-2026", "engines": ["1.3L M282 Turbo", "1.6L / 2.0L M270 / M260", "2.0L AMG A35 / A45 S"]},
{"model": "Mercedes-Benz Clase C / E / S / GLC / GLE / GLS", "years": "2008-2026", "engines": ["1.5L / 2.0L M274 / M264 / M254 EQ Boost", "3.0L M256 Inline-6", "4.0L V8 Biturbo AMG"]},
{"model": "Mercedes-Benz Sprinter / Vito / Smart Fortwo", "years": "2008-2026", "engines": ["1.0L / 0.9L Turbo Smart", "2.1L OM651 / 2.0L OM654 Turbo Diésel"]}
],
"suzuki": [
{"model": "Suzuki Swift / Ignis / Baleno / Ciaz / Dzire", "years": "2007-2026", "engines": ["1.2L K12M / BoosterGreen Mild Hybrid", "1.4L K14B", "1.4L K14C Boosterjet Turbo Sport"]},
{"model": "Suzuki Vitara / S-Cross / Grand Vitara / Jimny / Ertiga / XL7", "years": "2007-2026", "engines": ["1.5L K15B", "1.6L M16A", "1.4L Boosterjet Turbo AllGrip", "2.4L J24B"]}
],
"mitsubishi": [
{"model": "Mitsubishi Mirage / G4 / Lancer / Eclipse Cross", "years": "2008-2026", "engines": ["1.2L 3A92 3-Cil", "2.0L / 2.4L MIVEC", "1.5L Turbo"]},
{"model": "Mitsubishi Outlander / ASX / Montero Sport / L200", "years": "2008-2026", "engines": ["2.4L / 2.5L Gasolina", "2.4L PHEV Híbrido Enchufable", "2.4L / 2.5L DI-D Turbo Diésel 4x4", "3.0L V6"]}
],
"subaru": [
{"model": "Subaru Impreza / WRX / STI / Legacy / BRZ", "years": "2008-2026", "engines": ["2.0L / 2.4L Boxer Aspirado", "2.0L FA20 / 2.4L FA24 Boxer Turbo", "2.5L EJ257 STI"]},
{"model": "Subaru Crosstrek (XV) / Forester / Outback / Ascent", "years": "2010-2026", "engines": ["2.0L / 2.5L Boxer FB20/FB25", "2.0L e-Boxer Hybrid", "2.4L Boxer Turbo"]}
],
"renault_dacia": [
{"model": "Renault Kwid / Stepway / Sandero / Logan / Clio", "years": "2008-2026", "engines": ["1.0L SCe 3-Cil", "1.6L K4M / H4M (HR16DE)"]},
{"model": "Renault Duster / Oroch / Captur / Koleos / Kangoo / Trafic", "years": "2011-2026", "engines": ["1.6L H4M", "2.0L F4R", "1.3L TCe Turbo", "2.5L QR25DE (Koleos)", "1.5L / 2.0L dCi Diésel"]}
],
"peugeot_citroen_opel": [
{"model": "Peugeot 208 / 301 / 308 / 2008 / 3008 / 5008", "years": "2010-2026", "engines": ["1.2L PureTech Turbo", "1.6L VTi / THP Turbo", "1.6L / 2.0L HDi / BlueHDi Diésel"]},
{"model": "Peugeot Partner / Rifter / Manager / Expert / Citroën C3 / C4 / C5 Aircross", "years": "2012-2026", "engines": ["1.2L PureTech", "1.6L / 2.0L / 2.2L HDi Diésel"]},
{"model": "Opel Corsa / Astra / Crossland / Grandland / Mokka", "years": "2012-2026", "engines": ["1.2L Turbo", "1.4L / 1.6L Turbo", "1.5L Diésel"]}
],
"fiat_alfa_romeo": [
{"model": "Fiat 500 / Mobi / Uno / Argo / Cronos / Pulse / Fastback / Ducato", "years": "2010-2026", "engines": ["1.0L / 1.3L FireFly", "1.4L Fire / MultiAir Turbo (Abarth)", "1.0L / 1.3L Turbo T200/T270", "2.3L / 3.0L MultiJet Diésel"]},
{"model": "Alfa Romeo Giulietta / Giulia / Stelvio / Tonale", "years": "2012-2026", "engines": ["1.4L / 1.75L TBI", "2.0L Turbo Q4", "2.9L V6 Bi-Turbo Quadrifoglio", "1.3L PHEV"]}
],
"volvo_polestar": [
{"model": "Volvo S60 / S90 / V60 / XC40 / XC60 / XC90 / EX30", "years": "2011-2026", "engines": ["2.0L T4 / T5 / B4 / B5 Mild Hybrid", "2.0L T6 / T8 Recharge Twin Engine PHEV", "Eléctrico P6 / P8"]}
],
"land_rover_jaguar": [
{"model": "Land Rover Discovery / Defender / Range Rover / Evoque / Velar / Sport", "years": "2010-2026", "engines": ["2.0L Ingenium Turbo / P300e PHEV", "3.0L P400 Inline-6 MHEV / TDV6 Diésel", "5.0L / 4.4L V8 Supercharged"]},
{"model": "Jaguar XE / XF / F-Type / E-Pace / F-Pace", "years": "2012-2026", "engines": ["2.0L Ingenium", "3.0L V6 Supercharged", "5.0L V8 SVR"]}
],
"porsche": [
{"model": "Porsche 911 (997/991/992) / 718 Boxster / Cayman / Cayenne / Macan / Panamera", "years": "2008-2026", "engines": ["2.0L / 2.5L Boxer Turbo", "3.0L / 3.6L / 3.8L Flat-6", "2.9L / 3.0L V6 Turbo", "4.0L / 4.8L V8 Twin-Turbo / E-Hybrid"]}
],
"tesla": [
{"model": "Tesla Model 3 / Model Y / Model S / Model X / Cybertruck", "years": "2014-2026", "engines": ["Standard Range RWD (LFP)", "Long Range Dual Motor AWD", "Performance / Plaid Tri-Motor"]}
],
"mg_saic": [
{"model": "MG 3 / MG 5 / MG GT / MG ZS / MG HS / MG RX5 / MG RX8 / MG4 EV", "years": "2020-2026", "engines": ["1.5L Aspirado (MG5/ZS)", "1.5L NetBlue Turbo (GT/HS/ZS)", "2.0L Turbo (HS Trophy/RX8)", "Eléctrico EV"]}
],
"byd": [
{"model": "BYD Dolphin / Dolphin Mini / Yuan Plus / Seal / Han / Tang / Song Plus DM-i / King", "years": "2022-2026", "engines": ["100% Eléctrico Blade Battery", "1.5L DM-i Super Híbrido Enchufable"]}
],
"chirey_omoda_jaecoo": [
{"model": "Chirey Tiggo 2 Pro / Tiggo 4 Pro / Tiggo 7 Pro / Tiggo 8 Pro Max", "years": "2022-2026", "engines": ["1.0L / 1.5L Turbo CVT", "1.6L TGDI DCT", "2.0L TGDI AWD"]},
{"model": "Omoda C5 / O5 / Jaecoo 7 / Jaecoo 8", "years": "2023-2026", "engines": ["1.5L Turbo", "1.6L TGDI", "2.0L TGDI"]}
],
"jac_gwm_geely": [
{"model": "JAC Sei 2 / Sei 3 / Sei 4 / J7 / Frison T6 / T8 / T9 / E10X", "years": "2018-2026", "engines": ["1.5L / 1.6L Aspirado y Turbo", "2.0L Turbo Gasolina y Diésel", "Eléctrico"]},
{"model": "GWM Haval H6 / Jolion / Ora 03 / Tank 300 / Poer", "years": "2023-2026", "engines": ["1.5L / 2.0L Turbo", "1.5L HEV Híbrido", "Eléctrico"]},
{"model": "Geely Coolray / Geometry C / Starray / GX3 Pro / Changan CS35 / CS55 / UNI-T", "years": "2022-2026", "engines": ["1.5L Turbo", "2.0L Turbo", "Eléctrico"]}
],
"bmw_motorrad": [
{"model": "BMW R 1250 GS / R 1250 GS Adventure (K50 / K51)", "years": "2019-2024", "engines": ["1254cc Boxer ShiftCam (Base / Rallye / Trophy / Triple Black)"]},
{"model": "BMW R 1300 GS / R 1300 GS Adventure", "years": "2024-2026", "engines": ["1300cc Boxer ShiftCam (Manual / ASA Automatizado)"]},
{"model": "BMW R 1200 GS / GSA (Aire y LC)", "years": "2004-2018", "engines": ["1170cc Boxer Aire/Aceite (2004-2012)", "1170cc Boxer Liquid Cooled (2013-2018)"]},
{"model": "BMW S 1000 RR / S 1000 R / S 1000 XR / M 1000 RR", "years": "2010-2026", "engines": ["999cc 4-Cilindros ShiftCam"]},
{"model": "BMW F 750 GS / F 850 GS / F 850 GSA / F 800 GS / F 900 GS / R / XR", "years": "2008-2026", "engines": ["798cc Rotax", "853cc Bicilíndrico", "895cc Bicilíndrico"]},
{"model": "BMW G 310 GS / G 310 R / R nineT / R 12 / R 18", "years": "2014-2026", "engines": ["313cc Monocilíndrico", "1170cc Boxer", "1802cc Big Boxer"]}
],
"yamaha_moto": [
{"model": "Yamaha MT-03 / MT-07 / MT-09 / MT-10 / Tracer 9 GT", "years": "2014-2026", "engines": ["321cc Bicilíndrico", "689cc CP2", "890cc CP3", "998cc CP4 Crossplane"]},
{"model": "Yamaha YZF-R3 / YZF-R6 / YZF-R7 / YZF-R1", "years": "2015-2026", "engines": ["321cc", "599cc 4-Cil", "689cc CP2", "998cc CP4"]},
{"model": "Yamaha Ténéré 700 / Super Ténéré 1200 / FZ-25 / XMAX 300", "years": "2012-2026", "engines": ["249cc", "292cc", "689cc CP2", "1199cc Bicilíndrico"]}
],
"honda_moto": [
{"model": "Honda CRF1000L / CRF1100L Africa Twin / Adventure Sports / Transalp 750", "years": "2016-2026", "engines": ["755cc Bicilíndrico", "998cc / 1084cc Manual o DCT Doble Embrague"]},
{"model": "Honda CB500F / CB500X / NX500 / CB650R / CBR650R / CB750 Hornet / CB1000R / CBR1000RR-R", "years": "2014-2026", "engines": ["471cc", "649cc 4-Cil (E-Clutch)", "755cc", "999cc 4-Cil"]},
{"model": "Honda NC750X / X-ADV 750 / Rebel 500 / Rebel 1100 / Gold Wing 1800", "years": "2015-2026", "engines": ["471cc", "745cc DCT", "1084cc DCT", "1833cc 6-Cilindros DCT"]}
],
"kawasaki_moto": [
{"model": "Kawasaki Ninja 400 / Ninja 500 / Ninja 650 / ZX-4RR / ZX-6R / ZX-10R / H2", "years": "2013-2026", "engines": ["399cc / 451cc Bicilíndrico", "649cc", "399cc / 636cc / 998cc 4-Cilindros (Supercharged H2)"]},
{"model": "Kawasaki Z400 / Z500 / Z650 / Z900 / Z1000 / Versys 650 / Versys 1000 / KLR 650", "years": "2012-2026", "engines": ["652cc Monocilíndrico", "399cc / 649cc", "948cc / 1043cc 4-Cilindros"]}
],
"suzuki_moto": [
{"model": "Suzuki V-Strom 250 / 650 / 800DE / 1050DE", "years": "2012-2026", "engines": ["248cc", "645cc V-Twin", "776cc Bicilíndrico", "1037cc V-Twin"]},
{"model": "Suzuki GSX-S750 / GSX-8S / GSX-S1000 / GSX-R600 / GSX-R750 / GSX-R1000 / Hayabusa 1300", "years": "2011-2026", "engines": ["599cc / 750cc / 999cc 4-Cil", "776cc", "1340cc 4-Cilindros"]}
],
"ducati": [
{"model": "Ducati Multistrada 950 / V2 / V4 / V4 S / V4 Rally / DesertX", "years": "2015-2026", "engines": ["937cc Testastretta L-Twin", "1158cc V4 Granturismo"]},
{"model": "Ducati Panigale V2 / V4 / Streetfighter V2 / V4 / Monster / Scrambler 800", "years": "2014-2026", "engines": ["803cc Desmodue", "937cc / 955cc Superquadro", "1103cc Desmosedici Stradale V4"]}
],
"triumph": [
{"model": "Triumph Tiger 660 / Tiger 800 / Tiger 900 GT / Rally / Tiger 1200", "years": "2012-2026", "engines": ["660cc Triple", "800cc / 888cc T-Plane Triple", "1160cc / 1215cc Triple Cardán"]},
{"model": "Triumph Trident 660 / Street Triple 765 / Speed Triple 1200 / Bonneville T100 / T120 / Scrambler", "years": "2013-2026", "engines": ["660cc / 765cc / 1160cc Triple", "900cc / 1200cc High Torque Twin"]}
],
"ktm_husqvarna": [
{"model": "KTM 390 / 790 / 890 / 1290 Super Adventure S / R / 1390 Super Duke R", "years": "2015-2026", "engines": ["373cc / 399cc Mono", "799cc / 889cc LC8c", "1301cc / 1350cc LC8 V-Twin"]},
{"model": "Husqvarna Svartpilen / Vitpilen 401 / 701 / Norden 901 / GasGas ES 700", "years": "2018-2026", "engines": ["373cc / 399cc", "692cc LC4", "889cc LC8c"]}
],
"harley_indian": [
{"model": "Harley-Davidson Sportster / Nightster / Pan America 1250 / Softail / Street Glide / Road Glide", "years": "2008-2026", "engines": ["883cc / 1200cc Evolution", "975cc / 1250cc Revolution Max", "103 / 107 / 114 / 117 / 121 ci Twin Cam / Milwaukee-Eight"]},
{"model": "Indian Scout / FTR 1200 / Chief / Chieftain / Challenger / Roadmaster", "years": "2014-2026", "engines": ["1133cc / 1203cc Liquid Cooled", "111 / 116 ci Thunderstroke", "108 ci PowerPlus"]}
]
}
dominio = "raw." + "githubusercontent.com"
BASE_URL = f"https://{dominio}/gedusanb-glitch/pro-obd-packs/main/packs"
catalog_items = []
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
