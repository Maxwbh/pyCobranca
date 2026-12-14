"""Motivo da ocorrência no retorno CNAB, conferido contra o manual de cada banco.

Cada teste monta o registro **nas posições que o manual do banco define** — não
nas do mapa da engine —, porque o que se quer pegar é justamente o mapa errado.
Um teste que lesse a faixa do próprio mapa para montar o arquivo concordaria com
qualquer faixa, inclusive com uma invertida.

Os manuais e as seções citadas estão em ``docs/bancos/fontes-oficiais.md``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from pycobranca.cnab.retorno import Retorno
from pycobranca.cnab.retorno.cnab240 import LAYOUTS_240
from pycobranca.cnab.retorno.cnab400 import LAYOUTS_400
from pycobranca.contracts import retorno_item_para_api, valida_contrato
from pycobranca.exceptions import LayoutGenerico

FIXTURES = Path(__file__).parent / "fixtures" / "retorno"


# --------------------------------------------------------------------------- #
# Montagem posicional (posições base 1, como nos manuais)
# --------------------------------------------------------------------------- #


def _grava(linha: list[str], inicio: int, texto: str) -> None:
    """Escreve ``texto`` a partir da posição ``inicio`` (base 1)."""
    linha[inicio - 1 : inicio - 1 + len(texto)] = list(texto)


def _retorno_400(banco: str, campos: dict[int, str]) -> Retorno:
    """Retorno CNAB 400 com um registro de detalhe montado posição a posição."""
    header = list(" " * 400)
    _grava(header, 1, "02RETORNO01COBRANCA")
    _grava(header, 77, banco)
    detalhe = list(" " * 400)
    _grava(detalhe, 1, "1")
    for inicio, texto in campos.items():
        _grava(detalhe, inicio, texto)
    trailer = "9" + " " * 399
    return Retorno.ler_linhas(["".join(header), "".join(detalhe), trailer], layout="400")


def _retorno_240(banco: str, segmento_t: dict[int, str]) -> Retorno:
    """Retorno CNAB 240 com um par T/U montado posição a posição."""
    header = list(" " * 240)
    _grava(header, 1, banco + "00000")
    t = list(" " * 240)
    _grava(t, 1, banco + "0001" + "3" + "00001" + "T")
    for inicio, texto in segmento_t.items():
        _grava(t, inicio, texto)
    u = list(" " * 240)
    _grava(u, 1, banco + "0001" + "3" + "00002" + "U")
    return Retorno.ler_linhas(["".join(header), "".join(t), "".join(u)], layout="240")


def _motivo(retorno: Retorno):
    (registro,) = retorno.registros
    return registro.motivo_ocorrencia


# --------------------------------------------------------------------------- #
# 004 — Banco do Nordeste, CNAB 400
# --------------------------------------------------------------------------- #
#
# Manual "Padrão CNAB — Manual de instruções e geração dos arquivos", registro de
# transação do retorno: 280–394 é a "Tabela de Erros" (nota 6). Não é uma lista de
# códigos: cada posição com "1" indica um erro — a 280 é o erro 01, a 296 o 17, a
# 356 o 77. E só vale para registro rejeitado, que volta com o código do serviço
# original acrescido de 50 (nota 5). Na liquidação, a observação do mesmo registro
# avisa que 296–301 "poderão conter a data de crédito".


def _bnb(ocorrencia: str, bandeiras: str = "") -> Retorno:
    return _retorno_400("004", {109: ocorrencia, 280: bandeiras})


def test_bnb_liquidacao_real_nao_devolve_motivo() -> None:
    """A fixture real é uma liquidação (06): as bandeiras em 298–300 não são erro."""
    retorno = Retorno.ler(FIXTURES / "CNAB400BANCONORDESTE.RET")
    (registro,) = retorno.registros
    assert registro.codigo_ocorrencia == "06"
    assert registro.motivo_ocorrencia == []
    item = retorno_item_para_api(registro, retorno.layout, retorno.codigo_banco)
    assert "motivos" not in item


def test_bnb_rejeicao_devolve_os_erros_marcados_na_tabela() -> None:
    bandeiras = "1" + "0" * 15 + "1"  # posições 280 e 296 → erros 01 e 17
    assert _motivo(_bnb("51", bandeiras)) == ["01", "17"]


def test_bnb_ultimo_erro_da_tabela_e_o_77_na_posicao_356() -> None:
    bandeiras = "0" * 76 + "1"  # posição 356
    assert _motivo(_bnb("54", bandeiras)) == ["77"]


def test_bnb_bandeira_fora_de_rejeicao_e_ignorada() -> None:
    """Liquidação com a data de crédito em 296–301 não pode virar lista de erros."""
    assert _motivo(_retorno_400("004", {109: "06", 296: "191114"})) == []


def test_bnb_data_de_credito_nao_e_a_de_vencimento() -> None:
    """147–152 é a data de vencimento; a engine devolvia ela como data de crédito."""
    retorno = _retorno_400("004", {109: "06", 147: "191114"})
    (registro,) = retorno.registros
    assert registro.data_vencimento == "191114"
    assert registro.data_credito is None


def test_bnb_le_os_valores_que_o_mapa_nao_tinha() -> None:
    retorno = _retorno_400(
        "004",
        {
            109: "06",
            117: "SEU0000001",  # 117–126 seu número
            189: "0000000000150",  # 189–201 outras despesas
            202: "0000000000270",  # 202–214 juros (operações de desconto)
            215: "0000000000033",  # 215–227 IOC de operações de seguro
        },
    )
    (registro,) = retorno.registros
    assert registro.documento_numero == "SEU0000001"
    assert registro.outras_despesas == "0000000000150"
    assert registro.juros_desconto == "0000000000270"
    assert registro.iof == "0000000000033"


# --------------------------------------------------------------------------- #
# 033 — Santander
# --------------------------------------------------------------------------- #


def test_santander_240_le_o_motivo_do_segmento_t() -> None:
    """H7815, segmento T, 209–218: cinco ocorrências de 2 dígitos (notas 41-A e 41-C).

    A faixa estava escrita invertida — ``(208, 117)`` — e o recorte saía sempre
    vazio: o Santander 240 nunca devolvia motivo, nem numa rejeição.
    """
    assert _motivo(_retorno_240("033", {16: "03", 209: "0410000000"})) == ["04", "10"]


def test_santander_240_fixture_real_continua_lida_igual() -> None:
    """Medido na fixture antes da correção: só o motivo pode mudar."""
    retorno = Retorno.ler(FIXTURES / "CNAB240SANTANDER.RET")
    medido = [
        ("02", "0000000001406", "01042016", "000000000001000", "000000000000392", "31638"),
        ("06", "0000000001406", "04042016", "000000000001000", "000000000000000", "22500"),
    ]
    lido = [
        (
            r.codigo_ocorrencia,
            r.nosso_numero,
            r.data_credito,
            r.valor_recebido,
            r.valor_tarifa,
            r.agencia_recebedora_com_dv,
        )
        for r in retorno.registros
    ]
    assert lido == medido
    # 209–218 da liquidação traz "04" — identificação da liquidação (nota 41-C)
    assert [r.motivo_ocorrencia for r in retorno.registros] == [[], ["04"]]


def test_santander_400_le_codigos_de_erro_de_tres_posicoes() -> None:
    """H7800, nota 31: três códigos de 3 posições em 137–139, 140–142 e 143–145.

    Lidos em blocos de 2, "371" e "372" viravam "37", "13" e "72".
    """
    assert _motivo(_retorno_400("033", {109: "03", 137: "371372"})) == ["371", "372"]


def test_santander_400_posicao_146_e_reservada() -> None:
    assert _motivo(_retorno_400("033", {109: "03", 137: "004", 146: "9"})) == ["004"]


# --------------------------------------------------------------------------- #
# Bancos cujo mapa já batia com o manual — o guarda prende a faixa
# --------------------------------------------------------------------------- #


def test_itau_ate_quatro_codigos_de_erro_em_378_385() -> None:
    """Itaú, Layout de Arquivos CNAB 400 (jan/2017), nota 20."""
    assert _motivo(_retorno_400("341", {109: "03", 378: "03040509"})) == [
        "03",
        "04",
        "05",
        "09",
    ]


def test_c6_codigo_da_recusa_de_quatro_digitos_em_378_393() -> None:
    """C6, Layout de Arquivos CNAB 400 v2.7 (jul/2025), campo 143 e nota 13."""
    assert _motivo(_retorno_400("336", {109: "03", 378: "90009017"})) == ["9000", "9017"]


def test_bradesco_ate_cinco_motivos_em_319_328() -> None:
    """Bradesco, Manual de Procedimentos 4008.524.0121 v11, motivos das ocorrências."""
    assert _motivo(_retorno_400("237", {109: "03", 319: "0104151721"})) == [
        "01",
        "04",
        "15",
        "17",
        "21",
    ]


def test_unicred_complemento_do_movimento_aceita_codigo_de_tres_digitos() -> None:
    """Unicred, Layout de Retorno CNAB 400: um código em 319–326, de 2 ou 3 dígitos.

    A tabela de complementos vai até o 149; lido em pares, "144" virava "14" e "4 ".
    """
    assert _motivo(_retorno_400("136", {109: "03", 319: "144"})) == "144"


def test_banrisul_motivos_em_pares_em_383_392() -> None:
    """Banrisul, Leiaute CNAB 400 ed. 06-2 (jul/2015), item 3.6: códigos de 2 dígitos."""
    assert _motivo(_retorno_400("041", {109: "03", 383: "1508"})) == ["15", "08"]


# --------------------------------------------------------------------------- #
# Toda faixa de motivo é lível
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("layout", "banco", "faixa"),
    [("400", b, m["motivo_ocorrencia"]) for b, m in LAYOUTS_400.items() if "motivo_ocorrencia" in m]
    + [
        ("240", b, m["ranges"]["motivo_ocorrencia"])
        for b, m in LAYOUTS_240.items()
        if "motivo_ocorrencia" in m["ranges"]
    ],
    ids=lambda v: v if isinstance(v, str) else None,
)
def test_nenhuma_faixa_de_motivo_esta_invertida(layout: str, banco: str, faixa) -> None:
    """Uma faixa com início depois do fim recorta vazio, sem erro nenhum."""
    inicio, fim, _modo = faixa
    assert inicio <= fim, f"{layout}/{banco}: faixa {faixa} recorta sempre vazio"


# --------------------------------------------------------------------------- #
# Contrato REST: ``motivos``
# --------------------------------------------------------------------------- #
#
# ``motivo_ocorrencia`` no RetornoItem é o **rótulo** da ocorrência ("Entrada
# rejeitada") e continua assim — é contrato publicado. Os códigos lidos do arquivo
# saem em ``motivos``: sempre lista, como o banco gravou, sem os itens em branco ou
# só de zeros, e omitidos quando não há nenhum.

#: Conteúdo gravado na faixa, por modo, e o que ``motivos`` deve devolver.
_GRAVADO = {
    "chunk2": ("0315", ["03", "15"]),
    "chunk3": ("371372", ["371", "372"]),
    "chunk4": ("90009001", ["9000", "9001"]),
    "bb2": ("05", ["05"]),
    "raw": ("15", ["15"]),
    "bnb": ("1" + "0" * 15 + "1", ["01", "17"]),
}

#: Código de rejeição por banco — o BNB soma 50 ao serviço original (nota 5).
_REJEICAO = {"004": "51"}


def _casos_400():
    for banco, mapa in LAYOUTS_400.items():
        if "motivo_ocorrencia" in mapa:
            yield banco, mapa


def _casos_240():
    for banco, mapa in LAYOUTS_240.items():
        if "motivo_ocorrencia" in mapa["ranges"]:
            yield banco, mapa["ranges"]


def _monta_400(banco: str, mapa: dict, ocorrencia: str, conteudo: str) -> Retorno:
    inicio, fim, _ = mapa["motivo_ocorrencia"]
    oc_inicio, _ = mapa["codigo_ocorrencia"]
    return _retorno_400(banco, {oc_inicio + 1: ocorrencia, inicio + 1: conteudo})


def _monta_240(banco: str, ranges: dict, ocorrencia: str, conteudo: str) -> Retorno:
    inicio, _fim, _ = ranges["motivo_ocorrencia"]
    oc_inicio, _ = ranges["codigo_ocorrencia"]
    if banco != "default":
        return _retorno_240(banco, {oc_inicio + 1: ocorrencia, inicio + 1: conteudo})
    # O layout genérico atende banco sem mapa próprio — e avisa que é genérico.
    with pytest.warns(LayoutGenerico):
        return _retorno_240("000", {oc_inicio + 1: ocorrencia, inicio + 1: conteudo})


@pytest.mark.parametrize(
    ("banco", "mapa"), list(_casos_400()), ids=lambda v: v if isinstance(v, str) else None
)
def test_motivos_400_traz_os_codigos_gravados(banco: str, mapa: dict) -> None:
    gravado, esperado = _GRAVADO[mapa["motivo_ocorrencia"][2]]
    retorno = _monta_400(banco, mapa, _REJEICAO.get(banco, "03"), gravado)
    (registro,) = retorno.registros
    item = retorno_item_para_api(registro, retorno.layout, retorno.codigo_banco)
    assert item.get("motivos") == esperado
    valida_contrato(item, "RetornoItem")


@pytest.mark.parametrize(
    ("banco", "ranges"), list(_casos_240()), ids=lambda v: v if isinstance(v, str) else None
)
def test_motivos_240_traz_os_codigos_gravados(banco: str, ranges: dict) -> None:
    gravado, esperado = _GRAVADO[ranges["motivo_ocorrencia"][2]]
    retorno = _monta_240(banco, ranges, "03", gravado)
    (registro,) = retorno.registros
    item = retorno_item_para_api(registro, retorno.layout, banco)
    assert item.get("motivos") == esperado
    valida_contrato(item, "RetornoItem")


@pytest.mark.parametrize(
    ("banco", "mapa"), list(_casos_400()), ids=lambda v: v if isinstance(v, str) else None
)
def test_liquidacao_com_faixa_zerada_nao_tem_motivos_400(banco: str, mapa: dict) -> None:
    inicio, fim, _ = mapa["motivo_ocorrencia"]
    retorno = _monta_400(banco, mapa, "06", "0" * (fim - inicio + 1))
    (registro,) = retorno.registros
    item = retorno_item_para_api(registro, retorno.layout, retorno.codigo_banco)
    assert "motivos" not in item


@pytest.mark.parametrize(
    ("banco", "ranges"), list(_casos_240()), ids=lambda v: v if isinstance(v, str) else None
)
def test_liquidacao_com_faixa_zerada_nao_tem_motivos_240(banco: str, ranges: dict) -> None:
    inicio, fim, _ = ranges["motivo_ocorrencia"]
    retorno = _monta_240(banco, ranges, "06", "0" * (fim - inicio + 1))
    (registro,) = retorno.registros
    assert "motivos" not in retorno_item_para_api(registro, retorno.layout, banco)


def test_motivo_ocorrencia_do_contrato_continua_sendo_o_rotulo() -> None:
    """Contrato publicado: o rótulo não vira a lista de códigos."""
    retorno = _retorno_400("341", {109: "03", 378: "03"})
    (registro,) = retorno.registros
    item = retorno_item_para_api(registro, retorno.layout, retorno.codigo_banco)
    assert item["motivo_ocorrencia"] == "Entrada rejeitada"
    assert item["motivos"] == ["03"]
