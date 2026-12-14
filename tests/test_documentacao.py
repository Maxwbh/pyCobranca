"""A documentação não pode ensinar API que não existe.

A página do CNAB documentou por um tempo `from pycobranca.cnab.remessa import
Remessa` — módulo que nunca existiu — enquanto as 26 classes reais de remessa
não apareciam em lugar nenhum. Quem copiava o exemplo recebia
``ModuleNotFoundError`` na página principal do subsistema.

Estes testes leem os blocos ```python de ``docs/`` e conferem que tudo que eles
importam de ``pycobranca`` resolve de verdade. Blocos que ilustram API de outro
projeto não importam do pacote e por isso não entram na varredura.
"""

from __future__ import annotations

import importlib
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"

BLOCO_PYTHON = re.compile(r"```python\n(.*?)```", re.S)
IMPORT_FROM = re.compile(r"^\s*from\s+(pycobranca[\w.]*)\s+import\s+([^\n#]+)", re.M)
IMPORT_MOD = re.compile(r"^\s*import\s+(pycobranca[\w.]*)", re.M)


def _paginas() -> list[Path]:
    return sorted(p for p in DOCS.rglob("*.md") if p.name != "changelog.md")


def _importacoes() -> list[tuple[str, str, str]]:
    """(página, módulo, nome) para cada símbolo importado de pycobranca."""
    achados: list[tuple[str, str, str]] = []
    for pagina in _paginas():
        for bloco in BLOCO_PYTHON.findall(pagina.read_text(encoding="utf-8")):
            for modulo, nomes in IMPORT_FROM.findall(bloco):
                for nome in re.split(r"[,\s()]+", nomes):
                    nome = nome.strip().rstrip(",")
                    if nome and nome != "as":
                        achados.append((pagina.name, modulo, nome))
            for modulo in IMPORT_MOD.findall(bloco):
                achados.append((pagina.name, modulo, ""))
    return achados


def test_ha_blocos_para_conferir() -> None:
    """Guarda contra o teste passar por não ter encontrado nada."""
    assert len(_importacoes()) >= 20


@pytest.mark.parametrize(
    ("pagina", "modulo", "nome"),
    _importacoes(),
    ids=lambda v: v if isinstance(v, str) else str(v),
)
def test_import_da_documentacao_resolve(pagina: str, modulo: str, nome: str) -> None:
    try:
        alvo = importlib.import_module(modulo)
    except ModuleNotFoundError as exc:  # pragma: no cover - só falha quando a doc erra
        pytest.fail(f"{pagina}: `{modulo}` não existe no pacote ({exc})")
    if nome:
        assert hasattr(alvo, nome), f"{pagina}: `{modulo}.{nome}` não existe"


# --------------------------------------------------------------------------- #
# Contagens e listas mantidas à mão
# --------------------------------------------------------------------------- #
#
# Nada disso é estilo. Um banco novo entra no registro e a documentação continua
# anunciando o número antigo — a home dos docs ficou dizendo "18 bancos" enquanto
# o README dizia 19, e uma página de roadmap seguiu listando o Inter como fora de
# escopo depois de ele ter entrado. Quem lê a documentação não tem como saber
# qual dos dois números é o verdadeiro.


def _bancos():
    from pycobranca.bancos import Bancos

    return sorted(Bancos.todos(), key=lambda b: b.codigo)


def test_todo_banco_do_registro_tem_pagina_propria() -> None:
    """Banco sem página é banco que ninguém sabe usar."""
    faltando = [
        f"{banco.codigo} {banco.nome}"
        for banco in _bancos()
        if not list(DOCS.glob(f"bancos/{banco.codigo}-*.md"))
    ]
    assert faltando == [], f"sem página em docs/bancos/: {faltando}"


