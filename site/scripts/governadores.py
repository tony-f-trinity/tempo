"""Fichas da Wiki para os governadores: quem governou no mandato 2023–2026 e quem foi eleito em 2026.

    python scripts/governadores.py            # baixa os dados do TSE (uma vez) e cria/atualiza as fichas
    python scripts/governadores.py --simular  # só mostra o que faria

De onde vem cada coisa (tudo do TSE):
- Candidaturas de 2022 e de 2026 (Portal de Dados Abertos, consulta_cand_<ano>.zip): quem foi eleito governador e vice
  em 2022, quem foi eleito em 2026 e para quais cargos cada pessoa se candidatou em 2026. Os arquivos ficam guardados
  em ../privado/tse/ (fora do git); apague a pasta para baixar de novo.
- Votos de 2026 (resultados.tse.jus.br) e foto oficial de candidato.

Quem governou no mandato 2023–2026:
- O governador eleito em 2022.
- Se ele se candidatou a outro cargo em 2026, a lei o obrigou a renunciar até abril; o vice assumiu. O vice só entra
  como governador quando ele mesmo não se candidatou a outro cargo (senão também teria renunciado e não dá para saber
  quem assumiu: o script avisa, para conferir à mão).
- Estados com eleição suplementar para governador no ciclo 2022 (o mandato de 2022 foi anulado) também são avisados.

Situação (pedida pela redação): quem governa e foi reeleito (ou eleito, no caso do vice que assumiu) fica como
governador em exercício e eleito para 2027–2030; quem não foi reeleito fica como ex-governador, mesmo que o mandato
só termine em 6 de janeiro de 2027. Os eleitos em 2026 que não governam hoje ficam como governadores eleitos.

Fichas que já existem (por exemplo, a de um senador eleito governador) só ganham as linhas novas em `cargos:`.
As fichas novas ficam como "em construção" até alguém escrever o Resumo.
"""
import csv
import io
import json
import re
import sys
import unicodedata
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import cabecalho  # noqa: E402

PASTA = RAIZ / "conteudo" / "politicos"
CACHE = RAIZ.parent / "privado" / "tse"
CANDIDATOS = "https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_{ano}.zip"
RESULTADOS = "https://resultados.tse.jus.br/oficial/ele2026"
ELEICAO_ESTADUAL, ELEICAO_ESTADUAL_T2, ELEICAO_FEDERAL = "6259", "6260", "6257"
AGENTE = {"User-Agent": "tempo-wiki-governadores"}

NOMES_UF = {"AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
            "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão", "MG": "Minas Gerais",
            "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco",
            "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte", "RO": "Rondônia",
            "RR": "Roraima", "RS": "Rio Grande do Sul", "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo",
            "TO": "Tocantins"}
# "de São Paulo", "do Acre", "da Bahia"
DE_UF = {"AC": "do", "AL": "de", "AM": "do", "AP": "do", "BA": "da", "CE": "do", "DF": "do", "ES": "do", "GO": "de",
         "MA": "do", "MG": "de", "MS": "de", "MT": "de", "PA": "do", "PB": "da", "PE": "de", "PI": "do", "PR": "do",
         "RJ": "do", "RN": "do", "RO": "de", "RR": "de", "RS": "do", "SC": "de", "SE": "de", "SP": "de", "TO": "do"}
# Nomes de urna de uma palavra só: o nome pelo qual a pessoa é conhecida (conferido contra o nome civil)
NOMES_CONHECIDOS = {"TARCÍSIO": "Tarcísio de Freitas", "HELDER": "Helder Barbalho", "FÁBIO": "Fábio Mitidieri",
                    "JOÃO": "João Azevêdo", "ZEMA": "Romeu Zema", "CLÉCIO": "Clécio Luís", "HANA": "Hana Ghassan",
                    "PROFESSOR MATEUS": "Mateus Simões", "JERÔNIMO": "Jerônimo Rodrigues", "ZUCCO": "Luciano Zucco",
                    "MAILZA": "Mailza Assis", "ZEZINHO": "Zezinho Sobral", "BARBOSINHA": "Barbosinha",
                    "CARLOS MASSA RATINHO JUNIOR": "Ratinho Júnior"}
