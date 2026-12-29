"""Remessa CNAB 400 — Bradesco (237).

Partiu de ``Remessa::Cnab400::Bradesco``; onde o manual do banco ("Manual de
Procedimentos Operacionais para Troca de Arquivos — Cobrança Bradesco", versão
Março/2023) e essa porta discordam, vale o manual:

- 093, condição de emissão: ``2`` por padrão; ``1`` com ``banco_emite_boleto``.
- 275–314, endereço completo: o logradouro sai inteiro; a cidade é que encurta.
- Fim do arquivo: ``0D0A`` no fim de cada registro, inclusive o trailer, e o
  finalizador ``1A`` depois dele ("Formatação do Arquivo", plataforma baixa).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from ...core.documentos import so_alfanumerico, so_digitos
from ...core.dv import modulo11_flex
from ...exceptions import BoletoInvalido
from ..formatacao import avisa_carteira_ignorada, format_size
from ..pagamento import Pagamento
from .base import RemessaCnab400Base

__all__ = ["RemessaBradesco400"]


#: Largura do "Endereço Completo" (275–314).
_TAMANHO_ENDERECO = 40


@dataclass
class RemessaBradesco400(RemessaCnab400Base):
    codigo_empresa: str = ""
    #: Posição 093. ``False`` (padrão) grava ``2``: a empresa emite o boleto e
    #: o nosso número é obrigatório. ``True`` grava ``1``: o banco emite e,
    #: com o nosso número vazio ou zerado, cria um — 071–082 saem zerados.
    banco_emite_boleto: bool = False

    finalizador_arquivo: ClassVar[str] = "\x1a"

    def validar(self) -> None:
        if not self.pagamentos:
            raise BoletoInvalido("remessa sem pagamentos")
        avisa_carteira_ignorada(self)
        for pagamento in self.pagamentos:
            self._valida_pagamento(pagamento)

    def _valida_pagamento(self, pagamento: Pagamento) -> None:
        pagamento.validar(exige_nosso_numero=not self.banco_emite_boleto)
        if not self.banco_emite_boleto and self._nosso_numero_vazio(pagamento):
            # Quem emite o boleto precisa do nosso número para o código de
            # barras. O manual de 2023 só deixa o banco criá-lo aqui se o
            # cadastro for "emissão cliente", e o validador do banco recusa
            # ("Para emissão do boleto pela empresa, obrigatório informar
            # nosso número") — então a recusa vem antes do arquivo.
            raise BoletoInvalido(
                "nosso_numero zerado: com a empresa emitindo o boleto (posição 093 = 2) "
                "o boleto precisa do nosso número; para o banco atribuir, use "
                "banco_emite_boleto=True"
            )

    @staticmethod
    def _nosso_numero_vazio(pagamento: Pagamento) -> bool:
        return not so_digitos(pagamento.nosso_numero or "").strip("0")

    def cod_banco(self) -> str:
        return "237"

    def nome_banco(self) -> str:
        return "BRADESCO".ljust(15)

    def info_conta(self) -> str:
        return so_digitos(self.codigo_empresa).zfill(20)

    def complemento(self) -> str:
        return " " * 8 + "MX" + so_digitos(self.sequencial_remessa).zfill(7) + " " * 277

    def _identificacao_empresa(self) -> str:
        return (
            "0"
            + so_digitos(self.carteira).zfill(3)
            + so_digitos(self.agencia).zfill(5)
            + so_digitos(self.conta_corrente).zfill(7)
            + self.digito_conta
        )

    def _digito_nosso_numero(self, nosso_numero: str) -> str:
        base = f"{self.carteira}{so_digitos(nosso_numero).rjust(11, chr(48))}"
        return str(
            modulo11_flex(
                base,
                fatores=(2, 3, 4, 5, 6, 7),
                mapa={10: "P", 11: 0},
                bloco=lambda total: 11 - (total % 11),
            )
        )

    def _endereco_sacado(self, pagamento: Pagamento) -> str:
        """``LOGRADOURO, CIDADE/UF`` em 40 posições, sem cortar o logradouro.

        Quando não cabe, quem encurta é a cidade — o CEP (327–334) já a
        identifica, o número da casa não tem outro lugar. Sem espaço nem para
        uma letra da cidade, o logradouro ocupa o campo sozinho.
        """
        logradouro = " ".join((pagamento.endereco_sacado or "").split())
        cidade = " ".join((pagamento.cidade_sacado or "").split())
        uf = (pagamento.uf_sacado or "").strip()
        endereco = f"{logradouro}, {cidade}/{uf}"
        if len(endereco) <= _TAMANHO_ENDERECO:
            return endereco.ljust(_TAMANHO_ENDERECO)
        espaco_cidade = _TAMANHO_ENDERECO - len(f"{logradouro}, /{uf}")
        if espaco_cidade < 1:
            return logradouro[:_TAMANHO_ENDERECO].ljust(_TAMANHO_ENDERECO)
        return f"{logradouro}, {cidade[:espaco_cidade].rstrip()}/{uf}".ljust(_TAMANHO_ENDERECO)

    def _nosso_numero_com_dv(self, pagamento: Pagamento) -> str:
        """071–082: nosso número (11) + DV; zerado quando o banco atribui."""
        if self.banco_emite_boleto and self._nosso_numero_vazio(pagamento):
            return "0" * 12
        return so_digitos(pagamento.nosso_numero).rjust(11, "0") + self._digito_nosso_numero(
            pagamento.nosso_numero
        )

    def monta_detalhe(self, pagamento: Pagamento, sequencial: int) -> str:
        self._valida_pagamento(pagamento)
        cep = so_digitos(pagamento.cep_sacado).zfill(8)
        return (
            "1"
            + "0" * 5
            + "0"
            + "0" * 5
            + "0" * 7
            + "0"
            + self._identificacao_empresa()
            + str(pagamento.documento_ou_numero).ljust(25)
            + "0" * 3
            + pagamento.codigo_multa
            + pagamento.formata_percentual_multa()
            + self._nosso_numero_com_dv(pagamento)
            + "0" * 10
            + ("1" if self.banco_emite_boleto else "2")
            + "N"
            + " " * 10
            + " "
            + "2"
            + " " * 2
            + pagamento.identificacao_ocorrencia
            + str(pagamento.numero).ljust(10)
            + pagamento.data_vencimento.strftime("%d%m%y")
            + pagamento.formata_valor()
            + "0" * 3
            + "0" * 5
            + "01"
            + "N"
            + pagamento.data_emissao.strftime("%d%m%y")
            + "0" * 2
            + "0" * 2
            + pagamento.formata_valor_mora()
            + pagamento.formata_data_desconto()
            + pagamento.formata_valor_desconto()
            + pagamento.formata_valor_iof()
            + pagamento.formata_valor_abatimento()
            + pagamento.identificacao_sacado()
            + so_alfanumerico(pagamento.documento_sacado).rjust(14, "0")
            + format_size(pagamento.nome_sacado, 40)
            + self._endereco_sacado(pagamento)
            + " " * 12
            + cep[:5]
            + cep[5:8]
            + " " * 60
            + str(sequencial).rjust(6, "0")
        )
