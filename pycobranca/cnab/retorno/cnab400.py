"""Parsing de retorno CNAB 400.

Cada banco é identificado pelo código lido do header (posições 76–78) e possui
um mapa posicional próprio. O **header** (primeira linha, tipo 0) e o **trailer**
(tipo 9) são ignorados: ``registros`` contém apenas os registros de detalhe
(títulos), não os registros de controle.
"""

from __future__ import annotations

import warnings

from ...core.dv import modulo11_flex
from ...exceptions import LayoutGenerico
from .base import RegistroRetorno, extrai_campo, transforma_motivo

__all__ = [
    "parse_cnab400",
    "banco_do_arquivo_400",
    "LAYOUTS_400",
    "REGISTROS_COMPLEMENTARES_400",
]

# Mapa posicional por banco: {atributo: (inicio, fim)} com faixas inclusivas.
# ``motivo_ocorrencia`` recebe uma tupla extra (inicio, fim, modo).
LAYOUTS_400: dict[str, dict[str, tuple]] = {
    "077": {  # Banco Inter — Manual CNAB 400 V9 (06/07/2026), seção 5.2 (posições 1-based)
        # Layout bem distante do comum: a ocorrência fica em 90-91, não em 109-110,
        # e o vencimento em 119-124, não em 147-152. Sem esta entrada o parser cairia
        # no fallback do Itaú e leria "seu número" como código de ocorrência — erro
        # silencioso, com o arquivo inteiro parecendo válido.
        "codigo_registro": (0, 0),
        "cedente_com_dv": (3, 16),  # 004-017 inscrição da empresa
        "carteira": (20, 22),  # 021-023
        "agencia_sem_dv": (23, 26),  # 024-027 — agência única 0001
        "convenio": (27, 36),  # 028-037 conta corrente
        "nosso_numero": (70, 80),  # 071-081 nosso número + DV
        "codigo_ocorrencia": (89, 90),  # 090-091
        "data_ocorrencia": (91, 96),  # 092-097
        "documento_numero": (97, 106),  # 098-107 "seu número"
        "data_vencimento": (118, 123),  # 119-124
        "valor_titulo": (124, 136),  # 125-137
        "banco_recebedor": (137, 139),  # 138-140
        "agencia_recebedora_com_dv": (140, 143),  # 141-144
        "especie_documento": (144, 145),  # 145-146
        "valor_recebido": (159, 171),  # 160-172 valor pago
        "data_credito": (172, 177),  # 173-178
        "motivo_ocorrencia": (240, 379, "raw"),  # 241-380 motivo da rejeição
        "sequencial": (394, 399),  # 395-400
    },
    "756": {  # Sicoob — Layout_Cobranca_CNAB400.xls (portal Sicoob, 19/05/2025), aba 04
        # O nosso número ocupa **63-73 mais o DV em 74** — doze posições contra as
        # oito que o layout de reserva lê. Ele truncava três dígitos e o dígito
        # verificador, em silêncio. A data de crédito é outro deslocamento grande:
        # fica em 176-181, e o de reserva lê 296-301.
        "codigo_registro": (0, 0),
        "cedente_com_dv": (3, 16),  # 004-017 CPF/CNPJ do beneficiário
        "agencia_sem_dv": (17, 21),  # 018-022 prefixo da cooperativa + DV
        "convenio": (22, 30),  # 023-031 conta corrente + DV
        "nosso_numero": (62, 73),  # 063-074 número(11) + DV(1)
        "motivo_ocorrencia": (80, 81, "raw"),  # 081-082 código de baixa/recusa
        "carteira": (106, 107),  # 107-108 carteira/modalidade, duas posições
        "codigo_ocorrencia": (108, 109),  # 109-110 comando/movimento
        "data_ocorrencia": (110, 115),  # 111-116 entrada/liquidação
        "documento_numero": (116, 125),  # 117-126 "seu número"
        "data_vencimento": (146, 151),  # 147-152
        "valor_titulo": (152, 164),  # 153-165
        "banco_recebedor": (165, 167),  # 166-168
        "agencia_recebedora_com_dv": (168, 172),  # 169-173
        "especie_documento": (173, 174),  # 174-175
        "data_credito": (175, 180),  # 176-181 — não 296-301
        "valor_tarifa": (181, 187),  # 182-188 — sete posições, não treze
        "outras_despesas": (188, 200),  # 189-201
        "iof": (214, 226),  # 215-227 IOF do desconto
        "valor_abatimento": (227, 239),  # 228-240
        "desconto": (240, 252),  # 241-253
        "valor_recebido": (253, 265),  # 254-266
        "juros_mora": (266, 278),  # 267-279
        "outros_recebimento": (279, 291),  # 280-292
        "abatimento_nao_aproveitado": (292, 304),  # 293-305
        "valor_lancamento": (305, 317),  # 306-318
        "indicativo_lancamento": (318, 318),  # 319
        "indicador_valor": (319, 319),  # 320
        "valor_ajuste": (320, 331),  # 321-332
        "sequencial": (394, 399),  # 395-400
    },
    "748": {  # Sicredi — Manual CNAB 400 v2.4 (26/09/2022), seção 9.2
        # O desvio decisivo é o **nosso número em 48-62 (quinze posições)**. O
        # layout de reserva lê 63-70, que no Sicredi é *filler* — e devolvia
        # zeros lidos de espaço em branco, com aparência de número válido. Foi
        # medido no retorno real de ``fixtures/retorno/externos``: o arquivo traz
        # ``00000162000015`` e o fallback entregava ``00000000``.
        "codigo_registro": (0, 0),
        "carteira": (1, 1),  # 002 — A simples, B caucionada, C descontada, D vinculada
        "tipo_cobranca": (13, 13),  # 014 — "A" = Sicredi cobrança com registro
        "nosso_numero": (47, 61),  # 048-062 sem edição
        "codigo_ocorrencia": (108, 109),  # 109-110
        "data_ocorrencia": (110, 115),  # 111-116
        "documento_numero": (116, 125),  # 117-126 "seu número"
        "data_vencimento": (146, 151),  # 147-152
        "valor_titulo": (152, 164),  # 153-165
        "especie_documento": (174, 174),  # 175 — uma letra, não dois dígitos
        "valor_tarifa": (175, 187),  # 176-188 despesas de cobrança
        "outras_despesas": (188, 200),  # 189-201 custas de protesto
        "valor_abatimento": (227, 239),  # 228-240
        "desconto": (240, 252),  # 241-253
        "valor_recebido": (253, 265),  # 254-266 valor efetivamente pago
        "juros_mora": (266, 278),  # 267-279
        "outros_recebimento": (279, 291),  # 280-292 multa
        "motivo_ocorrencia": (318, 327, "chunk2"),  # 319-328, cinco pares
        # 329-336 é AAAAMMDD, oito posições — o resto do layout usa DDMMAA em
        # seis. Fica cru, como vem: converter aqui esconderia a diferença.
        "data_credito": (328, 335),
        "sequencial": (394, 399),  # 395-400
    },
    "422": {  # Banco Safra — Leiaute de Arquivos, Cobrança CNAB 400, seção 6.2
        # Datas e valores caem nas posições comuns, mas o **nosso número ocupa
        # 63-71 (nove posições)**, contra as oito do Itaú. No fallback o último
        # dígito — que é justamente o DV — seria cortado em silêncio, e a
        # conciliação passaria a comparar um número que não é o do título.
        # O motivo também muda de lugar: aqui é o código de rejeição em 105-107.
        "codigo_registro": (0, 0),
        "cedente_com_dv": (3, 16),  # 004-017 inscrição da empresa
        "agencia_sem_dv": (17, 21),  # 018-022 cód. do beneficiário: agência(5)
        "convenio": (22, 30),  # 023-031 e conta de cobrança(9)
        "nosso_numero": (62, 70),  # 063-071 sequencial(8) + DV
        "motivo_ocorrencia": (104, 106, "raw"),  # 105-107 código de rejeição
        "carteira": (107, 107),  # 108
        "codigo_ocorrencia": (108, 109),  # 109-110
        "data_ocorrencia": (110, 115),  # 111-116
        "documento_numero": (116, 125),  # 117-126 "seu número"
        "data_vencimento": (146, 151),  # 147-152
        "valor_titulo": (152, 164),  # 153-165
        "banco_recebedor": (165, 167),  # 166-168
        "agencia_recebedora_com_dv": (168, 172),  # 169-173
        "especie_documento": (173, 174),  # 174-175
        "valor_tarifa": (175, 187),  # 176-188
        "iof": (214, 226),  # 215-227
        "valor_abatimento": (227, 239),  # 228-240
        "desconto": (240, 252),  # 241-253
        "valor_recebido": (253, 265),  # 254-266 valor líquido pago
        "juros_mora": (266, 278),  # 267-279
        "outros_recebimento": (279, 291),  # 280-292
        "data_credito": (295, 300),  # 296-301
        "sequencial": (394, 399),  # 395-400
    },
    # Itaú — motivo conferido com "Layout de Arquivos – CNAB 400" (jan/2017), nota 20:
    # até quatro códigos de erro de 2 posições em 378-385. Demais campos não conferidos.
    "341": {
        "codigo_registro": (0, 0),
        "agencia_com_dv": (17, 20),
        "cedente_com_dv": (23, 28),
        "nosso_numero": (62, 69),
        "carteira_variacao": (82, 84),
        "carteira": (107, 107),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 115),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "especie_documento": (173, 174),
        "valor_tarifa": (175, 187),
        "iof": (214, 226),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "outros_recebimento": (279, 291),
        "data_credito": (295, 300),
        "motivo_ocorrencia": (377, 384, "chunk2"),
        "sequencial": (394, 399),
    },
    # Bradesco — motivo conferido com o Manual de Procedimentos 4008.524.0121, versão 11:
    # até cinco motivos de 2 posições em 319-328. Demais campos não conferidos.
    "237": {
        "codigo_registro": (0, 0),
        "carteira": (21, 23),
        "agencia_sem_dv": (24, 28),
        "cedente_com_dv": (29, 36),
        "nosso_numero": (70, 81),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 115),
        "documento_numero": (116, 125),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "especie_documento": (173, 174),
        "valor_tarifa": (175, 187),
        "iof": (214, 226),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "outros_recebimento": (279, 291),
        "data_credito": (295, 300),
        "motivo_ocorrencia": (318, 327, "chunk2"),
        "sequencial": (394, 399),
    },
    "001": {  # Banco do Brasil
        "codigo_registro": (0, 0),
        "agencia_com_dv": (17, 21),
        "cedente_com_dv": (22, 30),
        "nosso_numero": (63, 79),
        "motivo_ocorrencia": (86, 87, "bb2"),
        "carteira_variacao": (91, 93),
        "carteira": (106, 107),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 115),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "especie_documento": (173, 174),
        "data_credito": (175, 180),
        "valor_tarifa": (181, 187),
        "iof": (214, 226),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "outros_recebimento": (279, 291),
        "sequencial": (394, 399),
    },
    # Santander — motivo conferido com o H7800, "Layout de Cobrança 353/400 posições",
    # v2.38 (out/2026) e v2.33 (jun/2024), nota 31. Demais campos não conferidos. Os
    # campos PIX vêm do registro 2, não daqui: ver ``REGISTROS_COMPLEMENTARES_400``.
    "033": {
        "codigo_registro": (0, 0),
        "agencia_com_dv": (17, 20),
        "cedente_com_dv": (23, 28),
        "nosso_numero": (62, 69),
        "carteira": (107, 107),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 115),
        # três códigos de erro de 3 posições: 137-139, 140-142, 143-145; 146 reservada
        "motivo_ocorrencia": (136, 144, "chunk3"),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "especie_documento": (173, 174),
        "valor_tarifa": (175, 187),
        "iof": (214, 226),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "outros_recebimento": (279, 291),
        "data_credito": (295, 300),
        "sequencial": (394, 399),
    },
    # Banco do Nordeste — "Novo Manual Leiaute CNAB 400" v2.0 (15/07/2011), notas 7 e 8,
    # e o anterior "Padrão CNAB: Manual de instruções e geração dos arquivos", notas 5 e
    # 6: arquivo-retorno, registro de transação. Conferido campo a campo; posições 1-based.
    "004": {
        "codigo_registro": (0, 0),
        "agencia_sem_dv": (17, 20),  # 018-021
        "cedente_com_dv": (23, 30),  # 024-030 conta + 031 dígito
        "nosso_numero": (62, 69),  # 063-069 + 070 dígito
        "carteira": (107, 107),  # 108
        "codigo_ocorrencia": (108, 109),  # 109-110 código de serviço (nota 5)
        "data_ocorrencia": (110, 115),  # 111-116
        "documento_numero": (116, 125),  # 117-126 seu número
        "data_vencimento": (146, 151),  # 147-152
        "valor_titulo": (152, 164),  # 153-165
        "banco_recebedor": (165, 167),  # 166-168
        "especie_documento": (173, 174),  # 174-175
        "valor_tarifa": (175, 187),  # 176-188
        "outras_despesas": (188, 200),  # 189-201
        "juros_desconto": (201, 213),  # 202-214 juros de operações de desconto
        "iof": (214, 226),  # 215-227 IOC de operações de seguro
        "valor_abatimento": (227, 239),  # 228-240
        "desconto": (240, 252),  # 241-253
        "valor_recebido": (253, 265),  # 254-266
        "juros_mora": (266, 278),  # 267-279
        # 280-394 "Tabela de Erros": bandeira por posição, só em rejeição (nota 6).
        # Sem data de crédito: o mapa lia 147-152, que é o vencimento. O manual diz
        # que 296-301 "poderão conter" a data de crédito na liquidação, mas a
        # fixture real liquidada traz "001110" ali — não é data. Fica sem mapa até
        # um arquivo real confirmar a posição.
        "motivo_ocorrencia": (279, 393, "bnb"),
        "sequencial": (394, 399),
    },
    # Banrisul — motivo conferido com o "Leiaute CNAB 400 Posições Padrão Febraban com
    # Código de Agência com 4 Dígitos", ed. 06-2 (jul/2015), item 3.6: posições 383-392,
    # ocorrências 03, 16 e 18, códigos de 2 dígitos — lidos em pares. Demais campos não
    # conferidos.
    "041": {
        "codigo_registro": (0, 0),
        "agencia_sem_dv": (17, 20),
        "cedente_com_dv": (21, 29),
        "nosso_numero": (62, 71),
        "carteira": (107, 107),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 115),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "especie_documento": (173, 174),
        "valor_tarifa": (175, 187),
        "iof": (188, 200),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "outros_recebimento": (279, 291),
        "data_credito": (295, 300),
        "motivo_ocorrencia": (382, 391, "chunk2"),
        "sequencial": (394, 399),
    },
    "097": {  # CrediSIS
        "codigo_registro": (0, 0),
        "nosso_numero": (62, 72),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "valor_recebido": (253, 265),
        "data_credito": (175, 180),
        "sequencial": (394, 399),
    },
    # C6 — motivo conferido com o "Layout de Arquivos, Cobrança Bancária, Padrão CNAB
    # 400" v2.7 (jul/2025), campo 143 e nota 13: código da recusa em 378-393, códigos
    # de 4 dígitos. Demais campos não conferidos.
    "336": {
        "codigo_registro": (0, 0),
        "cedente_com_dv": (17, 28),
        "documento_numero": (37, 61),
        "nosso_numero": (62, 72),
        "carteira": (106, 107),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 115),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "valor_tarifa": (175, 187),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "outros_recebimento": (279, 291),
        "data_credito": (295, 300),
        "motivo_ocorrencia": (377, 392, "chunk4"),
        "sequencial": (394, 399),
    },
    # Unicred — motivo conferido com o "Layout de Retorno de Boletos – CNAB 400
    # posições" (Cobrança Web, Unicred do Brasil): complemento do movimento em
    # 319-326, um código de 2 ou 3 dígitos. Demais campos não conferidos — o manual
    # põe a data de crédito em 176-181 e a de liquidação em 111-116.
    "136": {
        "codigo_registro": (0, 0),
        "agencia_sem_dv": (17, 20),
        "cedente_com_dv": (22, 30),
        "nosso_numero": (45, 61),
        "codigo_ocorrencia": (108, 109),
        "data_credito": (110, 115),
        "data_vencimento": (146, 151),
        "valor_titulo": (152, 164),
        "banco_recebedor": (165, 167),
        "agencia_recebedora_com_dv": (168, 172),
        "valor_tarifa": (181, 187),
        "valor_abatimento": (227, 239),
        "desconto": (240, 252),
        "valor_recebido": (253, 265),
        "juros_mora": (266, 278),
        "motivo_ocorrencia": (318, 325, "raw"),
        "sequencial": (394, 399),
    },
    "070": {  # Banco de Brasília / BRB (datas de 8 posições)
        "codigo_registro": (0, 0),
        "cedente_com_dv": (20, 36),
        "nosso_numero": (70, 81),
        "codigo_ocorrencia": (108, 109),
        "data_ocorrencia": (110, 117),
        "data_vencimento": (148, 155),
        "valor_titulo": (156, 168),
        "banco_recebedor": (169, 171),
        "especie_documento": (177, 178),
        "valor_tarifa": (179, 191),
        "iof": (218, 230),
        "valor_abatimento": (231, 243),
        "desconto": (244, 256),
        "valor_recebido": (257, 269),
        "outros_recebimento": (283, 295),
        "data_credito": (299, 306),
        # BRB, "Manual e Leiautes" v077 (maio/2017), aba Leiaute Retorno: 365-394, motivo
        # de rejeição em texto livre de 30 posições (o exemplo traz "CEP inválido").
        "motivo_ocorrencia": (364, 393, "raw"),
        "sequencial": (394, 399),
    },
}


