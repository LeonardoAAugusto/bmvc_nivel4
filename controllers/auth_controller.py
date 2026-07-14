"""
AutenticacaoController
------------------------
Login/logout. Recebe sempre uma Requisicao (nunca form dict solto) e
devolve sempre RespostaHtml ou Redirecionamento (nunca dict
{"redirect":..., "set_cookie":...} solto). Quem cria/derruba sessão é
o GerenciadorSessoes injetado — não um dict global.
"""

from request_handler import RespostaHtml, Redirecionamento, CookieSessao, Requisicao
from views.auth_view import ContextoLogin


class AutenticacaoController:
    def __init__(self, view, usuario_repository, gerenciador_sessoes):
        self._view = view
        self._usuarios = usuario_repository
        self._sessoes = gerenciador_sessoes

    def form_login(self, requisicao: Requisicao = None, erro: bool = False):
        contexto = ContextoLogin(erro)
        return RespostaHtml(self._view.render("auth/login.html", contexto))

    def login(self, requisicao: Requisicao):
        login = requisicao.formulario.obter("usuario")
        senha = requisicao.formulario.obter("senha")
        usuario = self._usuarios.autenticar(login, senha)
        if usuario is None:
            return self.form_login(requisicao, erro=True)
        sessao = self._sessoes.criar(usuario)
        return Redirecionamento("/livros", CookieSessao.definir(sessao.token))

    def logout(self, requisicao: Requisicao):
        if requisicao.sessao is not None:
            self._sessoes.destruir(requisicao.sessao.token)
        return Redirecionamento("/login", CookieSessao.limpar())
