# Universal – Direcciones

Mapa interactivo de las **55 iglesias** de la Iglesia Universal en Uruguay, basado en la
página pública [universal.org.uy/direcciones](https://universal.org.uy/direcciones/).
Sitio estático publicado en
<https://carlos1290.github.io/universal-direcciones/>.

## Sobre este proyecto

Es un **ejercicio técnico de réplica** de una página pública real, hecho para
practicar mapas web, consumo de APIs y procesamiento de datos. **No es el
sitio oficial** de la organización ni un trabajo encargado por ella: el diseño
replica el tema del sitio fuente y las imágenes pertenecen a su titular (ver
«Atribuciones y límites»).

Lo que el proyecto agrega sobre la página original es desarrollo propio:

- Búsqueda de la iglesia más cercana a una dirección, con geocodificación
  (Photon, con Nominatim de respaldo) y ordenamiento por distancia.
- Geolocalización del navegador y ruta dibujada sobre el mapa con OSRM.
- Pipeline de datos en Python: geocodificación masiva con caché, verificación
  de coordenadas y generación del JSON-LD `Church` que consume la página.

## Qué incluye

- Mapa Leaflet + OpenStreetMap con las 55 iglesias, agrupadas por región y con popup
  de nombre, dirección, departamento y precisión de la ubicación.
- Buscador por dirección (Photon y, como respaldo, Nominatim) con las **5 iglesias más
  cercanas** ordenadas por distancia.
- Botón **«Usar mi ubicación»** con la Geolocation API del navegador.
- Ruta dibujada sobre el mapa hasta la iglesia elegida (OSRM), con distancia y duración.
- Enlace **«Abrir en Google Maps»** con origen, destino y medio de viaje; también a pie,
  en bici y en transporte público.
- Listado completo plegable con las 55 direcciones y enlaces profundos (`#rivera`,
  `#pando`, etc.).
- Bloque **«Más recientes»** con las últimas 4 notas de la portada (título, foto, fecha y
  clicks), en la columna derecha junto a la foto, como en el sitio original.
- Diseño responsive (mapa arriba y panel tipo hoja inferior en móvil), impresión del
  listado y JSON-LD `Church` para buscadores.

| Sección | Cantidad |
| --- | --- |
| Sede principal / Catedral (entrada y estacionamiento) | 2 |
| Barrios de Montevideo | 10 |
| Canelones | 8 |
| Interior | 35 |

## Estructura

```
universal-direcciones/
├── index.html                  # Página completa (mapa, panel, listado)
├── css/styles.css              # Estilos y responsive
├── js/main.js                  # Mapa, búsqueda, geolocalización y rutas
├── datos/
│   ├── iglesias.js             # window.IGLESIAS — fuente de datos del sitio
│   └── iglesias.json           # Mismo contenido, para scripts y verificación
├── scripts/
│   ├── geocodificar.py         # Genera los datos con Nominatim (caché)
│   ├── verificar.py            # Valida cantidad, campos y coordenadas
│   ├── generar_jsonld.py       # Inserta el JSON-LD en index.html
│   └── probe.py                # Sonda de desarrollo para revisar candidatos
├── vendor/                     # Leaflet 1.9.4 y MarkerCluster 1.5.3 (locales)
├── assets/                     # Logo y favicon
└── README.md
```

El logo y las librerías se guardan localmente. La foto de la fachada se carga desde
`universal.org.uy`, igual que en la página fuente. Los colores, la tipografía (Outfit)
y el degradé azul del encabezado replican el tema SmartMag original.

El bloque «Más recientes» es una copia estática de las 4 notas publicadas al momento
de la réplica (diciembre de 2026); si la portada cambia, hay que actualizar esos enlaces
en `index.html`.

## Datos y geocodificación

`datos/iglesias.json` es la fuente de verdad. Cada iglesia tiene `id`, `nombre`,
`region`, `departamento`, `ciudad`, `direccion`, `lat`, `lon` y `precision`
(`exacta` o `aproximada`).

Para regenerar las coordenadas (requiere conexión y respeta el límite de 1 consulta
por segundo de Nominatim):

```powershell
python -X utf8 scripts/geocodificar.py
python -X utf8 scripts/verificar.py
python -X utf8 scripts/generar_jsonld.py
```

El geocodificador usa una caché local (`scripts/cache_geocoding.json`, fuera del
repositorio) y overrides manuales para direcciones rurales o sin número de puerta en
OpenStreetMap. Resultado actual: **34 exactas y 21 aproximadas**; las aproximadas se
marcan como tales en el mapa y en la ruta.

## Cómo verla

Con un servidor local (recomendado para que funcionen la geolocalización y las rutas):

```powershell
python -m http.server 8000
```

y entrar a <http://localhost:8000>. También se puede abrir `index.html` directamente,
pero el navegador bloquea la geolocalización en `file://`.

## Privacidad y servicios externos

- La dirección que escribe el usuario se envía a **Photon** y, si falla, a **Nominatim**
  para obtener coordenadas. No se guarda en el sitio.
- La ubicación del dispositivo se obtiene con permiso explícito y solo se usa en el
  navegador; si se pide una ruta, las coordenadas de origen y destino se envían a
  **OSRM** para calcularla.
- Google Maps solo se abre al pulsar un enlace, con origen y destino en la URL.
- El sitio no tiene backend, cuentas, cookies ni analítica.

## Atribuciones y límites

- Mapas: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright).
- Rutas: [OSRM](https://project-osrm.org/) (servidor de demostración, perfil de auto).
- Búsqueda: [Photon](https://photon.komoot.io/) y [Nominatim](https://nominatim.org/).
- Librerías: [Leaflet](https://leafletjs.com/) y
  [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster).

Los servidores públicos de geocodificación y ruteo son para uso liviano y pueden
tardar o limitar solicitudes. La ruta dibujada usa el perfil de auto; los enlaces a
Google Maps permiten elegir auto, a pie, bici o transporte.

## Nota

Copia sin fines comerciales, con fines educativos. El contenido y las imágenes
pertenecen a la Iglesia Universal Uruguay.