#: Registros que **completam** o título do tipo 1 logo antes deles — tipo do
#: registro → campos que ele traz para aquele título (vazio: só é pulado). Sem
#: isto, cada um viraria um título a mais, lido com o mapa do tipo 1.
REGISTROS_COMPLEMENTARES_400: dict[str, dict[str, dict[str, tuple[int, int]]]] = {
    # Bradesco — "Manual de Procedimentos Operacionais para Troca de Arquivos",
    # versão Março/2023: retorno com os registros 0, 1, 3, 4 e 9.
    "237": {
        "3": {},  # rateio de crédito
        "4": {  # QR Code
            "codigo_chave_dict": (28, 104),  # 029–105 chave Pix / URL do QR Code
            "txid": (105, 139),  # 106–140
        },
    },
    # Santander — H7800, "Layout de Cobrança 353/400 posições", v2.38: retorno com
    # os registros 0, 1, 2, 3 e 9.
    "033": {
        "2": {  # dados do QR Code (PIX)
            "tipo_chave_dict": (1, 1),  # 002
            "codigo_chave_dict": (2, 78),  # 003–079 chave DICT / URL gerada
            "txid": (79, 113),  # 080–114
        },
        "3": {},  # vínculo a ativo financeiro
    },
}


def banco_do_arquivo_400(primeira_linha: str) -> str:
    """Código do banco no header do retorno CNAB 400 (posições 76–78)."""
    return primeira_linha[76:79]


