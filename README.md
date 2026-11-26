# Vagas Jacira Chavare

Site estático com as vagas de emprego divulgadas no grupo de WhatsApp da vereadora Jacira Chavare (Santa Bárbara d'Oeste e região).

## Como funciona

- `index.html` – o site inteiro (busca, filtros por cidade/área e página de detalhe da vaga).
- `vagas.js` – a lista de vagas, gerada a partir da exportação do grupo.
- `scripts/importar_whatsapp.py` – lê a exportação do WhatsApp (`chat.txt`) e gera o `vagas.js`.

Não há cadastro nem login. Em cada vaga, o candidato:
- **Vaga por e-mail:** clica em "Enviar currículo" e abre o e-mail dele já com destinatário, assunto pedido pela vaga e a frase "Faço parte do Grupo de Vagas da Jacira Chavare". Só falta anexar o currículo.
- **Vaga por WhatsApp:** clica em "Chamar no WhatsApp" e abre a conversa com uma mensagem pronta.

Cada vaga tem link próprio (`#vaga-123`) para compartilhar.

## Publicar no GitHub Pages

1. Crie um repositório no GitHub e envie estes arquivos.
2. Em **Settings → Pages**, escolha *Deploy from a branch*, branch `main`, pasta `/ (root)`.
3. O site fica disponível em `https://<usuario>.github.io/<repositorio>/`.

## Atualizar as vagas

1. No WhatsApp, exporte a conversa do grupo (sem mídia) e extraia o `chat.txt`.
2. Rode:
   ```bash
   python3 scripts/importar_whatsapp.py chat.txt vagas.js
   ```
3. Faça commit do `vagas.js` atualizado.

O importador identifica as vagas automaticamente (cargo, cidade, área, e-mail/WhatsApp e assunto). Alguns títulos podem sair imperfeitos – vale uma revisão rápida.

## Configuração

No final do `index.html`, troque `LINK_GRUPO` pelo link de convite do grupo do WhatsApp.
