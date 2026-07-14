"""
LivroController
-----------------
CRUD de livros, recebendo sempre uma Requisicao. Não precisa mais
avisar nada em tempo real "empurrando" para o navegador: quem quiser
saber se algo mudou simplesmente pergunta, chamando `fragmento()`
(GET /livros/parcial) de tempos em tempos — é o próprio main.js que
faz esse polling, sem nenhuma infraestrutura extra aqui no Controller.

`fragmento()` devolve só o pedaço de HTML da estante (as fichas), que
o main.js troca no DOM quando percebe que o conteúdo mudou.
"""

from request_handler import RespostaHtml, Redirecionamento, Requisicao
from models.livro import StatusLeitura, Nota
from views.livro_view import LivroView, ContextoLista, ContextoFormulario


class LivroController:
    def __init__(self, view, livro_repository):
        self._view = view
        self._livros = livro_repository

    def index(self, requisicao: Requisicao):
        livros = self._livros.listar()
        fichas_html = LivroView.renderizar_lista(livros)
        contexto = ContextoLista(len(livros), fichas_html, requisicao.usuario.nome)
        return RespostaHtml(self._view.render("livros/lista.html", contexto))

    def fragmento(self, requisicao: Requisicao):
        """Só o fragmento das fichas — o cliente busca isso periodicamente
        (polling) para saber se a estante mudou, sem precisar de WebSocket."""
        return RespostaHtml(LivroView.renderizar_lista(self._livros.listar()))

    def novo(self, requisicao: Requisicao):
        contexto = ContextoFormulario(
            titulo_pagina="Novo livro",
            acao_form="/livros/criar",
            texto_botao="Adicionar",
            titulo_val="",
            autor_val="",
            genero_val="",
            nota_val="0",
            opcoes_status_html=LivroView.renderizar_opcoes_status(StatusLeitura.QUERO_LER),
        )
        return RespostaHtml(self._view.render("livros/form.html", contexto))

    def criar(self, requisicao: Requisicao):
        formulario = requisicao.formulario
        self._livros.criar(
            titulo=formulario.obter("titulo"),
            autor=formulario.obter("autor"),
            genero=formulario.obter("genero"),
            status=StatusLeitura.por_codigo(formulario.obter("status")),
            nota=Nota(formulario.obter("nota", 0)),
        )
        return Redirecionamento("/livros?ok=1")

    def editar(self, requisicao: Requisicao):
        id_livro = requisicao.parametros.obter("id")
        livro = self._livros.buscar(id_livro)
        contexto = ContextoFormulario(
            titulo_pagina="Editar livro",
            acao_form=f"/livros/atualizar/{livro.id}",
            texto_botao="Salvar alterações",
            titulo_val=livro.titulo,
            autor_val=livro.autor,
            genero_val=livro.genero,
            nota_val=str(livro.nota.valor),
            opcoes_status_html=LivroView.renderizar_opcoes_status(livro.status),
        )
        return RespostaHtml(self._view.render("livros/form.html", contexto))

    def atualizar(self, requisicao: Requisicao):
        id_livro = requisicao.parametros.obter("id")
        formulario = requisicao.formulario
        self._livros.atualizar(
            id_livro,
            titulo=formulario.obter("titulo"),
            autor=formulario.obter("autor"),
            genero=formulario.obter("genero"),
            status=StatusLeitura.por_codigo(formulario.obter("status")),
            nota=Nota(formulario.obter("nota", 0)),
        )
        return Redirecionamento("/livros?ok=1")

    def deletar(self, requisicao: Requisicao):
        id_livro = requisicao.parametros.obter("id")
        self._livros.deletar(id_livro)
        return Redirecionamento("/livros?ok=1")
