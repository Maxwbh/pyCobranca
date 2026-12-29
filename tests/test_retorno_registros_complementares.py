"""Retorno CNAB 400 — registros complementares não viram título.

Alguns bancos devolvem, logo depois do detalhe tipo 1 de um título, registros
que **completam** aquele título — o QR Code do Bolepix, o rateio de crédito, o
vínculo a ativo financeiro. Eles têm outro layout, e ler um deles com o mapa do
tipo 1 inventa um título que o banco nunca liquidou. O que eles trazem de PIX
(chave ou URL do QR Code, ``txid``) vai para o título a que pertencem.

Fontes:

- **Bradesco (237)** — "Manual de Procedimentos Operacionais para Troca de
  Arquivos — Cobrança Bradesco", versão Março/2023, "Descrição do Arquivo":
  o retorno tem os registros 0, 1, 3 (rateio de crédito), 4 (QR Code) e 9.
- **Santander (033)** — "Layout CNAB 400", versão 2.38, "O arquivo retorno é
  composto por": registros 0, 1, 2 (dados do QR Code), 3 (vínculo a ativo
  financeiro) e 9.
"""

from __future__ import annotations

from pathlib import Path

from pycobranca.cnab.retorno import Retorno

FIXTURES = Path(__file__).parent / "fixtures" / "retorno"


def _linhas(arquivo: str) -> list[str]:
    texto = (FIXTURES / arquivo).read_bytes().decode("latin-1")
    return [linha for linha in texto.splitlines() if linha.strip()]


def _registro_4_bradesco(detalhe: str, sequencial: int) -> str:
    """Registro 4 — QR Code, nas posições do manual de março/2023."""
    linha = (
        "4"
        + detalhe[21:24]  # 002–004 carteira (no tipo 1: 022–024)
        + detalhe[24:29]  # 005–009 agência (no tipo 1: 025–029)
        + detalhe[29:36]  # 010–016 conta sem DV (no tipo 1: 030–036)
        + detalhe[70:82]  # 017–028 nosso número + DV (no tipo 1: 071–082)
        + "https://qr.exemplo/v2/cobv/abc123".ljust(77)  # 029–105 chave Pix / URL
        + "TXID0001".ljust(35)  # 106–140 txid
        + " " * 254  # 141–394
        + f"{sequencial:06d}"  # 395–400
    )
    assert len(linha) == 400
    return linha


def _registro_3_bradesco(sequencial: int) -> str:
    """Registro 3 — rateio de crédito; o conteúdo do meio não importa aqui."""
    linha = "3" + "0" * 393 + f"{sequencial:06d}"
    assert len(linha) == 400
    return linha


def test_registro_4_do_bradesco_nao_vira_titulo() -> None:
    header, *detalhes, trailer = _linhas("CNAB400BRADESCO.RET")
    linhas = [header]
    for detalhe in detalhes:
        linhas += [detalhe, _registro_4_bradesco(detalhe, len(linhas) + 2)]
    linhas.append(trailer)

    retorno = Retorno.ler_linhas(linhas)

    assert len(retorno.registros) == len(detalhes) == 6
    assert {r.codigo_registro for r in retorno.registros} == {"1"}
    esperado = Retorno.ler(FIXTURES / "CNAB400BRADESCO.RET").registros
    assert [r.nosso_numero for r in retorno.registros] == [r.nosso_numero for r in esperado]
    for registro in retorno.registros:
        assert registro.codigo_chave_dict == "https://qr.exemplo/v2/cobv/abc123"
        assert registro.txid == "TXID0001"


def test_sem_registro_4_o_titulo_do_bradesco_nao_tem_dados_pix() -> None:
    retorno = Retorno.ler(FIXTURES / "CNAB400BRADESCO.RET")
    assert all(r.txid is None and r.codigo_chave_dict is None for r in retorno.registros)


def test_registro_3_do_bradesco_nao_vira_titulo() -> None:
    header, detalhe, *_, trailer = _linhas("CNAB400BRADESCO.RET")
    retorno = Retorno.ler_linhas([header, detalhe, _registro_3_bradesco(3), trailer])
    assert len(retorno.registros) == 1
    assert retorno.registros[0].codigo_registro == "1"


def test_registro_2_do_santander_nao_vira_titulo() -> None:
    """O arquivo de referência traz 52 detalhes tipo 1 e um registro 2 (QR Code)."""
    linhas = _linhas("CNAB400SANTANDER.RET")
    assert sum(linha[0] == "1" for linha in linhas) == 52
    assert sum(linha[0] == "2" for linha in linhas) == 1

    retorno = Retorno.ler(FIXTURES / "CNAB400SANTANDER.RET")

    assert len(retorno.registros) == 52
    assert {r.codigo_registro for r in retorno.registros} == {"1"}


def test_o_registro_2_do_santander_completa_o_titulo_anterior() -> None:
    """Os dados PIX são do registro 2 (002, 003–079, 080–114), não do tipo 1."""
    linhas = _linhas("CNAB400SANTANDER.RET")
    anterior = linhas[[linha[0] for linha in linhas].index("2") - 1]

    registros = Retorno.ler(FIXTURES / "CNAB400SANTANDER.RET").registros

    com_pix = [r for r in registros if r.txid]
    assert len(com_pix) == 1
    assert com_pix[0].sequencial == anterior[394:400]
    assert com_pix[0].tipo_chave_dict == "1"
    assert com_pix[0].codigo_chave_dict == "12345678901"
    assert com_pix[0].txid == "d48c95197d6ec3985b89bc3ccb3351"
    assert all(r.codigo_chave_dict is None for r in registros if r is not com_pix[0])


def test_registro_3_do_santander_nao_vira_titulo() -> None:
    header, detalhe, *_, trailer = _linhas("CNAB400SANTANDER.RET")
    vinculo = "3" + " " * 393 + "000003"
    retorno = Retorno.ler_linhas([header, detalhe, vinculo, trailer])
    assert len(retorno.registros) == 1


def test_banco_sem_registro_complementar_mapeado_le_como_antes() -> None:
    """Itaú: o retorno do manual tem 0, 1 e 9 — nada muda na leitura."""
    retorno = Retorno.ler(FIXTURES / "CNAB400ITAU.RET")
    assert len(retorno.registros) == 52
