"""Testes da lição 1 de banco de dados (veja o README.md).

Começam PULADOS. Para começar a lição, apague a linha "pytestmark = ..."
logo abaixo dos imports e rode:

    pytest test_licao1_sql.py -v

Repare que cada teste calcula a resposta certa em Python puro (com for, if
e sorted) e compara com o resultado do seu SQL. É a mesma pergunta feita
de dois jeitos: compare os dois para entender o que cada parte do SQL faz.
"""

import csv
import sqlite3

import pytest

import licao1_sql
from banco_de_treino import CAMINHO_MUNICIPIOS, abrir_banco_de_treino, empresas_validas

pytestmark = pytest.mark.skip(reason="Lição 1 — apague esta linha quando começar")


@pytest.fixture
def conexao():
    conexao = abrir_banco_de_treino()
    yield conexao
    conexao.close()


@pytest.fixture
def empresas():
    return empresas_validas()


def rodar(conexao, sql, parametros=()):
    """Roda o SQL e devolve (nomes das colunas, linhas)."""
    cursor = conexao.execute(sql, parametros)
    colunas = [descricao[0] for descricao in cursor.description or []]
    return colunas, cursor.fetchall()


# ===========================================================================
# Parte A — consultando
# ===========================================================================


def test_exercicio_1_nomes_em_ordem(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.NOMES_EM_ORDEM)

    esperado = sorted(empresa["nome"] for empresa in empresas)
    assert colunas == ["nome"]
    assert [linha[0] for linha in linhas] == esperado


def test_exercicio_2_joinville_e_blumenau(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.EMPRESAS_DE_JOINVILLE_E_BLUMENAU)

    esperado = [
        (empresa["id"], empresa["nome"], empresa["cidade"])
        for empresa in sorted(empresas, key=lambda empresa: empresa["id"])
        if empresa["cidade"] in ("Joinville", "Blumenau")
    ]
    assert colunas == ["id", "nome", "cidade"]
    assert linhas == esperado


def test_exercicio_3_antigas_com_muitos_robos(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.ANTIGAS_COM_MUITOS_ROBOS)

    escolhidas = [
        empresa
        for empresa in empresas
        if empresa["ano_fundacao"] is not None
        and empresa["ano_fundacao"] < 2000
        and empresa["qtd_robos"] is not None
        and empresa["qtd_robos"] > 10
    ]
    escolhidas.sort(key=lambda empresa: empresa["ano_fundacao"])
    esperado = [(empresa["nome"], empresa["ano_fundacao"], empresa["qtd_robos"]) for empresa in escolhidas]
    assert colunas == ["nome", "ano_fundacao", "qtd_robos"]
    assert linhas == esperado


def test_exercicio_4_tres_com_mais_robos(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.TRES_COM_MAIS_ROBOS)

    com_robos = [empresa for empresa in empresas if empresa["qtd_robos"] is not None]
    com_robos.sort(key=lambda empresa: empresa["qtd_robos"], reverse=True)
    esperado = [(empresa["nome"], empresa["qtd_robos"]) for empresa in com_robos[:3]]
    assert colunas == ["nome", "qtd_robos"]
    assert linhas == esperado


def test_exercicio_5_sem_quantidade_de_robos(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.SEM_QUANTIDADE_DE_ROBOS)

    esperado = [
        (empresa["id"], empresa["nome"])
        for empresa in sorted(empresas, key=lambda empresa: empresa["id"])
        if empresa["qtd_robos"] is None
    ]
    assert colunas == ["id", "nome"]
    assert linhas == esperado


def test_exercicio_5_zero_robos_nao_e_o_mesmo_que_nao_informado(conexao, empresas):
    _, linhas = rodar(conexao, licao1_sql.SEM_QUANTIDADE_DE_ROBOS)

    assert linhas, "o SQL não devolveu nenhuma empresa"
    ids_com_zero = {empresa["id"] for empresa in empresas if empresa["qtd_robos"] == 0}
    assert ids_com_zero, "os dados de treino deveriam ter empresas com 0 robôs"
    assert ids_com_zero.isdisjoint(linha[0] for linha in linhas)


def test_exercicio_6_quantas_grandes(conexao, empresas):
    _, linhas = rodar(conexao, licao1_sql.QUANTAS_GRANDES)

    esperado = sum(1 for empresa in empresas if empresa["porte"] == "Grande")
    assert linhas == [(esperado,)]


def test_exercicio_7_contagem_por_porte(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.CONTAGEM_POR_PORTE)

    contagem = {}
    for empresa in empresas:
        if empresa["porte"] is None:
            continue
        contagem[empresa["porte"]] = contagem.get(empresa["porte"], 0) + 1
    # Ordena pelo total (o "-" inverte: do maior para o menor) e, no empate, pelo nome.
    esperado = sorted(contagem.items(), key=lambda item: (-item[1], item[0]))
    assert colunas == ["porte", "total"]
    assert linhas == esperado


