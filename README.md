# Universal – Direcciones

Copia estática de la página [universal.org.uy/direcciones](https://universal.org.uy/direcciones/)
de la Iglesia Universal Uruguay, recreada en HTML/CSS/JS sin framework, a partir del
HTML público de WordPress del sitio original (tema SmartMag).

## Contenido

La página reproduce las 4 tablas del original (**55 direcciones** en total):

| Sección | Cantidad |
| --- | --- |
| Sede Principal / Catedral (entrada y estacionamiento) | 2 |
| Barrios de Montevideo | 10 |
| Canelones | 8 |
| Interior (departamento / ciudad) | 35 |

## Mejoras respecto del original

- **Buscador** que filtra por barrio, ciudad o calle, sin distinguir mayúsculas ni acentos
  (buscar `colon` encuentra `COLÓN`).
- Enlace **«Cómo llegar →»** en cada dirección, que abre la ubicación en Google Maps.
- Tablas semánticas (`<thead>`, `scope="col"`, `<caption>`) y diseño responsive.

## Estructura

```
universal-direcciones/
├── index.html      # Página completa (encabezado, tablas y pie)
├── css/
│   └── styles.css  # Estilos: rojo #dd3333, encabezado celeste #d9edf7, fuente Outfit
├── js/
│   └── main.js     # Buscador, enlaces a Maps y año del pie
├── assets/
│   └── logo-universal-header.png
└── README.md
```

El logo se guarda localmente en `assets/` (el sitio original no permite
cargarlo desde `localhost`) y la foto de la fachada se carga desde
`universal.org.uy`, igual que en la página fuente. Los colores, la tipografía
(Outfit) y el degradé azul del encabezado replican el tema SmartMag original.

## Cómo verla

Sin servidor, abriendo el archivo:

```
index.html
```

O con un servidor local (recomendado):

```powershell
python -m http.server 8000
```

y entrar a <http://localhost:8000>.

## Nota

Copia sin fines comerciales, con fines educativos. El contenido y las imágenes
pertenecen a la Iglesia Universal Uruguay.
