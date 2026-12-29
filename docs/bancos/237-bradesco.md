---
description: >-
  Boleto Bradesco (237) em Python: campo livre posição a posição, dígitos verificadores, nosso número e carteiras aceitas (03, 06, 09, 19, 21, 22, 25, 26). Remessa e retorno CNAB 400. Suporta PIX/Bolepix.
---

# Bradesco (237)

**Manuais oficiais de referência:** *Especificação de Boleto de Cobrança* (Bradesco, ago/2015) ·
*Layout CNAB 240 posições* · *Layout CNAB 400 posições* (layout do boleto e DV do nosso número).
Fontes e portal em [`fontes-oficiais.md`](fontes-oficiais.md) — os PDFs não são redistribuídos,
apenas citados.

**Implementação:** [`pycobranca/bancos/bradesco.py`](../../pycobranca/bancos/bradesco.py) ·
Dígito do banco: **2** · PIX: ✅

**Logo empacotado:** disponível via `logo_do_banco("237")` — a marca é do banco (uso nominativo); ver [`render/logos/NOTICE.md`](../../pycobranca/render/logos/NOTICE.md).

## Resumo

DV do nosso número por módulo 11 base 7 (resto 1 → 'P', resto 0 → '0').

## Campo livre (25 posições)

| Posições | Tam. | Conteúdo |
|:--------:|:----:|----------|
| 1–4   | 4  | Agência |
| 5–6   | 2  | Carteira |
| 7–17  | 11 | Nosso número |
| 18–24 | 7  | Conta |
| 25    | 1  | `0` |

## DV do nosso número — módulo 11 **base 7**

Sobre `carteira(2) + nosso número(11)`, pesos cíclicos 2..7 da direita para a esquerda:

| Resto | DV |
|:-----:|:--:|
| 0 | `0` |
| 1 | `P` |
| demais | `11 - resto` |

## Carteiras suportadas

`03, 06, 09, 19, 21, 22, 25, 26`.

## Validação de campos (geração do boleto)

Tamanhos em **dígitos** (mín.–máx.); a máscara é descartada e o valor é preenchido com zero à esquerda. Violações vêm em `BoletoInvalido.erros` (lista) — ver o [contrato de erros e a matriz completa](../14-validacao-campos.md).

| Campo | Regra |
|-------|-------|
| Agência | 1–4 dígitos |
| Conta | 1–7 dígitos |
| Nosso número | 1–11 dígitos |
| Carteira | conjunto: 03, 06, 09, 19, 21, 22, 25, 26 |

## Formatos de exibição

- Nosso número: `carteira/nosso_numero-DV` → `06/00000000002-9`.

## Exemplo validado (por vetores de referência ✓)

Entrada: agência `1234`, conta `56789`, carteira `06`, nosso número `2`, R$ 127,50,
vencimento 15/08/2026.

```
Campo livre:      1234060000000000200567890
Código de barras: 23799153900000127501234060000000000200567890
Linha digitável:  23791.23405 60000.000004 02005.678905 9 15390000012750
DV nosso número:  "0600000000002" → soma 46 → resto 2 → DV 9
```

## Remessa CNAB 400 — implementada e conferida com o manual ✓

**Implementação:** [`pycobranca/cnab/cnab400/bradesco.py`](../../pycobranca/cnab/cnab400/bradesco.py) ·
fixture: [`tests/fixtures/remessa_bradesco_cnab400.rem`](../../tests/fixtures/remessa_bradesco_cnab400.rem)

Estrutura do arquivo (registros de 400 posições, cada um terminado em CRLF — `0D0A` —, maiúsculas
sem acentos, e o **finalizador `1A`** depois do trailer, como o manual pede em "Formatação do
Arquivo"):

| Registro | Conteúdo principal |
|----------|--------------------|
| Header | código da empresa(20) · empresa(30) · `237` + `BRADESCO` · data · `MX` + sequencial de remessa(7) |
| Detalhe (tipo 1) | identificação da empresa (`0`+carteira 3+agência 5+conta 7+DV) · nº controle(25) · multa · nosso número(11) + **DV base 7** (`P`/`0`) · condição de emissão (093) `2` — ou `1` com `banco_emite_boleto=True` — e `N` · ocorrência · nº documento(10) · vencimento · valor(13) · espécie `01` · emissão · mora/desconto/IOF/abatimento · sacado (doc/nome 40/**endereço composto com cidade/UF** 40 — o logradouro sai inteiro; quando não cabe, encurta a cidade) · CEP (5+3) |
| Trailer (tipo 9) | 393 brancos + sequencial(6) |

Conforme o "Manual de Procedimentos Operacionais para Troca de Arquivos — Cobrança Bradesco", versão Março/2023. A fixture deixou de ser vetor de paridade em dois pontos, onde o banco recusava o
arquivo da referência: o endereço que não cabe em 40 posições e o finalizador `1A`, que a
referência não gravava. Quem confere é
[`tests/test_remessa_bradesco400.py`](../../tests/test_remessa_bradesco400.py), contra o manual.

**Condição de emissão (093).** Com `RemessaBradesco400(..., banco_emite_boleto=True)`, o banco
emite o boleto e, com o nosso número vazio ou zerado, atribui um — as posições 071–082 saem
zeradas. No padrão (`False`), a empresa emite, e o nosso número zerado é recusado antes de virar
arquivo.

**PIX na remessa.** O manual não tem registro PIX na remessa (os registros são 0, 1, 2, 3, 6, 7 e
9): a chave fica no convênio com o banco, e o QR Code volta no **retorno**, no registro 4
(chave ou URL em 029–105, `txid` em 106–140). `RemessaBradesco400Pix` está obsoleta — gera o mesmo arquivo que
`RemessaBradesco400` e avisa com `DeprecationWarning`.

## Retorno CNAB 400 — motivo da ocorrência

**Layout:** `LAYOUTS_400["237"]` em [`pycobranca/cnab/retorno/cnab400.py`](../../pycobranca/cnab/retorno/cnab400.py).

| Campo | Posições | Formato |
|---|:--:|---|
| Motivo da ocorrência | 319–328 | até cinco códigos de 2 posições — sai como **lista** |

Conforme o *Manual de Procedimentos 4008.524.0121*, versão 11, "Motivos para os Códigos de
Ocorrência". Fonte e seção em [`fontes-oficiais.md`](fontes-oficiais.md#motivo-da-ocorrencia-no-retorno-cnab-conferencia-de-14122026).

## Retorno CNAB 400 — registros 3 e 4

O retorno tem os registros 0, 1, 3 (rateio de crédito), 4 (QR Code) e 9 (manual de março/2023).
Os registros 3 e 4 completam o título do tipo 1 logo antes deles e **não viram título**. Do
registro 4 saem, para aquele título:

| Campo | Posições |
|---|:--:|
| `codigo_chave_dict` — chave Pix ou URL do QR Code | 029–105 |
| `txid` | 106–140 |
