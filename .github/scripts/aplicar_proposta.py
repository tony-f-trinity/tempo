"""Aplica no repositório uma proposta enviada pelo editor público (site/editor/ no GitHub Pages).

Roda dentro da Action .github/workflows/propostas.yml quando alguém da equipe marca a issue com o rótulo
"aprovar". Lê a issue do evento (GITHUB_EVENT_PATH), nunca de texto colado no comando, e só mexe em
site/conteudo/<tipo>/<id>.md (e em site/imagens/materias/, para fotos arrastadas para a issue).

O corpo da issue, montado por editor/editor.js (corpoProposta), tem:
  <!-- tc-proposta {"acao": "salvar"|"apagar", "tipo": "noticias", "id": "...", "novo": true|false} -->
  e, para "salvar", o arquivo Markdown inteiro num bloco ````markdown ... ````.
Quem revisa pode editar a issue antes de aprovar (ajustar a data, o destaque, o texto): vale o corpo do momento
em que o rótulo é posto.

Saídas: grava em $RUNNER_TEMP/mensagem.txt a mensagem do commit e em $RUNNER_TEMP/resposta.md o comentário que
vai para a issue. Se algo estiver errado, sai com erro e explica o motivo em $RUNNER_TEMP/resposta.md.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CONTEUDO = RAIZ / "site" / "conteudo"
IMAGENS = RAIZ / "site" / "imagens" / "materias"
TEMP = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
MAX_TEXTO = 300_000
MAX_IMAGEM = 10 * 1024 * 1024
TIPOS_IMAGEM = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/gif": "gif"}
RE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,119}$")
RE_ANEXO = re.compile(r"https://github\.com/user-attachments/assets/[0-9a-fA-F-]{20,}")


class Recusa(Exception):
    pass


def ler_proposta(corpo):
    m = re.search(r"<!--\s*tc-proposta\s+(\{.*?\})\s*-->", corpo, re.S)
    if not m:
        raise Recusa("a issue não tem o marcador `tc-proposta` (ela não foi aberta pelo editor do site).")
    try:
        meta = json.loads(m.group(1))
    except ValueError:
        raise Recusa("o marcador `tc-proposta` está corrompido.")
    acao, tipo, ident = meta.get("acao"), meta.get("tipo"), meta.get("id")
    if acao not in ("salvar", "apagar"):
        raise Recusa("ação desconhecida no marcador.")
    tipos = {p.name for p in CONTEUDO.iterdir() if p.is_dir()}
    if tipo not in tipos:
        raise Recusa(f"tipo de conteúdo desconhecido: `{tipo}`.")
    if not isinstance(ident, str) or not RE_ID.match(ident):
        raise Recusa("o endereço (id) do arquivo é inválido.")
    return acao, tipo, ident, bool(meta.get("novo")), corpo[m.end():]


def ler_bloco(resto):
    """Devolve (texto do bloco ```markdown, corpo fora do bloco)."""
    m = re.search(r"^(`{3,})markdown[ \t]*\r?\n(.*?)\r?\n\1[ \t]*$", resto, re.S | re.M)
    if not m:
        raise Recusa("não achei o texto do arquivo (o bloco que começa com ````markdown).")
    texto = m.group(2).replace("\r\n", "\n")
    if len(texto) > MAX_TEXTO:
        raise Recusa("o texto é grande demais.")
    if not texto.startswith("---\n") or "\n---" not in texto[4:]:
        raise Recusa("o texto não começa com o cabeçalho `---` do editor (talvez tenha sido cortado ao colar).")
    return texto, resto[:m.start()] + resto[m.end():]


def baixar_imagem(url, base):
    pedido = urllib.request.Request(url, headers={"User-Agent": "tempo-propostas"})
    try:
        with urllib.request.urlopen(pedido, timeout=30) as r:
            tipo = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            dados = r.read(MAX_IMAGEM + 1)
    except OSError as e:
        raise Recusa(f"não consegui baixar a imagem {url} ({e}).")
    if tipo not in TIPOS_IMAGEM:
        raise Recusa(f"o anexo {url} não é uma imagem JPG, PNG, WebP ou GIF.")
    if len(dados) > MAX_IMAGEM:
        raise Recusa(f"a imagem {url} passa de 10 MB.")
    IMAGENS.mkdir(parents=True, exist_ok=True)
    ext, n = TIPOS_IMAGEM[tipo], 1
    destino = IMAGENS / f"{base}.{ext}"
    while destino.exists():
        n += 1
        destino = IMAGENS / f"{base}-{n}.{ext}"
    destino.write_bytes(dados)
    return "imagens/materias/" + destino.name


