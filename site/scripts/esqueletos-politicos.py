"""Cria na Wiki uma ficha-esqueleto para cada parlamentar em exercício (dados/parlamentares.json).

    python scripts/esqueletos-politicos.py            # cria as fichas que faltam
    python scripts/esqueletos-politicos.py --simular  # só mostra o que faria

Cada deputado federal, senador e deputado estadual ou distrital ganha conteudo/politicos/<id>.md com o que os dados
oficiais trazem (nome, partido, estado, casa, foto e página oficial) e o campo `parlamentar`, que liga a ficha ao
registro de contatos: a página da ficha mostra e-mail, telefone, gabinete e redes lidos na hora de
dados/parlamentares.json, então eles ficam em dia sempre que `scripts/parlamentares.py` atualizar os contatos.

O texto (Resumo, Trajetória, Atuação, Posições, Controvérsias) fica para a redação escrever pelo editor. Enquanto a
ficha não tiver Resumo, a Wiki a mostra como "ficha em construção".

Nunca sobrescreve uma ficha que já existe. Uma ficha escrita à mão para alguém que é parlamentar (mesmo nome e
estado) só ganha a linha `parlamentar:`. Rode de novo depois de atualizar os contatos para criar as fichas de quem
assumiu; quem saiu continua na Wiki e aparece listado no fim, para a redação decidir.
"""
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import cabecalho  # noqa: E402

PASTA = RAIZ / "conteudo" / "politicos"
CONTATOS = RAIZ / "dados" / "parlamentares.json"

NOMES_UF = {"AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
            "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão", "MG": "Minas Gerais",
            "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco",
            "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte", "RO": "Rondônia",
            "RR": "Roraima", "RS": "Rio Grande do Sul", "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo",
            "TO": "Tocantins"}
# Preposição antes do nome do estado ("por São Paulo", "pelo Acre", "pela Bahia")
POR_UF = {"AC": "pelo", "AL": "por", "AM": "pelo", "AP": "pelo", "BA": "pela", "CE": "pelo", "DF": "pelo",
          "ES": "pelo", "GO": "por", "MA": "pelo", "MG": "por", "MS": "por", "MT": "por", "PA": "pelo", "PB": "pela",
          "PE": "por", "PI": "pelo", "PR": "pelo", "RJ": "pelo", "RN": "pelo", "RO": "por", "RR": "por", "RS": "pelo",
          "SC": "por", "SE": "por", "SP": "por", "TO": "pelo"}
CASAS = {"camara": ("Deputado federal", "Câmara dos Deputados"), "senado": ("Senador", "Senado Federal")}


def slug(texto, limite=80):
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:limite].strip("-")


def chave_nome(texto):
    return slug(texto, 200)


def iniciais(nome):
    partes = [p for p in re.split(r"\s+", nome or "") if p and p[0].isalpha()
              and p.lower().strip(".") not in ("da", "de", "do", "das", "dos", "e", "dr", "dra")]
    if not partes:
        return ""
    return (partes[0][0] + (partes[-1][0] if len(partes) > 1 else "")).upper()


def ref_de(p):
    return f"{p['casa']}-{p['id']}" if p["casa"] != "estadual" else f"estadual-{p['id']}"


def q(v):
    return json.dumps(str(v), ensure_ascii=False)


def montar(p, hoje):
    uf, casa = p.get("uf") or "", p["casa"]
    if casa == "estadual":
        categoria = "Deputado distrital" if uf == "DF" else "Deputado estadual"
        nome_casa = p.get("assembleia") or ("Câmara Legislativa do Distrito Federal" if uf == "DF"
                                            else f"Assembleia Legislativa ({uf})")
        curto = "Câmara Legislativa do DF" if uf == "DF" else "Assembleia Legislativa"
    else:
        categoria, nome_casa = CASAS[casa]
        curto = nome_casa
    partido = p.get("partido") or ""
    # Frases neutras (sem "o deputado"/"a deputada"): os dados oficiais não dizem o gênero
    subtitulo = f"Mandato na {nome_casa}" if nome_casa.startswith(("Câmara", "Assembleia")) else f"Mandato no {nome_casa}"
    if casa != "estadual" and uf:
        subtitulo += f" {POR_UF.get(uf, 'por')} {NOMES_UF.get(uf, uf)}"
    if partido:
        subtitulo += f" · {partido}"
    dados = [("Nome parlamentar", p.get("nome", "")), ("Casa", nome_casa)]
    if uf:
        dados.append(("Estado", f"{NOMES_UF.get(uf, uf)} ({uf})"))
    if partido:
        dados.append(("Partido atual", partido))
    linhas = ["---",
              f"nome: {q(p.get('nome', ''))}",
              f"iniciais: {q(iniciais(p.get('nome', '')))}",
              f"foto: {q(p.get('foto') or '')}",
              f"categoria: {q(categoria)}",
              f"cargo_curto: {q(curto)}",
              f"partido: {q(partido)}",
              f"uf: {q(uf)}",
              f"chamada: {q('')}",
              f"subtitulo: {q(subtitulo)}",
              f"parlamentar: {q(ref_de(p))}",
              f"atualizado: {q(hoje)}",
              "selos:",
              f"  - texto: {q('Mandato em exercício')}",
              "    destaque: true",
              "dados:"]
    for rotulo, valor in dados:
        linhas += [f"  - rotulo: {q(rotulo)}", f"    valor: {q(valor)}"]
    linhas += ["eleicoes: []", f"nota_eleicoes: {q('')}", "---", ""]
    fontes = []
    if p.get("pagina"):
        fontes.append(f"- [Página oficial — {nome_casa}]({p['pagina']})")
    if fontes:
        linhas += ["## Fontes", ""] + fontes
    return "\n".join(linhas).rstrip() + "\n"


