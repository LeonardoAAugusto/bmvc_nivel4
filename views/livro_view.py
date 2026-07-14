"""
LivroView
---------
É a única camada que sabe transformar objetos Livro/StatusLeitura em
fragmentos de HTML (fichas, opções do <select>). ContextoLista e
ContextoFormulario são os objetos que a View genérica (view.py) usa
para preencher os templates.
"""

from models.livro import StatusLeitura


class ContextoLista:
    def __init__(self, total: int, fichas_html: str, usuario_nome: str):
        self._total = total
        self._fichas_html = fichas_html
        self._usuario_nome = usuario_nome

    def placeholders(self) -> list:
        return [
            ("total", str(self._total)),
            ("fichas", self._fichas_html),
            ("usuario_nome", self._usuario_nome),
        ]


class ContextoFormulario:
    def __init__(
        self,
        titulo_pagina: str,
        acao_form: str,
        texto_botao: str,
        titulo_val: str,
        autor_val: str,
        genero_val: str,
        nota_val: str,
        opcoes_status_html: str,
    ):
        self._titulo_pagina = titulo_pagina
        self._acao_form = acao_form
        self._texto_botao = texto_botao
        self._titulo_val = titulo_val
        self._autor_val = autor_val
        self._genero_val = genero_val
        self._nota_val = nota_val
        self._opcoes_status_html = opcoes_status_html

    def placeholders(self) -> list:
        return [
            ("titulo_pagina", self._titulo_pagina),
            ("acao_form", self._acao_form),
            ("texto_botao", self._texto_botao),
            ("titulo_val", self._titulo_val),
            ("autor_val", self._autor_val),
            ("genero_val", self._genero_val),
            ("nota_val", self._nota_val),
            ("opcoes_status", self._opcoes_status_html),
        ]


class LivroView:
    """Métodos estáticos que sabem desenhar HTML a partir de objetos do Model."""

    @staticmethod
    def renderizar_ficha(livro) -> str:
        estrelas_html = "".join(
            f"<span class='estrela {'estrela--cheia' if estrela.preenchida else ''}'>&#9733;</span>"
            for estrela in livro.nota.estrelas()
        )
        return f"""
        <article class="ficha">
          <span class="ficha__selo ficha__selo--{livro.status.classe_css}">{livro.status.codigo}</span>
          <h3 class="ficha__titulo">{livro.titulo}</h3>
          <p class="ficha__autor">{livro.autor}</p>
          <p class="ficha__genero">{livro.genero}</p>
          <div class="ficha__estrelas">{estrelas_html}</div>
          <div class="ficha__acoes">
            <a href="/livros/editar/{livro.id}" class="botao botao--secundario">editar</a>
            <form action="/livros/deletar/{livro.id}" method="POST" class="form-inline js-form-remover">
              <button type="submit" class="botao botao--perigo">remover</button>
            </form>
          </div>
        </article>
        """

    @staticmethod
    def renderizar_lista(livros: list) -> str:
        if not livros:
            return "<p class='vazio'>Nenhum livro cadastrado ainda. Que tal adicionar o primeiro?</p>"
        return "".join(LivroView.renderizar_ficha(livro) for livro in livros)

    @staticmethod
    def renderizar_opcoes_status(atual) -> str:
        return "".join(
            f"<option value='{status.codigo}' {'selected' if status == atual else ''}>{status.codigo}</option>"
            for status in StatusLeitura.TODOS
        )
