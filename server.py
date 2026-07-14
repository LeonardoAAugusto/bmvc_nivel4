"""
BMVC IV - Biblioteca Pessoal (com Login + atualização automática)
-----------------------------------------------------------------
Ponto de entrada. Não tem lógica de negócio: só instancia cada camada
(View, Router, StaticServer, GerenciadorSessoes, Repositórios,
Controllers) e as conecta antes de subir o servidor — igual ao
Nível III, mais a rota /livros/parcial usada pelo polling do main.js
para simular tempo real sem WebSocket. Nada roda solto no escopo do
módulo.
"""

import os
from http.server import ThreadingHTTPServer

from view import View
from router import Router
from static_server import StaticServer
from request_handler import BMVCRequestHandler, Redirecionamento
from models.sessao import GerenciadorSessoes
from models.livro import LivroRepository
from models.usuario import UsuarioRepository
from controllers.livro_controller import LivroController
from controllers.auth_controller import AutenticacaoController

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIEWS_DIR = os.path.join(BASE_DIR, "views")
DATA_DIR = os.path.join(BASE_DIR, "data")
PORT = 8000


class Servidor:
    """Encapsula o HTTPServer para manter a inicialização fora do fluxo do main()."""

    def __init__(self, porta: int, handler_class):
        self._porta = porta
        self._httpd = ThreadingHTTPServer(("127.0.0.1", porta), handler_class)

    def iniciar(self) -> None:
        print(f"Servidor BMVC rodando em: http://127.0.0.1:{self._porta}/login")
        print("Pressione CTRL+C para parar.")
        try:
            self._httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")
            self._httpd.server_close()


def montar_aplicacao() -> Servidor:
    """Instancia e conecta cada camada do BMVC (injeção de dependências)."""
    view = View(VIEWS_DIR)
    gerenciador_sessoes = GerenciadorSessoes()

    livro_repository = LivroRepository(os.path.join(DATA_DIR, "livros.json"))
    usuario_repository = UsuarioRepository(os.path.join(DATA_DIR, "usuarios.json"))

    livro_controller = LivroController(view, livro_repository)
    auth_controller = AutenticacaoController(view, usuario_repository, gerenciador_sessoes)

    router = Router()

    # rotas públicas
    router.registrar("GET", r"^/$", lambda requisicao: Redirecionamento("/livros"))
    router.registrar("GET", r"^/login/?$", auth_controller.form_login)
    router.registrar("POST", r"^/login/?$", auth_controller.login)
    router.registrar("GET", r"^/logout/?$", auth_controller.logout)

    # rotas protegidas: exigem sessão de login válida
    router.registrar("GET", r"^/livros/?$", livro_controller.index, protegida=True)
    router.registrar("GET", r"^/livros/parcial/?$", livro_controller.fragmento, protegida=True)
    router.registrar("GET", r"^/livros/novo/?$", livro_controller.novo, protegida=True)
    router.registrar("POST", r"^/livros/criar/?$", livro_controller.criar, protegida=True)
    router.registrar("GET", r"^/livros/editar/(?P<id>\d+)/?$", livro_controller.editar, protegida=True)
    router.registrar("POST", r"^/livros/atualizar/(?P<id>\d+)/?$", livro_controller.atualizar, protegida=True)
    router.registrar("POST", r"^/livros/deletar/(?P<id>\d+)/?$", livro_controller.deletar, protegida=True)

    static_server = StaticServer(BASE_DIR)

    BMVCRequestHandler.configurar(router, static_server, gerenciador_sessoes)
    return Servidor(PORT, BMVCRequestHandler)


if __name__ == "__main__":
    montar_aplicacao().iniciar()
