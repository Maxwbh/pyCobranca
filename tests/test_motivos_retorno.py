"""Posições base 1 independentes dos mapas. Fontes em docs/bancos/fontes-oficiais.md."""

from pathlib import Path

import pytest

from pycobranca.cnab.retorno import Retorno
from pycobranca.cnab.retorno.base import RegistroRetorno
from pycobranca.cnab.retorno.cnab240 import LAYOUTS_240, parse_cnab240
from pycobranca.cnab.retorno.cnab400 import LAYOUTS_400, parse_cnab400
from pycobranca.contracts import retorno_item_para_api, valida_contrato
from pycobranca.contracts.contrato_rest import ErroDeContrato

ARQUIVOS = Path(__file__).parent / "fixtures" / "retorno"

# início, fim, conteúdo, resultado. O BNB sinaliza os erros 01, 03 e 77.
CASOS = {
    "001": (87, 88, "01", ["01"]),
    "004": (280, 394, "101" + "0" * 73 + "1", ["01", "03", "77"]),
    "033": (137, 145, "001000137", ["001", "137"]),
    "041": (383, 392, "0100000008", ["01", "08"]),
    "070": (365, 394, "019CEP INVALIDO", ["019CEP INVALIDO"]),
    "077": (241, 380, "ERRO NO TITULO", ["ERRO NO TITULO"]),
    "136": (319, 326, "01000004", ["01", "04"]),
    "237": (319, 328, "0100000004", ["01", "04"]),
    "336": (378, 393, "9000000000009013", ["9000", "9013"]),
    "341": (378, 385, "03000004", ["03", "04"]),
    "422": (105, 107, "005", ["005"]),
    "748": (319, 328, "0100000004", ["01", "04"]),
    "756": (81, 82, "05", ["05"]),
}


def test_cobertura():
    assert set(CASOS) == {b for b, m in LAYOUTS_400.items() if "motivo_ocorrencia" in m}


def detalhe(tamanho, inicio, fim, conteudo, liquidacao):
    linha = [" "] * tamanho
    linha[inicio - 2] = linha[fim] = "X"
    largura = fim - inicio + 1
    linha[inicio - 1 : fim] = "0" * largura if liquidacao else conteudo.ljust(largura)
    assert len(linha) == tamanho
    return linha


@pytest.mark.parametrize("banco", CASOS)
@pytest.mark.parametrize("liquidacao", [False, True])
def test_motivos_400(banco, liquidacao):
    inicio, fim, conteudo, esperado = CASOS[banco]
    linha = detalhe(400, inicio, fim, conteudo, liquidacao)
    linha[0] = "1"
    pos = 90 if banco == "077" else 109
    codigo = "06" if liquidacao else {"004": "51", "070": "09"}.get(banco, "03")
    linha[pos - 1 : pos + 1] = codigo
    (registro,) = parse_cnab400(["0".ljust(400), "".join(linha)], banco)
    assert registro.codigo_ocorrencia == codigo
    if not liquidacao:
        assert registro.motivo_ocorrencia == (
            conteudo if banco in {"070", "077", "422", "756"} else esperado
        )
    item = retorno_item_para_api(registro, "400", banco)
    valida_contrato(item, "RetornoItem")
    if liquidacao:
        assert "motivos" not in item
    else:
        assert item["motivos"] == esperado


@pytest.mark.parametrize("banco", LAYOUTS_240)
@pytest.mark.parametrize("liquidacao", [False, True])
def test_motivos_240(banco, liquidacao):
    inicio = 209 if banco == "033" else 214
    t = detalhe(240, inicio, inicio + 9, "0100  0004", liquidacao)
    t[7], t[13] = "3", "T"
    t[15:17] = "06" if liquidacao else "03"
    u = "       3     U".ljust(240)
    (registro,) = parse_cnab240(["".join(t), u], banco)
    assert registro.motivo_ocorrencia == ([] if liquidacao else ["01", "04"])
    item = retorno_item_para_api(registro, "240", banco)
    valida_contrato(item, "RetornoItem")
    if liquidacao:
        assert "motivos" not in item
    else:
        assert item["motivo_ocorrencia"] == "Entrada rejeitada"
        assert item["motivos"] == ["01", "04"]


def test_bnb_real():
    (r,) = Retorno.ler(ARQUIVOS / "CNAB400BANCONORDESTE.RET").registros
    assert r.codigo_ocorrencia == "06"
    assert not r.motivo_ocorrencia
    assert "motivos" not in retorno_item_para_api(r, "400", "004")


def test_bnb_rejeicao():
    assert (
        retorno_item_para_api(RegistroRetorno(codigo_ocorrencia="51"), "400", "004")[
            "motivo_ocorrencia"
        ]
        == "Entrada rejeitada"
    )


def test_santander_real():
    a, b = Retorno.ler(ARQUIVOS / "CNAB240SANTANDER.RET").registros
    assert (a.valor_tarifa, b.valor_tarifa) == ("000000000000392", "000000000000000")
    assert (a.data_credito, b.data_credito) == ("01042016", "04042016")
    assert a.valor_recebido == b.valor_recebido == "000000000001000"
    assert (a.codigo_ocorrencia, a.motivo_ocorrencia) == ("02", [])
    assert (b.codigo_ocorrencia, b.motivo_ocorrencia) == ("06", ["04"])


def test_filtro():
    r = RegistroRetorno(motivo_ocorrencia=[" ", "00", "000", "01", "Z8", "01"])
    assert retorno_item_para_api(r)["motivos"] == ["01", "Z8", "01"]


def test_schema():
    with pytest.raises(ErroDeContrato):
        valida_contrato({"motivos": [1]}, "RetornoItem")


def test_bnb_servico_recusado_ignora_posicoes_vagas():
    linha = detalhe(400, 280, 394, "01" + "0" * 75 + "1" * 38, False)
    linha[0] = "1"
    linha[108:110] = "52"
    (r,) = parse_cnab400(["0".ljust(400), "".join(linha)], "004")
    assert r.motivo_ocorrencia == ["02"]