MANDATO_NOVO = {"GOVERNADOR": ("Governador", "2027–2030"), "VICE-GOVERNADOR": ("Vice-governador", "2027–2030"),
                "SENADOR": ("Senador", "2027–2035"), "DEPUTADO FEDERAL": ("Deputado federal", "2027–2031"),
                "DEPUTADO ESTADUAL": ("Deputado estadual", "2027–2031"), "DEPUTADO DISTRITAL": ("Deputado distrital", "2027–2031"),
                "PRESIDENTE": ("Presidente", "2027–2030")}
PARTICULAS = {"de", "da", "do", "das", "dos", "e"}


def norm(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", t).split()


def slug(t):
    return "-".join(norm(t))[:80].strip("-")


def q(v):
    return json.dumps(v, ensure_ascii=False)


def titulo(texto):
    palavras = []
    for i, p in enumerate(str(texto or "").strip().split()):
        if i and p.lower() in PARTICULAS:
            palavras.append(p.lower())
        elif not re.search(r"[AEIOUÁÉÍÓÚÂÊÔÃÕaeiou]", p):   # siglas como JHC
            palavras.append(p.upper())
        else:
            palavras.append(p[:1].upper() + p[1:].lower())
    return " ".join(palavras)


def baixar(url, destino=None):
    pedido = urllib.request.Request(url, headers=AGENTE)
    with urllib.request.urlopen(pedido, timeout=120) as r:
        dados = r.read()
    if destino:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(dados)
    return dados


def candidaturas(ano):
    arq = CACHE / f"consulta_cand_{ano}.zip"
    if not arq.exists():
        print(f"Baixando as candidaturas de {ano} do TSE…")
        baixar(CANDIDATOS.format(ano=ano), arq)
    with zipfile.ZipFile(arq) as z:
        with z.open(f"consulta_cand_{ano}_BRASIL.csv") as f:
            return list(csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";"))


def pessoa_de(linha):
    cpf = linha["NR_CPF_CANDIDATO"]
    return cpf if cpf and not cpf.startswith("-") else "nome:" + " ".join(norm(linha["NM_CANDIDATO"])) + ":" + linha["DT_NASCIMENTO"]


def final(linhas):
    """Situação final de uma candidatura (a linha do último turno)."""
    return max(linhas, key=lambda x: int(x["NR_TURNO"] or 1))


def votos_2026():
    """sqcand -> 'votos (pct%)' dos candidatos a governador em 2026 (turno decisivo)."""
    votos = {}
    for uf in NOMES_UF:
        for ele in (ELEICAO_ESTADUAL, ELEICAO_ESTADUAL_T2):
            url = f"{RESULTADOS}/{ele}/dados/{uf.lower()}/{uf.lower()}-c0003-e00{ele}-u.json"
            try:
                d = json.loads(baixar(url))
            except OSError:
                continue
            for cargo in d.get("carg", []):
                for agr in cargo.get("agr", []):
                    for par in agr.get("par", []):
                        for c in par.get("cand", []):
                            if c.get("vap"):
                                votos[c["sqcand"]] = f"{int(c['vap']):,}".replace(",", ".") + f" ({c.get('pvap', '')}%)"
    return votos


def foto_2026(linha):
    if not linha:
        return ""
    ele, abr = (ELEICAO_FEDERAL, "br") if linha["DS_CARGO"] == "PRESIDENTE" else (ELEICAO_ESTADUAL, linha["SG_UF"].lower())
    url = f"{RESULTADOS}/{ele}/fotos/{abr}/{linha['SQ_CANDIDATO']}.jpeg"
    try:
        pedido = urllib.request.Request(url, headers=AGENTE, method="HEAD")
        with urllib.request.urlopen(pedido, timeout=20) as r:
            return url if r.status == 200 else ""
    except OSError:
        return ""


def nome_publico(linhas):
    """Nome pelo qual a pessoa é conhecida: o de urna mais recente (ou o da lista acima, para nomes de uma palavra)."""
    recente = max(linhas, key=lambda x: x["ANO_ELEICAO"])
    civil = set(norm(recente["NM_CANDIDATO"]))
    for l in sorted(linhas, key=lambda x: x["ANO_ELEICAO"], reverse=True):
        urna = l["NM_URNA_CANDIDATO"].strip()
        conhecido = NOMES_CONHECIDOS.get(urna)
        if conhecido and set(norm(conhecido)) - civil - {"junior"} and conhecido not in ("Barbosinha", "Ratinho Júnior", "Zezinho Sobral"):
            print(f"Aviso: o nome '{conhecido}' não bate com o nome civil de {recente['NM_CANDIDATO']}", file=sys.stderr)
        if conhecido:
            return conhecido
        if len(urna.split()) > 1:
            return titulo(urna)
    return titulo(recente["NM_URNA_CANDIDATO"])


