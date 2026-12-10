# Banco de dados (SQL com SQLite)

Hoje o backend do site Atlas lê as empresas de um CSV e guarda tudo numa lista na memória. O objetivo destas lições é trocar isso por um **banco de dados SQLite**, aprendendo SQL pelo caminho. Os exercícios ficam aqui; as lições 3 e 4 são feitas no próprio repositório do Atlas.

| Lição | Assunto | Situação |
| --- | --- | --- |
| **1** | SQL básico: consultar, contar, criar tabela, inserir | **disponível** |
| 2 | Modelagem: várias tabelas, chaves estrangeiras e JOIN (como guardar "Automotiva;Agroindústria") | em breve |
| 3 | Script que carrega o CSV no banco, com transações | em breve |
| 4 | `dados.py` lendo do banco (`FONTE_DADOS=sqlite`), sem mudar nenhum teste da API | em breve |
| 5 | Índices e desempenho (opcional) | em breve |

O CSV continua sendo a fonte padrão do site até a lição 4 terminar.

### Antes de começar

Tudo aqui usa só o Python, mais o `pytest` para os testes. Se ainda não tiver o pytest:

```bash
py -m pip install pytest
```

Rode os comandos sempre de dentro desta pasta (`banco-de-dados/`).

---

## Lição 1 — SQL básico

### O que é um banco de dados (e por que o SQLite)

Um banco de dados relacional guarda os dados em **tabelas**, parecidas com uma planilha:

- cada **coluna** tem um nome e um tipo (texto, número inteiro, número decimal);
- cada **linha** é um registro (uma empresa);
- uma coluna especial, a **chave primária**, identifica cada linha e não pode repetir (o nosso `id`).

Você conversa com o banco usando **SQL**, uma linguagem em que você descreve **o que** quer, e o banco decide **como** buscar. Compare:

```python
# Python: você diz COMO fazer (percorrer, testar, guardar)
resultado = []
for empresa in empresas:
    if empresa["cidade"] == "Joinville":
        resultado.append(empresa["nome"])
```

```sql
-- SQL: você diz O QUE quer
SELECT nome FROM empresas WHERE cidade = 'Joinville';
```

O **SQLite** é um banco que vive num arquivo só e já vem com o Python (módulo `sqlite3`): não precisa instalar nem configurar servidor. Bancos maiores, como o PostgreSQL, usam quase o mesmo SQL. O que você aprender aqui vale lá também.

### O terminal de treino

Preparamos um banco de treino com as 18 empresas fictícias válidas na tabela `empresas`:

| coluna | tipo | exemplo |
| --- | --- | --- |
| `id` | INTEGER (chave primária) | `15` |
| `nome` | TEXT | `Startup Drones Ilha Exemplo` |
| `cidade` | TEXT | `Florianópolis` |
| `mesorregiao` | TEXT | `Grande Florianópolis` |
| `porte` | TEXT | `Micro` |
| `ano_fundacao` | INTEGER | `2018` |
| `qtd_robos` | INTEGER | `20` |
| `estagio` | TEXT | `Consolidado` |

Para abrir:

```bash
python explorar.py
```

Digite um comando terminado em `;` (pode quebrar em várias linhas) e veja o resultado. O banco fica só na memória: é recriado toda vez que você abre, então pode errar à vontade. Para sair, `sair`.

```
sql> SELECT id, nome, porte FROM empresas WHERE id > 15;
id | nome                              | porte
---+-----------------------------------+------
16 | Laboratório Educa Oeste Fictício  | Micro
17 | Distribuidora Alto Vale Inventada | NULL
18 | Madeireira Meio-Oeste Fictícia    | Média
(3 linhas)
```

### Tour pelo SQL

Os exemplos abaixo usam colunas **diferentes** das dos exercícios, para você adaptar e não só copiar. Rode cada um no terminal e mude coisas para ver o que acontece.

**`SELECT` e `FROM`: escolher colunas.**

```sql
SELECT nome, estagio FROM empresas;
SELECT * FROM empresas;          -- * = todas as colunas
```

**`WHERE`: escolher linhas.** Textos vão entre aspas **simples**. A comparação é com `=` (um só), e diferente é `<>` ou `!=`.

```sql
SELECT nome FROM empresas WHERE estagio = 'Piloto';
SELECT nome FROM empresas WHERE ano_fundacao >= 2010;
```

Para juntar condições: `AND` (as duas precisam valer), `OR` (basta uma) e `NOT`. Para comparar com uma lista: `IN`.

```sql
SELECT nome FROM empresas WHERE estagio = 'Piloto' AND ano_fundacao > 2000;
SELECT nome FROM empresas WHERE estagio IN ('Piloto', 'Não iniciado');
```

**`ORDER BY`: ordenar.** Do menor para o maior por padrão; `DESC` inverte. Dá para desempatar com uma segunda coluna. `LIMIT` corta o resultado.

```sql
SELECT nome, ano_fundacao FROM empresas ORDER BY ano_fundacao DESC, nome;
SELECT nome, ano_fundacao FROM empresas ORDER BY ano_fundacao LIMIT 2;
```

**`NULL`: o valor que falta.** `NULL` significa "não informado". Ele **não é** zero nem texto vazio, e não se compara com `=`: `estagio = NULL` nunca é verdadeiro. Use `IS NULL` e `IS NOT NULL`.

```sql
SELECT nome FROM empresas WHERE estagio IS NULL;
```

Repare também no último exemplo do `ORDER BY`: a primeira empresa veio com `ano_fundacao` `NULL`. No SQLite, ao ordenar, o `NULL` vem **antes** de tudo (e por último com `DESC`).

**Funções de agregação: resumir várias linhas num valor.** `COUNT(*)` conta linhas; `SUM`, `AVG`, `MIN` e `MAX` fazem o que o nome diz. As funções sobre uma coluna **ignoram os `NULL`**.

