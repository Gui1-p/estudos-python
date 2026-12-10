"""Lição 1 — SQL básico. Escreva o SQL de cada exercício entre as aspas triplas.

Antes de começar, leia a lição no README.md.

Teste cada comando no terminal de treino antes de colar aqui:

    python explorar.py

Depois confira com os testes (apague a linha do skip em test_licao1_sql.py):

    pytest test_licao1_sql.py -v

A tabela "empresas" tem as colunas:
    id, nome, cidade, mesorregiao, porte, ano_fundacao, qtd_robos, estagio

Quando o exercício pede colunas, devolva exatamente essas, nessa ordem.
"""

# ===========================================================================
# Parte A — consultando (SELECT)
# ===========================================================================

# Exercício 1 — SELECT e ORDER BY
# O nome de todas as empresas, em ordem alfabética.
# Colunas: nome
NOMES_EM_ORDEM = """
"""

# Exercício 2 — WHERE
# As empresas de Joinville... e de Blumenau também! (dica: OR ou IN)
# Colunas: id, nome, cidade. Ordem: pelo id.
EMPRESAS_DE_JOINVILLE_E_BLUMENAU = """
"""

# Exercício 3 — WHERE com duas condições
# As empresas fundadas antes de 2000 E com mais de 10 robôs.
# Colunas: nome, ano_fundacao, qtd_robos. Ordem: da mais antiga para a mais nova.
ANTIGAS_COM_MUITOS_ROBOS = """
"""

# Exercício 4 — ORDER BY ... DESC e LIMIT
# As 3 empresas com mais robôs.
# Colunas: nome, qtd_robos. Ordem: da que tem mais robôs para a que tem menos.
TRES_COM_MAIS_ROBOS = """
"""

# Exercício 5 — NULL
# As empresas que NÃO informaram a quantidade de robôs.
# Cuidado: "não informou" (NULL) é diferente de "tem zero robôs" (0).
# Colunas: id, nome. Ordem: pelo id.
SEM_QUANTIDADE_DE_ROBOS = """
"""

# Exercício 6 — COUNT
# Quantas empresas são de porte Grande?
# Uma coluna só, com o número.
QUANTAS_GRANDES = """
"""

# Exercício 7 — GROUP BY
# Quantas empresas há em cada porte. É a conta das barras "Por porte" do site!
# Deixe de fora as empresas sem porte informado.
# Colunas: porte, total. Ordem: do maior total para o menor; empate, pelo nome do porte.
CONTAGEM_POR_PORTE = """
"""

# Exercício 8 — AVG e HAVING
# A média de robôs das empresas de cada mesorregião, mostrando só as
# mesorregiões que têm pelo menos 3 empresas. Não arredonde a média.
# Colunas: mesorregiao, media. Ordem: da maior média para a menor.
MEDIA_DE_ROBOS_POR_MESORREGIAO = """
"""

# Exercício 9 — parâmetro "?"
# As empresas de uma cidade qualquer: a cidade NÃO vai escrita no SQL.
# Use um "?" no lugar dela; o teste passa a cidade separada, assim:
#     conexao.execute(EMPRESAS_DA_CIDADE, ("Chapecó",))
# Colunas: id, nome. Ordem: pelo id.
EMPRESAS_DA_CIDADE = """
"""

# ===========================================================================
# Parte B — criando uma tabela e inserindo linhas
# ===========================================================================

# Exercício 10 — CREATE TABLE
# Crie a tabela "municipios", para guardar os 295 municípios de SC
# (o arquivo data/municipios_sc.csv), com 3 colunas:
#   codigo_ibge  número inteiro, identifica o município (não pode repetir)
#   nome         texto, obrigatório e sem repetir (dica: UNIQUE)
#   mesorregiao  texto, obrigatório
# Veja o exemplo em banco_de_treino.py.
CRIAR_TABELA_MUNICIPIOS = """
"""

# Exercício 11 — INSERT com parâmetros
# Insira UM município na tabela acima, com "?" no lugar dos 3 valores, nesta
# ordem: codigo_ibge, nome, mesorregiao. O teste usa o seu INSERT com
# executemany para inserir os 295 municípios de uma vez.
INSERIR_MUNICIPIO = """
"""
