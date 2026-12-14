#!/usr/bin/env python3
"""Verifica la integridad de datos/iglesias.json.

Comprueba cantidad, campos obligatorios, ids únicos, coordenadas dentro de
Uruguay y que no haya dos iglesias en el mismo punto.

Uso: python -X utf8 scripts/verificar.py
"""

import json
import math
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(BASE, "datos", "iglesias.json")

ESPERADAS = 55
CAMPOS = ("id", "nombre", "region", "departamento", "ciudad", "direccion",
          "lat", "lon", "precision")
REGIONES = {"sede": 2, "montevideo": 10, "canelones": 8, "interior": 35}
# Uruguay continental, con margen
LAT_MIN, LAT_MAX = -35.2, -29.9
LON_MIN, LON_MAX = -58.7, -52.9


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def main():
    with open(RUTA, encoding="utf-8") as f:
        datos = json.load(f)

    errores = []
    ids = set()
    for i, it in enumerate(datos, 1):
        faltan = [c for c in CAMPOS if c not in it or it[c] in ("", None)]
        if faltan:
            errores.append(f"#{i} {it.get('id', '?')}: faltan campos {faltan}")
        if it["id"] in ids:
            errores.append(f"#{i}: id duplicado {it['id']}")
        ids.add(it["id"])
        if not (LAT_MIN <= it["lat"] <= LAT_MAX and LON_MIN <= it["lon"] <= LON_MAX):
            errores.append(f"#{i} {it['id']}: coordenadas fuera de Uruguay ({it['lat']}, {it['lon']})")
        if it["region"] not in REGIONES:
            errores.append(f"#{i} {it['id']}: región desconocida {it['region']}")
        if it["precision"] not in ("exacta", "aproximada"):
            errores.append(f"#{i} {it['id']}: precisión inválida {it['precision']}")

    if len(datos) != ESPERADAS:
        errores.append(f"Se esperaban {ESPERADAS} iglesias y hay {len(datos)}")

    for region, cantidad in REGIONES.items():
        real = sum(1 for it in datos if it["region"] == region)
        if real != cantidad:
            errores.append(f"Región {region}: se esperaban {cantidad} y hay {real}")

    # Distancia mínima entre iglesias distintas (la sede entrada/estacionamiento
    # está a ~100 m y es válida; alertamos solo si están a menos de 40 m).
    for i in range(len(datos)):
        for j in range(i + 1, len(datos)):
            a, b = datos[i], datos[j]
            d = haversine(a["lat"], a["lon"], b["lat"], b["lon"])
            if d < 40:
                errores.append(f"{a['id']} y {b['id']} están a {d:.0f} m: posible duplicado")

    exactas = sum(1 for it in datos if it["precision"] == "exacta")
    print(f"Iglesias: {len(datos)}  |  exactas: {exactas}  |  aproximadas: {len(datos) - exactas}")
    print("Regiones:", ", ".join(f"{k}={sum(1 for it in datos if it['region'] == k)}" for k in REGIONES))

    if errores:
        print(f"\n{len(errores)} problema(s):")
        for e in errores:
            print("  ✗", e)
        return 1
    print("\n✓ Datos válidos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
