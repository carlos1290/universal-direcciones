#!/usr/bin/env python3
"""Inserta el JSON-LD de las 55 iglesias en index.html.

El bloque se reemplaza entre los marcadores INICIO JSONLD / FIN JSONLD, así
que se puede ejecutar cada vez que cambien los datos.

Uso: python -X utf8 scripts/generar_jsonld.py
"""

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(BASE, "datos", "iglesias.json")
HTML = os.path.join(BASE, "index.html")
SITIO = "https://carlos1290.github.io/universal-direcciones/"
INICIO = "<!-- INICIO JSONLD -->"
FIN = "<!-- FIN JSONLD -->"


def main():
    with open(DATOS, encoding="utf-8") as f:
        iglesias = json.load(f)

    grafo = [{
        "@type": "WebPage",
        "name": "Direcciones – Iglesia Universal Uruguay",
        "url": SITIO,
        "inLanguage": "es",
        "description": "Mapa interactivo de las 55 iglesias de la Iglesia Universal en Uruguay.",
    }]

    for ig in iglesias:
        grafo.append({
            "@type": "Church",
            "name": "Iglesia Universal – " + ig["nombre"],
            "url": SITIO + "#" + ig["id"],
            "address": {
                "@type": "PostalAddress",
                "streetAddress": ig["direccion"],
                "addressLocality": ig["ciudad"],
                "addressRegion": ig["departamento"],
                "addressCountry": "UY",
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": ig["lat"],
                "longitude": ig["lon"],
            },
        })

    bloque = {
        "@context": "https://schema.org",
        "@graph": grafo,
    }
    jsonld = json.dumps(bloque, ensure_ascii=False, separators=(",", ":"))
    if "</script" in jsonld.lower():
        print("Error: el JSON contiene </script>")
        return 1

    with open(HTML, encoding="utf-8") as f:
        html = f.read()

    if INICIO not in html or FIN not in html:
        print("Error: no se encontraron los marcadores JSONLD en index.html")
        return 1

    antes, resto = html.split(INICIO, 1)
    _, despues = resto.split(FIN, 1)
    nuevo = (
        antes + INICIO + "\n  "
        + '<script type="application/ld+json">' + jsonld + "</script>\n  "
        + FIN + despues
    )

    with open(HTML, "w", encoding="utf-8") as f:
        f.write(nuevo)

    print(f"JSON-LD insertado: {len(grafo) - 1} iglesias, {len(jsonld)} caracteres")
    return 0


if __name__ == "__main__":
    sys.exit(main())