def test_nenhuma_pagina_anuncia_um_numero_de_bancos_desatualizado() -> None:
    """Varre o texto por "N bancos" e recusa o que contradiz o registro.

    Só entram as frases sobre a biblioteca inteira. "CNAB 400 para 14 bancos" é um
    recorte legítimo e fica de fora — a expressão exigida aqui é a que o leitor lê
    como o tamanho do catálogo.
    """
    total = len(_bancos())
    # "para 18 bancos", "os 18 bancos", "dos 18 bancos", "nos **18 bancos**"
    # "N bancos", "N classes de boleto", "N códigos aceitos" — as três formas que
    # a documentação usou para dizer a mesma coisa, e as três derivaram.
    frase = re.compile(
        r"(?:para|os|dos|nos|em|registro d[oa]s?|as)\s+\**(\d+)\**\s+"
        r"(?:bancos|c[óo]digos|classes de boleto)\b",
        re.I,
    )
    # linhas que recortam o catálogo em vez de medi-lo
    recorte = re.compile(r"\d+\s+dos\s+\d+\s+bancos|CNAB\s*(?:400|240)|remessa|retorno|PIX", re.I)
    erradas = []
    for pagina in _paginas():
        for linha in pagina.read_text(encoding="utf-8").splitlines():
            if recorte.search(linha):
                continue
            for numero in frase.findall(linha):
                if int(numero) != total:
                    erradas.append(f"{pagina.name}: {linha.strip()[:90]}")
    assert erradas == [], f"contagem de bancos divergente (registro tem {total}):\n" + "\n".join(
        erradas
    )


def test_a_documentacao_nao_oferece_carteira_que_o_banco_recusa() -> None:
    """Carteira anunciada e recusada é promessa que sempre falha.

    Foi o caso da ``CSB`` do HSBC: documentada como suportada, com um campo livre
    de 27 posições onde cabem 25. A retirada dela do código só vale se a
    documentação parar de oferecê-la.
    """
    from pycobranca.exceptions import PyCobrancaError

    retiradas = {"399": {"CSB"}}
    oferecidas = []
    for banco in _bancos():
        for carteira in retiradas.get(banco.codigo, set()):
            for pagina in DOCS.glob(f"bancos/{banco.codigo}-*.md"):
                texto = pagina.read_text(encoding="utf-8")
                if re.search(rf"carteiras? (?:aceitas?|suportadas?)[^\n]*{carteira}", texto, re.I):
                    oferecidas.append(f"{pagina.name}: oferece {carteira}")
            assert carteira not in banco.carteiras, (
                f"{banco.codigo}: {carteira} voltou para `carteiras` — "
                "atualize esta lista ou a documentação"
            )
    assert oferecidas == [], oferecidas
    assert PyCobrancaError  # importado para o teste falhar cedo se a hierarquia sumir


def test_a_pagina_do_banco_lista_todo_campo_com_regra_declarada() -> None:
    """A tabela "Validação de campos" tem de espelhar ``regras_campos``.

    Não é zelo de formatação. As regras que faltavam nessas tabelas eram
    justamente as de uma posição — ``digito_conta``, ``digito_agencia``,
    ``byte_idt``, a variação e a parcela do Sicoob —, que entram no campo livre e
    quebram o boleto inteiro quando estouram. Quem lê a página para saber o que
    precisa preencher não via nenhuma delas.

    Serve o rótulo amigável (``_ROTULOS_CAMPOS``, que é o que a mensagem de erro
    usa) **ou** o nome cru do atributo: o Inter chama o convênio de "número da
    operação", como o manual dele, e escreve ``(`convenio`)`` ao lado — nomeia o
    campo, que é o que importa.
    """
    from pycobranca.bancos.base import _ROTULOS_CAMPOS

    secao = re.compile(r"^## Validação de campos.*?(?=^## )", re.M | re.S)
    faltando = []
    for banco in _bancos():
        for pagina in DOCS.glob(f"bancos/{banco.codigo}-*.md"):
            achou = secao.search(pagina.read_text(encoding="utf-8"))
            if not achou:
                continue
            tabela = achou.group(0).lower()
            for campo in banco.regras_campos:
                rotulo = _ROTULOS_CAMPOS.get(campo, campo).lower()
                if rotulo not in tabela and campo not in tabela:
                    faltando.append(f"{pagina.name}: sem linha para {campo!r} ({rotulo!r})")
    assert faltando == [], "\n".join(faltando)


