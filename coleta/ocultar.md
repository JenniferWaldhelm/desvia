# Pedido para ocultar uma empresa (LGPD)

A empresa pede pelo WhatsApp da Mawé, a partir do link "Pedir para ocultar" no quadro da empresa ou da página de privacidade (`/privacidade/#sua-empresa`). A mensagem já vem com o código do Desvia (ex.: `CBR-004`) quando a pessoa clica no quadro.

## 1. Conferir quem pede

- Abrir o CNPJ na Receita (ou na planilha, coluna CNPJ do código recebido).
- Responder pelo **telefone ou e-mail que está no cadastro da Receita**. Se o pedido veio desse mesmo número, já está conferido.
- Se o cadastro não tiver contato: pedir o cartão CNPJ ou o certificado do MEI. Conferir o nome do titular.
- Na dúvida, não ocultar e pedir mais informação. Um concorrente não pode tirar outra empresa do site.

## 2. Ocultar (em até 15 dias do pedido)

1. Na planilha (aba Pontos), coluna **Situação**: `oculto`. Na Obs: `Ocultado a pedido do titular em DD/MM/AAAA`.
2. Em `coleta/recusados.csv`, acrescentar uma linha:
   `CNPJ,Nome,Ocultado a pedido do titular (LGPD),DD/MM/AAAA`
   O Motivo precisa começar com **Ocultado**.
3. Rodar a ação **Atualizar páginas de resíduos** (ou esperar a de segunda-feira).

O passo 2 é o que impede a empresa de voltar: as buscas da Receita, dos localizadores e a publicação das empresas de confiança Alta pulam todo CNPJ de `recusados.csv`. O gerador também tira do site qualquer CNPJ com Motivo "Ocultado", mesmo que a Situação não tenha sido mudada na planilha.

## 3. Responder

Avisar a pessoa que a empresa saiu do site, com a data. O pedido fica registrado em `recusados.csv` (data e motivo) e no histórico do WhatsApp.

## Não se aplica

- Ponto público (ecoponto, UBS, PEV da prefeitura, escola): não é dado de uma pessoa. Explicar e oferecer correção dos dados.
- Pedido só de correção (telefone, endereço comercial, resíduos aceitos): corrigir na planilha, sem ocultar.

## Se a empresa quiser voltar

Apagar a linha de `recusados.csv` e voltar a Situação para vazio.
