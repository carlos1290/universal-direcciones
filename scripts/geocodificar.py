#!/usr/bin/env python3
"""Genera datos/iglesias.js con las 55 iglesias y sus coordenadas.

Geocodifica con Nominatim (OpenStreetMap), valida contra el centroide de cada
ciudad y guarda caché para no repetir consultas. Las direcciones rurales sin
número tienen coordenadas manuales en OVERRIDES.

Uso: python -X utf8 scripts/geocodificar.py
"""

import json
import math
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_PATH = os.path.join(BASE, "scripts", "cache_geocoding.json")
SALIDA_JS = os.path.join(BASE, "datos", "iglesias.js")
SALIDA_JSON = os.path.join(BASE, "datos", "iglesias.json")

UA = "universal-direcciones-uy/1.0 (sitio estatico educativo; GitHub Pages)"
PAUSA = 1.1  # política de uso de Nominatim: máximo 1 consulta por segundo

# ---------------------------------------------------------------------------
# Datos base: 55 registros (2 sede + 10 Montevideo + 8 Canelones + 35 interior)
# lat0/lon0 = centroide aproximado de la ciudad, solo para validar el resultado.
# ---------------------------------------------------------------------------
ENTRADAS = [
    # --- Sede principal ---
    dict(id="catedral-entrada", nombre="Catedral – Entrada principal", region="sede",
         dept="Montevideo", ciudad="Montevideo", direccion="Av. 18 de Julio 2025 entre Pablo de María y Martín C. Martínez",
         query="Avenida 18 de Julio 2025, Montevideo, Uruguay", lat0=-34.9011, lon0=-56.1645, max_km=8),
    dict(id="catedral-estacionamiento", nombre="Catedral – Estacionamiento", region="sede",
         dept="Montevideo", ciudad="Montevideo", direccion="Colonia 2020 esq. Martín C. Martínez",
         query="Colonia 2020, Montevideo, Uruguay", lat0=-34.9011, lon0=-56.1645, max_km=8),

    # --- Barrios de Montevideo ---
    dict(id="union", nombre="Unión", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Av. 8 de Octubre 3865", query="Avenida 8 de Octubre 3865, Montevideo, Uruguay",
         lat0=-34.8760, lon0=-56.1370, max_km=10),
    dict(id="punta-de-rieles", nombre="Punta de Rieles", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Camino Maldonado 6965", query="Camino Maldonado 6965, Montevideo, Uruguay",
         lat0=-34.8380, lon0=-56.1180, max_km=15),
    dict(id="paso-molino", nombre="Paso Molino", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="San Quintín 4290", query="San Quintín 4290, Montevideo, Uruguay",
         lat0=-34.8580, lon0=-56.2060, max_km=10),
    dict(id="colon", nombre="Colón", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Av. Eugenio Garzón 2021 esq. Margarita", query="Avenida Eugenio Garzón 2021, Montevideo, Uruguay",
         lat0=-34.8070, lon0=-56.2170, max_km=12),
    dict(id="sayago", nombre="Sayago", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Camino Ariel 4778", query="Camino Ariel 4778, Montevideo, Uruguay",
         lat0=-34.8330, lon0=-56.2360, max_km=12),
    dict(id="cerro", nombre="Cerro", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Av. Carlos María Ramírez 1575", query="Avenida Carlos María Ramírez 1575, Montevideo, Uruguay",
         lat0=-34.8820, lon0=-56.2560, max_km=12),
    dict(id="paso-de-la-arena", nombre="Paso de la Arena", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Cno. Tomkinson 2381, local 8", query="Camino Tomkinson 2381, Montevideo, Uruguay",
         lat0=-34.8380, lon0=-56.2950, max_km=15),
    dict(id="piedras-blancas", nombre="Piedras Blancas", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Av. Belloni 4562", query="Avenida Belloni 4562, Montevideo, Uruguay",
         lat0=-34.8280, lon0=-56.1660, max_km=12),
    dict(id="punta-de-manga", nombre="Punta de Manga", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Av. Belloni 6285", query="Avenida Belloni 6285, Montevideo, Uruguay",
         lat0=-34.7980, lon0=-56.1490, max_km=15),
    dict(id="cerrito", nombre="Cerrito", region="montevideo", dept="Montevideo", ciudad="Montevideo",
         direccion="Av. General Flores 4140 esq. Serrato", query="Avenida General Flores 4140, Montevideo, Uruguay",
         lat0=-34.8530, lon0=-56.1700, max_km=10),

    # --- Canelones ---
    dict(id="atlantida", nombre="Atlántida", region="canelones", dept="Canelones", ciudad="Atlántida",
         direccion="República de Chile y calle 18", query="República de Chile y calle 18, Atlántida, Canelones, Uruguay",
         lat0=-34.7710, lon0=-55.7580, max_km=12),
    dict(id="canelones", nombre="Canelones", region="canelones", dept="Canelones", ciudad="Canelones",
         direccion="Tomás Berreta esq. Francisco Soca", query="Tomás Berreta y Francisco Soca, Canelones, Uruguay",
         lat0=-34.5230, lon0=-56.2810, max_km=10),
    dict(id="pando", nombre="Pando", region="canelones", dept="Canelones", ciudad="Pando",
         direccion="Wilson Ferreira Aldunate 1123", query="Wilson Ferreira Aldunate 1123, Pando, Canelones, Uruguay",
         lat0=-34.7170, lon0=-55.9580, max_km=10),
    dict(id="lagomar", nombre="Lagomar", region="canelones", dept="Canelones", ciudad="Lagomar",
         direccion="Km 22.100 de la Av. Giannastassio", query="Avenida Giannattasio km 22, Lagomar, Canelones, Uruguay",
         lat0=-34.8320, lon0=-55.9800, max_km=12),
    dict(id="san-ramon", nombre="San Ramón", region="canelones", dept="Canelones", ciudad="San Ramón",
         direccion="José Pedro Varela 1468", query="José Pedro Varela 1468, San Ramón, Canelones, Uruguay",
         lat0=-34.2910, lon0=-55.9560, max_km=10),
    dict(id="toledo", nombre="Toledo", region="canelones", dept="Canelones", ciudad="Toledo",
         direccion="Ruta 6 km 23.200", query="Ruta 6 km 23, Toledo, Canelones, Uruguay",
         lat0=-34.7340, lon0=-56.0920, max_km=12),
    dict(id="paso-carrasco", nombre="Paso Carrasco", region="canelones", dept="Canelones", ciudad="Paso Carrasco",
         direccion="Wilson Ferreira Aldunate 12", query="Wilson Ferreira Aldunate 12, Paso Carrasco, Canelones, Uruguay",
         lat0=-34.8330, lon0=-56.0520, max_km=10),
    dict(id="las-piedras", nombre="Las Piedras", region="canelones", dept="Canelones", ciudad="Las Piedras",
         direccion="Leandro Gómez 581 esq. Av. Artigas", query="Leandro Gómez 581, Las Piedras, Canelones, Uruguay",
         lat0=-34.7300, lon0=-56.2200, max_km=10),

    # --- Interior ---
    dict(id="artigas", nombre="Artigas", region="interior", dept="Artigas", ciudad="Artigas",
         direccion="Av. Coronel Carlos Lecueder 533", query="Avenida Coronel Carlos Lecueder 533, Artigas, Uruguay",
         lat0=-30.4020, lon0=-56.4680, max_km=12),
    dict(id="ansina", nombre="Ansina", region="interior", dept="Tacuarembó", ciudad="Ansina",
         direccion="Ruta 26 y Bvar. Artigas", query="Ruta 26 y Bvar. Artigas, Ansina, Tacuarembó, Uruguay",
         lat0=-31.8700, lon0=-55.4700, max_km=15),
    dict(id="bella-union", nombre="Bella Unión", region="interior", dept="Artigas", ciudad="Bella Unión",
         direccion="Gral. Fructuoso Rivera 1723 esq. San José", query="General Fructuoso Rivera 1723, Bella Unión, Uruguay",
         lat0=-30.2600, lon0=-57.5990, max_km=12),
    dict(id="chuy", nombre="Chuy", region="interior", dept="Rocha", ciudad="Chuy",
         direccion="Arroyo San Miguel 176", query="Arroyo San Miguel 176, Chuy, Rocha, Uruguay",
         lat0=-33.6980, lon0=-53.4600, max_km=12),
    dict(id="carmelo", nombre="Carmelo", region="interior", dept="Colonia", ciudad="Carmelo",
         direccion="19 de Abril 632", query="19 de Abril 632, Carmelo, Colonia, Uruguay",
         lat0=-33.9890, lon0=-58.2860, max_km=10),
    dict(id="colonia", nombre="Colonia", region="interior", dept="Colonia", ciudad="Colonia del Sacramento",
         direccion="Intendente Suárez 184 entre 18 de Julio y Gral. Flores",
         query="Intendente Suárez 184, Colonia del Sacramento, Uruguay",
         lat0=-34.4710, lon0=-57.8440, max_km=10),
    dict(id="dolores", nombre="Dolores", region="interior", dept="Soriano", ciudad="Dolores",
         direccion="Dr. Adalberto Schuster 1275 esq. 18 de Julio", query="Adalberto Schuster 1275, Dolores, Soriano, Uruguay",
         lat0=-33.5300, lon0=-58.2170, max_km=10),
    dict(id="durazno", nombre="Durazno", region="interior", dept="Durazno", ciudad="Durazno",
         direccion="Av. 19 de Abril 928", query="Avenida 19 de Abril 928, Durazno, Uruguay",
         lat0=-33.3800, lon0=-56.5230, max_km=10),
    dict(id="florida", nombre="Florida", region="interior", dept="Florida", ciudad="Florida",
         direccion="Independencia 752 esq. Juan I. Cardoso", query="Independencia 752, Florida, Uruguay",
         lat0=-34.1000, lon0=-56.2140, max_km=10),
    dict(id="fray-bentos", nombre="Fray Bentos", region="interior", dept="Río Negro", ciudad="Fray Bentos",
         direccion="18 de Julio 2011 esq. Wilson Ferreira", query="18 de Julio 2011, Fray Bentos, Uruguay",
         lat0=-33.1330, lon0=-58.3030, max_km=10),
    dict(id="juan-lacaze", nombre="Juan Lacaze", region="interior", dept="Colonia", ciudad="Juan Lacaze",
         direccion="Av. Artigas 465", query="Avenida Artigas 465, Juan Lacaze, Colonia, Uruguay",
         lat0=-34.4310, lon0=-57.4480, max_km=10),
    dict(id="lascano", nombre="Lascano", region="interior", dept="Rocha", ciudad="Lascano",
         direccion="Calle Rocha 1169", query="Calle Rocha 1169, Lascano, Rocha, Uruguay",
         lat0=-33.6700, lon0=-54.2080, max_km=10),
    dict(id="maldonado", nombre="Maldonado", region="interior", dept="Maldonado", ciudad="Maldonado",
         direccion="Sarandí 1037 esq. Román Bergalli", query="Sarandí 1037, Maldonado, Uruguay",
         lat0=-34.9040, lon0=-54.9580, max_km=10),
    dict(id="melo", nombre="Melo", region="interior", dept="Cerro Largo", ciudad="Melo",
         direccion="Dr. Luis Alberto de Herrera 560 esq. Ansina", query="Luis Alberto de Herrera 560, Melo, Uruguay",
         lat0=-32.3700, lon0=-54.1680, max_km=10),
    dict(id="mercedes", nombre="Mercedes", region="interior", dept="Soriano", ciudad="Mercedes",
         direccion="Calle Colón 619", query="Colón 619, Mercedes, Soriano, Uruguay",
         lat0=-33.2520, lon0=-58.0300, max_km=10),
    dict(id="minas", nombre="Minas", region="interior", dept="Lavalleja", ciudad="Minas",
         direccion="25 de Mayo 579 entre 18 de Julio y Washington Beltrán",
         query="25 de Mayo 579, Minas, Lavalleja, Uruguay",
         lat0=-34.3720, lon0=-55.2350, max_km=10),
    dict(id="minas-de-corrales", nombre="Minas de Corrales", region="interior", dept="Rivera", ciudad="Minas de Corrales",
         direccion="Av. Dr. Davison (al lado del BROU)", query="Doctor Davison, Minas de Corrales, Rivera, Uruguay",
         lat0=-31.5800, lon0=-55.4700, max_km=12),
    dict(id="paso-de-los-toros", nombre="Paso de los Toros", region="interior", dept="Tacuarembó", ciudad="Paso de los Toros",
         direccion="Ángela B. de López 434", query="Ángela B. de López 434, Paso de los Toros, Uruguay",
         lat0=-32.8160, lon0=-56.5100, max_km=10),
    dict(id="paysandu", nombre="Paysandú", region="interior", dept="Paysandú", ciudad="Paysandú",
         direccion="Sarandí 1116 bis esquina 19 de Abril", query="Sarandí 1116, Paysandú, Uruguay",
         lat0=-32.3190, lon0=-58.0750, max_km=10),
    dict(id="piriapolis", nombre="Piriápolis", region="interior", dept="Maldonado", ciudad="Piriápolis",
         direccion="Av. Francisco Piria 920 esq. Tucumán", query="Avenida Francisco Piria 920, Piriápolis, Uruguay",
         lat0=-34.8680, lon0=-55.2840, max_km=10),
    dict(id="playa-pascual", nombre="Playa Pascual", region="interior", dept="San José", ciudad="Playa Pascual",
         direccion="Zorrilla de San Martín esq. Av. Río de la Plata (Parada 7)",
         query="Zorrilla de San Martín y Avenida Río de la Plata, Playa Pascual, Uruguay",
         lat0=-34.7540, lon0=-56.4580, max_km=12),
    dict(id="rio-branco", nombre="Río Branco", region="interior", dept="Cerro Largo", ciudad="Río Branco",
         direccion="Virrey Arredondo 1198", query="Virrey Arredondo 1198, Río Branco, Uruguay",
         lat0=-32.5980, lon0=-53.3890, max_km=10),
    dict(id="rivera", nombre="Rivera", region="interior", dept="Rivera", ciudad="Rivera",
         direccion="Av. Sarandí 982 esq. Presidente Viera", query="Avenida Sarandí 982, Rivera, Uruguay",
         lat0=-30.9040, lon0=-55.5510, max_km=10),
    dict(id="rocha", nombre="Rocha", region="interior", dept="Rocha", ciudad="Rocha",
         direccion="25 de Agosto 128 frente a Callejuela José Ribot", query="25 de Agosto 128, Rocha, Uruguay",
         lat0=-34.4830, lon0=-54.3330, max_km=10),
    dict(id="salto", nombre="Salto", region="interior", dept="Salto", ciudad="Salto",
         direccion="Uruguay 1529", query="Uruguay 1529, Salto, Uruguay",
         lat0=-31.3830, lon0=-57.9600, max_km=10),
    dict(id="san-carlos", nombre="San Carlos", region="interior", dept="Maldonado", ciudad="San Carlos",
         direccion="Treinta y Tres 1036 entre Ituzaingó y Alvariza", query="Treinta y Tres 1036, San Carlos, Maldonado, Uruguay",
         lat0=-34.7910, lon0=-54.9190, max_km=10),
    dict(id="san-gregorio", nombre="San Gregorio", region="interior", dept="Tacuarembó", ciudad="San Gregorio",
         direccion="Calle Artigas 222 esq. Guerra", query="Calle Artigas 222, San Gregorio, Tacuarembó, Uruguay",
         lat0=-31.4500, lon0=-55.8500, max_km=60),
    dict(id="sarandi-del-yi", nombre="Sarandí del Yí", region="interior", dept="Durazno", ciudad="Sarandí del Yí",
         direccion="Dr. Petrini esq. Sosa Bernadet", query="Doctor Petrini y Sosa Bernadet, Sarandí del Yí, Uruguay",
         lat0=-33.3400, lon0=-55.6300, max_km=12),
    dict(id="san-jose", nombre="San José", region="interior", dept="San José", ciudad="San José de Mayo",
         direccion="25 de Mayo 614", query="25 de Mayo 614, San José de Mayo, Uruguay",
         lat0=-34.3370, lon0=-56.7130, max_km=10),
    dict(id="tacuarembo", nombre="Tacuarembó", region="interior", dept="Tacuarembó", ciudad="Tacuarembó",
         direccion="Luis Batlle Berres 256 esq. Gral. Flores", query="Luis Batlle Berres 256, Tacuarembó, Uruguay",
         lat0=-31.7160, lon0=-55.9810, max_km=10),
    dict(id="tranqueras", nombre="Tranqueras", region="interior", dept="Rivera", ciudad="Tranqueras",
         direccion="Dr. Dellepiane S/N esq. Brasil y Gral. Rivera", query="Doctor Dellepiane, Tranqueras, Rivera, Uruguay",
         lat0=-31.2000, lon0=-55.7500, max_km=15),
    dict(id="trinidad", nombre="Trinidad", region="interior", dept="Flores", ciudad="Trinidad",
         direccion="Gral. Fructuoso Rivera 605 bis", query="General Fructuoso Rivera 605, Trinidad, Flores, Uruguay",
         lat0=-33.5180, lon0=-56.8990, max_km=10),
    dict(id="treinta-y-tres", nombre="Treinta y Tres", region="interior", dept="Treinta y Tres", ciudad="Treinta y Tres",
         direccion="Pantaleón Artigas 1125", query="Pantaleón Artigas 1125, Treinta y Tres, Uruguay",
         lat0=-33.2330, lon0=-54.3830, max_km=10),
    dict(id="vichadero", nombre="Vichadero", region="interior", dept="Rivera", ciudad="Vichadero",
         direccion="Uruguay 172", query="Uruguay 172, Vichadero, Rivera, Uruguay",
         lat0=-31.7780, lon0=-54.6920, max_km=12),
    dict(id="young", nombre="Young", region="interior", dept="Río Negro", ciudad="Young",
         direccion="18 de Julio 1932", query="18 de Julio 1932, Young, Uruguay",
         lat0=-32.6990, lon0=-57.6240, max_km=10),
]

