"""
Model: Usuario
---------------
Guarda os usuários que podem logar no sistema. A senha nunca é uma
string crua circulando pelo sistema: é um objeto Senha, que já nasce
como hash PBKDF2-HMAC-SHA256 + salt e sabe se comparar sozinho, em
tempo constante (hmac.compare_digest) — nem o próprio Usuario enxerga
a senha em texto puro depois de criada.
"""

import json
import os
import hashlib
import hmac
import secrets


class Senha:
    """Uma senha, já protegida: hash PBKDF2 + salt. `confere()` é a única
    forma de comparar — ninguém compara string de senha solta."""

    ITERACOES = 100_000

    def __init__(self, hash_hex: str, salt_hex: str):
        self._hash = hash_hex
        self._salt = salt_hex

    @staticmethod
    def _derivar(texto: str, salt: str) -> str:
        return hashlib.pbkdf2_hmac("sha256", texto.encode(), salt.encode(), Senha.ITERACOES).hex()

    @staticmethod
    def criar(texto_plano: str) -> "Senha":
        salt = secrets.token_hex(16)
        return Senha(Senha._derivar(texto_plano, salt), salt)

    def confere(self, tentativa: str) -> bool:
        return hmac.compare_digest(Senha._derivar(tentativa, self._salt), self._hash)

    def to_dict(self) -> dict:
        return {"hash": self._hash, "salt": self._salt}

    @staticmethod
    def from_dict(dados: dict) -> "Senha":
        return Senha(dados["hash"], dados["salt"])


class Usuario:
    def __init__(self, login: str, senha: Senha, nome: str = "Leitor(a)"):
        self._login = login
        self._senha = senha
        self._nome = nome

    @property
    def login(self) -> str:
        return self._login

    @property
    def nome(self) -> str:
        return self._nome

    def autenticar(self, tentativa_senha: str) -> bool:
        return self._senha.confere(tentativa_senha)

    def to_dict(self) -> dict:
        return {"login": self._login, "senha": self._senha.to_dict(), "nome": self._nome}

    @staticmethod
    def from_dict(dados: dict) -> "Usuario":
        return Usuario(dados["login"], Senha.from_dict(dados["senha"]), dados.get("nome", "Leitor(a)"))


class UsuarioRepository:
    def __init__(self, caminho: str):
        self._caminho = caminho
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        if not os.path.exists(caminho):
            usuario_padrao = Usuario("admin", Senha.criar("estudos123"), "Administrador(a)")
            self._salvar([usuario_padrao])

    def _carregar(self) -> list:
        with open(self._caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        return [Usuario.from_dict(item) for item in dados]

    def _salvar(self, usuarios: list) -> None:
        with open(self._caminho, "w", encoding="utf-8") as arquivo:
            json.dump([usuario.to_dict() for usuario in usuarios], arquivo, ensure_ascii=False, indent=2)

    def buscar(self, login: str) -> Usuario:
        for usuario in self._carregar():
            if usuario.login == login:
                return usuario
        return None

    def autenticar(self, login: str, senha_tentativa: str) -> Usuario:
        """Retorna o Usuario se as credenciais forem válidas, senão None."""
        usuario = self.buscar(login)
        if usuario and usuario.autenticar(senha_tentativa):
            return usuario
        return None
