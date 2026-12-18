"""Monta a versão publicável do site na pasta _site/.

    python scripts/publicar.py

O que faz:
- refaz os índices de dados/ (scripts/gerar-indice.py);
- copia para _site/ só o que o público usa: as páginas, js/, dados/, conteudo/, imagens/, logos/ e arquivos/;
- leva o editor (editor/) no modo público: no site publicado ele não grava nada, abre o GitHub com a mudança pronta
  para virar um pull request (ver editor/editor.js). Ficam de fora os Mapas do Movimento (editor/mapas/) e a tela de
  login do editor online (editor/entrar.html). O Gerador de imagens vai junto, com o seu motor (js/motor/);
- deixa de fora os scripts, o .github e os textos de documentação.

Todos os dossiês são publicados, inclusive os que ainda estão com o texto-modelo do editor.

A pasta _site/ pode ir para qualquer hospedagem de site estático (GitHub Pages, Netlify, Cloudflare Pages,
um servidor comum). O GitHub Actions (.github/workflows/publicar-site.yml) usa este mesmo script.
"""

import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "_site"

PASTAS = ["js", "dados", "conteudo", "imagens", "logos", "arquivos"]
# js/motor/ (motor do Gerador de imagens, em WebAssembly) vai junto: o gerador também funciona no editor publicado
IGNORAR = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "Thumbs.db", "desktop.ini")

def copiar_editor_publico():
    """editor/ no modo público: sem os Mapas do Movimento e sem o login do editor online."""
    destino = SAIDA / "editor"
    shutil.copytree(RAIZ / "editor", destino, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "mapas", "entrar.html"))
    pagina = destino / "index.html"
    html = pagina.read_text(encoding="utf-8")
    html = html.replace('  <link rel="stylesheet" href="mapas/mapas.css">\n', "")
    html = html.replace('  <script src="mapas/mapas.js"></script>\n', "")
    marca = '<script src="editor.js"></script>'
    if marca not in html:
        sys.exit("publicar.py: não achei editor.js em editor/index.html para ligar o modo público")
    html = html.replace(marca, "<script>window.TC_EDITOR_PUBLICO = true;</script>\n  " + marca)
    pagina.write_text(html, encoding="utf-8")


def main():
    subprocess.run([sys.executable, str(RAIZ / "scripts" / "gerar-indice.py")], check=True)

    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir()

    for pagina in sorted(RAIZ.glob("*.html")):
        shutil.copy2(pagina, SAIDA / pagina.name)
    for pasta in PASTAS:
        if (RAIZ / pasta).exists():
            shutil.copytree(RAIZ / pasta, SAIDA / pasta, ignore=IGNORAR)

    copiar_editor_publico()

    # Sem isto, o GitHub Pages passaria o site pelo Jekyll quando publicado a partir de um branch.
    (SAIDA / ".nojekyll").write_text("", encoding="utf-8")
    (SAIDA / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")

    arquivos = [a for a in SAIDA.rglob("*") if a.is_file()]
    tamanho = sum(a.stat().st_size for a in arquivos) / 1024 / 1024
    print(f"Site pronto em {SAIDA.relative_to(RAIZ)}/: {len(arquivos)} arquivos, {tamanho:.1f} MB")


if __name__ == "__main__":
    main()
