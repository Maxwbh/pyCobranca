# Fontes oficiais para documentação bancária

Este arquivo registra as fontes oficiais usadas para preencher e revisar os documentos em
`docs/bancos/*.md`. A regra é: **não copiar regra bancária de fonte comunitária sem confirmação
em manual oficial**; ao usar um manual, registrar a URL, a versão e a data de consulta.

## Fonte regulatória comum

- [Banco Central do Brasil — Lista de Participantes do STR](https://dadosabertos.bcb.gov.br/dataset/lista-de-participantes-do-str)
- [Banco Central do Brasil — Participantes do STR (PDF)](https://www.bcb.gov.br/content/estabilidadefinanceira/str1/ParticipantesSTR.pdf)
- [Banco Central do Brasil — Manual do BR Code / Pix (Bolepix)](https://www.bcb.gov.br/estabilidadefinanceira/pix)

## Fontes oficiais por banco

| Banco | Fontes oficiais | Uso na documentação |
|-------|-----------------|---------------------|
| Banco do Brasil (001) | [Leiautes de arquivos](https://bb.com.br/site/pro-seu-negocio/aplicativos-leiautes-de-arquivos/) · [API de Cobrança](https://bb.com.br/site/developers/api-cobranca/) · Manual CNAB 240 (ago/2017) e Especificação de Boleto (jan/2016) | Boleto, CNAB 240/400 e API. |
| Bradesco (237) | [Validador de leiautes](https://wspf.bradesco.com.br/wsValidadorUniversal/validadorgeral) · Layout CNAB 240 e 400 posições · Especificação de Boleto (ago/2015) | CNAB 240/400 e tabelas de ocorrência. |
| Itaú (341) | [CNAB 400](https://download.itau.com.br/bankline/layout_cobranca_400bytes_cnab_itau.pdf) · [CNAB 240](https://download.itau.com.br/bankline/cobranca_cnab240.pdf) · Especificação de Boleto (mar/2015) | Cobrança bancária CNAB. |
| Santander (033) | [Layout de arquivos](https://www.santander.com.br/layout-de-arquivos) · Cobrança 400 posições H7800 (v2.33, jun/2024) · CNAB 240 H7815 (Multibanco) · Código de barras (v34, set/2021) | CNAB e boleto/código de barras. |
| Caixa (104) | [CNAB 400](https://www.caixa.gov.br/Downloads/cobranca-caixa/Manual_de_Leiaute_de_Arquivo_Eletronico_CNAB_400.pdf) · [CNAB 240](https://www.caixa.gov.br/Downloads/cobranca-caixa/Manual_de_Leiaute_de_Arquivo_Eletronico_CNAB_240.pdf) · Manual de Boleto (2020) · Código de barras SIGCB | CNAB e boleto SIGCB. |
| C6 Bank (336) | [Manual CNAB](https://cms-assets-p.c6bank.com.br/uploads/manual-cnab.pdf) · [Boleto de Cobrança](https://www.c6bank.com.br/boletocobranca/) · [Developers](https://developers.c6bank.com.br/) | CNAB 400, boleto e APIs. |
| Sicoob (756) | [Validador CNAB](https://www.sicoob.com.br/web/sicoob/validador-cnab) (só CNAB240) · [`Layout_Cobranca_CNAB400.xls`](https://www.sicoob.com.br/documents/20128/263767178/Layout_Cobranca_CNAB400.xls) (portal Sicoob, 19/05/2025) · Sicoobnet Empresarial | CNAB 240/400 e homologação. O XLS traz as abas de remessa e retorno 400 — o validador não oferece 400, mas o layout segue publicado. |
| Sicredi (748) | [Cobrança para empresas / manuais CNAB](https://www.sicredi.com.br/site/recebimentos-para-empresa/cobranca/) · Manual CNAB 240 e CNAB 400 (ago/2019) · [API Pix PJ](https://www.sicredi.com.br/site/pixpj/api-pix/) | CNAB 240/400 e Pix. |
| Banco do Nordeste (004) | [Cobrança BNB](https://www.bnb.gov.br/cobranca-bancaria) · Cobrança Eletrônica BNB · Padrão BNB CNAB 400 | CNAB 400. |
| Banrisul (041) | [Cobrança Banrisul](https://www.banrisul.com.br/) · Layout Cobrança CNAB 400 e CNAB 240 posições | CNAB 240/400. |
| Ailos (085) | [Cooperativas Ailos](https://ailos.coop.br/) · Manual Técnico de Cobrança Bancária — 240 Posições | CNAB 240. |
| Unicred (136) | [Unicred](https://www.unicred.com.br/) · Manual de Cobrança Unicred (leiautes CNAB 240 e CNAB 400) | CNAB 240/400. |
| Safra (422) | [Leiaute de Arquivos — Cobrança CNAB 400](https://www.safra.com.br/data/files/74/70/C8/0F/1451971028EDDE77E03EF9C2/Leiaute%20de%20Arquivos%20-%20Cobranca%20CNAB%20400.pdf) | Boleto (seções 7.1 e 7.2.2) e CNAB 400 (seções 5, 6.1 e 6.2). Não há CNAB 240 de cobrança. |

## Bancos pendentes de manual público localizado

Para os bancos abaixo, manter apenas os dados confirmados pelo Banco Central e o layout **portado
por comparação byte a byte com os vetores de referência**, complementando com manual oficial quando obtido no
portal do banco ou via canal de homologação:

- Banestes (021)
- Banco de Brasília / BRB (070) — layout DCB obtido via canal de homologação
- Banco Inter (077) — *Manual CNAB 400 — Emissão boletos de cobrança*, V9 (06/07/2026),
  publicado pelo banco em `developers.inter.co/docs/cnab/manuais`. Seções usadas: 6 (carteiras
  110 e 112), 7.1.3 (campo livre) e 7.3 (DV do nosso número, com exemplo resolvido)
- CrediSIS (097) — *Padronização Boletos de Pagamento*, Cooperativa Central de Crédito Noroeste
  Brasileiro Ltda., v1.0 (maio/2017): define a composição do nosso número
  `097XAAAACCCCCCSSSSSS` (com `X` = módulo 11 do CPF/CNPJ do beneficiário). **Anterior à
  IN RFB 2.229/2024** — não cobre CNPJ alfanumérico.
- Citibank (745) — layout Citibank de cobrança 400 posições

## Regra de preenchimento

- Registrar no arquivo do banco a URL, a versão do manual e a data de consulta.
- Quando o manual for recebido por gerente/canal privado, registrar nome do documento, versão e
  data, sem publicar dados sensíveis.
- Enquanto não houver evidência oficial de uma regra, a fonte de verdade é a **paridade byte a
  byte com vetores de referência** (fixtures em `tests/fixtures/`), explicitamente anotada nos documentos.

## Fixtures de retorno externos (regressão)

Além dos vetores próprios, o parser e o validador estrutural são exercitados contra retornos CNAB
**reais de terceiros**, em `tests/fixtures/retorno/externos/` (Caixa 240, HSBC 400, Sicredi 400).
Extraídos do projeto **[laravel-boleto](https://github.com/eduardokum/laravel-boleto)** sob **licença
MIT** — atribuição completa em [`externos/NOTICE.md`](../../tests/fixtures/retorno/externos/NOTICE.md).

## Motivos no retorno de cobrança

Consulta em 14/12/2026. Posições inclusivas, base 1. Os links do Git apontam para
cópias dos manuais dos bancos em uma revisão fixa do BRCobrança.

| Banco | Manual e seção | Campo conferido |
|---|---|---|
| 004 | [Cobrança Eletrônica BNB v2.0](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/BNB/Novo%20Manual%20Leiaute%20CNAB400%20v2%200.pdf), 15/07/2011, §7.2 e notas 3, 4 e 8 | 280–394, indicadores. Serviço recusado = original + 50. Cada `1` de 280 a 356 aponta para o erro 01 a 77. 357–394 vagas. |
| 033 / 240 | [Santander H7815 v8.5](https://cms.santander.com.br/sites/WPS/documentos/arq-layout-de-arquivos-download-cob240ptbr/26-02-25_131410_h7815_layout_cobran%C3%A7a_cnab_240_posi%C3%A7%C3%B5es_padr%C3%A3o_santander_multibanco_fev_2026_v.8.5_%28portugu%C3%AAs%29.pdf), fev/2026, segmento T, nota 40-A | 209–218, cinco pares. |
| 033 / 400 | [Santander H7800 v2.38](https://cms.santander.com.br/sites/WPS/documentos/arq-layout-de-arquivos-download-cob400ptbr/26-11-06_133532_h7800_layout_de_cobranca_353_400_posicoes_v_2_38_out_2026_portugues.pdf), out/2026, nota 31 | 137–145, três trios. 146 reservado. |
| 001 | [BB CBR643, convênios de sete posições](https://www.bb.com.br/docs/pub/emp/empl/dwn/Doc2628CBR643Pos7.pdf), jul/2023, campo 14 e nota 05 | 87–88, natureza do recebimento. Para comando 03, motivo da recusa. |
| 041 | [Banrisul CNAB 400 ed. 06-2](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/Banrisul/CobrancaEletronicaBanrisul_pdr400_vrs15072015_ed06-2.pdf), jul/2015, §3.6 | 383–392, motivos de dois caracteres no detalhe de título. |
| 070 | [BRB Cobrança v077](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/BRB/BRB%20Cobran%C3%A7a%20%20-%20Manual%20e%20Leiautes%20-%20Maio2017%20%28vers%C3%A3o%20077%29.xls), maio/2017, abas Leiaute Retorno e Exemplo Retorno | 365–394, campo alfanumérico único, inclui código e mensagem. |
| 136 | [Unicred COB136](https://www.unicred.com.br/site/LayoutdeRetorno-de-Boletos-CNAB-400.pdf), revisão de 09/03/2023, detalhe e informações adicionais | 319–326, complemento do movimento. Pares como 01 e 04. Ver ressalva abaixo. |
| 237 | [Bradesco 4008.524.0121 v11](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/Bradesco/4008-524-0121-layout-cobranca-versao-portugues.pdf), PDF de 27/07/2017, p. 47 | 319–328, até cinco pares. |
| 336 | [C6 Manual CNAB v2.7](https://cms-assets-p.c6bank.com.br/uploads/manual-cnab.pdf), jul/2025, campo 143 e nota 13 | 378–393, códigos de quatro dígitos. |
| 341 | [Itaú Cobrança CNAB 400](https://download.itau.com.br/bankline/layout_cobranca_400bytes_cnab_itau.pdf), edição jan/2017, nota 20 | 378–385, até quatro pares na rejeição do título. |

**BNB.** A remissão do detalhe à nota 07 diverge da numeração da tabela, impressa como
nota 8. O [manual anterior](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/BNB/PADRAO%20BNB%20-%20CNAB400.pdf)
também restringe a tabela aos registros rejeitados. A posição 215–227 é IOC de seguro.
O detalhe não define um campo separado de outros recebimentos. Não se deduziu IOF ou
outros recebimentos da tabela de erros.

**Unicred.** O header COB136 fixa `136UNICREDDOBRASIL` em 77–94.
`CNAB400UNICRED.RET` coincide byte a byte com o [arquivo de origem](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/spec/arquivos/CNAB400UNICRED.RET).
Header `001BANCO DO BRASIL` e trailer `9201001` identificam o leiaute do BB.
Não há comprovação de convênio compartilhado nem de troca de arquivo. Falta um retorno
real 136. O manual também lista N10 e N11 sem esclarecer o empacotamento em oito
posições. O recorte em pares foi mantido e não está validado para esses casos.
