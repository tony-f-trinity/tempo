/* Tempo Continuum — recorte da foto principal das matérias.
   A foto aparece sempre recortada: 3:2 na página da matéria e nos cartões (Home e Notícias), 16:9 no destaque da Home.
   O campo "recorte" do cabeçalho da matéria diz qual parte da foto fica à vista: "X Y Z", com
     X = posição horizontal (0 = borda esquerda, 100 = borda direita), Y = posição vertical (0 = topo, 100 = base)
     Z = zoom em % (100 = a foto inteira cabe no recorte pelo lado mais curto; até 300).
   Sem o campo (ou "50 50 100"), o recorte é pelo centro, sem zoom.
   No site: <div style="overflow: hidden; aspect-ratio: 3 / 2"><img style="width: 100%; height: 100%; object-fit: cover; {{estilo}}"></div>
   O ponto (X%, Y%) da foto fica no ponto (X%, Y%) do quadro, e o zoom cresce a partir dele: o que se vê no
   editor é o que aparece no site, em qualquer proporção. */
(function () {
  'use strict';
  var PADRAO = { x: 50, y: 50, z: 100 };
  var ZOOM_MAX = 300;
  function limitar(v, min, max, padrao) { v = Number(v); return isFinite(v) ? Math.min(max, Math.max(min, v)) : padrao; }
  function ler(texto) {
    var p = String(texto == null ? '' : texto).trim().split(/[\s,;]+/);
    return {
      x: limitar(p[0], 0, 100, PADRAO.x),
      y: limitar(p[1], 0, 100, PADRAO.y),
      z: limitar(p[2], 100, ZOOM_MAX, PADRAO.z)
    };
  }
  function padrao(r) { return r.x === PADRAO.x && r.y === PADRAO.y && r.z === PADRAO.z; }
  // Texto para o cabeçalho; vazio quando é o recorte padrão (o campo nem é gravado)
  function texto(r) {
    r = typeof r === 'string' ? ler(r) : r;
    return padrao(r) ? '' : Math.round(r.x) + ' ' + Math.round(r.y) + ' ' + Math.round(r.z);
  }
  // Declarações CSS para o <img> (object-fit: cover e o contêiner com overflow: hidden ficam no markup)
  function estilo(valor) {
    var r = typeof valor === 'string' || valor == null ? ler(valor) : valor;
    var pos = r.x + '% ' + r.y + '%';
    return 'object-position: ' + pos + ';' + (r.z !== 100 ? ' transform: scale(' + (r.z / 100) + '); transform-origin: ' + pos + ';' : '');
  }
  window.TCRecorte = { ler: ler, texto: texto, estilo: estilo, padrao: PADRAO, zoomMax: ZOOM_MAX, proporcao: 3 / 2 };
})();