# --------------------------------------------------------------------------- #
# Tabelas de bancos
# --------------------------------------------------------------------------- #
#
# As tabelas por banco derivavam cada uma para um lado. A de encargos CNAB 400
# do README tinha 13 linhas e faltava o Inter; a mesma tabela em docs/06-cnab.md
# também tinha 13 e faltava o Safra — que a legenda dali ainda dizia "só emitir
# boleto". Os totais da matriz do README contavam 13 remessas 400, 15 retornos e
# 18 logos, quando as próprias linhas logo acima somavam 14, 16 e 19. Nenhum
# teste lia essas tabelas, então nada acusava. Agora todas são conferidas contra
# o código: quem decide o que cada banco faz é o pacote, não a lembrança de quem
# editou a tabela por último.

README = RAIZ / "README.md"
LOGOS = RAIZ / "pycobranca" / "render" / "logos"

#: Remessa que grava no header o código de **outro** banco, por desenho: a do
#: Unicred 240 é a do Sicredi sem alteração, inclusive o ``748`` (nota ² da
#: matriz do README). Para saber a que banco ela atende, vale o nome da classe.
_REMESSA_COM_CODIGO_DE_OUTRO_BANCO = {"RemessaUnicred240": "136"}


def _bancos_com_remessa(formato: str) -> set[str]:
    """Códigos com classe ``Remessa*<formato>`` exportada — as variantes PIX não contam à parte."""
    import pycobranca.cnab as cnab

    codigos = set()
    for nome in cnab.__all__:
        if nome.startswith("Remessa") and nome.endswith(formato):
            classe = getattr(cnab, nome)
            codigo = _REMESSA_COM_CODIGO_DE_OUTRO_BANCO.get(nome)
            codigos.add(codigo or classe.__new__(classe).cod_banco())
    return codigos


def _bancos_com_retorno_proprio() -> set[str]:
    from pycobranca.cnab.retorno.cnab240 import LAYOUTS_240
    from pycobranca.cnab.retorno.cnab400 import LAYOUTS_400

    return (set(LAYOUTS_400) | set(LAYOUTS_240)) - {"default"}


def _verdade() -> dict[str, set[str]]:
    """O que cada coluna das matrizes deveria marcar, segundo o código."""
    todos = {banco.codigo for banco in _bancos()}
    return {
        "boleto": todos,
        "pix": {banco.codigo for banco in _bancos() if banco.suporta_pix},
        "400": _bancos_com_remessa("400"),
        "240": _bancos_com_remessa("240"),
        "retorno": _bancos_com_retorno_proprio(),
        "logo": {p.stem for p in LOGOS.glob("*.png")},
    }


#: Cabeçalho de coluna das matrizes → chave de :func:`_verdade`.
_COLUNAS = {
    "Boleto": "boleto",
    "PIX": "pix",
    "Rem. 400": "400",
    "Remessa 400": "400",
    "Rem. 240": "240",
    "Remessa 240": "240",
    "Retorno": "retorno",
    "Logo": "logo",
}


def _celulas(linha: str) -> list[str]:
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def _matriz(texto: str, inicio: str) -> tuple[dict[str, set[str]], dict[str, int]]:
    """Lê a matriz de bancos que começa na linha ``inicio``.

    Devolve, por coluna, os códigos marcados com ✅ e, se houver linha **Σ**, o
    total que ela declara.
    """
    linhas = texto.splitlines()
    i = next(n for n, linha in enumerate(linhas) if linha.startswith(inicio))
    cabecalho = _celulas(linhas[i])
    marcados: dict[str, set[str]] = {}
    totais: dict[str, int] = {}
    for linha in linhas[i + 2 :]:
        if not linha.startswith("|"):
            break
        celulas = _celulas(linha)
        for titulo, valor in zip(cabecalho, celulas, strict=True):
            chave = _COLUNAS.get(titulo)
            if chave is None:
                continue
            if celulas[0].startswith("**Σ"):
                totais[chave] = int(valor.strip("*"))
            elif "✅" in valor:
                marcados.setdefault(chave, set()).add(celulas[0])
    return marcados, totais


