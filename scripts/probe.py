#!/usr/bin/env python3
"""Sonda de geocodificación: muestra todos los candidatos de Nominatim para
elegir coordenadas a mano. Herramienta de desarrollo, no se usa en el sitio."""

import json
import math
import time
import unicodedata
import urllib.parse
import urllib.request

UA = "universal-direcciones-uy/1.0 (sitio estatico educativo)"

CONSULTAS = [
    ("piedras-blancas", "Avenida José Belloni 4562, Montevideo, Uruguay", -34.828, -56.166),
    ("punta-de-manga", "Avenida José Belloni 6285, Montevideo, Uruguay", -34.798, -56.149),
    ("punta-de-rieles", "Camino Maldonado 6965, Montevideo, Uruguay", -34.838, -56.118),
    ("atlantida", "República de Chile 18, Atlántida, Canelones, Uruguay", -34.771, -55.758),
    ("canelones", "Tomás Berreta, Canelones, Uruguay", -34.523, -56.281),
    ("ansina", "Bvar. Artigas, Ansina, Tacuarembó, Uruguay", -31.870, -55.470),
    ("bella-union", "Rivera 1723, Bella Unión, Artigas, Uruguay", -30.260, -57.599),
    ("durazno", "19 de Abril 928, Durazno, Uruguay", -33.380, -56.523),
    ("florida", "Independencia 752, Florida, Uruguay", -34.100, -56.214),
    ("lascano", "Rocha 1169, Lascano, Rocha, Uruguay", -33.670, -54.208),
    ("mercedes", "Colón 619, Mercedes, Soriano, Uruguay", -33.252, -58.030),
    ("piriapolis", "Francisco Piria 920, Piriápolis, Maldonado, Uruguay", -34.868, -55.284),
    ("rivera", "Sarandí 982, Rivera, Uruguay", -30.904, -55.551),
    ("rocha", "25 de Agosto 128, Rocha, Uruguay", -34.483, -54.333),
    ("trinidad", "Fructuoso Rivera 605, Trinidad, Flores, Uruguay", -33.518, -56.899),
    ("tacuarembo", "Luis Batlle Berres 256, Tacuarembó, Uruguay", -31.716, -55.981),
    ("vichadero", "Uruguay 172, Vichadero, Rivera, Uruguay", -31.778, -54.692),
    ("dolores", "Adalberto Schuster 1275, Dolores, Soriano, Uruguay", -33.530, -58.217),
    ("san-gregorio", "San Gregorio, Tacuarembó, Uruguay", -31.450, -55.850),
    ("playa-pascual", "Zorrilla de San Martín, Playa Pascual, San José, Uruguay", -34.754, -56.458),
    ("sarandi-del-yi", "Petrini, Sarandí del Yí, Durazno, Uruguay", -33.340, -55.630),
    ("minas-de-corrales", "Davison, Minas de Corrales, Rivera, Uruguay", -31.580, -55.470),
    ("tranqueras", "Brasil, Tranqueras, Rivera, Uruguay", -31.200, -55.750),
]


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if unicodedata.category(c) != "Mn")


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def buscar(query):
    url = ("https://nominatim.openstreetmap.org/search?format=jsonv2"
           "&countrycodes=uy&limit=8&accept-language=es&q=" + urllib.parse.quote(query))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.load(r)
    except Exception as exc:  # noqa: BLE001
        print("  !", exc)
        return []


for nombre, query, lat0, lon0 in CONSULTAS:
    print(f"\n=== {nombre}: {query}")
    for r in buscar(query):
        try:
            lat, lon = float(r["lat"]), float(r["lon"])
        except (KeyError, TypeError, ValueError):
            continue
        km = haversine(lat0, lon0, lat, lon)
        if km > 80:
            continue
        print(f"  {lat:.6f},{lon:.6f}  {km:5.1f} km  [{r.get('type')}] {r.get('display_name','')[:110]}")
    time.sleep(1.1)
