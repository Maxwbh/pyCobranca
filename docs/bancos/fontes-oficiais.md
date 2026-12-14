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
| Bradesco (237) | [Validador de leiautes](https://wspf.bradesco.com.br/wsValidadorUniversal/validadorgeral) · Layout CNAB 240 e 400 posições · Especificação de Boleto (ago/2015) | CNAB 240/400 e tabelas de ocorrência. || 319–328: até cinco códigos de 2 posições. |
| Itaú (341) | [CNAB 400](https://download.itau.com.br/bankline/layout_cobranca_400bytes_cnab_itau.pdf) · [CNAB 240](https://download.itau.com.br/bankline/cobranca_cnab240.pdf) · Especificação de Boleto (mar/2015) | Cobrança bancária CNAB. || 378–385: até quatro códigos de 2 posições. |
| Santander (033) | [Layout de arquivos](https://www.santander.com.br/layout-de-arquivos) · Cobrança 400 posições H7800 (v2.33, jun/2024) · CNAB 240 H7815 (Multibanco) · Código de barras (v34, set/2021) | CNAB e boleto/código de barras. |
| Caixa (104) | [CNAB 400](https://www.caixa.gov.br/Downloads/cobranca-caixa/Manual_de_Leiaute_de_Arquivo_Eletronico_CNAB_400.pdf) · [CNAB 240](https://www.caixa.gov.br/Downloads/cobranca-caixa/Manual_de_Leiaute_de_Arquivo_Eletronico_CNAB_240.pdf) · Manual de Boleto (2020) · Código de barras SIGCB | CNAB e boleto SIGCB. |
| C6 Bank (336) | [Manual CNAB](https://cms-assets-p.c6bank.com.br/uploads/manual-cnab.pdf) · [Boleto de Cobrança](https://www.c6bank.com.br/boletocobranca/) · [Developers](https://developers.c6bank.com.br/) | CNAB 400, boleto e APIs. || 378–393: códigos de 4 dígitos. |
| Sicoob (756) | [Validador CNAB](https://www.sicoob.com.br/web/sicoob/validador-cnab) (só CNAB240) · [`Layout_Cobranca_CNAB400.xls`](https://www.sicoob.com.br/documents/20128/263767178/Layout_Cobranca_CNAB400.xls) (portal Sicoob, 19/05/2025) · Sicoobnet Empresarial | CNAB 240/400 e homologação. O XLS traz as abas de remessa e retorno 400 — o validador não oferece 400, mas o layout segue publicado. |
| Sicredi (748) | [Cobrança para empresas / manuais CNAB](https://www.sicredi.com.br/site/recebimentos-para-empresa/cobranca/) · Manual CNAB 240 e CNAB 400 (ago/2019) · [API Pix PJ](https://www.sicredi.com.br/site/pixpj/api-pix/) | CNAB 240/400 e Pix. |
| Banco do Nordeste (004) | [Cobrança BNB](https://www.bnb.gov.br/cobranca-bancaria) · Cobrança Eletrônica BNB · Padrão BNB CNAB 400 | CNAB 400. || 280–394: tabela de bandeiras (280 = erro 01 … 356 = erro 77), só em registro rejeitado. Sem data de crédito no registro. |
| Banrisul (041) | [Cobrança Banrisul](https://www.banrisul.com.br/) · Layout Cobrança CNAB 400 e CNAB 240 posições | CNAB 240/400. || 383–392: códigos de 2 posições, lidos em pares; o manual não diz quantos cabem na faixa. |
| Ailos (085) | [Cooperativas Ailos](https://ailos.coop.br/) · Manual Técnico de Cobrança Bancária — 240 Posições | CNAB 240. |
| Unicred (136) | [Unicred](https://www.unicred.com.br/) · Manual de Cobrança Unicred (leiautes CNAB 240 e CNAB 400) | CNAB 240/400. || 319–326: um código de 2 ou 3 dígitos. |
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

## Motivo da ocorrência no retorno CNAB — conferência de 14/12/2026

Cada faixa de `motivo_ocorrencia` em `pycobranca/cnab/retorno/` foi conferida contra o registro
de detalhe do retorno no manual do banco. Quando o site do banco recusou o download automatizado
ou não publicava o leiaute — o PDF do portal do Banco do Nordeste é o manual do aplicativo S707,
sem posições —, o documento veio dos diretórios que guardam os manuais dos próprios bancos nos
projetos [laravel-boleto](https://github.com/eduardokum/laravel-boleto) (`manuais/`) e
[BRCobrança](https://github.com/kivanio/brcobranca) (`docs/`, revisão `9e28ee2`). Só valeu o
documento que traz a identificação do banco. O que essa conferência corrigiu está no
[CHANGELOG](../changelog.md) da 1.1.3.

| Banco | Documento | Onde | Seção | Faixa e formato |
|-------|-----------|------|-------|-----------|
| Banco do Nordeste (004) | *Novo Manual Leiaute CNAB 400* v2.0 (15/07/2011) e o anterior *Padrão CNAB — Manual de instruções e geração dos arquivos* | [BRCobrança](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/BNB/Novo%20Manual%20Leiaute%20CNAB400%20v2%200.pdf) · laravel-boleto, `manuais/BNB/` | Registro de transação do retorno; v2.0 notas 7 e 8, anterior notas 5 e 6 | 280–394: tabela de bandeiras (280 = erro 01 … 356 = erro 77), só em registro rejeitado. Sem data de crédito no registro. |
| Santander (033) — 240 | *H7815 — Layout Cobrança CNAB 240 posições*, v8.5 (fev/2026) e v2.9 (abr/2018) | [cms.santander.com.br](https://cms.santander.com.br/sites/WPS/documentos/arq-layout-de-arquivos-download-cob240ptbr/26-02-25_131410_h7815_layout_cobran%C3%A7a_cnab_240_posi%C3%A7%C3%B5es_padr%C3%A3o_santander_multibanco_fev_2026_v.8.5_%28portugu%C3%AAs%29.pdf) · laravel-boleto, `manuais/SANTANDER/` | Segmento T, 209–218; v8.5 notas 40-A e 40-C, v2.9 notas 41-A e 41-C | 209–218 do segmento T: cinco códigos de 2 posições. |
| Santander (033) — 400 | *H7800 — Layout de Cobrança 353/400 posições*, v2.38 (out/2026) e v2.33 (jun/2024) | [cms.santander.com.br](https://cms.santander.com.br/sites/WPS/documentos/arq-layout-de-arquivos-download-cob400ptbr/26-11-06_133532_h7800_layout_de_cobranca_353_400_posicoes_v_2_38_out_2026_portugues.pdf) · laravel-boleto, `manuais/SANTANDER/` | Registro de detalhe do retorno, 137–145; nota 31 | 137–145: três códigos de 3 posições; a 146 é reservada. |
| Unicred (136) | *Layout de Retorno de Boletos – CNAB 400 posições* (Cobrança Web, Unicred do Brasil) | laravel-boleto, `manuais/UNICRED/CNAB400/` | Complemento do movimento, 319–326 | 319–326: um código de 2 ou 3 dígitos. |
| Itaú (341) | *Layout de Arquivos – CNAB 400* (jan/2017) | [download.itau.com.br](https://download.itau.com.br/bankline/layout_cobranca_400bytes_cnab_itau.pdf) | Registro de detalhe do retorno, 378–385; nota 20; tabela 1 | 378–385: até quatro códigos de 2 posições. |
| C6 Bank (336) | *Layout de Arquivos, Cobrança Bancária, Padrão CNAB 400*, v2.7 (jul/2025) | [cms-assets-p.c6bank.com.br](https://cms-assets-p.c6bank.com.br/uploads/manual-cnab.pdf) | Campo 143 (378–393); nota 13 | 378–393: códigos de 4 dígitos. |
| Bradesco (237) | *Manual de Procedimentos 4008.524.0121 — Troca de Arquivos, Cobrança Bradesco*, versão 11 | laravel-boleto, `manuais/BRADESCO/400_posicoes.pdf` | Motivos das ocorrências, 319–328 | 319–328: até cinco códigos de 2 posições. |
| Banrisul (041) | *Leiaute CNAB 400 Posições Padrão Febraban com Código de Agência com 4 Dígitos*, ed. 06-2 (jul/2015) | [BRCobrança](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/Banrisul/CobrancaEletronicaBanrisul_pdr400_vrs15072015_ed06-2.pdf) · laravel-boleto, `manuais/BANRISUL/` | Item 3.6 e registro do retorno, 383–392 | 383–392: códigos de 2 posições, lidos em pares; o manual não diz quantos cabem na faixa. |
| BRB (070) | *BRB Cobrança — Manual e Leiautes* v077 (maio/2017) | [BRCobrança](https://github.com/kivanio/brcobranca/blob/9e28ee273444a098b88aa1742452e28d8d189de1/docs/BRB/BRB%20Cobran%C3%A7a%20%20-%20Manual%20e%20Leiautes%20-%20Maio2017%20%28vers%C3%A3o%20077%29.xls) | Abas *Leiaute Retorno* e *Exemplo Retorno*, 365–394 | 365–394: texto livre de 30 posições (o exemplo do manual traz "CEP inválido"). |

**Banco do Brasil (001), sem alteração.** A faixa 87–88 foi conferida contra o CBR643
(convênios de 7 posições, jul/2023, campo 14 e nota 05): traz a natureza do recebimento e, no
comando 03, o motivo da recusa. O documento não está arquivado aqui, porque o portal do BB recusa
download automatizado.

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
