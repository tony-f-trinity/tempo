/* Tempo Continuum — Academia interativa (curso.html).
 *
 * Um curso é um arquivo Markdown em conteudo/cursos/<id>.md. O cabeçalho (entre linhas ---) traz titulo,
 * descricao, publico, atualizado, cor e aviso. No texto, linhas que começam com @ marcam a estrutura:
 *
 *   @unidade Nome da unidade
 *
 *   @aula id-da-aula | Título da aula
 *   resumo: uma frase                      (opcional, logo abaixo do @aula)
 *   video: https://www.youtube.com/...     (opcional)
 *
 *   Texto da aula em Markdown (## intertítulos, listas, **negrito**, > citações).
 *
 *   @pratica id-da-habilidade | Nome da habilidade
 *   aula: id-da-aula                       (a aula que ensina esta habilidade)
 *   requer: outra-habilidade, mais-uma     (pré-requisitos, para o mapa e a recomendação)
 *
 *   @escolha                               múltipla escolha; mais de um [x] vira "marque todas"
 *   Enunciado
 *   - [ ] errada
 *   - [x] certa
 *   dica: texto (opcional)
 *   explicação: texto
 *
 *   @vf verdadeiro                         (ou @vf falso)
 *   Afirmação
 *
 *   @ordenar                               os itens são escritos na ordem certa e embaralhados na tela
 *   Enunciado
 *   1. primeiro
 *   2. segundo
 *
 *   @associar                              cada termo com o seu par; os pares são embaralhados na tela
 *   Enunciado
 *   - termo :: definição
 *
 * Domínio (por habilidade): 0 Não iniciada, 1 Tentou, 2 Familiarizada, 3 Proficiente, 4 Domina.
 *   Prática (5 questões): 100% leva a Proficiente, 80% a Familiarizada, menos que isso a Tentou. Prática nunca baixa
 *   o nível nem leva a Domina.
 *   Teste da unidade, desafio do curso e revisão: acertar todas as questões de uma habilidade sobe um nível (até
 *   Domina); errar alguma desce um.
 *   Uma questão só conta como acerto se for respondida certo na primeira tentativa e sem dica.
 * Revisão espaçada: habilidades em Proficiente ou Domina voltam para revisão em 2 ou 4 dias; cada revisão certa
 *   dobra o intervalo (até 60 dias), uma errada traz a revisão para o dia seguinte.
 * O progresso fica só neste navegador (localStorage "tc-academia-v1"), com exportação e importação em JSON.
 */
