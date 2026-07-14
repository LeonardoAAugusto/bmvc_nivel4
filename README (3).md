# Biblioteca Pessoal — BMVC Nível IV (com Login + Atualização Automática)

CRUD completo de livros + login (Nível III) + **atualização automática
da estante**: quando alguém cria, edita ou remove um livro, todos os
navegadores com a estante aberta percebem a mudança sozinhos e
atualizam a lista — sem precisar apertar F5.

Assim como no Nível III, nenhum dado de estado circula entre as
camadas como dict, tupla ou string solta: tudo é objeto.

## Credenciais de demonstração

| Usuário | Senha        |
|---------|--------------|
| admin   | estudos123   |

A senha é gravada como hash **PBKDF2-HMAC-SHA256 + salt** dentro do
objeto `Senha` (`models/usuario.py`) — nunca em texto puro, e a
comparação usa `hmac.compare_digest` (tempo constante).

## Como funciona a atualização automática

Em vez de manter uma conexão aberta (WebSocket), o navegador **pergunta
periodicamente** se algo mudou — é só uma rota HTTP comum, o mesmo
mecanismo GET que o resto do MVC já usa:

- `GET /livros/parcial` é uma rota protegida que devolve **só o
  fragmento HTML das fichas** (não a página inteira).
- No cliente, a classe `EstanteAutoAtualizavel` (`static/js/main.js`)
  chama esse endpoint a cada poucos segundos (`setInterval`) e só
  substitui o conteúdo da estante quando o HTML recebido é diferente
  do último que ela já tinha.
- Isso significa que abrir a estante em duas abas e criar/editar/remover
  um livro numa delas faz a outra se atualizar sozinha, sem F5 — sem
  precisar de socket cru, handshake ou frame binário.

## Estrutura

```
bmvc-nivel4/
├── server.py                    # Monta as camadas (View, Router, Sessões, Controllers) e sobe o servidor
├── router.py                    # Rota (com `protegida`), Correspondencia, Router
├── view.py                      # View genérica: renderiza templates a partir de um contexto-objeto
├── static_server.py             # StaticServer com TabelaMime
├── request_handler.py           # Fala HTTP: DadosFormulario, Requisicao, RespostaHtml,
│                                 # Redirecionamento, CookieSessao
├── models/
│   ├── livro.py                  # Livro, StatusLeitura, Nota, Estrela, LivroRepository
│   ├── usuario.py                # Usuario, Senha (hash+salt), UsuarioRepository
│   └── sessao.py                 # Sessao, GerenciadorSessoes (sessões em memória)
├── controllers/
│   ├── livro_controller.py       # CRUD de livros + fragmento() para o polling
│   └── auth_controller.py        # Login/logout, cria/destrói Sessao
├── views/
│   ├── livro_view.py              # LivroView + ContextoLista/ContextoFormulario
│   ├── auth_view.py               # ContextoLogin
│   ├── livros/{lista.html, form.html}
│   └── auth/login.html
├── static/
│   ├── css/style.css
│   └── js/main.js                # EstanteAutoAtualizavel (polling em /livros/parcial)
└── data/
    ├── livros.json                # "banco" de livros
    └── usuarios.json              # gerado automaticamente no 1º uso (se não existir)
```

## Como funciona o controle de acesso

- Cada `Rota` sabe se é `protegida` (`Router.registrar(..., protegida=True)`).
- `Router.resolver()` devolve uma `Correspondencia` (callback + parâmetros +
  `protegida`) — nunca uma tupla solta.
- O `BMVCRequestHandler` lê o cookie, pergunta ao `GerenciadorSessoes` se o
  token corresponde a uma `Sessao` válida e só chama o Controller se a rota
  não for protegida ou se houver sessão. Caso contrário, devolve um
  `Redirecionamento("/login")` sem nem instanciar a `Requisicao`.
- No login bem-sucedido, o `AutenticacaoController` pede ao
  `GerenciadorSessoes` uma `Sessao` nova e devolve um `Redirecionamento`
  carregando um `CookieSessao.definir(token)` — só o handler sabe transformar
  isso num header `Set-Cookie` de verdade.
- No `/logout`, o `AutenticacaoController` destrói a sessão e devolve
  `CookieSessao.limpar()`.

## Rotas

| Método | Rota                        | Protegida? | Ação                                  |
|--------|------------------------------|:----------:|-----------------------------------------|
| GET    | /login                        | não        | Formulário de login                     |
| POST   | /login                        | não        | Autentica e cria sessão                 |
| GET    | /logout                       | não        | Encerra a sessão                        |
| GET    | /livros                       | **sim**    | Lista os livros (Read)                  |
| GET    | /livros/parcial                | **sim**    | Fragmento HTML da estante (polling)     |
| GET    | /livros/novo                   | **sim**    | Formulário de criação                   |
| POST   | /livros/criar                    | **sim**    | Cria um livro (Create)                  |
| GET    | /livros/editar/<id>              | **sim**    | Formulário de edição                    |
| POST   | /livros/atualizar/<id>            | **sim**    | Atualiza um livro (Update)              |
| POST   | /livros/deletar/<id>              | **sim**    | Remove um livro (Delete)                |

## Como rodar

Requisito: apenas Python 3.10+ (nenhuma dependência externa).

```bash
python3 server.py
```

Acesse: http://127.0.0.1:8000/login

## Como testar a atualização automática

1. Rode o servidor e faça login.
2. Abra `http://127.0.0.1:8000/livros` em **duas abas** (ou dois
   navegadores) lado a lado, ambas logadas.
3. Numa aba, cadastre, edite ou remova um livro.
4. Em alguns segundos, veja a outra aba atualizar sozinha, sem apertar F5.

## Como subir para o GitHub (repositório público)

```bash
git init
git add .
git commit -m "BMVC Nivel 4 - Biblioteca Pessoal com Login e atualizacao automatica"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/bmvc-nivel4.git
git push -u origin main
```

Confirme em **Settings > General** que o repositório está como **Public**
antes de colar o link na entrega.
