/* Tempo Continuum — plenário (cadeiras das casas legislativas) e etiqueta "quem senta aqui".
   Usado por contatos.html (Parlamentares) e politicos.html (Wiki).

   TCPlenario.desenho(n, casa, c) devolve as posições de n cadeiras e os enfeites (Mesa, bancada) prontos para o SVG:
     { vb, mesa, decor, arcos, rotuloMesa, vazias, lugares: [{ x, y, t, rx, giro }], minLarg, maxLarg }
   A página monta as cadeiras com class="tc-cadeira", data-grupo (bancada), data-nome e data-info (linha de baixo).
   TCPlenario.instalarDica() liga, uma vez, a etiqueta e o realce da bancada ao passar o mouse ou focar uma cadeira
   (ou um botão .tc-grupo-chip da legenda); TCPlenario.mostrar(el, ms) e TCPlenario.esconder() servem ao toque. */
(function () {
  var ESCALA = 30;
  var _geometrias = {};
  function geometriaPlenario(n) {
    if (_geometrias[n]) return _geometrias[n];
    var R = n <= 10 ? 1 : Math.max(2, Math.round(Math.sqrt(n / 3.2)));
    var A = 60 * Math.PI / 180, g = (n > 40 ? 2.5 : 2) * Math.PI / 180, vao = 2 * (A - g);
    var r0 = Math.max(3.2, R * 1.25 + 1.5), raios = [], soma = 0;
    for (var i = 0; i < R; i++) { raios.push(r0 + i); soma += r0 + i; }
    var cotas = raios.map(function (r) { return n * r / soma; });
    var qtd = cotas.map(Math.floor), falta = n - qtd.reduce(function (a, b) { return a + b; }, 0);
    cotas.map(function (c, i) { return [c - Math.floor(c), i]; }).sort(function (a, b) { return b[0] - a[0]; })
      .slice(0, falta).forEach(function (x) { qtd[x[1]]++; });
    var lugares = [], passo = Infinity;
    raios.forEach(function (r, i) {
      var m = qtd[i];
      if (!m) return;
      passo = Math.min(passo, vao * r / m);
      for (var k = 0; k < m; k++) {
        var t = (k + 0.5) / m * vao;
        var th = t < A - g ? Math.PI / 2 + A - t : Math.PI / 2 - g - (t - (A - g));
        lugares.push({ th: th, r: r, x: r * Math.cos(th) * ESCALA, y: r * Math.sin(th) * ESCALA });
      }
    });
    lugares.sort(function (a, b) { return (b.th - a.th) || (a.r - b.r); });
    var tam = Math.min(0.8, passo * 0.8) * ESCALA;
    var mesa = { w: Math.min(r0 * 0.9, 6) * ESCALA, h: 0.75 * ESCALA };
    mesa.x = -mesa.w / 2; mesa.y = (r0 - 1.6) * ESCALA - mesa.h / 2; mesa.ty = mesa.y + mesa.h / 2; mesa.fs = Math.round(Math.max(ESCALA * 0.4, mesa.w * 0.06));
    var xs = lugares.map(function (l) { return l.x; }), ys = lugares.map(function (l) { return l.y; });
    var x0 = Math.min.apply(null, xs.concat(mesa.x)) - tam, x1 = Math.max.apply(null, xs.concat(mesa.x + mesa.w)) + tam;
    var y0 = Math.min.apply(null, ys.concat(mesa.y)) - tam, y1 = Math.max.apply(null, ys) + tam;
    var geo = { lugares: lugares, tam: tam, mesa: mesa, fileiras: R, decor: [], arcos: [], semRotulo: false,
      vb: [x0, y0, x1 - x0, y1 - y0].map(function (v) { return Math.round(v * 10) / 10; }).join(' '), largura: x1 - x0 };
    _geometrias[n] = geo;
    return geo;
  }
  function geometriaSenado(n) {
    var chave = 'senado-' + n;
    if (_geometrias[chave]) return _geometrias[chave];
    var porLado = 7, R = Math.max(6, Math.ceil(n / (2 * porLado))), r0 = 30;
    var d = 1.12 / r0, g = 0.8 / r0, lugares = [];
    for (var i = 0; i < R; i++) {
      var r = r0 + i * 1.05;
      for (var k = 0; k < 2 * porLado; k++) {
        // colunas iguais em todas as fileiras: da esquerda (ângulo maior) para a direita
        var th = k < porLado ? Math.PI / 2 + g + (porLado - 1 - k + 0.5) * d : Math.PI / 2 - g - (k - porLado + 0.5) * d;
        lugares.push({ th: th, r: r, x: r * Math.cos(th) * ESCALA, y: r * Math.sin(th) * ESCALA });
      }
    }
    lugares.sort(function (a, b) { return (b.th - a.th) || (a.r - b.r); });
    var tam = 0.8 * ESCALA, decor = [], arcos = [];
    // Bancada da Mesa: faixa curva logo acima da primeira fileira, com as mesinhas da assessoria
    var rb = r0 - 1.25, a0 = Math.PI / 2 + g + porLado * d, a1 = Math.PI / 2 - g - porLado * d;
    var pt = function (r, a) { return (r * Math.cos(a) * ESCALA).toFixed(1) + ' ' + (r * Math.sin(a) * ESCALA).toFixed(1); };
    arcos.push({ d: 'M ' + pt(rb, a0) + ' A ' + (rb * ESCALA).toFixed(1) + ' ' + (rb * ESCALA).toFixed(1) + ' 0 0 0 ' + pt(rb, a1), w: (0.9 * ESCALA).toFixed(1) });
    [-3, -2, 2, 3].forEach(function (j) {
      var a = Math.PI / 2 - j * 1.6 * d, x = rb * Math.cos(a) * ESCALA, y = rb * Math.sin(a) * ESCALA, w = 0.5 * ESCALA;
      decor.push({ tipo: 'mesinha', x: x - w / 2, y: y - w / 2, w: w, h: w, rx: 3, giro: 'rotate(' + ((a * 180 / Math.PI - 90).toFixed(1)) + ' ' + x.toFixed(1) + ' ' + y.toFixed(1) + ')' });
    });
    // Mesa e as cinco cadeiras da Mesa Diretora (a do meio é a da Presidência)
    var yMesa = (r0 - 3.2) * ESCALA, wMesa = 3.6 * ESCALA, hMesa = 0.85 * ESCALA;
    var mesa = { x: -wMesa / 2, y: yMesa - hMesa / 2, w: wMesa, h: hMesa, ty: yMesa, fs: Math.round(ESCALA * 0.38) };
    [-2, -1, 0, 1, 2].forEach(function (j) {
      var w = (j === 0 ? 0.9 : 0.75) * ESCALA, x = j * 0.98 * ESCALA, y = yMesa - hMesa / 2 - 0.25 * ESCALA - w / 2;
      decor.push({ tipo: 'cadeira', x: x - w / 2, y: y - w / 2, w: w, h: w, rx: 5, giro: '' });
    });
    var xs = lugares.map(function (l) { return l.x; }), ys = lugares.map(function (l) { return l.y; });
    var x0 = Math.min.apply(null, xs) - tam, x1 = Math.max.apply(null, xs) + tam;
    var y0 = yMesa - hMesa / 2 - 0.25 * ESCALA - 0.9 * ESCALA - tam * 0.4, y1 = Math.max.apply(null, ys) + tam;
    var geo = { lugares: lugares, tam: tam, mesa: mesa, decor: decor, arcos: arcos, semRotulo: true,
      vb: [x0, y0, x1 - x0, y1 - y0].map(function (v) { return Math.round(v * 10) / 10; }).join(' '), largura: x1 - x0 };
    _geometrias[chave] = geo;
    return geo;
  }


  var CORES = { claro: ['#556A2F', '#8A9A5B'], escuro: ['#9DAE6A', '#6E7F45'] };
  var COR_ESCOLHIDA = '#D9682B';
  var arred = function (v) { return Math.round(v * 10) / 10; };

  function desenho(n, casa, c) {
    var geo = casa === 'senado' ? geometriaSenado(n) : geometriaPlenario(n), t = geo.tam;
    var lugar = function (l) {
      return { x: arred(l.x - t / 2), y: arred(l.y - t / 2), t: arred(t), rx: arred(t * 0.22),
        giro: 'rotate(' + arred(l.th * 180 / Math.PI - 90) + ' ' + arred(l.x) + ' ' + arred(l.y) + ')' };
    };
    return {
      vb: geo.vb, mesa: geo.mesa, arcos: geo.arcos, rotuloMesa: !geo.semRotulo,
      decor: geo.decor.map(function (d) {
        return { x: arred(d.x), y: arred(d.y), w: arred(d.w), h: arred(d.h), rx: d.rx, giro: d.giro || 'rotate(0)', cor: d.tipo === 'mesinha' ? c.bg : c.line };
      }),
      lugares: geo.lugares.slice(0, n).map(lugar), vazias: geo.lugares.slice(n).map(lugar),
      minLarg: n > 200 ? 640 : 0, maxLarg: casa === 'senado' ? 640 : n > 200 ? 1100 : n > 60 ? 820 : 560
    };
  }

  var CSS = '.tc-cadeira{cursor:pointer;transition:fill .12s}' +
    '.tc-cadeira.tc-realce{fill:#F2B33D}' +
    '.tc-cadeira[aria-pressed="true"].tc-realce{fill:#A8380A}' +
    '.tc-cadeira:focus{outline:none}' +
    '.tc-cadeira:focus-visible{stroke:currentColor;stroke-width:3}' +
    '.tc-plenario{overflow-x:auto;-webkit-overflow-scrolling:touch}' +
    '@media (pointer: coarse){.tc-legenda>button{min-height:40px}}' +
    '#tc-dica{position:fixed;z-index:90;pointer-events:none;background:#101010;color:#FFFAF0;font:500 13px/1.35 "Montserrat",Arial,sans-serif;padding:7px 11px;border-radius:4px;box-shadow:0 4px 14px rgba(16,16,16,.3);max-width:260px;transform:translate(-50%,-100%);margin-top:-10px}' +
    '#tc-dica::after{content:"";position:absolute;left:50%;bottom:-6px;margin-left:-6px;border:6px solid transparent;border-bottom:0;border-top-color:#101010}' +
    '#tc-dica small{display:block;font-size:12px;opacity:.8}';

  var dica = null, tempo = null;
  function realcar(grupo) {
    document.querySelectorAll('.tc-cadeira.tc-realce').forEach(function (el) { el.classList.remove('tc-realce'); });
    if (grupo) document.querySelectorAll('.tc-cadeira').forEach(function (el) { if (el.getAttribute('data-grupo') === grupo) el.classList.add('tc-realce'); });
  }
  function mostrar(el, ms) {
    if (!dica || !el) return;
    var r = el.getBoundingClientRect();
    dica.textContent = '';
    var b = document.createElement('strong'); b.textContent = el.getAttribute('data-nome'); dica.appendChild(b);
    var info = el.getAttribute('data-info');
    if (info) { var sm = document.createElement('small'); sm.textContent = info; dica.appendChild(sm); }
    dica.hidden = false;
    dica.style.left = Math.max(70, Math.min(window.innerWidth - 70, r.left + r.width / 2)) + 'px';
    dica.style.top = r.top + 'px';
    realcar(el.getAttribute('data-grupo'));
    clearTimeout(tempo);
    if (ms) tempo = setTimeout(esconder, ms);
  }
  function esconder() { if (dica) dica.hidden = true; realcar(''); }
  function instalarDica() {
    if (dica) return;
    var estilo = document.createElement('style'); estilo.textContent = CSS; document.head.appendChild(estilo);
    dica = document.createElement('div');
    dica.id = 'tc-dica'; dica.hidden = true; dica.setAttribute('role', 'presentation');
    document.body.appendChild(dica);
    var alvoDe = function (el) { return el && el.closest ? el.closest('.tc-cadeira, .tc-grupo-chip') : null; };
    document.addEventListener('pointerover', function (e) {
      var alvo = alvoDe(e.target);
      if (!alvo || e.pointerType === 'touch') return;
      if (alvo.classList.contains('tc-cadeira')) mostrar(alvo); else { dica.hidden = true; realcar(alvo.getAttribute('data-grupo')); }
    });
    document.addEventListener('pointerout', function (e) {
      if (e.pointerType === 'touch') return;
      if (alvoDe(e.target) && !alvoDe(e.relatedTarget)) esconder();
    });
    document.addEventListener('focusin', function (e) {
      if (e.target.classList && e.target.classList.contains('tc-cadeira')) mostrar(e.target); else esconder();
    });
    window.addEventListener('scroll', function () { if (dica && !dica.hidden) esconder(); }, { passive: true });
  }
  // Toque: o navegador manda o clique com pointerType "touch" (ou firesTouchEvents)
  function eToque(e) { return !!e && (e.pointerType === 'touch' || !!(e.sourceCapabilities && e.sourceCapabilities.firesTouchEvents)); }

  window.TCPlenario = { desenho: desenho, instalarDica: instalarDica, mostrar: mostrar, esconder: esconder, eToque: eToque,
    CORES: CORES, COR_ESCOLHIDA: COR_ESCOLHIDA };
})();