@pytest.mark.parametrize(
    ("pagina", "inicio"),
    [(README, "| Cód. | Banco |"), (DOCS / "05-bancos-suportados.md", "| Código | Banco |")],
    ids=["README", "05-bancos-suportados"],
)
def test_a_matriz_de_bancos_bate_com_o_codigo(pagina: Path, inicio: str) -> None:
    marcados, _ = _matriz(pagina.read_text(encoding="utf-8"), inicio)
    verdade = _verdade()
    divergentes = []
    for chave, codigos in marcados.items():
        if codigos != verdade[chave]:
            sobra, falta = sorted(codigos - verdade[chave]), sorted(verdade[chave] - codigos)
            divergentes.append(f"coluna {chave!r}: marcado sem ter {sobra}, falta marcar {falta}")
    assert divergentes == [], f"{pagina.name}:\n" + "\n".join(divergentes)


def test_os_totais_da_matriz_do_readme_somam_as_linhas() -> None:
    """A linha Σ é escrita à mão; as linhas acima dela, conferidas contra o código."""
    marcados, totais = _matriz(README.read_text(encoding="utf-8"), "| Cód. | Banco |")
    errados = {
        coluna: (declarado, len(marcados.get(coluna, ())))
        for coluna, declarado in totais.items()
        if declarado != len(marcados.get(coluna, ()))
    }
    assert errados == {}, f"Σ declarado × contado nas linhas: {errados}"


def test_os_totais_da_pagina_de_bancos_batem_com_o_codigo() -> None:
    texto = (DOCS / "05-bancos-suportados.md").read_text(encoding="utf-8")
    rotulos = {
        "boleto": "boleto",
        "PIX": "pix",
        "remessa 400": "400",
        "remessa 240": "240",
        "layout de retorno": "retorno",
    }
    frase = re.compile(r"\*\*(\d+)\*\*\s+com\s+(" + "|".join(rotulos) + ")")
    declarados = {rotulos[rotulo]: int(numero) for numero, rotulo in frase.findall(texto)}
    verdade = {chave: len(codigos) for chave, codigos in _verdade().items()}
    errados = {k: (v, verdade[k]) for k, v in declarados.items() if v != verdade[k]}
    assert len(declarados) == 5, f"frase de totais não encontrada inteira: {declarados}"
    assert errados == {}, f"total declarado × código: {errados}"


@pytest.mark.parametrize("pagina", [README, DOCS / "06-cnab.md"], ids=["README", "06-cnab"])
@pytest.mark.parametrize("formato", ["400", "240"])
def test_a_tabela_de_encargos_lista_todo_banco_com_remessa(pagina: Path, formato: str) -> None:
    """Banco fora da tabela de encargos é banco cujo suporte a juros e multa ninguém sabe."""
    texto = pagina.read_text(encoding="utf-8")
    inicio = f"| Banco (CNAB {formato}) |"
    linhas = texto.splitlines()
    i = next(n for n, linha in enumerate(linhas) if linha.startswith(inicio))
    listados = set()
    for linha in linhas[i + 2 :]:
        if not linha.startswith("|"):
            break
        listados.update(re.findall(r"\((\d{3})\)", _celulas(linha)[0]))
    esperado = _bancos_com_remessa(formato)
    assert listados == esperado, (
        f"{pagina.name}, encargos CNAB {formato}: falta {sorted(esperado - listados)}, "
        f"sobra {sorted(listados - esperado)}"
    )


@pytest.mark.parametrize("pagina", [README, DOCS / "06-cnab.md"], ids=["README", "06-cnab"])
def test_quem_so_emite_boleto_e_quem_nao_tem_remessa(pagina: Path) -> None:
    """A legenda das tabelas de encargos chegou a dizer que o Safra só emitia boleto."""
    linha = next(
        linha
        for linha in pagina.read_text(encoding="utf-8").splitlines()
        if "só emitem boleto" in linha
    )
    citados = set(re.findall(r"\((\d{3})\)", linha))
    sem_remessa = _verdade()["boleto"] - _bancos_com_remessa("400") - _bancos_com_remessa("240")
    assert citados == sem_remessa, (
        f"{pagina.name}: a legenda cita {sorted(citados)}, sem remessa são {sorted(sem_remessa)}"
    )


