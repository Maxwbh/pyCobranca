---
description: >-
  Boleto Santander (033) em Python: campo livre posição a posição, dígitos verificadores, nosso número e carteiras aceitas (101, 102, 121). Remessa e retorno CNAB 400 e 240. Suporta PIX/Bolepix.
---

# Santander (033)

**Manuais oficiais de referência:** *H7800 — Layout de Cobrança 353/400 posições* (v2.33,
jun/2024) · *H7815 — Layout Cobrança CNAB 240 (Multibanco)* · *Layout de Código de Barras*
(v34, set/2021). Fontes e portal em [`fontes-oficiais.md`](fontes-oficiais.md) — os PDFs não são
redistribuídos, apenas citados.

**Implementação:** [`pycobranca/bancos/santander.py`](../../pycobranca/bancos/santander.py) ·
Dígito do banco: **7** · PIX: ✅

**Logo empacotado:** disponível via `logo_do_banco("033")` — a marca é do banco (uso nominativo); ver [`render/logos/NOTICE.md`](../../pycobranca/render/logos/NOTICE.md).

## Resumo

Campo livre com IOS e código do cedente; DV do nosso número por módulo 11 (pesos 2..9,
resultado > 9 vira 0).

## Campo livre (posições 20–44 do código de barras)

| Posições | Tam. | Conteúdo |
|:--------:|:----:|----------|
| 1     | 1  | `9` (fixo) |
| 2–8   | 7  | Código do cedente (convênio) |
| 9–20  | 12 | Nosso número (com zeros à esquerda) |
| 21    | 1  | DV do nosso número |
| 22    | 1  | `0` (IOS — seguros) |
| 23–25 | 3  | Carteira |

## Dígitos verificadores

- **DV do nosso número** — módulo 11 (pesos 2..9): `DV = 11 - (soma % 11)`; resultados
  **maiores que 9 viram 0**. Zeros à esquerda não alteram o DV (o cálculo sobre 7 dígitos chega
  ao mesmo resultado).

## Carteiras suportadas

`101` (rápida com registro), `102` (sem registro), `121`.

## Validação de campos (geração do boleto)

Tamanhos em **dígitos** (mín.–máx.); a máscara é descartada e o valor é preenchido com zero à esquerda. Violações vêm em `BoletoInvalido.erros` (lista) — ver o [contrato de erros e a matriz completa](../14-validacao-campos.md).

| Campo | Regra |
|-------|-------|
| Código do cedente | 1–7 dígitos (`convenio` ou, na falta, `conta`) |
| Nosso número | 1–12 dígitos |
| Carteira | conjunto: 101, 102, 121 |

## Formatos de exibição

- Nosso número: `nnnnnnnnnnnn-DV` → `000001234567-9`

O layout oficial do Santander define o nosso número impresso com **13 posições (12 dígitos +
DV)**: `000001234567-9`. O vetor de referência omite os zeros à esquerda (`1234567-9`) — diferença
**apenas cosmética**; o código de barras é idêntico nos dois sistemas. A PyCobrança segue o
manual oficial.

## Exemplo validado (por vetores de referência ✓)

Entrada: código do cedente `3300123`, carteira `101`, nosso número `1234567`, R$ 127,50,
vencimento 15/08/2026.

```
Campo livre:      9330012300000123456790101
Código de barras: 03396153900000127509330012300000123456790101
Linha digitável:  03399.33004 12300.000127 34567.901011 6 15390000012750
```

## Remessa CNAB 400 — implementada e validada byte a byte ✓

**Implementação:** [`pycobranca/cnab/cnab400/santander.py`](../../pycobranca/cnab/cnab400/santander.py) ·
fixture: [`tests/fixtures/remessa_santander_cnab400.rem`](../../tests/fixtures/remessa_santander_cnab400.rem)

Estrutura do arquivo (registros de 400 posições, CRLF, maiúsculas sem acentos):

