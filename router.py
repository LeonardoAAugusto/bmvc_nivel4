"""
Router
------
Mapeia (método HTTP + caminho de URL) para um método de controller.
Cada rota é um objeto (Rota), guardado numa lista — não um dict solto
nem uma tupla (metodo, regex, funcao, protegida) circulando pelo
módulo, como estava no server.py "solto" do Nível IV original.

Quem resolve uma URL não recebe uma tupla (callback, parametros): recebe
um objeto Correspondencia, que já carrega os três dados juntos
(callback, parâmetros e se a rota é protegida).
"""

import re


class ParametrosRota:
    """Parâmetros extraídos da URL (ex: o :id em /livros/editar/3), como objeto."""

    def __init__(self, valores: dict):
        self._valores = valores or {}

    def obter(self, nome: str, padrao=None):
        return self._valores.get(nome, padrao)


class Correspondencia:
    """O resultado de resolver uma URL: o callback a chamar, os parâmetros
    extraídos da URL e se a rota exige uma sessão autenticada."""

    def __init__(self, callback, parametros: ParametrosRota, protegida: bool):
        self._callback = callback
        self._parametros = parametros
        self._protegida = protegida

    @property
    def callback(self):
        return self._callback

    @property
    def parametros(self) -> ParametrosRota:
        return self._parametros

    @property
    def protegida(self) -> bool:
        return self._protegida


class Rota:
    """Representa uma única rota: método + padrão de caminho + callback de
    controller + se exige login para ser acessada."""

    def __init__(self, metodo: str, padrao: str, callback, protegida: bool = False):
        self._metodo = metodo
        self._expressao = re.compile(padrao)
        self._callback = callback
        self._protegida = protegida

    @property
    def callback(self):
        return self._callback

    @property
    def protegida(self) -> bool:
        return self._protegida

    def resolver(self, metodo: str, caminho: str):
        if metodo != self._metodo:
            return None
        correspondencia = self._expressao.match(caminho)
        if not correspondencia:
            return None
        return ParametrosRota(correspondencia.groupdict())


class Router:
    def __init__(self):
        self._rotas: list[Rota] = []

    def registrar(self, metodo: str, padrao: str, callback, protegida: bool = False) -> None:
        self._rotas.append(Rota(metodo, padrao, callback, protegida))

    def resolver(self, metodo: str, caminho: str):
        for rota in self._rotas:
            parametros = rota.resolver(metodo, caminho)
            if parametros is not None:
                return Correspondencia(rota.callback, parametros, rota.protegida)
        return None
