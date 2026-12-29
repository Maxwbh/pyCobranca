"""Remessa CNAB 400 do Bradesco (237) — guardas das issues #82 a #85.

Fonte das posições: "Manual de Procedimentos Operacionais para Troca de Arquivos —
Cobrança Bradesco", versão Março/2023. As posições citadas abaixo são as do manual,
1-based; no Python, a posição ``p`` é o índice ``p - 1``.

- #82 — "Descrição do Arquivo": a remessa tem os registros 0, 1, 2, 3, 6, 7 e 9;
  **não existe tipo 8** (o QR Code volta no retorno, registro 4).
- #83 — "Formatação do Arquivo": delimitador ``0D0A`` no fim de cada registro e
  finalizador ``1A`` no fim do trailer. A issue mandava o arquivo terminando em
  ``0D0A`` sem o ``1A``, e o Net Empresa leu uma quarta linha vazia.
- #84 — 275–314 é o "Endereço Completo", 40 posições.
- #85 — 093 é a "Condição para Emissão da Papeleta": ``1`` = o banco emite e,
  sem nosso número em 071–082, cria um; ``2`` = o cliente emite.
"""

from __future__ import annotations

from datetime import date

import pytest

from pycobranca.cnab import Pagamento, PagamentoPix, RemessaBradesco400, RemessaBradesco400Pix
from pycobranca.exceptions import BoletoInvalido

_CONTA = dict(
    empresa_mae="EMPRESA TESTE",
    agencia="1234",
    conta_corrente="56789",
    digito_conta="0",
    carteira="9",
    codigo_empresa="1234567",
    sequencial_remessa="1",
    data_geracao=date(2026, 12, 17),
)


def _pagamento(**campos) -> Pagamento:
    dados = dict(
        nosso_numero="00000000001",
        data_vencimento=date(2026, 12, 21),
        valor=10.0,
        documento_sacado="12345678909",
        nome_sacado="SACADO TESTE",
        endereco_sacado="RUA TESTE, 1",
        cep_sacado="01001000",
        cidade_sacado="SAO PAULO",
        uf_sacado="SP",
        data_emissao=date(2026, 12, 17),
    )
    dados.update(campos)
    return Pagamento(**dados)


def _pagamento_pix() -> PagamentoPix:
    return PagamentoPix(
        nosso_numero="00000000001",
        data_vencimento=date(2026, 12, 21),
        valor=10.0,
        documento_sacado="12345678909",
        nome_sacado="SACADO TESTE",
        endereco_sacado="RUA TESTE, 1",
        cep_sacado="01001000",
        cidade_sacado="SAO PAULO",
        uf_sacado="SP",
        data_emissao=date(2026, 12, 17),
        tipo_chave_dict="cnpj",
        codigo_chave_dict="11222333000181",
        txid="TXID12345678901234567890123456",
    )


def _registros(conteudo: str) -> list[str]:
    """Registros do arquivo, sem o finalizador ``1A`` que fecha o trailer."""
    return conteudo.removesuffix("\x1a").split("\r\n")[:-1]


def _detalhe(**campos) -> str:
    remessa = RemessaBradesco400(pagamentos=[_pagamento(**campos)], **_CONTA)
    return _registros(remessa.gera_arquivo())[1]


# ---- #82: não há registro tipo 8 na remessa do Bradesco ----


def test_a_remessa_pix_do_bradesco_nao_gera_registro_tipo_8() -> None:
    with pytest.warns(DeprecationWarning, match="tipo 8"):
        remessa = RemessaBradesco400Pix(pagamentos=[_pagamento_pix()], **_CONTA)
    linhas = _registros(remessa.gera_arquivo())
    assert [linha[0] for linha in linhas] == ["0", "1", "9"]


def test_a_remessa_pix_do_bradesco_sai_igual_a_remessa_comum() -> None:
    with pytest.warns(DeprecationWarning):
        pix = RemessaBradesco400Pix(pagamentos=[_pagamento_pix()], **_CONTA)
    comum = RemessaBradesco400(pagamentos=[_pagamento_pix()], **_CONTA)
    assert pix.gera_arquivo() == comum.gera_arquivo()


# ---- #83: 0D0A em cada registro e 1A depois do trailer ----