def main():
    simular = "--simular" in sys.argv
    hoje = date.today().isoformat()
    parlamentares = json.loads(CONTATOS.read_text(encoding="utf-8"))["parlamentares"]
    PASTA.mkdir(parents=True, exist_ok=True)

    existentes = {}          # id do arquivo -> (dados, texto)
    por_ref, por_nome = {}, {}
    for arq in sorted(PASTA.glob("*.md")):
        texto = arq.read_text(encoding="utf-8")
        dados, _ = cabecalho.ler(texto)
        existentes[arq.stem] = (dados, texto)
        if dados.get("parlamentar"):
            por_ref[str(dados["parlamentar"])] = arq.stem
        por_nome.setdefault(chave_nome(dados.get("nome")), []).append(arq.stem)

    usados = set(existentes)
    ordem = {"senado": 0, "camara": 1, "estadual": 2}
    criadas, ligadas, atuais = 0, [], set()
    for p in sorted(parlamentares, key=lambda x: (ordem.get(x["casa"], 9), chave_nome(x.get("nome")), x.get("uf") or "")):
        ref = ref_de(p)
        atuais.add(ref)
        if ref in por_ref:
            continue
        # Ficha escrita à mão para esta pessoa (mesmo nome; mesmo estado, se a ficha informar): só liga
        candidatos = [i for i in por_nome.get(chave_nome(p.get("nome")), [])
                      if not existentes.get(i, ({}, ""))[0].get("parlamentar")
                      and str(existentes[i][0].get("uf") or p.get("uf")) == str(p.get("uf"))]
        if candidatos:
            ident = candidatos[0]
            dados, texto = existentes[ident]
            novo = re.sub(r'^(uf:.*)$', lambda m: m.group(1) + "\nparlamentar: " + q(ref), texto, count=1, flags=re.M)
            if novo == texto:
                novo = texto.replace("\n---", "\nparlamentar: " + q(ref) + "\n---", 1)
            if not simular:
                (PASTA / f"{ident}.md").write_text(novo, encoding="utf-8", newline="\n")
            existentes[ident] = (dict(dados, parlamentar=ref), novo)
            por_ref[ref] = ident
            ligadas.append(f"{ident} ← {p['nome']} ({p['casa']}, {p.get('uf')})")
            continue
        base = slug(p.get("nome")) or "parlamentar"
        uf = (p.get("uf") or "").lower()
        opcoes = [base, f"{base}-{uf}", f"{base}-{uf}-{p['casa']}"]
        ident = next((o for o in opcoes if o not in usados), None)
        n = 2
        while ident is None:
            ident = f"{base}-{uf}-{n}" if f"{base}-{uf}-{n}" not in usados else None
            n += 1
        usados.add(ident)
        por_ref[ref] = ident
        criadas += 1
        if not simular:
            (PASTA / f"{ident}.md").write_text(montar(p, hoje), encoding="utf-8", newline="\n")

    sairam = sorted(i for r, i in por_ref.items() if r not in atuais)
    acao = "seriam criadas" if simular else "criadas"
    print(f"{criadas} fichas-esqueleto {acao} em {PASTA.relative_to(RAIZ)}")
    for linha in ligadas:
        print(f"Ligada à ficha existente: {linha}")
    if sairam:
        print(f"{len(sairam)} fichas de quem não está mais na lista de parlamentares em exercício:")
        for i in sairam:
            print(f"  - {i}")
    if not simular and criadas:
        print("Rode scripts/gerar-indice.py (ou abra o site pelo servidor local) para atualizar a Wiki.")


if __name__ == "__main__":
    main()
