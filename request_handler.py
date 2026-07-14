"""
BMVCRequestHandler
-------------------
Única camada que fala HTTP de fato (sockets, headers, status codes,
cookies). Não decide regra de negócio: delega ao Router e devolve o
que o Controller retornar.

  - DadosFormulario: dados de um POST, com .obter(chave, padrao)
  - CookieSessao: a instrução "grave este cookie" ou "apague este
    cookie" — só o handler sabe transformar isso num header Set-Cookie
  - Requisicao: parâmetros de URL + formulário + a Sessao atual (ou
    None), um objeto só por request
  - RespostaHtml / Redirecionamento: o que um Controller pode devolver
    (Redirecionamento carrega opcionalmente um CookieSessao)
"""

from http.server import BaseHTTPRequestHandler
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlparse

from router import Router


class DadosFormulario:
    """Dados de um formulário (POST), como objeto — não um dict circulando solto."""

    def __init__(self, valores: dict):
        self._valores = valores or {}

    def obter(self, chave: str, padrao=""):
        return self._valores.get(chave, padrao)


class Requisicao:
    """Tudo que um método de controller precisa saber sobre a requisição
    atual — incluindo a sessão de quem está logado (ou None, se ninguém)."""

    def __init__(self, parametros, formulario: DadosFormulario, sessao=None):
        self._parametros = parametros
        self._formulario = formulario
        self._sessao = sessao

    @property
    def parametros(self):
        return self._parametros

    @property
    def formulario(self) -> DadosFormulario:
        return self._formulario

    @property
    def sessao(self):
        return self._sessao

    @property
    def usuario(self):
        """Atalho: o Usuario logado nesta sessão, ou None."""
        return self._sessao.usuario if self._sessao is not None else None


class RespostaHtml:
    """Um Controller que devolve isso quer que o handler envie um HTML pronto
    (pode ser uma página inteira ou só um fragmento, ex: /livros/parcial)."""

    def __init__(self, conteudo: str):
        self._conteudo = conteudo

    @property
    def conteudo(self) -> str:
        return self._conteudo


class CookieSessao:
    """Instrução de cookie de sessão — gravar um token novo ou apagar o
    cookie existente. Só quem fala HTTP de fato (o handler) transforma isso
    num header Set-Cookie de verdade."""

    NOME = "bmvc_sessao"

    def __init__(self, token: str = None, remover: bool = False):
        self._token = token
        self._remover = remover

    @staticmethod
    def definir(token: str) -> "CookieSessao":
        return CookieSessao(token=token)

    @staticmethod
    def limpar() -> "CookieSessao":
        return CookieSessao(remover=True)

    def cabecalho(self) -> str:
        if self._remover:
            return f"{self.NOME}=; HttpOnly; Path=/; Max-Age=0"
        return f"{self.NOME}={self._token}; HttpOnly; Path=/; SameSite=Lax"


class Redirecionamento:
    """Um Controller que devolve isso quer que o handler responda 303 -> destino,
    opcionalmente gravando/apagando o cookie de sessão junto (via CookieSessao)."""

    def __init__(self, destino: str, cookie: CookieSessao = None):
        self._destino = destino
        self._cookie = cookie

    @property
    def destino(self) -> str:
        return self._destino

    @property
    def cookie(self):
        return self._cookie


class BMVCRequestHandler(BaseHTTPRequestHandler):

    router: Router = None
    static_server = None
    gerenciador_sessoes = None

    @classmethod
    def configurar(cls, router: Router, static_server, gerenciador_sessoes) -> None:
        cls.router = router
        cls.static_server = static_server
        cls.gerenciador_sessoes = gerenciador_sessoes

    def do_GET(self):
        if self.path.startswith("/static/"):
            self._servir_estatico()
            return
        self._despachar("GET", DadosFormulario({}))

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        corpo = self.rfile.read(tamanho).decode("utf-8") if tamanho else ""
        valores = {chave: valor[0] for chave, valor in parse_qs(corpo).items()}
        self._despachar("POST", DadosFormulario(valores))

    def _despachar(self, metodo: str, formulario: DadosFormulario):
        caminho = urlparse(self.path).path
        correspondencia = self.router.resolver(metodo, caminho)
        if correspondencia is None:
            self._enviar_404()
            return
        sessao = self._sessao_atual()
        if correspondencia.protegida and sessao is None:
            self._responder(Redirecionamento("/login"))
            return
        requisicao = Requisicao(correspondencia.parametros, formulario, sessao)
        self._responder(correspondencia.callback(requisicao))

    def _sessao_atual(self):
        cabecalho = self.headers.get("Cookie")
        if not cabecalho:
            return None
        cookies = SimpleCookie()
        cookies.load(cabecalho)
        if CookieSessao.NOME not in cookies:
            return None
        token = cookies[CookieSessao.NOME].value
        return self.gerenciador_sessoes.obter(token)

    def _responder(self, resultado):
        if isinstance(resultado, Redirecionamento):
            self.send_response(303)
            self.send_header("Location", resultado.destino)
            if resultado.cookie is not None:
                self.send_header("Set-Cookie", resultado.cookie.cabecalho())
            self.end_headers()
            return
        self._enviar_html(resultado.conteudo)

    def _servir_estatico(self):
        conteudo, mime = self.static_server.carregar(self.path)
        if conteudo is None:
            self._enviar_404()
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(conteudo)))
        self.end_headers()
        self.wfile.write(conteudo)

    def _enviar_html(self, corpo: str):
        dados = corpo.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _enviar_404(self):
        corpo = b"<h1>404 - Pagina nao encontrada</h1>"
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def address_string(self):
        return self.client_address[0]

    def log_message(self, fmt, *args):
        print("[BMVC]", self.address_string(), "-", fmt % args)