def test_a_remessa_do_bradesco_fecha_o_trailer_com_0d0a_e_1a() -> None:
    conteudo = RemessaBradesco400(pagamentos=[_pagamento()], **_CONTA).gera_arquivo()
    assert conteudo.endswith("\r\n\x1a")
    assert conteudo.count("\x1a") == 1
    corpo = conteudo.removesuffix("\x1a")
    assert corpo.count("\r\n") == 3
    linhas = corpo.split("\r\n")
    assert linhas[-1] == ""
    assert [linha[0] for linha in linhas[:-1]] == ["0", "1", "9"]
    assert all(len(linha) == 400 for linha in linhas[:-1])
    assert "\n" not in corpo.replace("\r\n", "")


def test_os_outros_layouts_400_nao_ganham_finalizador() -> None:
    from pycobranca.cnab import RemessaItau400

    remessa = RemessaItau400(
        pagamentos=[_pagamento(nosso_numero="12345678")],
        empresa_mae="EMPRESA TESTE",
        agencia="0057",
        conta_corrente="12345",
        digito_conta="7",
        carteira="109",
        data_geracao=date(2026, 12, 17),
    )
    assert remessa.gera_arquivo().endswith("\r\n")
    assert "\x1a" not in remessa.gera_arquivo()


# ---- #84: endereço completo, 275–314 ----


def test_endereco_longo_mantem_o_numero_e_os_separadores() -> None:
    linha = _detalhe(
        endereco_sacado="ALAMEDA MARQUESAS, 175",
        cep_sacado="06543160",
        cidade_sacado="SANTANA DE PARNAIBA",
        uf_sacado="SP",
    )
    assert linha[274:314] == "ALAMEDA MARQUESAS, 175, SANTANA DE PA/SP"


def test_endereco_com_numero_embutido_nao_perde_o_ultimo_digito() -> None:
    linha = _detalhe(
        endereco_sacado="ALAMEDA MARQUESAS 175",
        cidade_sacado="SANTANA DE PARNAIBA",
        uf_sacado="SP",
    )
    assert linha[274:314].startswith("ALAMEDA MARQUESAS 175, ")


def test_endereco_que_cabe_sai_inteiro() -> None:
    linha = _detalhe(endereco_sacado="RUA DAS FLORES, 100", cidade_sacado="BELO HORIZONTE")
    assert linha[274:314] == "RUA DAS FLORES, 100, BELO HORIZONTE/SP".ljust(40)


def test_logradouro_sem_espaco_para_a_cidade_ocupa_o_campo_todo() -> None:
    logradouro = "AVENIDA DOUTOR PEDRO DE ALCANTARA MACHADO, 1234"
    linha = _detalhe(endereco_sacado=logradouro)
    assert linha[274:314] == logradouro[:40]
    assert len(linha) == 400


# ---- #85: condição de emissão, 093 ----


def test_por_padrao_o_cliente_emite_o_boleto() -> None:
    linha = _detalhe()
    assert linha[92] == "2"
    # DV base 7 de "9" + "00000000001": 9×7 + 1×2 = 65; 65 % 11 = 10; 11 − 10 = 1.
    assert linha[70:82] == "00000000001" + "1"


def test_banco_emite_grava_1_e_mantem_o_nosso_numero_informado() -> None:
    remessa = RemessaBradesco400(pagamentos=[_pagamento()], banco_emite_boleto=True, **_CONTA)
    linha = _registros(remessa.gera_arquivo())[1]
    assert linha[92] == "1"
    # DV base 7 de "9" + "00000000001": 9×7 + 1×2 = 65; 65 % 11 = 10; 11 − 10 = 1.
    assert linha[70:82] == "00000000001" + "1"


@pytest.mark.parametrize("nosso_numero", ["", "0", "00000000000"])
def test_banco_emite_sem_nosso_numero_zera_071_a_082(nosso_numero: str) -> None:
    remessa = RemessaBradesco400(
        pagamentos=[_pagamento(nosso_numero=nosso_numero)], banco_emite_boleto=True, **_CONTA
    )
    linha = _registros(remessa.gera_arquivo())[1]
    assert linha[92] == "1"
    assert linha[70:82] == "0" * 12
    assert len(linha) == 400


@pytest.mark.parametrize("nosso_numero", ["", "0", "00000000000"])
def test_cliente_emite_sem_nosso_numero_e_recusado(nosso_numero: str) -> None:
    remessa = RemessaBradesco400(pagamentos=[_pagamento(nosso_numero=nosso_numero)], **_CONTA)
    with pytest.raises(BoletoInvalido, match="nosso_numero"):
        remessa.gera_arquivo()
