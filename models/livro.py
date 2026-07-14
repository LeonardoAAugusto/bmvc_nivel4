"""
Model: Livro
-------------
Representa o objeto de domínio (Livro) e o Repositório que faz a
persistência dele em data/livros.json.

Nada aqui circula como string/int solto: status de leitura é um
StatusLeitura (objeto, não string crua), nota é uma Nota (objeto, não
int cru) que sabe se desenhar em Estrelas.
"""

import json
import os


class Estrela:
    """Uma estrelinha da nota: sabe apenas se está preenchida ou não."""

    def __init__(self, preenchida: bool):
        self._preenchida = preenchida

    @property
    def preenchida(self) -> bool:
        return self._preenchida


class Nota:
    """Nota de 0 a 5, como objeto — nunca um int cru circulando pelas camadas."""

    MINIMA = 0
    MAXIMA = 5

    def __init__(self, valor):
        self._valor = max(self.MINIMA, min(self.MAXIMA, int(valor)))

    @property
    def valor(self) -> int:
        return self._valor

    def estrelas(self) -> list:
        return [Estrela(indice < self._valor) for indice in range(self.MAXIMA)]

    def __eq__(self, outra):
        return isinstance(outra, Nota) and self._valor == outra._valor


class StatusLeitura:
    """Status de leitura de um livro. Em vez de comparar strings soltas
    ("quero ler", "lendo", "lido") pelo sistema todo, cada status é uma
    instância única que sabe seu próprio código e sua classe CSS."""

    def __init__(self, codigo: str, classe_css: str):
        self._codigo = codigo
        self._classe_css = classe_css

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def classe_css(self) -> str:
        return self._classe_css

    def __eq__(self, outro):
        return isinstance(outro, StatusLeitura) and self._codigo == outro._codigo

    def __hash__(self):
        return hash(self._codigo)

    @classmethod
    def por_codigo(cls, codigo: str) -> "StatusLeitura":
        for status in cls.TODOS:
            if status.codigo == codigo:
                return status
        return cls.QUERO_LER


StatusLeitura.QUERO_LER = StatusLeitura("quero ler", "quero-ler")
StatusLeitura.LENDO = StatusLeitura("lendo", "lendo")
StatusLeitura.LIDO = StatusLeitura("lido", "lido")
StatusLeitura.TODOS = [StatusLeitura.QUERO_LER, StatusLeitura.LENDO, StatusLeitura.LIDO]


class Livro:
    def __init__(self, id, titulo: str, autor: str, genero: str,
                 status: StatusLeitura = None, nota: Nota = None):
        self._id = int(id)
        self._titulo = titulo
        self._autor = autor
        self._genero = genero
        self._status = status or StatusLeitura.QUERO_LER
        self._nota = nota if isinstance(nota, Nota) else Nota(nota or 0)

    @property
    def id(self) -> int:
        return self._id

    @property
    def titulo(self) -> str:
        return self._titulo

    @property
    def autor(self) -> str:
        return self._autor

    @property
    def genero(self) -> str:
        return self._genero

    @property
    def status(self) -> StatusLeitura:
        return self._status

    @property
    def nota(self) -> Nota:
        return self._nota

    def atualizar(self, titulo: str, autor: str, genero: str, status: StatusLeitura, nota: Nota):
        self._titulo = titulo
        self._autor = autor
        self._genero = genero
        self._status = status
        self._nota = nota

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "titulo": self._titulo,
            "autor": self._autor,
            "genero": self._genero,
            "status": self._status.codigo,
            "nota": self._nota.valor,
        }

    @staticmethod
    def from_dict(dados: dict) -> "Livro":
        return Livro(
            id=dados["id"],
            titulo=dados["titulo"],
            autor=dados["autor"],
            genero=dados["genero"],
            status=StatusLeitura.por_codigo(dados.get("status", "quero ler")),
            nota=Nota(dados.get("nota", 0)),
        )


class LivroRepository:
    """CRUD completo do Model Livro, persistido em JSON."""

    def __init__(self, caminho: str):
        self._caminho = caminho
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        if not os.path.exists(caminho):
            self._salvar([])

    def _carregar(self) -> list:
        with open(self._caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        return [Livro.from_dict(item) for item in dados]

    def _salvar(self, livros: list) -> None:
        with open(self._caminho, "w", encoding="utf-8") as arquivo:
            json.dump([livro.to_dict() for livro in livros], arquivo, ensure_ascii=False, indent=2)

    def listar(self) -> list:
        return self._carregar()

    def buscar(self, id) -> Livro:
        id = int(id)
        for livro in self._carregar():
            if livro.id == id:
                return livro
        return None

    def criar(self, titulo: str, autor: str, genero: str, status: StatusLeitura, nota: Nota) -> Livro:
        livros = self._carregar()
        proximo_id = (max(livro.id for livro in livros) + 1) if livros else 1
        livro = Livro(proximo_id, titulo, autor, genero, status, nota)
        livros.append(livro)
        self._salvar(livros)
        return livro

    def atualizar(self, id, titulo: str, autor: str, genero: str, status: StatusLeitura, nota: Nota) -> None:
        id = int(id)
        livros = self._carregar()
        for livro in livros:
            if livro.id == id:
                livro.atualizar(titulo, autor, genero, status, nota)
        self._salvar(livros)

    def deletar(self, id) -> None:
        id = int(id)
        livros = [livro for livro in self._carregar() if livro.id != id]
        self._salvar(livros)
