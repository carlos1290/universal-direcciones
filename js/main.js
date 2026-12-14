// Copia de universal.org.uy/direcciones/ — mapa interactivo de iglesias.
// Datos: datos/iglesias.js (generado por scripts/geocodificar.py)
// Mapas: Leaflet + OpenStreetMap · Rutas: OSRM · Geocodificación: Photon/Nominatim

(function () {
  "use strict";

  var IGLESIAS = window.IGLESIAS || [];
  var REGIONES = {
    sede: { nombre: "Sede principal", color: "#111111" },
    montevideo: { nombre: "Montevideo", color: "#dd3333" },
    canelones: { nombre: "Canelones", color: "#e67e22" },
    interior: { nombre: "Interior", color: "#203560" }
  };

  var estadoEl = document.getElementById("estado");
  var resultadosEl = document.getElementById("resultados");
  var resultadosHead = document.getElementById("resultados-head");
  var rutaInfoEl = document.getElementById("ruta-info");
  var form = document.getElementById("form-busqueda");
  var input = document.getElementById("dir-input");
  var btnGeo = document.getElementById("btn-geo");
  var btnLimpiar = document.getElementById("btn-limpiar");

  var anio = document.getElementById("anio");
  if (anio) anio.textContent = new Date().getFullYear();

  if (!window.L || !IGLESIAS.length) {
    if (estadoEl) estadoEl.textContent = "No se pudo cargar el mapa. Recargá la página.";
    return;
  }

  // ---------------------------------------------------------------------
  // Utilidades
  // ---------------------------------------------------------------------
  function esc(texto) {
    return String(texto == null ? "" : texto).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function haversine(lat1, lon1, lat2, lon2) {
    var R = 6371;
    var p1 = lat1 * Math.PI / 180;
    var p2 = lat2 * Math.PI / 180;
    var dp = (lat2 - lat1) * Math.PI / 180;
    var dl = (lon2 - lon1) * Math.PI / 180;
    var a = Math.sin(dp / 2) * Math.sin(dp / 2) +
            Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) * Math.sin(dl / 2);
    return 2 * R * Math.asin(Math.sqrt(a));
  }

  function distanciaA(ig) {
    if (!usuario) return null;
    return haversine(usuario.lat, usuario.lon, ig.lat, ig.lon);
  }

  function formatearDistancia(km) {
    if (km == null) return "";
    if (km < 1) return Math.max(10, Math.round(km * 1000 / 10) * 10) + " m";
    return km.toLocaleString("es-UY", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + " km";
  }

  function formatearDuracion(segundos) {
    var min = Math.max(1, Math.round(segundos / 60));
    if (min < 60) return min + " min";
    var h = Math.floor(min / 60);
    var m = min % 60;
    return h + " h" + (m ? " " + m + " min" : "");
  }

  function estado(mensaje) {
    if (estadoEl) estadoEl.textContent = mensaje;
  }

  function enUruguay(lat, lon) {
    return lat >= -35.2 && lat <= -29.9 && lon >= -58.7 && lon <= -52.9;
  }

  function mapsUrl(ig, modo) {
    var params = new URLSearchParams();
    params.set("api", "1");
    params.set("destination", ig.lat + "," + ig.lon);
    params.set("travelmode", modo || "driving");
    if (usuario) params.set("origin", usuario.lat + "," + usuario.lon);
    return "https://www.google.com/maps/dir/?" + params.toString();
  }

  // ---------------------------------------------------------------------
  // Mapa
  // ---------------------------------------------------------------------
  var map = L.map("mapa", {
    scrollWheelZoom: true,
    worldCopyJump: true
  }).setView([-32.8, -56.0], 7);

  // Panel propio para que la ubicación del usuario quede siempre por encima
  // de los clusters de iglesias, pero por debajo de los popups.
  map.createPane("usuario");
  map.getPane("usuario").style.zIndex = 650;

  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
  }).addTo(map);

  var cluster = L.markerClusterGroup({
    maxClusterRadius: 46,
    showCoverageOnHover: false,
    spiderfyOnMaxZoom: true,
    disableClusteringAtZoom: 15,
    iconCreateFunction: function (c) {
      return L.divIcon({
        html: '<div class="cluster">' + c.getChildCount() + "</div>",
        className: "cluster-wrap",
        iconSize: [40, 40]
      });
    }
  });

  var marcadores = {};
  var porId = {};

  function popupHtml(ig) {
    var region = REGIONES[ig.region] ? REGIONES[ig.region].nombre : ig.departamento;
    return '<div class="popup">' +
      '<p class="popup-region">' + esc(region) + " · " + esc(ig.departamento) + "</p>" +
      "<h3>" + esc(ig.nombre) + "</h3>" +
      '<p class="popup-dir">' + esc(ig.direccion) + "</p>" +
      (ig.precision === "aproximada" ? '<p class="popup-nota">Ubicación aproximada</p>' : "") +
      '<div class="popup-acciones">' +
        '<button type="button" class="btn-primario btn-chico" data-ruta="' + esc(ig.id) + '">Trazar ruta</button>' +
        '<a class="btn-secundario btn-chico" href="' + esc(mapsUrl(ig)) + '" target="_blank" rel="noopener">Google Maps</a>' +
      "</div>" +
    "</div>";
  }

  IGLESIAS.forEach(function (ig) {
    porId[ig.id] = ig;
    var region = REGIONES[ig.region] || REGIONES.interior;
    var icono = L.divIcon({
      className: "marcador-iglesia",
      html: '<span style="--pin:' + region.color + '"></span>',
      iconSize: [22, 22],
      iconAnchor: [11, 22],
      popupAnchor: [0, -20]
    });
    var marcador = L.marker([ig.lat, ig.lon], {
      icon: icono,
      title: ig.nombre,
      alt: ig.nombre + " – " + ig.direccion,
      keyboard: true,
      riseOnHover: true
    });
    marcador.bindPopup(popupHtml(ig), { maxWidth: 310, minWidth: 230 });
    marcadores[ig.id] = marcador;
    cluster.addLayer(marcador);
  });

  map.addLayer(cluster);
  map.fitBounds(cluster.getBounds(), { padding: [30, 30] });

  // ---------------------------------------------------------------------
  // Estado del usuario y de la ruta
  // ---------------------------------------------------------------------
  var usuario = null;
  var marcadorUsuario = null;
  var capaRuta = null;
  var iglesiaRuta = null;

  function limpiarRuta() {
    if (capaRuta) {
      map.removeLayer(capaRuta);
      capaRuta = null;
    }
    iglesiaRuta = null;
    if (rutaInfoEl) {
      rutaInfoEl.hidden = true;
      rutaInfoEl.innerHTML = "";
    }
  }

  function quitarUsuario() {
    if (marcadorUsuario) {
      map.removeLayer(marcadorUsuario);
      marcadorUsuario = null;
    }
    usuario = null;
    if (resultadosEl) resultadosEl.innerHTML = "";
    if (resultadosHead) resultadosHead.hidden = true;
    limpiarRuta();
  }

  function setUsuario(lat, lon, etiqueta, precision) {
    usuario = { lat: lat, lon: lon, etiqueta: etiqueta || "Tu ubicación" };
    if (marcadorUsuario) map.removeLayer(marcadorUsuario);

    var punto = L.marker([lat, lon], {
      icon: L.divIcon({
        className: "marcador-usuario",
        html: "<span></span>",
        iconSize: [20, 20],
        iconAnchor: [10, 10]
      }),
      interactive: false,
      keyboard: false,
      pane: "usuario",
      zIndexOffset: 1000
    });

    var radio = L.circle([lat, lon], {
      radius: Math.min(Math.max(precision || 120, 60), 400),
      color: "#126cdf",
      weight: 1,
      fillColor: "#126cdf",
      fillOpacity: 0.1,
      interactive: false
    });

    marcadorUsuario = L.layerGroup([radio, punto]).addTo(map);
    limpiarRuta();
    renderResultados();
  }

  // ---------------------------------------------------------------------
  // Resultados por cercanía
  // ---------------------------------------------------------------------
  function renderResultados() {
    if (!resultadosEl) return;
    resultadosEl.innerHTML = "";
    if (resultadosHead) resultadosHead.hidden = !usuario;
    if (!usuario) return;

    var orden = IGLESIAS.map(function (ig) {
      return { ig: ig, km: distanciaA(ig) };
    }).sort(function (a, b) { return a.km - b.km; }).slice(0, 5);

    orden.forEach(function (item, indice) {
      var ig = item.ig;
      var li = document.createElement("li");
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "resultado-btn";
      btn.setAttribute("data-ruta", ig.id);
      btn.innerHTML =
        '<span class="resultado-nombre">' + esc(ig.nombre) +
          (indice === 0 ? ' <span class="badge-cercana">Más cercana</span>' : "") +
        "</span>" +
        '<span class="resultado-dept">' + esc(ig.departamento) + "</span>" +
        '<span class="resultado-dist">' + formatearDistancia(item.km) + "</span>";
      li.appendChild(btn);
      resultadosEl.appendChild(li);
    });

    estado("Más cercana: " + orden[0].ig.nombre + " (" + formatearDistancia(orden[0].km) + "). Elegí una para ver la ruta.");
  }

  // ---------------------------------------------------------------------
  // Ruta con OSRM + exportación a Google Maps
  // ---------------------------------------------------------------------
  function mostrarInfoRuta(ig, metros, segundos) {
    if (!rutaInfoEl) return;
    var resumen = "";
    if (typeof metros === "number" && metros >= 0) {
      if (metros < 20) {
        resumen = '<p class="ruta-resumen"><strong>Ya estás ahí</strong> · a menos de 20 m</p>';
      } else {
        resumen = '<p class="ruta-resumen"><strong>' + formatearDistancia(metros / 1000) + "</strong> · " +
          formatearDuracion(segundos) + " en auto</p>";
      }
    }
    var mapaHtml =
      '<h2>Ruta hasta ' + esc(ig.nombre) + "</h2>" +
      resumen +
      (ig.precision === "aproximada"
        ? '<p class="popup-nota">La ubicación de esta iglesia es aproximada.</p>'
        : "") +
      '<div class="ruta-acciones">' +
        '<a class="btn-primario btn-chico" href="' + esc(mapsUrl(ig)) + '" target="_blank" rel="noopener">Abrir en Google Maps</a>' +
        '<button type="button" class="btn-secundario btn-chico" id="btn-quitar-ruta">Quitar ruta</button>' +
      "</div>" +
      '<p class="ruta-modos">También podés abrirla ' +
        '<a href="' + esc(mapsUrl(ig, "walking")) + '" target="_blank" rel="noopener">a pie</a> · ' +
        '<a href="' + esc(mapsUrl(ig, "bicycling")) + '" target="_blank" rel="noopener">en bici</a> · ' +
        '<a href="' + esc(mapsUrl(ig, "transit")) + '" target="_blank" rel="noopener">en transporte</a>' +
      "</p>";
    rutaInfoEl.innerHTML = mapaHtml;
    rutaInfoEl.hidden = false;
    if (typeof rutaInfoEl.scrollIntoView === "function") {
      rutaInfoEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function trazarRuta(ig) {
    if (!usuario) {
      estado("Primero escribí tu dirección o usá «Usar mi ubicación».");
      enfocar(ig);
      if (input) {
        input.focus();
        input.select();
      }
      return;
    }

    estado("Calculando la ruta hasta " + ig.nombre + "…");
    var url = "https://router.project-osrm.org/route/v1/driving/" +
      usuario.lon + "," + usuario.lat + ";" + ig.lon + "," + ig.lat +
      "?overview=full&geometries=geojson";

    var controlador = typeof AbortController !== "undefined" ? new AbortController() : null;
    var temporizador = setTimeout(function () {
      if (controlador) controlador.abort();
    }, 25000);

    fetch(url, controlador ? { signal: controlador.signal } : undefined)
      .then(function (r) { return r.json(); })
      .then(function (data) {
        clearTimeout(temporizador);
        if (!data.routes || !data.routes.length) throw new Error("Sin ruta");
        var ruta = data.routes[0];
        limpiarRuta();
        capaRuta = L.geoJSON(ruta.geometry, {
          style: { color: "#dd3333", weight: 5, opacity: 0.85 }
        }).addTo(map);
        map.fitBounds(capaRuta.getBounds(), { padding: [40, 40] });
        iglesiaRuta = ig;
        mostrarInfoRuta(ig, ruta.distance, ruta.duration);
        if (ruta.distance < 20) {
          estado("Ya estás en " + ig.nombre + ".");
        } else {
          estado("Ruta lista: " + formatearDistancia(ruta.distance / 1000) + " hasta " + ig.nombre + ".");
        }
      })
      .catch(function () {
        clearTimeout(temporizador);
        estado("No pudimos calcular la ruta en el mapa. Igual podés abrirla en Google Maps.");
        mostrarInfoRuta(ig, null, null);
      });
  }

  // ---------------------------------------------------------------------
  // Enfocar iglesia
  // ---------------------------------------------------------------------
  function enfocar(ig, sinPopup) {
    var marcador = marcadores[ig.id];
    if (!marcador) return;
    var abrir = function () {
      if (!sinPopup) marcador.openPopup();
    };
    if (cluster.hasLayer(marcador)) {
      cluster.zoomToShowLayer(marcador, function () {
        map.setView([ig.lat, ig.lon], Math.max(map.getZoom(), 14));
        abrir();
      });
    } else {
      map.setView([ig.lat, ig.lon], Math.max(map.getZoom(), 14));
      abrir();
    }
  }

  // ---------------------------------------------------------------------
  // Geocodificación (Photon primero, Nominatim de respaldo)
  // ---------------------------------------------------------------------
  function etiquetaPhoton(p) {
    var partes = [];
    // Preferimos la dirección postal al nombre del local que ocupa esa esquina.
    if (p.street) {
      partes.push(p.street + (p.housenumber ? " " + p.housenumber : ""));
    } else if (p.name) {
      partes.push(p.name);
    }
    var ciudad = p.city || p.town || p.village || p.municipality || p.district;
    if (ciudad && partes.indexOf(ciudad) === -1) partes.push(ciudad);
    if (p.state && partes.indexOf(p.state) === -1 && p.state !== ciudad) partes.push(p.state);
    return partes.filter(Boolean).slice(0, 3).join(", ");
  }

  function etiquetaNominatim(item) {
    var a = item.address || {};
    var calle = a.road || a.pedestrian || a.footway || a.residential;
    var numero = a.house_number ? " " + a.house_number : "";
    var ciudad = a.city || a.town || a.village || a.municipality || a.county;
    var partes = [];
    if (calle) partes.push(calle + numero);
    else if (item.name) partes.push(item.name);
    if (ciudad && partes.indexOf(ciudad) === -1) partes.push(ciudad);
    if (!calle && !partes.length && a.state) partes.push(a.state);
    if (!partes.length) {
      return String(item.display_name || "").split(",").slice(0, 3).join(", ");
    }
    return partes.slice(0, 3).join(", ");
  }

  function geocodificarNominatim(texto) {
    var url = "https://nominatim.openstreetmap.org/search?format=jsonv2&addressdetails=1&countrycodes=uy" +
      "&limit=1&accept-language=es&q=" + encodeURIComponent(texto);
    return fetch(url, { headers: { Accept: "application/json" } })
      .then(function (r) { return r.json(); })
      .then(function (lista) {
        if (!lista.length) return null;
        var lat = parseFloat(lista[0].lat);
        var lon = parseFloat(lista[0].lon);
        if (!enUruguay(lat, lon)) return null;
        return {
          lat: lat,
          lon: lon,
          label: etiquetaNominatim(lista[0]) || String(lista[0].display_name).split(",").slice(0, 3).join(", ")
        };
      });
  }

  function geocodificar(texto) {
    var url = "https://photon.komoot.io/api/?q=" + encodeURIComponent(texto) + "&limit=8";
    return fetch(url)
      .then(function (r) { return r.json(); })
      .then(function (json) {
        var features = (json && json.features) || [];
        var elegido = null;
        for (var i = 0; i < features.length; i++) {
          var f = features[i];
          if (!f.geometry || !f.geometry.coordinates) continue;
          var p = f.properties || {};
          var pais = String(p.countrycode || "").toUpperCase();
          var nombrePais = String(p.country || "");
          // Photon puede devolver direcciones homónimas de Argentina o Brasil
          // que caen dentro del rectángulo aproximado de Uruguay.
          if (pais && pais !== "UY") continue;
          if (!pais && nombrePais && !/uruguay/i.test(nombrePais)) continue;
          var lon = f.geometry.coordinates[0];
          var lat = f.geometry.coordinates[1];
          if (!enUruguay(lat, lon)) continue;
          elegido = {
            lat: lat,
            lon: lon,
            label: etiquetaPhoton(p) || texto
          };
          break;
        }
        if (elegido) return elegido;
        return geocodificarNominatim(texto);
      })
      .catch(function () {
        return geocodificarNominatim(texto);
      });
  }

  // ---------------------------------------------------------------------
  // Eventos
  // ---------------------------------------------------------------------
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var texto = input.value.trim();
      if (!texto) {
        estado("Escribí una dirección para buscar la iglesia más cercana.");
        input.focus();
        return;
      }
      estado("Buscando «" + texto + "»…");
      geocodificar(texto)
        .then(function (res) {
          if (!res) {
            estado("No encontramos esa dirección. Probá agregar la ciudad o usá tu ubicación.");
            return;
          }
          setUsuario(res.lat, res.lon, res.label, 150);
          map.flyTo([res.lat, res.lon], 13, { duration: 1.1 });
          estado("Ubicación: " + res.label + ".");
        })
        .catch(function () {
          estado("Hubo un problema al buscar la dirección. Intentá de nuevo.");
        });
    });
  }

  if (btnGeo) {
    btnGeo.addEventListener("click", function () {
      if (!navigator.geolocation) {
        estado("Tu navegador no permite obtener la ubicación. Escribí tu dirección.");
        return;
      }
      estado("Obteniendo tu ubicación…");
      btnGeo.disabled = true;
      navigator.geolocation.getCurrentPosition(
        function (pos) {
          btnGeo.disabled = false;
          setUsuario(pos.coords.latitude, pos.coords.longitude, "Tu ubicación actual", pos.coords.accuracy);
          map.flyTo([pos.coords.latitude, pos.coords.longitude], 13, { duration: 1.1 });
        },
        function (err) {
          btnGeo.disabled = false;
          if (err && err.code === 1) {
            estado("Permiso de ubicación denegado. Podés escribir tu dirección.");
          } else {
            estado("No pudimos obtener tu ubicación. Probá escribiendo tu dirección.");
          }
        },
        { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 }
      );
    });
  }

  if (btnLimpiar) {
    btnLimpiar.addEventListener("click", function () {
      quitarUsuario();
      if (input) input.value = "";
      map.fitBounds(cluster.getBounds(), { padding: [30, 30] });
      estado("Elegí una iglesia en el mapa o buscá tu dirección.");
    });
  }

  document.addEventListener("click", function (e) {
    var botonRuta = e.target.closest("[data-ruta]");
    if (botonRuta) {
      e.preventDefault();
      var ig = porId[botonRuta.getAttribute("data-ruta")];
      if (ig) trazarRuta(ig);
      return;
    }

    var botonFoco = e.target.closest("[data-foco]");
    if (botonFoco) {
      e.preventDefault();
      var igFoco = porId[botonFoco.getAttribute("data-foco")];
      if (igFoco) {
        var detalle = document.getElementById("listado-detalle");
        if (detalle) detalle.open = false;
        document.querySelector(".mapa-seccion").scrollIntoView({ behavior: "smooth", block: "start" });
        enfocar(igFoco);
      }
      return;
    }

    if (e.target && e.target.id === "btn-quitar-ruta") {
      limpiarRuta();
      estado("Ruta quitada.");
    }
  });

  var temporizador;
  window.addEventListener("resize", function () {
    clearTimeout(temporizador);
    temporizador = setTimeout(function () { map.invalidateSize(); }, 180);
  });

  // ---------------------------------------------------------------------
  // Listado completo de direcciones
  // ---------------------------------------------------------------------
  (function construirListado() {
    var contenedor = document.getElementById("listado");
    if (!contenedor) return;
    var grupos = { sede: [], montevideo: [], canelones: [], interior: [] };
    IGLESIAS.forEach(function (ig) {
      (grupos[ig.region] || grupos.interior).push(ig);
    });

    var html = "";
    Object.keys(grupos).forEach(function (clave) {
      var lista = grupos[clave];
      if (!lista.length) return;
      html += '<section class="listado-grupo" style="--pin:' + REGIONES[clave].color + '"><h3>' + esc(REGIONES[clave].nombre) +
        " <span>" + lista.length + "</span></h3><ul>";
      lista.forEach(function (ig) {
        html += '<li><button type="button" class="listado-item" data-foco="' + esc(ig.id) + '">' +
          "<strong>" + esc(ig.nombre) + "</strong>" +
          "<span>" + esc(ig.direccion) + " · " + esc(ig.departamento) + "</span>" +
        "</button></li>";
      });
      html += "</ul></section>";
    });
    contenedor.innerHTML = html;
  })();

  // ---------------------------------------------------------------------
  // Enlaces profundos (#rivera) e impresión del listado
  // ---------------------------------------------------------------------
  function irAlHash() {
    var id = decodeURIComponent((location.hash || "").replace(/^#/, ""));
    if (!id || !porId[id]) return;
    var seccion = document.querySelector(".mapa-seccion");
    if (seccion) seccion.scrollIntoView({ behavior: "smooth", block: "start" });
    enfocar(porId[id]);
  }

  window.addEventListener("hashchange", irAlHash);
  setTimeout(irAlHash, 350);

  var detalleListado = document.getElementById("listado-detalle");
  window.addEventListener("beforeprint", function () {
    if (detalleListado) detalleListado.open = true;
  });
})();
