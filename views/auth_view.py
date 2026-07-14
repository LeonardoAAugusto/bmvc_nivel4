"""
AuthView
--------
ContextoLogin é o objeto de contexto que a tela de login usa para se
preencher — no lugar de um dict solto {"mensagem_erro": "..."}.
"""


class ContextoLogin:
    def __init__(self, erro: bool = False):
        self._erro = erro

    def placeholders(self) -> list:
        return [("mensagem_erro", self._mensagem_erro())]

    def _mensagem_erro(self) -> str:
        if not self._erro:
            return ""
        return "<p class='alerta'>Usuário ou senha inválidos. Tente novamente.</p>"