# --------------------------------------------------------------------------- #
# Licença dos logos empacotados
# --------------------------------------------------------------------------- #
#
# O logo do Inter entrou no pacote sem linha na tabela de origem e licença:
# 19 arquivos distribuídos, 18 com procedência registrada. E os dois arquivos
# de origem MIT seguiam sem o aviso de copyright que a MIT exige junto das
# cópias. O NOTICE.md vai no wheel ao lado dos PNG — é ali que a procedência
# tem de estar.


def _secao(texto: str, titulo: str) -> str:
    inicio = texto.index(f"## {titulo}")
    fim = texto.find("\n## ", inicio + 1)
    return texto[inicio : fim if fim != -1 else None]


def test_todo_logo_empacotado_tem_origem_e_licenca_registradas() -> None:
    texto = (LOGOS / "NOTICE.md").read_text(encoding="utf-8")
    arquivos = {p.stem for p in LOGOS.glob("*.png")}

    tabela = {}
    for linha in _secao(texto, "Bancos incluídos").splitlines():
        if re.match(r"\|\s*\d{3}\s*\|", linha):
            celulas = _celulas(linha)
            tabela[celulas[0]] = celulas[-1]
    assert set(tabela) == arquivos, (
        f"tabela de licenças: falta {sorted(arquivos - set(tabela))}, "
        f"sobra {sorted(set(tabela) - arquivos)}"
    )
    sem_licenca = [codigo for codigo, licenca in tabela.items() if not licenca]
    assert sem_licenca == [], f"linha sem licença declarada: {sem_licenca}"

    citados = re.findall(r"`(\d{3})`", _secao(texto, "Fonte dos arquivos"))
    assert sorted(citados) == sorted(arquivos), "cada arquivo em exatamente uma origem"


def test_os_logos_de_origem_mit_levam_o_aviso_da_mit() -> None:
    texto = (LOGOS / "NOTICE.md").read_text(encoding="utf-8")
    mit = sorted(
        c for c, licenca in re.findall(r"^\|\s*(\d{3})\s*\|.*\|\s*(MIT)\s*\|$", texto, re.M)
    )
    assert mit, "nenhum arquivo MIT na tabela — o teste perdeu o alvo"
    assert (
        "Copyright (c)" in texto
        and "The above copyright notice and this permission notice" in texto
    ), f"arquivos {mit} são MIT e o aviso de copyright e permissão não está no NOTICE.md"


# --------------------------------------------------------------------------- #
# Motivo da ocorrência nas páginas por banco
# --------------------------------------------------------------------------- #
#
# A posição do motivo de cada banco foi conferida contra o manual e está no mapa
# de retorno. A página do banco repete essa posição para quem lê — e, sem nada que
# compare as duas, a próxima correção no mapa deixaria a página para trás. Toda
# linha de tabela que começa por "Motivo" numa página de banco é lida aqui: a
# primeira coluna diz o layout (240 quando cita "240"; senão 400), a segunda traz
# a faixa.


def _motivos_nas_paginas() -> dict[tuple[str, str], tuple[int, int]]:
    achados: dict[tuple[str, str], tuple[int, int]] = {}
    for pagina in sorted(DOCS.glob("bancos/[0-9][0-9][0-9]-*.md")):
        codigo = pagina.name[:3]
        for linha in pagina.read_text(encoding="utf-8").splitlines():
            if not re.match(r"\|\s*\**Motivo", linha):
                continue
            celulas = _celulas(linha)
            faixa = re.search(r"(\d{3})\s*[–-]\s*(\d{3})", celulas[1])
            assert faixa, f"{pagina.name}: linha de motivo sem faixa: {linha.strip()}"
            layout = "240" if "240" in celulas[0] else "400"
            achados[(layout, codigo)] = (int(faixa[1]), int(faixa[2]))
    return achados


