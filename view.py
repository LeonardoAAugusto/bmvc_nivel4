"""
View
----
Carrega um template HTML (podendo estar em subpastas, ex: livros/lista.html)
e substitui os placeholders {{ var }} pelos valores de um objeto de
contexto. A View nunca recebe dict — recebe um objeto que sabe se
descrever via `.placeholders()` (ver views/livro_view.py, views/auth_view.py).
"""

import os


class View:
    def __init__(self, views_dir: str):
        self._views_dir = views_dir

    def _carregar_template(self, nome_arquivo: str) -> str:
        caminho = os.path.join(self._views_dir, nome_arquivo)
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return arquivo.read()

    def render(self, template_name: str, contexto) -> str:
        html = self._carregar_template(template_name)
        for chave, valor in contexto.placeholders():
            html = html.replace("{{ " + chave + " }}", valor)
        return html