def main():
    simular = "--simular" in sys.argv
    hoje = date.today().isoformat()
    c22, c26 = candidaturas(2022), candidaturas(2026)
    avisos = []

    # Governador e vice eleitos em 2022 (eleição ordinária) e estados com suplementar no ciclo
    eleitos22 = [x for x in c22 if x["NM_TIPO_ELEICAO"] == "ELEIÇÃO ORDINÁRIA" and x["DS_SIT_TOT_TURNO"] == "ELEITO"
                 and x["DS_CARGO"] in ("GOVERNADOR", "VICE-GOVERNADOR")]
    titular = {x["SG_UF"]: x for x in eleitos22 if x["DS_CARGO"] == "GOVERNADOR"}
    vice = {x["SG_UF"]: x for x in eleitos22 if x["DS_CARGO"] == "VICE-GOVERNADOR"
            and titular.get(x["SG_UF"], {}).get("NR_CANDIDATO") == x["NR_CANDIDATO"]}
    suplementar = {x["SG_UF"] for x in c22 if x["NM_TIPO_ELEICAO"] == "ELEIÇÃO SUPLEMENTAR" and x["DS_CARGO"] == "GOVERNADOR"}

    por_pessoa26 = {}
    for x in c26:
        por_pessoa26.setdefault(pessoa_de(x), {}).setdefault((x["DS_CARGO"], x["SG_UF"]), []).append(x)

    def candidaturas26(p):
        return {k: final(v) for k, v in por_pessoa26.get(p, {}).items()}

    eleitos26 = {}
    for x in c26:
        if x["DS_CARGO"] == "GOVERNADOR" and x["DS_SIT_TOT_TURNO"] == "ELEITO":
            eleitos26[x["SG_UF"]] = x
    for uf in sorted(set(NOMES_UF) - set(eleitos26)):
        avisos.append(f"{uf}: o TSE ainda não registra governador eleito em 2026; ninguém foi marcado como eleito.")

    pessoas = {}   # chave -> {"linhas": [...], "uf", "cargos": [(cargo, local, situacao, periodo)], "eleicoes": [...]}

    def pessoa(linha):
        k = pessoa_de(linha)
        p = pessoas.setdefault(k, {"chave": k, "linhas": [], "uf": linha["SG_UF"], "cargos": [], "eleicoes": [], "notas": []})
        if linha not in p["linhas"]:
            p["linhas"].append(linha)
        return p

    def cargo(p, *c):
        if c not in p["cargos"]:
            p["cargos"].append(c)

    for uf in sorted(NOMES_UF):
        t, v, e = titular.get(uf), vice.get(uf), eleitos26.get(uf)
        if not t:
            avisos.append(f"{uf}: sem governador eleito em 2022 nos dados do TSE.")
            continue
        pe = pessoa_de(e) if e else None
        if e:
            cargo(pessoa(e), "Governador", uf, "eleito", "2027–2030")
        cand_t = candidaturas26(pessoa_de(t))
        outro = [c for (c, _u) in cand_t if c not in ("GOVERNADOR",)]
        pt = pessoa(t)
        reeleito_t = pe == pessoa_de(t)
        if uf in suplementar:
            avisos.append(f"{uf}: houve eleição suplementar para governador no ciclo 2022 (o mandato de 2022 foi anulado). "
                          f"{titulo(t['NM_URNA_CANDIDATO'])} ficou como ex-governador; confira à mão quem governa hoje.")
            cargo(pt, "Governador", uf, "ex", "2023–2026 (mandato anulado)")
            continue
        if outro:
            cargo(pt, "Governador", uf, "ex", "2023–2026 (renunciou em 2026)")
            pt["notas"].append(f"Renunciou ao governo em 2026 para disputar {outro[0].lower()}.")
            if not v:
                continue
            cand_v = candidaturas26(pessoa_de(v))
            outro_v = [c for (c, _u) in cand_v if c not in ("GOVERNADOR", "VICE-GOVERNADOR")]
            if outro_v:
                avisos.append(f"{uf}: {titulo(t['NM_URNA_CANDIDATO'])} renunciou para disputar outro cargo, mas o vice "
                              f"({titulo(v['NM_URNA_CANDIDATO'])}) também foi candidato a {outro_v[0].lower()}; "
                              "não dá para saber pelos dados do TSE quem assumiu. Confira à mão.")
                continue
            pv = pessoa(v)
            cargo(pv, "Vice-governador", uf, "ex", "2023–2026")
            if pe == pessoa_de(v):
                cargo(pv, "Governador", uf, "atual", "desde 2026")
            else:
                cargo(pv, "Governador", uf, "ex", "2026")
            pv["notas"].append(f"Assumiu o governo em 2026, com a renúncia de {nome_publico([t])}.")
        else:
            cargo(pt, "Governador", uf, "atual" if reeleito_t else "ex", "2023–2026")
        # Vice de 2022 eleito governador em 2026 sem ter assumido (ex.: DF)
        if v and e and pe == pessoa_de(v) and not outro:
            pv = pessoa(v)
            cargo(pv, "Vice-governador", uf, "atual", "2023–2026")

    # Outros cargos para os quais cada uma dessas pessoas foi eleita em 2026, e a tabela de eleições
    votos = votos_2026()
    for p in pessoas.values():
        for (c, uf), l in candidaturas26(p["chave"]).items():
            sit = l["DS_SIT_TOT_TURNO"]
            if sit.startswith("ELEITO") and c in MANDATO_NOVO and c != "GOVERNADOR":
                nome_c, periodo = MANDATO_NOVO[c]
                cargo(p, nome_c, "Brasil" if uf == "BR" else uf, "eleito", periodo)
            p["linhas"].append(l)
        vistos = set()
        for l in sorted(p["linhas"], key=lambda x: (x["ANO_ELEICAO"], x["DS_CARGO"])):
            k = (l["ANO_ELEICAO"], l["DS_CARGO"], l["SG_UF"])
            if k in vistos or l["NM_TIPO_ELEICAO"] != "ELEIÇÃO ORDINÁRIA":
                continue
            vistos.add(k)
            l = final([x for x in p["linhas"] if (x["ANO_ELEICAO"], x["DS_CARGO"], x["SG_UF"]) == k])
            sit = l["DS_SIT_TOT_TURNO"]
            resultado = {"ELEITO": "Eleito", "NÃO ELEITO": "Não eleito", "SUPLENTE": "Suplente", "2º TURNO": "2º turno",
                         "ELEITO POR QP": "Eleito", "ELEITO POR MÉDIA": "Eleito"}.get(sit, sit.title() if sit and not sit.startswith("#") else "Sem resultado")
            nome_cargo = titulo(l["DS_CARGO"]).replace("Vice-Governador", "Vice-governador").replace("Deputado Federal", "Deputado federal") \
                .replace("Deputado Estadual", "Deputado estadual").replace("Deputado Distrital", "Deputado distrital")
            if l["DS_GENERO"] == "FEMININO":
                resultado = resultado.replace("Eleito", "Eleita")
                nome_cargo = re.sub(r"([Gg]overnador|Senador|Deputado)\b", lambda m: m.group(1) + "a" if m.group(1) != "Deputado" else "Deputada", nome_cargo)
            local = "" if l["SG_UF"] == "BR" else f" ({l['SG_UF']})"
            p["eleicoes"].append({"ano": int(l["ANO_ELEICAO"]), "cargo": nome_cargo + local,
                                  "partido": l["SG_PARTIDO"], "votos": votos.get(l["SQ_CANDIDATO"], "") if l["ANO_ELEICAO"] == "2026" else "",
                                  "resultado": resultado, "destaque": resultado.startswith("Eleit") and l["ANO_ELEICAO"] == "2026"})

    # Fichas existentes: liga pelo nome (e estado)
    existentes = {}
    for arq in PASTA.glob("*.md"):
        d, _ = cabecalho.ler(arq.read_text(encoding="utf-8"))
        existentes[arq.stem] = d

    def achar(p):
        chaves = set()
        for l in p["linhas"]:
            chaves |= {" ".join(norm(l["NM_URNA_CANDIDATO"])), " ".join(norm(l["NM_CANDIDATO"]))}
        chaves.add(" ".join(norm(nome_publico(p["linhas"]))))
        tokens = set()
        for l in p["linhas"]:
            tokens |= set(norm(l["NM_URNA_CANDIDATO"])) | set(norm(l["NM_CANDIDATO"]))
        achados = []
        for ident, d in existentes.items():
            if str(d.get("uf") or p["uf"]) != p["uf"]:
                continue
            nome = norm(d.get("nome"))
            urnas = [norm(l["NM_URNA_CANDIDATO"]) for l in p["linhas"]]
            # nome de uma palavra (ex.: "Cleitinho"): só vale para ficha de parlamentar e se for a 1ª palavra do nome de urna
            uma = len(nome) == 1 and d.get("parlamentar") and any(u and u[0] == nome[0] for u in urnas)
            if " ".join(nome) in chaves or (len(nome) >= 2 and set(nome) <= tokens) or uma:
                achados.append(ident)
        return achados

    criadas, atualizadas = [], []
    for p in sorted(pessoas.values(), key=lambda x: (x["uf"], nome_publico(x["linhas"]))):
        nome = nome_publico(p["linhas"])
        achados = achar(p)
        if len(achados) > 1:
            avisos.append(f"{nome} ({p['uf']}): mais de uma ficha parecida ({', '.join(achados)}); nada foi feito.")
            continue
        if achados:
            ident = achados[0]
            arq = PASTA / f"{ident}.md"
            texto = arq.read_text(encoding="utf-8")
            d, _ = cabecalho.ler(texto)
            ja = [(c.get("cargo"), c.get("local"), c.get("situacao"), c.get("periodo")) for c in (d.get("cargos") or []) if isinstance(c, dict)]
            novos = [c for c in p["cargos"] if c not in ja]
            if not novos:
                continue
            linhas = []
            for c in novos:
                linhas += [f"  - cargo: {q(c[0])}", f"    local: {q(c[1])}", f"    situacao: {q(c[2])}", f"    periodo: {q(c[3])}"]
            if re.search(r"^cargos:\s*$", texto, re.M):
                m = re.search(r"^cargos:\s*\n((?:  .*\n)*)", texto, re.M)
                texto = texto[:m.end()] + "\n".join(linhas) + "\n" + texto[m.end():]
            else:
                texto = re.sub(r"^(selos:)", "cargos:\n" + "\n".join(linhas) + r"\n\1", texto, count=1, flags=re.M)
            if not simular:
                arq.write_text(texto, encoding="utf-8", newline="\n")
            atualizadas.append(f"{ident} ← " + "; ".join(f"{c[0]} {c[2]} {c[3]}" for c in novos))
            continue
        ident = slug(nome) or "governador"
        if ident in existentes:
            ident = f"{ident}-{p['uf'].lower()}"
        texto = montar(p, nome, hoje)
        if not simular:
            (PASTA / f"{ident}.md").write_text(texto, encoding="utf-8", newline="\n")
        existentes[ident] = {"nome": nome, "uf": p["uf"]}
        criadas.append(f"{ident} ({p['uf']}): " + "; ".join(f"{c[0]} {c[2]} {c[3]}" for c in p["cargos"]))

    acao = "seriam criadas" if simular else "criadas"
    print(f"{len(criadas)} fichas {acao}:")
    for c in criadas:
        print("  + " + c)
    print(f"{len(atualizadas)} fichas que já existiam ganharam cargos:")
    for c in atualizadas:
        print("  ~ " + c)
    for a in avisos:
        print("Aviso: " + a)


