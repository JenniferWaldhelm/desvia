# RAPP/IBAMA no Paraná (25/12/2026)

- Linhas do Paraná: 819
- Empresas (CNPJ) do Paraná: 8
- Já estão no Desvia: 1 (0 com categorias que faltam no cadastro)
- Recebem resíduo de terceiros e não estão no Desvia: 7
- Recebem cinza (destinador, armazenador ou reciclador): 0

## Avisos

- destinador: não baixou (https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden; https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden)
- armazenador: não baixou (https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden; https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden)
- gerador: não baixou (https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden; https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden)
- transportador: não baixou (https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden; https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden)
- produtos-reciclados: não baixou (https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden; https://dadosabertos.ibama.gov.br/dados/: HTTP Error 403: Forbidden)
- pilhas-fabricante-destinacao: sem coluna de UF ou município; base ignorada

## Colunas reconhecidas em cada base

Confira se cada campo caiu na coluna certa. Se não, ajuste CAMPOS ou NAO_SAO no script.

### pilhas-reciclador (reciclador)

- Arquivo: 0.9 MB, separador `;`, codificação utf-8-sig
- Linhas: 5586; no Paraná: 819
- Campos: cnpj → `CNPJ`; razao → `Razão_Social`; uf → `ESTADO`; municipio → `MUNICÍPIO`; residuo → `TIPO_DE_PILHA`; ano → `ANO`; quantidade → `QUANTIDADE_RECEBIDA`; destinacao → `TIPO_DE_DESTINAÇÃO`
- Cabeçalho completo: `CNPJ` | `Razão_Social` | `ESTADO` | `MUNICÍPIO` | `ANO` | `TIPO_DE_PILHA` | `MODELO` | `Peso_Unitário(kg)` | `QUANTIDADE_RECEBIDA` | `Peso_Total(kg)` | `CNPJ_ATERRO` | `TIPO_DE_DESTINAÇÃO` | `EMPRESA_FORNECEDORA`

### pilhas-fabricante-destinacao (destinador)

- Arquivo: 0.0 MB, separador `;`, codificação utf-8-sig
- Linhas: ?; no Paraná: ?
- Campos: cnpj → `CNPJ do destinador`; ano → `Ano do relatório`; destinacao → `Método de destinação e tratamento`
- Cabeçalho completo: `CNPJ` | `Ano do relatório` | `CNPJ do destinador` | `Número da licença de operação` | `Validade da licença de operação` | `Atividades constantes na licença de operação` | `Método de destinação e tratamento`
