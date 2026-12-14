# Tempo Continuum

Site do Tempo Continuum: notícias, fichas de políticos, votações do e-Cidadania, streaming, dossiês, cursos e
ferramentas de tecnologia cívica. É um site estático, publicado no GitHub Pages.

## Pastas

| Pasta | O que é |
|---|---|
| [`site/`](site/) | O site (páginas, `js/`, `dados/`, `conteudo/`, imagens) e o editor local (`site/editor/`). Veja [site/README.md](site/README.md). |
| [`motor-imagens/`](motor-imagens/) | Código em Rust do motor do Gerador de imagens. Compilado, vai para `site/js/motor/`. Veja [motor-imagens/README.md](motor-imagens/README.md). |
| [`.github/workflows/`](.github/workflows/) | Publicação automática no GitHub Pages e aplicação das propostas aprovadas do editor público. |
| `LEIA-ME.md`, `tempocontinuum.code-workspace` | Guia e espaço de trabalho do VS Code. |

## Publicação no GitHub Pages

1. No GitHub: **Settings › Pages › Build and deployment › Source = "GitHub Actions"** (uma vez só).
2. Cada push no `main` que mude algo em `site/` roda [`publicar-site.yml`](.github/workflows/publicar-site.yml):
   ele executa `site/scripts/publicar.py`, que refaz os índices de `site/dados/` e monta `site/_site/` só com o
   que é público. Os scripts e a documentação ficam de fora; o editor (`site/editor/`) vai em modo público.
3. O endereço fica em `https://<usuário>.github.io/<repositório>/`. Todos os caminhos do site são relativos,
   então ele funciona nesse subcaminho sem ajustes.

No GitHub Pages, o editor de matérias (`site/editor/`) funciona em **modo público**: não grava nada e transforma
cada mudança numa issue no GitHub; quando a equipe põe o rótulo `aprovar`, a Action
[`propostas.yml`](.github/workflows/propostas.yml) grava e publica (ver [site/README.md](site/README.md)). Para gravar direto, use o
editor local, com o servidor (`site/scripts/servidor.py`), e publique com um push.

## Rodar no computador

```
python3 site/scripts/servidor.py
```

Site em http://localhost:8000/ e editor em http://localhost:8000/editor/.

Para ver exatamente o que vai para o GitHub Pages:

```
python3 site/scripts/publicar.py
python3 -m http.server 8000 --directory site/_site
```

## Editor online (ramo `editor-online`, em teste)

O mesmo editor, num servidor na internet, para os voluntários escreverem de casa. Nada muda no modo local.

- Rodar: `python3 site/scripts/servidor.py --online --ramo main` atrás de um proxy com HTTPS (Caddy, nginx).
- Login: cada voluntário tem usuário e senha próprios em `privado/usuarios.json` (fora do git; só o hash PBKDF2 da
  senha). Criar ou trocar senha: `python3 site/scripts/usuarios.py adicionar <usuario> [--revisor]`; tirar:
  `python3 site/scripts/usuarios.py remover <usuario>`. Sessão de 12 horas (cookie HttpOnly e Secure); 5 senhas
  erradas travam o login daquele endereço por 10 minutos.
- Revisão antes de publicar: salvar, apagar ou enviar imagem muda só o servidor (a mudança fica pendente, com o nome
  de quem editou). No editor, o botão **Publicar** lista as pendências; quem é revisor
  (`python3 site/scripts/usuarios.py revisor <usuario> sim`) pode descartar cada uma ou publicar tudo, num commit só
  com o nome do revisor e de quem editou cada item, e push para o ramo configurado.
- Segurança: no modo online, `site/local/`, `site/scripts/` e a rota `/api/local` ficam fechadas para a internet.
- Mapas do Movimento (`site/editor/mapas/`): ferramenta do editor, no git. Salvar o texto de um mapa (`plano-tc.md`,
  `plano.md`) também vira pendência e vai para o GitHub quando um revisor publica.
- Código: `site/scripts/online.py` (login, sessões, git), `site/scripts/usuarios.py`, `site/editor/entrar.html` e
  poucas linhas em `servidor.py` e `editor/editor.js`.
