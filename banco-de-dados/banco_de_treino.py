"""Banco de treino da lição 1: as empresas fictícias numa tabela SQLite.

As empresas vêm de dados/empresas.csv (18 empresas inventadas do projeto Atlas).

O banco fica só na memória (":memory:"): é criado do zero toda vez que
alguém chama abrir_banco_de_treino() e some quando o programa termina.
Assim dá para errar à vontade, sem estragar nada.

Este arquivo também é um EXEMPLO de como criar uma tabela e inserir linhas
pelo Python. Leia com calma: a parte B dos exercícios pede algo parecido.
"""

import csv
import sqlite3
from pathlib import Path

# Pasta "dados/" ao lado deste arquivo, funcione de onde o programa for rodado.
PASTA_DADOS = Path(__file__).resolve().parent / "dados"
CAMINHO_EMPRESAS = PASTA_DADOS / "empresas.csv"
CAMINHO_MUNICIPIOS = PASTA_DADOS / "municipios_sc.csv"

# Para guardar textos no SQL, usamos aspas SIMPLES. Os nomes das colunas
# não levam aspas. Cada coluna tem um tipo:
#   INTEGER  número inteiro       TEXT  texto
#   REAL     número com vírgula   (e qualquer coluna pode ficar vazia: NULL)
#
# "PRIMARY KEY" diz que o id identifica a linha: não pode repetir.
# "NOT NULL" diz que a coluna é obrigatória.
CRIAR_TABELA_EMPRESAS = """
CREATE TABLE empresas (
    id            INTEGER PRIMARY KEY,
    nome          TEXT NOT NULL,
    cidade        TEXT NOT NULL,
    mesorregiao   TEXT,
    porte         TEXT,
    ano_fundacao  INTEGER,
    qtd_robos     INTEGER,
    estagio       TEXT
)
"""

# Os "?" são lugares vazios que o sqlite3 preenche com os valores, na ordem.
# Nunca monte o SQL colando os valores no texto (com f-string ou +):
# o README explica por quê.
INSERIR_EMPRESA = """
INSERT INTO empresas (id, nome, cidade, mesorregiao, porte, ano_fundacao, qtd_robos, estagio)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""


def _texto_ou_none(texto: str) -> str | None:
    """Célula vazia no CSV vira None (que no banco vira NULL)."""
    return texto if texto != "" else None


def _inteiro_ou_none(texto: str) -> int | None:
    return int(texto) if texto != "" else None


def empresas_validas() -> list[dict]:
    """As empresas do CSV como dicionários, com os números já convertidos."""
    resultado = []
    with open(CAMINHO_EMPRESAS, encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            resultado.append(
                {
                    "id": int(linha["id"]),
                    "nome": linha["nome"],
                    "cidade": linha["cidade"],
                    "mesorregiao": _texto_ou_none(linha["mesorregiao"]),
                    "porte": _texto_ou_none(linha["porte"]),
                    "ano_fundacao": _inteiro_ou_none(linha["ano_fundacao"]),
                    "qtd_robos": _inteiro_ou_none(linha["qtd_robos"]),
                    "estagio": _texto_ou_none(linha["estagio"]),
                }
            )
    return resultado


def abrir_banco_de_treino() -> sqlite3.Connection:
    """Cria o banco na memória, com a tabela empresas já preenchida."""
    conexao = sqlite3.connect(":memory:")
    conexao.execute(CRIAR_TABELA_EMPRESAS)

    linhas = []
    for empresa in empresas_validas():
        linhas.append(
            (
                empresa["id"],
                empresa["nome"],
                empresa["cidade"],
                empresa["mesorregiao"],
                empresa["porte"],
                empresa["ano_fundacao"],
                empresa["qtd_robos"],
                empresa["estagio"],
            )
        )
    # executemany roda o mesmo INSERT uma vez para cada tupla da lista.
    conexao.executemany(INSERIR_EMPRESA, linhas)

    # commit confirma as mudanças. Até aqui elas eram "provisórias".
    conexao.commit()
    return conexao