| Registro | Conteúdo principal |
|----------|--------------------|
| Header (`01REMESSA01COBRANCA`) | código de transmissão(20) · empresa(30) · `033` + `SANTANDER` · data (DDMMAA) · 16 zeros · complemento · `058` + `000001` |
| Detalhe (tipo 1) | tipo/CPF-CNPJ da empresa · código de transmissão(20) · uso da empresa(25) · nosso número(8) · 2º desconto · **código/percentual de multa** · data da multa · código da carteira · ocorrência · nº documento(10) · vencimento (DDMMAA) · valor(13) · `033` · espécie · aceite · emissão · instruções · mora/desconto/IOF/abatimento · sacado (doc/nome 40/endereço 40/bairro 12/CEP/cidade 15/UF) · avalista(30) · complemento de conta (padrão novo) · dias de protesto |
| Trailer (tipo 9) | sequencial(6) + total dos títulos(13) + zeros + sequencial(6) |

Código de transmissão preenchido à esquerda com zeros (20). Conta “padrão novo” (>8 dígitos)
preenche o identificador de movimento (`I` + dígito + DV).

## Remessa CNAB 240 — implementada e validada byte a byte ✓

**Implementação:** [`pycobranca/cnab/cnab240/santander.py`](../../pycobranca/cnab/cnab240/santander.py) ·
fixture: [`tests/fixtures/remessa_santander_cnab240.rem`](../../tests/fixtures/remessa_santander_cnab240.rem)

Estrutura em lotes (versão de arquivo `040`, de lote `030`). Header de arquivo e segmentos
P/Q são customizados.

> **Correção de um registro anterior.** Esta página dizia que o segmento P era emitido com **241
> posições** porque *o desvio vinha do layout do banco*, e que por isso `tamanho_registro` ficava
> em `None`. Não era o layout: o `dias_baixa` tem **2 posições**, e um valor de 3 dígitos
> atravessava para a posição seguinte, porque `rjust` preenche e não corta. A fixture não pegava —
> vem da implementação de referência, que estoura igual. Hoje o valor que não cabe é **recusado**,
> todos os registros saem em 240, e a conferência de tamanho está ligada.

| Registro | Conteúdo principal |
|----------|--------------------|
| Header de Arquivo (0) | `033` · CPF/CNPJ(15) · código de transmissão(15) · empresa(30) · `BANCO SANTANDER` · data + sequencial · versão `040`; densidade e hora em brancos |
| Header de Lote (1) | serviço `01` · código de transmissão no convênio do lote · empresa · versão `030` |
| Segmento P (**241**) | ocorrência · agência 4 + **DV agência** · conta 9 + dígito (duas vezes) · **identificador do título** (nosso número + DV mód. 11 fatores 2..9, 13 pos.) · vencimento (DDMMAAAA) · valor(15) · espécie `02` · mora/desconto/IOF/abatimento · protesto · baixa |
| Segmento Q | dados do sacado + avalista |
| Trailers de Lote (5) e de Arquivo (9) | contadores |

**DV agência:** módulo 11 com mapa `{10: "X", 11: "X"}`. **DV do título:** módulo 11
fatores 2..9, `{10: 0, 11: 0}`.

## Retorno CNAB 400 e 240 — motivo da ocorrência

**Layout:** `LAYOUTS_400["033"]` em [`pycobranca/cnab/retorno/cnab400.py`](../../pycobranca/cnab/retorno/cnab400.py).

| Campo | Posições | Formato |
|---|:--:|---|
| Motivo da ocorrência (CNAB 400) | 137–145 | três códigos de 3 posições; a 146 é reservada — sai como **lista** |
| Motivo da ocorrência (CNAB 240, segmento T) | 209–218 | cinco códigos de 2 posições — sai como **lista** |

CNAB 400 conforme o H7800 v2.38 (out/2026), nota 31; CNAB 240 conforme o H7815 v8.5 (fev/2026),
notas 40-A e 40-C. No 240 o mapa é `LAYOUTS_240["033"]`, em
[`cnab240.py`](../../pycobranca/cnab/retorno/cnab240.py). Fonte e seção em [`fontes-oficiais.md`](fontes-oficiais.md#motivo-da-ocorrencia-no-retorno-cnab-conferencia-de-14122026).

## Retorno CNAB 400 — registros 2 e 3

O retorno 400 tem os registros 0, 1, 2 (dados do QR Code), 3 (vínculo a ativo financeiro) e 9
(H7800 v2.38). Os registros 2 e 3 completam o título do tipo 1 logo antes deles e **não viram
título**. Do registro 2 saem, para aquele título:

| Campo | Posições |
|---|:--:|
| `tipo_chave_dict` | 002 |
| `codigo_chave_dict` — chave DICT ou URL gerada | 003–079 |
| `txid` | 080–114 |