def test_exercicio_8_media_de_robos_por_mesorregiao(conexao, empresas):
    colunas, linhas = rodar(conexao, licao1_sql.MEDIA_DE_ROBOS_POR_MESORREGIAO)

    por_mesorregiao = {}
    for empresa in empresas:
        por_mesorregiao.setdefault(empresa["mesorregiao"], []).append(empresa["qtd_robos"])
    esperado = []
    for mesorregiao, quantidades in por_mesorregiao.items():
        if len(quantidades) < 3:
            continue
        # Como o AVG do SQL, a média ignora quem não informou (None).
        informadas = [quantidade for quantidade in quantidades if quantidade is not None]
        esperado.append((mesorregiao, sum(informadas) / len(informadas)))
    esperado.sort(key=lambda item: item[1], reverse=True)

    assert colunas == ["mesorregiao", "media"]
    assert [linha[0] for linha in linhas] == [item[0] for item in esperado]
    for linha, item in zip(linhas, esperado, strict=True):
        assert linha[1] == pytest.approx(item[1])


@pytest.mark.parametrize("cidade", ["Chapecó", "Florianópolis", "Lages", "Cidade Que Não Existe"])
def test_exercicio_9_empresas_da_cidade(conexao, empresas, cidade):
    colunas, linhas = rodar(conexao, licao1_sql.EMPRESAS_DA_CIDADE, (cidade,))

    esperado = [
        (empresa["id"], empresa["nome"])
        for empresa in sorted(empresas, key=lambda empresa: empresa["id"])
        if empresa["cidade"] == cidade
    ]
    assert colunas == ["id", "nome"]
    assert linhas == esperado


def test_exercicio_9_texto_malicioso_nao_vira_sql(conexao):
    # Se o SQL fosse montado colando o texto, isto viraria
    #   WHERE cidade = 'x' OR '1'='1'
    # e devolveria TODAS as empresas. Com "?", é só uma cidade de nome estranho.
    _, linhas = rodar(conexao, licao1_sql.EMPRESAS_DA_CIDADE, ("x' OR '1'='1",))

    assert linhas == []


# ===========================================================================
# Parte B — criando uma tabela e inserindo linhas
# ===========================================================================


def ler_municipios():
    with open(CAMINHO_MUNICIPIOS, encoding="utf-8-sig", newline="") as arquivo:
        return [
            (int(linha["codigo_ibge"]), linha["nome"], linha["mesorregiao"])
            for linha in csv.DictReader(arquivo)
        ]


@pytest.fixture
def banco_com_municipios():
    conexao = sqlite3.connect(":memory:")
    conexao.execute(licao1_sql.CRIAR_TABELA_MUNICIPIOS)
    conexao.executemany(licao1_sql.INSERIR_MUNICIPIO, ler_municipios())
    conexao.commit()
    yield conexao
    conexao.close()


def test_exercicio_10_colunas_da_tabela(banco_com_municipios):
    # PRAGMA table_info mostra como a tabela foi criada: uma linha por coluna,
    # com (posição, nome, tipo, not null?, valor padrão, chave primária?).
    colunas = banco_com_municipios.execute("PRAGMA table_info(municipios)").fetchall()

    nomes = [coluna[1] for coluna in colunas]
    tipos = {coluna[1]: coluna[2].upper() for coluna in colunas}
    chave_primaria = [coluna[1] for coluna in colunas if coluna[5]]
    assert nomes == ["codigo_ibge", "nome", "mesorregiao"]
    assert tipos == {"codigo_ibge": "INTEGER", "nome": "TEXT", "mesorregiao": "TEXT"}
    assert chave_primaria == ["codigo_ibge"]


def test_exercicio_11_insere_os_295_municipios(banco_com_municipios):
    total = banco_com_municipios.execute("SELECT COUNT(*) FROM municipios").fetchone()[0]
    mesorregiao = banco_com_municipios.execute(
        "SELECT mesorregiao FROM municipios WHERE codigo_ibge = ?", (4205407,)
    ).fetchone()

    assert total == 295
    assert mesorregiao == ("Grande Florianópolis",)


@pytest.mark.parametrize(
    "municipio",
    [
        (4205407, "Outro Nome", "Serrana"),  # código repetido
        (9999999, "Florianópolis", "Serrana"),  # nome repetido
        (9999999, None, "Serrana"),  # sem nome
        (9999999, "Cidade Nova", None),  # sem mesorregião
    ],
)
def test_exercicio_10_o_banco_recusa_dados_errados(banco_com_municipios, municipio):
    # IntegrityError é o erro do banco quando uma regra da tabela é quebrada.
    with pytest.raises(sqlite3.IntegrityError):
        banco_com_municipios.execute(licao1_sql.INSERIR_MUNICIPIO, municipio)
