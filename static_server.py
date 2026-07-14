"""
StaticServer
-------------
Serve arquivos estáticos (CSS, JS) de dentro de /static, protegendo
contra path traversal. A tabela extensão -> Content-Type é um objeto
(TabelaMime), não um dict solto de classe.
"""

import os


class AssociacaoMime:
    def __init__(self, extensao: str, mime: str):
        self._extensao = extensao
        self._mime = mime

    @property
    def extensao(self) -> str:
        return self._extensao

    @property
    def mime(self) -> str:
        return self._mime


class TabelaMime:
    PADRAO = "application/octet-stream"

    def __init__(self):
        self._associacoes = [
            AssociacaoMime(".css", "text/css"),
            AssociacaoMime(".js", "application/javascript"),
            AssociacaoMime(".png", "image/png"),
            AssociacaoMime(".jpg", "image/jpeg"),
            AssociacaoMime(".svg", "image/svg+xml"),
            AssociacaoMime(".ico", "image/x-icon"),
        ]

    def mime_para_extensao(self, extensao: str) -> str:
        for associacao in self._associacoes:
            if associacao.extensao == extensao:
                return associacao.mime
        return self.PADRAO


class StaticServer:
    def __init__(self, base_dir: str):
        self._base_dir = base_dir
        self._tabela_mime = TabelaMime()

    def carregar(self, url_path: str):
        safe_path = os.path.normpath(url_path.lstrip("/"))
        full_path = os.path.join(self._base_dir, safe_path)
        if not full_path.startswith(self._base_dir) or not os.path.isfile(full_path):
            return None, None
        ext = os.path.splitext(full_path)[1]
        mime = self._tabela_mime.mime_para_extensao(ext)
        with open(full_path, "rb") as arquivo:
            return arquivo.read(), mime