```sql
SELECT COUNT(*) FROM empresas WHERE estagio = 'Consolidado';
SELECT MIN(ano_fundacao), MAX(ano_fundacao) FROM empresas;
```

**`AS`: dar nome a uma coluna do resultado.**

```sql
SELECT MIN(ano_fundacao) AS mais_antiga FROM empresas;
```

**`GROUP BY`: uma conta por grupo.** Separa as linhas em grupos com o mesmo valor e faz a agregação em cada um. É assim que se fazem as barras do resumo do site:

```sql
SELECT estagio, COUNT(*) AS total
FROM empresas
GROUP BY estagio
ORDER BY total DESC;
```

**`HAVING`: filtrar grupos.** O `WHERE` escolhe **linhas antes** de agrupar; o `HAVING` escolhe **grupos depois** de agrupar (e por isso pode usar `COUNT`, `AVG`...).

```sql
SELECT estagio, MIN(ano_fundacao) AS mais_antiga
FROM empresas
GROUP BY estagio
HAVING COUNT(*) >= 4;
```

A ordem das partes é sempre esta (as que você não usar ficam de fora):

```sql
SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT ...;
```

### Criando tabelas e inserindo linhas

```sql
CREATE TABLE robos (
    id     INTEGER PRIMARY KEY,
    modelo TEXT NOT NULL UNIQUE,   -- obrigatório e sem repetir
    peso   REAL                    -- pode ficar vazio (NULL)
);

INSERT INTO robos (id, modelo, peso) VALUES (1, 'Braço X', 12.5);
SELECT * FROM robos;
```

Essas regras (`PRIMARY KEY`, `NOT NULL`, `UNIQUE`) fazem o **próprio banco** recusar dados errados, com um `IntegrityError`. No CSV, era o nosso código Python que precisava conferir tudo.

### SQL pelo Python e o perigo de colar texto

No Python, o SQL é um texto que você entrega ao `sqlite3`:

```python
import sqlite3

conexao = sqlite3.connect("atlas.db")          # ou ":memory:" para um banco só na memória
cursor = conexao.execute("SELECT nome FROM empresas WHERE porte = ?", ("Micro",))
for (nome,) in cursor.fetchall():              # cada linha vem como uma tupla
    print(nome)
```

Repare no `?`: o valor vai **separado**, numa tupla. Nunca monte o SQL colando o valor no texto:

```python
# ERRADO: nunca faça isso
cidade = input("Cidade: ")
conexao.execute(f"SELECT nome FROM empresas WHERE cidade = '{cidade}'")
```

Se alguém digitar `x' OR '1'='1`, o SQL vira `WHERE cidade = 'x' OR '1'='1'`, que é sempre verdadeiro: a pessoa mudou o seu comando. Isso se chama **SQL injection** e é uma das falhas de segurança mais comuns da web. Com o `?`, o `sqlite3` trata o valor sempre como dado, nunca como parte do comando. (O exercício 9 tem um teste justamente para isso.)

Dois detalhes do Python:

- uma tupla de um item só precisa da vírgula: `("Micro",)`. Sem ela, `("Micro")` é só um texto entre parênteses;
- comandos que mudam o banco (`INSERT`, `UPDATE`, `DELETE`) só valem de verdade depois de `conexao.commit()`.

O arquivo `banco_de_treino.py` monta o banco de treino exatamente assim. Leia-o: é o exemplo para a parte B.

### Exercícios

Os exercícios estão em `licao1_sql.py`: cada um é um texto vazio para você preencher com SQL. Eles vão do mais simples ao mais difícil:

| # | Pratica |
| --- | --- |
| 1 | `SELECT`, `ORDER BY` |
| 2 | `WHERE` com `OR` ou `IN` |
| 3 | `WHERE` com `AND` e `ORDER BY` |
| 4 | `ORDER BY ... DESC` e `LIMIT` |
| 5 | `IS NULL` (e a diferença entre `NULL` e zero) |
| 6 | `COUNT(*)` |
| 7 | `GROUP BY` e `AS` — as barras "Por porte" do site |
| 8 | `AVG` e `HAVING` |
| 9 | parâmetro `?` |
| 10 | `CREATE TABLE` com `PRIMARY KEY`, `NOT NULL`, `UNIQUE` |
| 11 | `INSERT` com parâmetros |

Como trabalhar:

1. Em `test_licao1_sql.py`, apague a linha que começa com `pytestmark = `.
2. `py -m pytest test_licao1_sql.py -v` — tudo vermelho.
3. Para cada exercício: experimente no terminal de treino até o resultado parecer certo, cole o SQL no `licao1_sql.py` e rode os testes de novo.
4. Quando um teste falhar, leia a mensagem: o pytest mostra o que esperava e o que veio. Leia também o teste: ele calcula a resposta certa em Python puro, então é uma "tradução" do que o SQL deveria fazer.
5. Vá fazendo commits conforme os exercícios passarem.

### Pedindo ajuda

Primeiro peça uma **dica** ("qual palavra do SQL eu deveria pesquisar?"), depois uma **explicação**, e só no fim a resposta. Quando terminar, peça uma revisão: muitas vezes há outro jeito de escrever a mesma consulta, e comparar os dois ensina bastante.

### Para pensar antes da lição 2

A tabela de treino não tem a coluna `atuacao`, e não foi por acaso. No CSV, uma empresa pode ter vários setores numa célula só: `Indústria metalmecânica;Automotiva`.

- Como você responderia "quantas empresas há em cada setor?" se o banco guardasse esse texto do jeito que está?
- E se a empresa trocar o nome de um setor, quantos lugares precisariam mudar?

A lição 2 responde isso com mais de uma tabela.
