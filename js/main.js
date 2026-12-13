// Copia de universal.org.uy/direcciones/
// Mejoras sobre la página original: buscador con filtro y enlaces "Cómo llegar".

(function () {
  "use strict";

  // Año actual en el pie
  var anio = document.getElementById("anio");
  if (anio) anio.textContent = new Date().getFullYear();

  // Normaliza texto para buscar sin importar mayúsculas ni acentos ("colon" encuentra "COLÓN")
  function normalizar(texto) {
    return texto
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  // Enlace "Cómo llegar" (Google Maps) en cada fila
  document.querySelectorAll(".tablepress tbody tr").forEach(function (fila) {
    var lugar = fila.querySelector(".lugar");
    var direccion = fila.querySelector(".direccion");
    if (!lugar || !direccion) return;

    var consulta = encodeURIComponent(lugar.textContent.trim() + " " + direccion.textContent.trim() + ", Uruguay");
    var enlace = document.createElement("a");
    enlace.className = "como-llegar";
    enlace.href = "https://www.google.com/maps/search/?api=1&query=" + consulta;
    enlace.target = "_blank";
    enlace.rel = "noopener";
    enlace.textContent = "Cómo llegar →";
    direccion.appendChild(enlace);
  });

  // Buscador / filtro
  var filtro = document.getElementById("filtro");
  var contador = document.getElementById("contador");
  var sinResultados = document.getElementById("sin-resultados");
  var secciones = document.querySelectorAll(".seccion");
  var filas = document.querySelectorAll(".tablepress tbody tr");
  var total = filas.length;

  function aplicarFiltro() {
    var texto = normalizar(filtro.value.trim());
    var visibles = 0;

    filas.forEach(function (fila) {
      var coincide = !texto || normalizar(fila.textContent).indexOf(texto) !== -1;
      fila.hidden = !coincide;
      if (coincide) visibles++;
    });

    // Oculta las secciones que quedan sin filas visibles
    secciones.forEach(function (seccion) {
      var hayVisibles = seccion.querySelector(".tablepress tbody tr:not([hidden])");
      seccion.hidden = !hayVisibles;
    });

    contador.textContent = texto
      ? "Mostrando " + visibles + " de " + total + " direcciones"
      : total + " direcciones en todo el país";
    sinResultados.hidden = visibles !== 0;
  }

  if (filtro) {
    filtro.addEventListener("input", aplicarFiltro);
    aplicarFiltro();
  }
})();