def parse_cnab400(linhas: list[str], codigo_banco: str) -> list[RegistroRetorno]:
    layout = LAYOUTS_400.get(codigo_banco)
    if layout is None:
        # Fallback: layout do Itaú (equivalente ao RetornoCnab400 legado). O
        # arquivo é lido até o fim e nada é levantado — por isso o aviso: os
        # campos podem sair de posições que não são as deste banco.
        layout = LAYOUTS_400["341"]
        warnings.warn(
            f"retorno CNAB 400 do banco {codigo_banco!r} lido com o layout genérico: "
            "não há mapa próprio para ele, e os campos podem estar em outras posições",
            LayoutGenerico,
            stacklevel=2,
        )
    complementares = REGISTROS_COMPLEMENTARES_400.get(codigo_banco, {})
    registros: list[RegistroRetorno] = []
    for linha in linhas[1:]:  # ignora o header (except: [1])
        if not linha.strip():
            continue
        if linha[0] == "9":  # ignora o trailer: registro de controle, não é título
            continue
        if linha[0] in complementares:
            # Completa o título anterior; um complemento sem título antes é órfão.
            if registros:
                for attr, faixa in complementares[linha[0]].items():
                    setattr(registros[-1], attr, extrai_campo(linha, faixa))
            continue
        registro = RegistroRetorno()
        faixa_ocorrencia = layout.get("codigo_ocorrencia")
        ocorrencia = extrai_campo(linha, faixa_ocorrencia) if faixa_ocorrencia else None
        for attr, faixa in layout.items():
            if attr == "motivo_ocorrencia":
                inicio, fim, modo = faixa
                bruto = linha[inicio : fim + 1]
                setattr(registro, attr, transforma_motivo(bruto, modo, ocorrencia))
            else:
                setattr(registro, attr, extrai_campo(linha, faixa))
        # Bradesco calcula a agência com DV a partir da agência sem DV (módulo 11).
        if codigo_banco == "237" and registro.agencia_sem_dv:
            dv = modulo11_flex(registro.agencia_sem_dv)
            registro.agencia_com_dv = f"{registro.agencia_sem_dv}-{dv}"
        registros.append(registro)
    return registros