def test_a_pagina_do_banco_traz_a_faixa_do_motivo_que_o_mapa_le() -> None:
    from pycobranca.cnab.retorno.cnab240 import LAYOUTS_240
    from pycobranca.cnab.retorno.cnab400 import LAYOUTS_400

    def base1(faixa):
        inicio, fim, _modo = faixa
        return (inicio + 1, fim + 1)

    mapas = {
        ("400", b): base1(m["motivo_ocorrencia"])
        for b, m in LAYOUTS_400.items()
        if "motivo_ocorrencia" in m
    }
    mapas[("240", "033")] = base1(LAYOUTS_240["033"]["ranges"]["motivo_ocorrencia"])

    nas_paginas = _motivos_nas_paginas()
    faltando = sorted(set(mapas) - set(nas_paginas))
    assert faltando == [], f"página de banco sem a faixa do motivo: {faltando}"
    divergentes = {
        chave: (nas_paginas[chave], mapas[chave])
        for chave in nas_paginas
        if chave in mapas and nas_paginas[chave] != mapas[chave]
    }
    assert divergentes == {}, f"faixa na página × no mapa (base 1): {divergentes}"


def test_a_tabela_de_fontes_traz_a_faixa_do_motivo_que_o_mapa_le() -> None:
    """A conferência em fontes-oficiais.md cita a faixa de cada banco — a mesma do mapa."""
    from pycobranca.cnab.retorno.cnab240 import LAYOUTS_240
    from pycobranca.cnab.retorno.cnab400 import LAYOUTS_400

    texto = (DOCS / "bancos" / "fontes-oficiais.md").read_text(encoding="utf-8")
    linhas = texto.splitlines()
    i = next(n for n, linha in enumerate(linhas) if linha.startswith("| Banco | Documento |"))
    divergentes, lidas = [], 0
    for linha in linhas[i + 2 :]:
        if not linha.startswith("|"):
            break
        celulas = _celulas(linha)
        codigo = re.search(r"\((\d{3})\)", celulas[0])[1]
        faixa = re.search(r"(\d{3})\s*[–-]\s*(\d{3})", celulas[-1])
        if "240" in celulas[0]:
            inicio, fim, _ = LAYOUTS_240[codigo]["ranges"]["motivo_ocorrencia"]
        else:
            inicio, fim, _ = LAYOUTS_400[codigo]["motivo_ocorrencia"]
        lidas += 1
        if (int(faixa[1]), int(faixa[2])) != (inicio + 1, fim + 1):
            divergentes.append(f"{celulas[0]}: tabela {faixa[0]}, mapa {inicio + 1}–{fim + 1}")
    assert lidas >= 9, f"só {lidas} linhas lidas na tabela de conferência"
    assert divergentes == [], "\n".join(divergentes)


def test_a_tabela_de_tipos_do_motivo_bate_com_o_mapa() -> None:
    """docs/06-cnab.md diz quais bancos devolvem lista e quais devolvem texto."""
    from pycobranca.cnab.retorno.cnab240 import LAYOUTS_240
    from pycobranca.cnab.retorno.cnab400 import LAYOUTS_400

    texto = (DOCS / "06-cnab.md").read_text(encoding="utf-8")
    secao = texto[texto.index("### Motivo da ocorrência") :]
    linhas = {
        _celulas(linha)[0]: _celulas(linha)[1]
        for linha in secao.splitlines()[:20]
        if linha.startswith("| ") and not linha.startswith("| Sai como")
    }

    def codigos_400(celula: str) -> set[str]:
        return set(re.findall(r"\((\d{3})\)", celula.split("·")[0]))

    modo = {
        b: m["motivo_ocorrencia"][2] for b, m in LAYOUTS_400.items() if "motivo_ocorrencia" in m
    }
    assert codigos_400(linhas["`list[str]`"]) == {b for b, m in modo.items() if m != "raw"}
    assert codigos_400(linhas["`str`"]) == {b for b, m in modo.items() if m == "raw"}
    assert codigos_400(linhas["ausente"]) == set(LAYOUTS_400) - set(modo)
    assert "CNAB 240: todos" in linhas["`list[str]`"]
    assert all(r["ranges"]["motivo_ocorrencia"][2] != "raw" for r in LAYOUTS_240.values())
