"""
Model: Sessao
--------------
Substitui o dict global `SESSOES = {}` (token -> nome) que o server.py
"solto" do Nível IV original usava. Aqui uma sessão é um objeto (Sessao)
que carrega o Usuario inteiro, não só o nome, e quem cria/derruba
sessões é um GerenciadorSessoes — nunca um dict manipulado direto pelo
handler ou pelos controllers.
"""

import secrets


class Sessao:
    def __init__(self, token: str, usuario):
        self._token = token
        self._usuario = usuario

    @property
    def token(self) -> str:
        return self._token

    @property
    def usuario(self):
        return self._usuario


class GerenciadorSessoes:
    """Sessões em memória: reinicia ao reiniciar o servidor — suficiente
    para o escopo do projeto."""

    def __init__(self):
        self._sessoes: dict[str, Sessao] = {}

    def criar(self, usuario) -> Sessao:
        token = secrets.token_hex(16)
        sessao = Sessao(token, usuario)
        self._sessoes[token] = sessao
        return sessao

    def obter(self, token: str) -> Sessao:
        return self._sessoes.get(token)

    def destruir(self, token: str) -> None:
        self._sessoes.pop(token, None)