# Coordenadas revisadas a mano (direcciones sin número de puerta en OSM,
# tramos de ruta o localidades sin calle geocodificable).
# id -> (lat, lon, precision, motivo)
OVERRIDES = {
    "piedras-blancas": (-34.820032, -56.139602, "exacta", "casa 4562 de Av. Belloni (OSM)"),
    "punta-de-manga": (-34.783545, -56.135985, "exacta", "casa 6285 de Av. Belloni (OSM)"),
    "punta-de-rieles": (-34.837802, -56.117922, "aproximada", "tramo de Camino Maldonado 6965 (OSM)"),
    "atlantida": (-34.776144, -55.759876, "exacta", "casa 18 de República de Chile (OSM)"),
    "canelones": (-34.524240, -56.281750, "aproximada", "centro de Canelones"),
    "ansina": (-31.874765, -55.473035, "aproximada", "Ruta 26 en Ansina (OSM)"),
    "bella-union": (-30.259258, -57.599620, "aproximada", "Gral. Rivera 1723, sin número en OSM"),
    "durazno": (-33.376030, -56.525007, "exacta", "casa 928 de 19 de Abril (OSM)"),
    "florida": (-34.101360, -56.214750, "aproximada", "centro de Florida"),
    "lascano": (-33.673347, -54.207947, "exacta", "casa 1169 de Calle Rocha (OSM)"),
    "mercedes": (-33.254178, -58.029375, "aproximada", "Colón 619, sin número en OSM"),
    "minas-de-corrales": (-31.569160, -55.473020, "aproximada", "centro de Minas de Corrales"),
    "piriapolis": (-34.873095, -55.276674, "aproximada", "Av. Francisco Piria, sin número en OSM"),
    "playa-pascual": (-34.748326, -56.451966, "aproximada", "Zorrilla de San Martín, Parada 7"),
    "rivera": (-30.901589, -55.541083, "aproximada", "Av. Sarandí, sin número en OSM"),
    "rocha": (-34.479383, -54.335588, "aproximada", "25 de Agosto, sin número en OSM"),
    "san-gregorio": (-32.616700, -55.916700, "aproximada", "centro de San Gregorio de Polanco"),
    "sarandi-del-yi": (-33.340493, -55.623789, "aproximada", "Av. Doctor Petrini, sin número en OSM"),
    "tacuarembo": (-31.709151, -55.979093, "aproximada", "Luis Batlle Berres, sin número en OSM"),
    "tranqueras": (-31.190836, -55.768015, "aproximada", "Gral. Fructuoso Rivera, Tranqueras"),
    "trinidad": (-33.523507, -56.900948, "aproximada", "Gral. Fructuoso Rivera, sin número en OSM"),
    "vichadero": (-31.775821, -54.689378, "aproximada", "Calle Uruguay, sin número en OSM"),
    "dolores": (-33.531325, -58.216234, "aproximada", "Schuster 1275, sin número en OSM"),
    "lagomar": (-34.836790, -55.985670, "aproximada", "Av. Giannattasio km 22,100, aproximado"),
    "toledo": (-34.734090, -56.091470, "aproximada", "Ruta 6 km 23,200, aproximado"),
}


