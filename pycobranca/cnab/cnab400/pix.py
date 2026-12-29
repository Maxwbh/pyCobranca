"""Registro PIX (tipo 8) da remessa CNAB 400 — porta de ``Cnab400::PixMixin``.

O registro tipo 8 (Bolepix) é gerado após o detalhe de cada título quando o
pagamento é um :class:`~pycobranca.cnab.pagamento.PagamentoPix`. As classes
``*Pix`` combinam a remessa do banco com este mixin — menos a do Bradesco, cujo
layout não tem registro PIX na remessa (ver :class:`RemessaBradesco400Pix`).
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass

from ..pagamento import PagamentoPix
from .banco_c6 import RemessaBancoC6_400
from .bradesco import RemessaBradesco400
from .itau import RemessaItau400
from .santander import RemessaSantander400

__all__ = [
    "PixMixinCnab400",
    "RemessaItau400Pix",
    "RemessaBradesco400Pix",
    "RemessaBancoC6_400Pix",
    "RemessaSantander400Pix",
]

#: Tipo de chave DICT → código do layout FEBRABAN.
DICT_MAPPING = {
    "cpf": "1",
    "cnpj": "2",
    "telefone": "3",
    "email": "4",
    "chave_aleatoria": "5",
}


class PixMixinCnab400:
    """Adiciona o registro detalhe PIX (tipo 8, 400 posições)."""

    def monta_detalhe_pix(self, pagamento: PagamentoPix, sequencial: int) -> str:
        pagamento.validar()
        return (
            "8"
            + str(int(pagamento.tipo_pagamento_pix)).rjust(2, "0")
            + str(pagamento.quantidade_pagamentos_pix).rjust(2, "0")
            + str(pagamento.tipo_valor_pix).rjust(1, "0")
            + pagamento.formata_valor_maximo_pix()
            + pagamento.formata_percentual_maximo_pix()
            + pagamento.formata_valor_minimo_pix()
            + pagamento.formata_percentual_minimo_pix()
            + DICT_MAPPING.get(pagamento.tipo_chave_dict, "0")
            + str(pagamento.codigo_chave_dict).ljust(77)
            + str(pagamento.txid or "").ljust(35)
            + " " * 239
            + str(sequencial).rjust(6, "0")
        )


class RemessaItau400Pix(PixMixinCnab400, RemessaItau400):
    """Itaú (341) com Bolepix (registro tipo 8)."""


@dataclass
class RemessaBradesco400Pix(RemessaBradesco400):
    """Bradesco (237) — **obsoleta**: o layout do banco não tem registro tipo 8.

    A remessa do manual ("Manual de Procedimentos Operacionais para Troca de
    Arquivos — Cobrança Bradesco", versão Março/2023) tem os registros 0, 1, 2,
    3, 6, 7 e 9, e o validador do banco recusa a linha que começa com ``8``. A
    chave PIX fica vinculada no convênio com o banco, e o QR Code volta no
    retorno (registro 4), não na remessa. Esta classe gera exatamente o que
    :class:`RemessaBradesco400` gera — chave DICT e ``txid`` do
    ``PagamentoPix`` não vão para o arquivo — e avisa com
    :class:`DeprecationWarning`. Use :class:`RemessaBradesco400`.
    """

    def __post_init__(self) -> None:
        warnings.warn(
            "RemessaBradesco400Pix está obsoleta: o CNAB 400 do Bradesco não tem "
            "registro tipo 8 na remessa, e a chave PIX fica no convênio com o banco. "
            "O arquivo sai igual ao de RemessaBradesco400; use essa classe.",
            DeprecationWarning,
            stacklevel=3,
        )


class RemessaBancoC6_400Pix(PixMixinCnab400, RemessaBancoC6_400):
    """C6 (336) com Bolepix (registro tipo 8)."""


class RemessaSantander400Pix(PixMixinCnab400, RemessaSantander400):
    """Santander (033) com Bolepix (registro tipo 8)."""