def montar(p, nome, hoje):
    recente = max(p["linhas"], key=lambda x: (x["ANO_ELEICAO"], x["NR_TURNO"]))
    fem = recente["DS_GENERO"] == "FEMININO"
    gov, vice_t = ("Governadora", "Vice-governadora") if fem else ("Governador", "Vice-governador")
    uf = p["uf"]
    de_uf = f"{DE_UF.get(uf, 'de')} {NOMES_UF.get(uf, uf)}"
    sit = {c[2] for c in p["cargos"] if c[0] == "Governador"}
    eleito = "eleita" if fem else "eleito"
    if "atual" in sit and "eleito" in sit:
        curto, subtitulo = f"{gov} {eleito} para 2027–2030", f"{gov} {de_uf} · {eleito} em 2026 para o mandato 2027–2030"
    elif "atual" in sit:
        curto, subtitulo = gov, f"{gov} {de_uf}"
    elif "eleito" in sit:
        curto, subtitulo = f"{gov} {eleito}", f"{gov} {eleito} {de_uf} em 2026 · mandato 2027–2030"
    else:
        curto = f"Ex-{gov.lower()}"
        periodo = next((c[3] for c in p["cargos"] if c[0] == "Governador"), "")
        subtitulo = f"Ex-{gov.lower()} {de_uf} ({periodo})"
    if any(c[0] == "Vice-governador" and c[2] == "atual" for c in p["cargos"]):
        subtitulo = f"{vice_t} {de_uf} · " + subtitulo
    partido = recente["SG_PARTIDO"]
    selos = []
    if "eleito" in sit:
        selos += [(f"{eleito.capitalize()} em 2026", True), ("Mandato 2027–2030", False)]
    if "atual" in sit:
        selos.append(("No cargo", not selos))
    if not sit - {"ex"} and sit:
        selos.append((f"Ex-{gov.lower()}", True))
    dados = [("Nome completo", titulo(recente["NM_CANDIDATO"])), ("Partido atual", partido),
             ("Estado", f"{NOMES_UF.get(uf, uf)} ({uf})")]
    nasc = recente.get("DT_NASCIMENTO", "")
    if re.match(r"\d{2}/\d{2}/\d{4}$", nasc):
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
                 "novembro", "dezembro"]
        dia, mes, ano = nasc.split("/")
        dados.append(("Nascimento", f"{int(dia)} de {meses[int(mes) - 1]} de {ano}"))
    foto = foto_2026(next((l for l in p["linhas"] if l["ANO_ELEICAO"] == "2026"), None))
    iniciais = "".join(w[0] for w in [x for x in nome.split() if x.lower() not in PARTICULAS][:1] +
                       [x for x in nome.split() if x.lower() not in PARTICULAS][1:][-1:]).upper()
    l = ["---", f"nome: {q(nome)}", f"iniciais: {q(iniciais)}", f"foto: {q(foto)}", f"categoria: {q('Governador')}",
         f"cargo_curto: {q(curto)}", f"partido: {q(partido)}", f"uf: {q(uf)}", f"chamada: {q('')}",
         f"subtitulo: {q(subtitulo)}", "incompleta: true", f"atualizado: {q(hoje)}", "cargos:"]
    for c in p["cargos"]:
        l += [f"  - cargo: {q(c[0])}", f"    local: {q(c[1])}", f"    situacao: {q(c[2])}", f"    periodo: {q(c[3])}"]
    l.append("selos:")
    for t, dst in selos:
        l += [f"  - texto: {q(t)}", f"    destaque: {'true' if dst else 'false'}"]
    l.append("dados:")
    for r, v in dados:
        l += [f"  - rotulo: {q(r)}", f"    valor: {q(v)}"]
    l.append("eleicoes:" if p["eleicoes"] else "eleicoes: []")
    for e in sorted(p["eleicoes"], key=lambda x: x["ano"]):
        l += [f"  - ano: {e['ano']}", f"    cargo: {q(e['cargo'])}", f"    partido: {q(e['partido'])}", f"    votos: {q(e['votos'])}",
              f"    resultado: {q(e['resultado'])}", f"    destaque: {'true' if e['destaque'] else 'false'}"]
    l += [f"nota_eleicoes: {q('Votos de 2026 no turno decisivo, segundo o TSE. Votos de 2022 ainda não informados.')}", "---", ""]
    if p["notas"]:
        l += ["## Trajetória", ""] + [f"- **2026:** {n}" for n in p["notas"]] + [""]
    l += ["## Fontes", "",
          "- [Candidaturas de 2022 — TSE, Portal de Dados Abertos](https://dadosabertos.tse.jus.br/dataset/candidatos-2022)",
          "- [Candidaturas de 2026 — TSE, Portal de Dados Abertos](https://dadosabertos.tse.jus.br/dataset/candidatos-2026)",
          "- [Resultados das eleições de 2026 — TSE](https://resultados.tse.jus.br/oficial/app/index.html)"]
    return "\n".join(l) + "\n"


if __name__ == "__main__":
    main()