def normalizar(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower())
        if unicodedata.category(c) != "Mn"
    )


def haversine(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def cargar_cache() -> dict:
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def guardar_cache(cache: dict) -> None:
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=1)


def nominatim(query: str, cache: dict) -> list:
    if query in cache:
        return cache[query]
    url = ("https://nominatim.openstreetmap.org/search?format=jsonv2"
           "&countrycodes=uy&limit=6&accept-language=es&q=" + urllib.parse.quote(query))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = json.load(r)
    except Exception as exc:  # noqa: BLE001
        print(f"  ! error de red: {exc}")
        data = []
    cache[query] = data
    guardar_cache(cache)
    time.sleep(PAUSA)
    return data


def numero_de_puerta(direccion: str):
    """Extrae el número de puerta de la dirección (ignora '18 de Julio', 'km 22')."""
    limpio = re.sub(r"\bkm\s*[\d.,]+", " ", direccion, flags=re.I)
    limpio = re.sub(r"\b(18|19|25)\s+de\s+(julio|abril|mayo|agosto)\b", " ", limpio, flags=re.I)
    numeros = re.findall(r"\b(\d{2,4})\b", limpio)
    return numeros[-1] if numeros else None


def elegir(resultados: list, entrada: dict) -> tuple:
    """Elige el candidato más plausible: prioriza el número de puerta, el tipo
    de vía y la cercanía al centro de la ciudad."""
    numero = numero_de_puerta(entrada["direccion"])
    ciudad = normalizar(entrada["ciudad"].split(",")[0])
    mejor = None
    for r in resultados:
        try:
            lat, lon = float(r["lat"]), float(r["lon"])
        except (KeyError, TypeError, ValueError):
            continue
        km = haversine(entrada["lat0"], entrada["lon0"], lat, lon)
        if km > entrada["max_km"]:
            continue
        display = normalizar(r.get("display_name", ""))
        puntos = 0.0
        if numero and re.search(r"\b" + numero + r"\b", display):
            puntos += 10
        if ciudad and ciudad in display:
            puntos += 3
        if r.get("type") in ("house", "place_of_worship", "building"):
            puntos += 4
        elif r.get("type") in ("residential", "primary", "secondary", "tertiary"):
            puntos += 1
        puntos -= km / max(entrada["max_km"], 1)
        if mejor is None or puntos > mejor[0]:
            mejor = (puntos, lat, lon, r.get("display_name", ""), km,
                     bool(numero and re.search(r"\b" + numero + r"\b", display)))
    if mejor is None:
        return None
    _, lat, lon, display, km, tiene_numero = mejor
    return lat, lon, display, km, tiene_numero


