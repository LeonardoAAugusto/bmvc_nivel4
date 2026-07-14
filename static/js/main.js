// ============================================================
// Biblioteca Pessoal — interações no cliente + atualização automática
// via polling (sem WebSocket): EstanteAutoAtualizavel pergunta de
// tempos em tempos a /livros/parcial se a estante mudou.
// ============================================================

class EstanteAutoAtualizavel {
  constructor(estanteElemento, intervaloMs = 3000) {
    this._estante = estanteElemento;
    this._intervaloMs = intervaloMs;
    this._ultimoHtml = estanteElemento ? estanteElemento.innerHTML : null;
  }

  iniciar() {
    setInterval(() => this._verificar(), this._intervaloMs);
  }

  async _verificar() {
    if (!this._estante) return;
    try {
      const resposta = await fetch("/livros/parcial");
      if (!resposta.ok) return;
      const html = await resposta.text();
      if (html !== this._ultimoHtml) {
        this._ultimoHtml = html;
        this._estante.innerHTML = html;
        this._estante.style.animation = "piscar 0.5s ease";
        setTimeout(() => (this._estante.style.animation = ""), 500);
      }
    } catch {
      // se o fetch falhar (ex: sessão expirou), a próxima navegação
      // normal do usuário já vai mandá-lo pro /login
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const primeiroCampo = document.querySelector(".ficha-form input");
  if (primeiroCampo) primeiroCampo.focus();

  // confirmação antes de remover um livro — delegação de evento, então
  // continua funcionando nas fichas trocadas pela EstanteAutoAtualizavel
  document.addEventListener("submit", (evento) => {
    if (evento.target.matches(".js-form-remover")) {
      const confirmado = confirm("Tem certeza que deseja remover este livro da estante?");
      if (!confirmado) evento.preventDefault();
    }
  });

  const estante = document.querySelector(".estante");
  if (estante) {
    new EstanteAutoAtualizavel(estante).iniciar();
  }
});

const estilo = document.createElement("style");
estilo.textContent = `
@keyframes surgir {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes piscar {
  0% { filter: brightness(1); }
  30% { filter: brightness(1.25); }
  100% { filter: brightness(1); }
}`;
document.head.appendChild(estilo);
