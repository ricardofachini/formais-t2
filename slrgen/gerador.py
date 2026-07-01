# Interface de projeto: orquestra a geracao da tabela SLR a partir de uma
# GLC, seguindo a ordem dos algoritmos do enunciado:
#
#   gramatica -> aumentada -> First/Follow (a)
#             -> colecao canonica via Closure/Goto (b, c)
#             -> tabela ACTION/GOTO (algoritmo 4.38, e)
#
# Os algoritmos (a)-(c)-(e) ficam em conjuntos.py, itens.py e tabela.py.
# A lista de palavras reservadas (que vai para a tabela de simbolos) e
# guardada junto com a tabela, para a interface de execucao usar depois.

from slrgen.conjuntos import calcular_first, calcular_follow
from slrgen.itens import colecao_canonica
from slrgen.tabela import ConflitoSLR, construir_tabela


def gerar_tabela(gramatica, palavras_reservadas=None):
    aumentada = gramatica.aumentada()

    first = calcular_first(aumentada)
    follow = calcular_follow(aumentada, first)

    estados, transicoes = colecao_canonica(aumentada)

    tabela, conflitos = construir_tabela(aumentada, first, follow, estados, transicoes)
    tabela.inicial_original = gramatica.inicial
    tabela.palavras_reservadas = list(palavras_reservadas or [])

    return tabela, conflitos


def descrever_conflitos(tabela, conflitos):
    # Texto explicando cada conflito encontrado (shift/reduce, reduce/reduce),
    # para a gramatica que nao for SLR.
    def texto_acao(acao):
        tipo = acao[0]
        if tipo == "d":
            return f"deslocar para o estado {acao[1]}"
        if tipo == "r":
            return f"reduzir por ({acao[1]}) {tabela.formatar_producao(acao[1])}"
        if tipo == "acc":
            return "aceitar"
        return str(acao)

    linhas = []
    for estado, terminal, existente, nova in conflitos:
        linhas.append(
            f"  estado {estado}, simbolo '{terminal}': "
            f"{texto_acao(existente)} X {texto_acao(nova)}"
        )
    return "\n".join(linhas)