def tem_foto(texto):
    cab = texto[:texto.index("\n---", 4)]
    m = re.search(r'^foto:[ \t]*(.*)$', cab, re.M)
    return bool(m and m.group(1).strip() not in ('', '""', "''"))


def trocar_foto(texto, caminho):
    """Põe o caminho no campo foto: do cabeçalho (vazio ou ausente)."""
    fim = texto.index("\n---", 4)
    cab, resto = texto[:fim], texto[fim:]
    m = re.search(r'^foto:[ \t]*(.*)$', cab, re.M)
    linha = f'foto: "{caminho}"'
    cab = cab[:m.start()] + linha + cab[m.end():] if m else cab + "\n" + linha
    return cab + resto


def titulo_de(texto):
    m = re.search(r'^(?:titulo|nome):[ \t]*"?(.*?)"?[ \t]*$', texto, re.M)
    return m.group(1) if m else ""


def main():
    evento = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    issue = evento["issue"]
    numero, autor = issue["number"], issue["user"]["login"]
    revisor = evento.get("sender", {}).get("login", "")
    acao, tipo, ident, novo, resto = ler_proposta((issue.get("body") or "").replace("\r\n", "\n"))
    pasta = CONTEUDO / tipo
    arquivo = pasta / f"{ident}.md"
    rel = arquivo.relative_to(RAIZ).as_posix()

    if acao == "apagar":
        if not arquivo.exists():
            raise Recusa(f"`{rel}` não existe mais.")
        subprocess.run(["git", "rm", "-q", str(arquivo)], check=True, cwd=RAIZ)
        resumo = f"Remove {tipo}/{ident}"
        resposta = f"Aprovado por @{revisor}: `{rel}` saiu do site. Obrigado, @{autor}!"
    else:
        texto, fora = ler_bloco(resto)
        if novo:
            base, n = ident, 1
            while arquivo.exists():
                n += 1
                ident = f"{base}-{n}"
                arquivo = pasta / f"{ident}.md"
            rel = arquivo.relative_to(RAIZ).as_posix()
        elif not arquivo.exists():
            raise Recusa(f"a correção é para `{rel}`, que não existe mais.")
        # Fotos arrastadas para a issue: baixa para imagens/materias/ e troca o link pelo caminho do site
        avisos, baixadas = [], {}
        for url in dict.fromkeys(RE_ANEXO.findall(texto)):
            baixadas[url] = baixar_imagem(url, ident)
            texto = texto.replace(url, baixadas[url])
        anexos_fora = [u for u in dict.fromkeys(RE_ANEXO.findall(fora)) if u not in baixadas]
        if anexos_fora:
            if tipo == "noticias":
                if tem_foto(texto):
                    avisos.append("A matéria já tinha foto (campo `foto`); a imagem anexada não foi usada.")
                else:
                    caminho = baixar_imagem(anexos_fora[0], ident)
                    texto = trocar_foto(texto, caminho)
                    avisos.append(f"Foto da matéria: `site/{caminho}`.")
                if len(anexos_fora) > 1:
                    avisos.append("Só a primeira imagem anexada fora do texto foi usada.")
            else:
                avisos.append("As imagens anexadas fora do texto foram ignoradas (só matérias têm foto).")
        if not texto.endswith("\n"):
            texto += "\n"
        pasta.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8", newline="\n")
        resumo = ("Nova: " if novo else "Corrige: ") + (titulo_de(texto) or f"{tipo}/{ident}")
        resposta = (f"Aprovado por @{revisor} e publicado em `{rel}`. Obrigado, @{autor}! "
                    "O site é atualizado em alguns minutos.")
        if avisos:
            resposta += "\n\n" + "\n".join("- " + a for a in avisos)

    (TEMP / "mensagem.txt").write_text(
        f"{resumo[:120]}\n\nProposta #{numero}, de @{autor}, aprovada por @{revisor} (editor público).\n",
        encoding="utf-8")
    (TEMP / "resposta.md").write_text(resposta + "\n", encoding="utf-8")
    print(rel)


if __name__ == "__main__":
    try:
        main()
    except Recusa as e:
        (TEMP / "resposta.md").write_text(
            f"Não consegui aplicar esta proposta: {e}\n\nCorrija a issue (pode editar o texto dela) e ponha o "
            "rótulo `aprovar` de novo.\n", encoding="utf-8")
        print(f"Recusada: {e}", file=sys.stderr)
        sys.exit(1)