(function () {
  'use strict';

  var NIVEIS = ['Não iniciada', 'Tentou', 'Familiarizada', 'Proficiente', 'Domina'];
  var PONTOS_NIVEL = [0, 0, 50, 80, 100];
  var DIA = 86400000;
  var CHAVE = 'tc-academia-v1';

  // ---------------------------------------------------------------- leitura do curso
  function lerCurso(texto, id) {
    var r = window.TCMarkdown.ler(texto);
    var c = { id: id, dados: r.dados || {}, unidades: [], aulas: [], habs: [], porAula: {}, porHab: {}, avisos: [] };
    var un = null, item = null, q = null, emMeta = false;

    function fecharQ() { if (q) { item.questoes.push(montarQuestao(q, item, c.avisos)); q = null; } }
    function fecharItem() {
      fecharQ();
      if (item && item.tipo === 'aula') { item.corpo = item.linhas.join('\n').trim(); delete item.linhas; }
      item = null;
    }
    function garantirUnidade() {
      if (!un) { un = { nome: 'Unidade 1', i: 0, aulas: [], habs: [] }; c.unidades.push(un); }
    }

    r.corpo.split('\n').forEach(function (linha) {
      var m;
      if ((m = /^@unidade\s+(.+)$/.exec(linha))) {
        fecharItem();
        un = { nome: m[1].trim(), i: c.unidades.length, aulas: [], habs: [] };
        c.unidades.push(un);
        return;
      }
      if ((m = /^@(aula|pratica)\s+([\w-]+)\s*\|\s*(.+)$/.exec(linha))) {
        fecharItem(); garantirUnidade();
        if (m[1] === 'aula') {
          item = { tipo: 'aula', id: m[2], titulo: m[3].trim(), unidade: un, linhas: [], resumo: '', video: '' };
          un.aulas.push(item); c.aulas.push(item); c.porAula[item.id] = item;
        } else {
          item = { tipo: 'pratica', id: m[2], titulo: m[3].trim(), unidade: un, aulaId: '', requer: [], questoes: [] };
          un.habs.push(item); c.habs.push(item); c.porHab[item.id] = item;
        }
        emMeta = true;
        return;
      }
      if ((m = /^@(escolha|vf|ordenar|associar)\b\s*(.*)$/.exec(linha))) {
        if (!item || item.tipo !== 'pratica') { c.avisos.push('Questão fora de uma @pratica: ' + linha); return; }
        fecharQ();
        q = { tipo: m[1], arg: m[2].trim(), linhas: [] };
        emMeta = false;
        return;
      }
      if (!item) return;
      if (emMeta) {
        if ((m = /^(resumo|video|aula|requer):\s*(.*)$/.exec(linha))) {
          var v = m[2].trim();
          if (m[1] === 'requer') item.requer = v ? v.split(',').map(function (s) { return s.trim(); }).filter(Boolean) : [];
          else if (m[1] === 'aula') item.aulaId = v;
          else item[m[1]] = v;
          return;
        }
        emMeta = false;
        if (linha.trim() === '') return;
      }
      if (q) { q.linhas.push(linha); return; }
      if (item.tipo === 'aula') item.linhas.push(linha);
    });
    fecharItem();

    c.habs.forEach(function (h) {
      h.aula = c.porAula[h.aulaId] || null;
      if (h.aula) h.aula.hab = h;
      else c.avisos.push('Habilidade "' + h.id + '" sem aula válida (aula: ' + h.aulaId + ')');
      h.requer = h.requer.filter(function (rid) {
        if (c.porHab[rid]) return true;
        c.avisos.push('Habilidade "' + h.id + '" requer "' + rid + '", que não existe');
        return false;
      });
      if (h.questoes.length < 2) c.avisos.push('Habilidade "' + h.id + '" tem menos de 2 questões');
    });
    return c;
  }

  function montarQuestao(q, hab, avisos) {
    var r = { tipo: q.tipo, hab: hab.id, enunciado: [], dica: '', explicacao: '', opcoes: [], itens: [], pares: [], resposta: null };
    q.linhas.forEach(function (l) {
      var m;
      if ((m = /^dica:\s*(.*)$/i.exec(l))) { r.dica = m[1].trim(); return; }
      if ((m = /^explica[çc][ãa]o:\s*(.*)$/i.exec(l))) { r.explicacao = m[1].trim(); return; }
      if (q.tipo === 'escolha' && (m = /^\s*-\s*\[([ xX])\]\s*(.+)$/.exec(l))) { r.opcoes.push({ t: m[2].trim(), certa: m[1] !== ' ' }); return; }
      if (q.tipo === 'ordenar' && (m = /^\s*\d+[.)]\s+(.+)$/.exec(l))) { r.itens.push(m[1].trim()); return; }
      if (q.tipo === 'associar' && (m = /^\s*-\s*(.+?)\s*::\s*(.+)$/.exec(l))) { r.pares.push({ a: m[1].trim(), b: m[2].trim() }); return; }
      if (l.trim()) r.enunciado.push(l.trim());
    });
    r.enunciado = r.enunciado.join('\n');
    r.id = hab.id + '-' + (hab.questoes.length + 1);
    if (q.tipo === 'vf') {
      if (!/^(verdadeiro|falso|v|f)$/i.test(q.arg)) avisos.push(r.id + ': @vf precisa de "verdadeiro" ou "falso"');
      r.resposta = /^v/i.test(q.arg);
    }
    r.multipla = r.opcoes.filter(function (o) { return o.certa; }).length > 1;
    if (q.tipo === 'escolha' && (r.opcoes.length < 2 || !r.opcoes.some(function (o) { return o.certa; }))) avisos.push(r.id + ': escolha sem opções ou sem resposta certa');
    if (q.tipo === 'ordenar' && r.itens.length < 2) avisos.push(r.id + ': ordenar precisa de 2 itens ou mais');
    if (q.tipo === 'associar' && r.pares.length < 2) avisos.push(r.id + ': associar precisa de 2 pares ou mais');
    return r;
  }

  // ---------------------------------------------------------------- progresso
  function carregar() {
    try {
      var p = JSON.parse(localStorage.getItem(CHAVE));
      if (p && typeof p === 'object' && p.cursos) return p;
    } catch (e) {}
    return { versao: 1, pontos: 0, cursos: {} };
  }
  function salvar(p) { try { localStorage.setItem(CHAVE, JSON.stringify(p)); return true; } catch (e) { return false; } }
  function estadoCurso(p, id) { return p.cursos[id] || (p.cursos[id] = { habs: {}, aulas: {}, historico: [] }); }
  function estadoHab(ec, id) { return ec.habs[id] || (ec.habs[id] = { nivel: 0, prox: null, intervalo: 0, resp: 0, acertos: 0 }); }
  function nivel(ec, id) { return ec.habs[id] ? ec.habs[id].nivel : 0; }

  function dominio(curso, ec) {
    if (!curso.habs.length) return 0;
    var s = curso.habs.reduce(function (t, h) { return t + PONTOS_NIVEL[nivel(ec, h.id)]; }, 0);
    return Math.round(s / curso.habs.length);
  }

  function revisoesDevidas(curso, ec, agora) {
    return curso.habs.filter(function (h) { var e = ec.habs[h.id]; return e && e.prox && e.prox <= agora; });
  }

  /* resultados: [{ q, certo (primeira tentativa, sem dica), resolvida (acertou em algum momento) }] */
  function aplicarSessao(p, curso, modo, resultados, agora) {
    var ec = estadoCurso(p, curso.id), porHab = {}, mudancas = [];
    resultados.forEach(function (r) { (porHab[r.q.hab] = porHab[r.q.hab] || []).push(r.certo); });
    Object.keys(porHab).forEach(function (hid) {
      var h = estadoHab(ec, hid), antes = h.nivel, lista = porHab[hid];
      var certos = lista.filter(Boolean).length, tudo = certos === lista.length;
      h.resp += lista.length; h.acertos += certos;
      if (modo === 'pratica') {
        var pct = certos / lista.length;
        h.nivel = Math.max(h.nivel, pct >= 1 ? 3 : pct >= 0.8 ? 2 : 1);
      } else if (tudo) {
        h.nivel = h.nivel < 2 ? 2 : Math.min(4, h.nivel + 1);
      } else {
        h.nivel = Math.max(1, h.nivel - 1);
      }
      if (h.nivel >= 3) {
        h.intervalo = tudo ? (h.intervalo ? Math.min(60, h.intervalo * 2) : (h.nivel === 4 ? 4 : 2)) : 1;
        h.prox = agora + h.intervalo * DIA;
      } else { h.intervalo = 0; h.prox = null; }
      mudancas.push({ hab: hid, antes: antes, depois: h.nivel, certos: certos, total: lista.length });
    });
    var pts = resultados.reduce(function (s, r) { return s + (r.certo ? 10 : (r.resolvida ? 3 : 0)); }, 0);
    var perfeito = resultados.length > 0 && resultados.every(function (r) { return r.certo; });
    if (modo !== 'pratica' && perfeito) pts += 50;
    p.pontos = (p.pontos || 0) + pts;
    ec.historico.push({ modo: modo, quando: agora, total: resultados.length, certos: resultados.filter(function (r) { return r.certo; }).length });
    if (ec.historico.length > 200) ec.historico = ec.historico.slice(-200);
    salvar(p);
    return { mudancas: mudancas, pontos: pts, perfeito: perfeito };
  }

  function marcarAula(p, curso, aulaId, agora) {
    var ec = estadoCurso(p, curso.id);
    if (!ec.aulas[aulaId]) { ec.aulas[aulaId] = agora; salvar(p); }
  }

  /* Próximo passo recomendado: revisão devida, depois a primeira habilidade abaixo de Proficiente (aula se não lida,
     senão prática), depois o teste da primeira unidade que ainda não está dominada, depois o desafio do curso. */
  function proximoPasso(curso, ec, agora) {
    var dev = revisoesDevidas(curso, ec, agora);
    if (dev.length) return { tipo: 'revisao', rota: '#revisao', rotulo: 'Fazer a revisão do dia', detalhe: dev.length + (dev.length === 1 ? ' habilidade para revisar' : ' habilidades para revisar') };
    for (var i = 0; i < curso.habs.length; i++) {
      var h = curso.habs[i];
      if (nivel(ec, h.id) >= 3) continue;
      if (h.aula && !ec.aulas[h.aula.id]) return { tipo: 'aula', rota: '#aula/' + h.aula.id, rotulo: 'Ler a aula: ' + h.aula.titulo, detalhe: 'Unidade ' + (h.unidade.i + 1) + ' · ' + h.unidade.nome };
      return { tipo: 'pratica', rota: '#pratica/' + h.id, rotulo: 'Praticar: ' + h.titulo, detalhe: 'Nível atual: ' + NIVEIS[nivel(ec, h.id)] };
    }
    for (var u = 0; u < curso.unidades.length; u++) {
      var un = curso.unidades[u];
      if (un.habs.some(function (x) { return nivel(ec, x.id) < 4; })) return { tipo: 'teste', rota: '#teste/' + (u + 1), rotulo: 'Fazer o teste da unidade ' + (u + 1), detalhe: un.nome };
    }
    return { tipo: 'desafio', rota: '#desafio', rotulo: 'Fazer o desafio do curso', detalhe: 'Você domina todas as habilidades. O desafio mantém o domínio em dia.' };
  }

  // ---------------------------------------------------------------- montagem das sessões
  function embaralhar(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function sortear(a, n) { return embaralhar(a).slice(0, n); }

  function montarSessao(curso, ec, modo, arg, agora) {
    var qs = [], titulo = '';
    if (modo === 'pratica') {
      var h = curso.porHab[arg];
      if (!h) return null;
      qs = sortear(h.questoes, 5); titulo = h.titulo;
    } else if (modo === 'teste') {
      var un = curso.unidades[Number(arg) - 1];
      if (!un) return null;
      un.habs.forEach(function (x) { qs = qs.concat(sortear(x.questoes, 2)); });
      qs = embaralhar(qs); titulo = 'Teste da unidade ' + arg + ': ' + un.nome;
    } else if (modo === 'desafio') {
      curso.habs.forEach(function (x) { qs = qs.concat(sortear(x.questoes, 1)); });
      qs = embaralhar(qs); titulo = 'Desafio do curso';
    } else if (modo === 'revisao') {
      revisoesDevidas(curso, ec, agora).slice(0, 5).forEach(function (x) { qs = qs.concat(sortear(x.questoes, 2)); });
      if (!qs.length) return null;
      qs = embaralhar(qs); titulo = 'Revisão do dia';
    }
    return { modo: modo, arg: arg, titulo: titulo, questoes: qs };
  }

  /* Profundidade de cada habilidade no mapa (maior caminho a partir das que não têm pré-requisito). */
  function camadas(curso) {
    var prof = {};
    function d(h, pilha) {
      if (prof[h.id] != null) return prof[h.id];
      if (pilha[h.id]) return 0;
      pilha[h.id] = 1;
      var v = h.requer.reduce(function (m, rid) { return Math.max(m, d(curso.porHab[rid], pilha) + 1); }, 0);
      delete pilha[h.id];
      return (prof[h.id] = v);
    }
    curso.habs.forEach(function (h) { d(h, {}); });
    return prof;
  }

  window.TCAcademia = {
    NIVEIS: NIVEIS, PONTOS_NIVEL: PONTOS_NIVEL, DIA: DIA, CHAVE: CHAVE,
    lerCurso: lerCurso, carregar: carregar, salvar: salvar, estadoCurso: estadoCurso, estadoHab: estadoHab, nivel: nivel,
    dominio: dominio, revisoesDevidas: revisoesDevidas, aplicarSessao: aplicarSessao, marcarAula: marcarAula,
    proximoPasso: proximoPasso, montarSessao: montarSessao, embaralhar: embaralhar, camadas: camadas
  };
})();
