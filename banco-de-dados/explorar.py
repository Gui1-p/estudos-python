"""Terminal para testar SQL no banco de treino.

Rode de dentro desta pasta (banco-de-dados/):

    python explorar.py

Digite um comando SQL terminado em ponto e vírgula (pode ocupar várias
linhas) e veja o resultado em forma de tabela. Para sair: sair (ou Ctrl+C).

Também dá para rodar um comando só, sem entrar no terminal:

    python explorar.py "SELECT nome FROM empresas;"
"""

import sqlite3
import sys

from banco_de_treino import abrir_banco_de_treino


def formatar_tabela(colunas: list[str], linhas: list[tuple]) -> str:
    """Monta uma tabela de texto, com as colunas alinhadas."""
    textos = [["NULL" if valor is None else str(valor) for valor in linha] for linha in linhas]
    larguras = [len(coluna) for coluna in colunas]
    for linha in textos:
        for posicao, valor in enumerate(linha):
            larguras[posicao] = max(larguras[posicao], len(valor))

    def juntar(valores):
        return " | ".join(valor.ljust(larguras[posicao]) for posicao, valor in enumerate(valores)).rstrip()

    partes = [juntar(colunas), "-+-".join("-" * largura for largura in larguras)]
    partes += [juntar(linha) for linha in textos]
    partes.append(f"({len(linhas)} linha{'' if len(linhas) == 1 else 's'})")
    return "\n".join(partes)


def executar(conexao: sqlite3.Connection, comando: str) -> str:
    """Roda um comando SQL e devolve o texto para mostrar na tela."""
    try:
        cursor = conexao.execute(comando)
    except sqlite3.Error as erro:
        return f"Erro: {erro}"
    if cursor.description is None:
        # Comandos como CREATE e INSERT não devolvem linhas.
        return f"OK ({cursor.rowcount} linha(s) afetada(s))" if cursor.rowcount >= 0 else "OK"
    colunas = [descricao[0] for descricao in cursor.description]
    return formatar_tabela(colunas, cursor.fetchall())


def main() -> None:
    # Garante que os acentos saiam certos também no terminal do Windows.
    sys.stdout.reconfigure(encoding="utf-8")
    conexao = abrir_banco_de_treino()

    if len(sys.argv) > 1:
        print(executar(conexao, " ".join(sys.argv[1:])))
        return

    print("Banco de treino aberto, com a tabela 'empresas'.")
    print("Termine cada comando com ; e digite 'sair' para sair.\n")
    comando = ""
    while True:
        try:
            linha = input("sql> " if comando == "" else " ... ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if comando == "" and linha.strip().lower() in ("sair", "exit", "quit"):
            break
        comando += linha + "\n"
        # complete_statement diz se o texto já forma um comando completo (com ;).
        if sqlite3.complete_statement(comando):
            print(executar(conexao, comando))
            print()
            comando = ""


if __name__ == "__main__":
    main()