def main() -> int:
    cache = cargar_cache()
    salida = []
    fallos = []

    for i, e in enumerate(ENTRADAS, 1):
        print(f"[{i:02d}/{len(ENTRADAS)}] {e['nombre']}")
        if e["id"] in OVERRIDES:
            lat, lon, precision, motivo = OVERRIDES[e["id"]]
            print(f"  = override ({precision}): {motivo}")
        else:
            elegido = elegir(nominatim(e["query"], cache), e)
            if elegido:
                lat, lon, display, km, tiene_numero = elegido
                precision = "exacta" if tiene_numero else "aproximada"
                print(f"  ✓ {lat:.5f},{lon:.5f} a {km:.1f} km del centro"
                      f" ({'con número' if tiene_numero else 'sin número'})\n    {display[:95]}")
            else:
                # Reintento con la ciudad sola (marcador aproximado en el centro)
                elegido = elegir(nominatim(f"{e['ciudad']}, Uruguay", cache), e)
                if not elegido:
                    fallos.append(e["id"])
                    print("  ✗ SIN RESULTADO")
                    continue
                lat, lon, display, km, _ = elegido
                precision = "aproximada"
                print(f"  ~ centro de {e['ciudad']} (aproximada): {lat:.5f},{lon:.5f}")

        item = {
            "id": e["id"],
            "nombre": e["nombre"],
            "region": e["region"],
            "departamento": e["dept"],
            "ciudad": e["ciudad"],
            "direccion": e["direccion"],
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "precision": precision,
        }
        salida.append(item)

    os.makedirs(os.path.dirname(SALIDA_JS), exist_ok=True)
    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)
    with open(SALIDA_JS, "w", encoding="utf-8") as f:
        f.write("// Generado por scripts/geocodificar.py — no editar a mano.\n")
        f.write("window.IGLESIAS = ")
        json.dump(salida, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    print(f"\n{len(salida)} de {len(ENTRADAS)} iglesias geocodificadas")
    if fallos:
        print("Faltaron:", ", ".join(fallos))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
