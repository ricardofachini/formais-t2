# Itens LR(0), fechamento (Closure, figura 4.32), funcao IR_PARA (GOTO) e a
# colecao canonica de conjuntos de itens LR(0) (figura 4.33). Tudo trabalha
# sobre a gramatica ja aumentada (producao 0 = S' ::= S).
#
# Um item e o par (indice_da_producao, posicao_do_ponto). Um conjunto de
# itens (um estado do automato LR) e um frozenset desses pares.


def fechamento(itens, gramatica):
    # Closure(I): enquanto houver um item [A ::= alfa . B beta] com B
    # nao-terminal, adiciona [B ::= . gama] para toda producao de B.
    fecho = set(itens)
    pilha = list(itens)
    while pilha:
        indice, ponto = pilha.pop()
        _, corpo = gramatica.producoes[indice]
        if ponto < len(corpo):
            simbolo = corpo[ponto]
            if simbolo in gramatica.nao_terminais:
                for j in gramatica.producoes_de(simbolo):
                    novo = (j, 0)
                    if novo not in fecho:
                        fecho.add(novo)
                        pilha.append(novo)
    return frozenset(fecho)


def ir_para(itens, simbolo, gramatica):
    # GOTO(I, X): avanca o ponto sobre X em todos os itens de I que tem o
    # ponto antes de X, e tira o fechamento do resultado.
    movidos = set()
    for indice, ponto in itens:
        _, corpo = gramatica.producoes[indice]
        if ponto < len(corpo) and corpo[ponto] == simbolo:
            movidos.add((indice, ponto + 1))
    if not movidos:
        return frozenset()
    return fechamento(movidos, gramatica)


def colecao_canonica(gramatica):
    # Constroi a colecao canonica C de conjuntos de itens LR(0) e a funcao
    # de transicao entre eles. Retorna (estados, transicoes) onde:
    #   estados     - lista de frozenset de itens (indice = numero do estado)
    #   transicoes  - dict (numero_estado, simbolo) -> numero_estado_destino
    estado_inicial = fechamento({(0, 0)}, gramatica)
    estados = [estado_inicial]
    indice_de = {estado_inicial: 0}
    transicoes = {}

    # ordem fixa dos simbolos -> numeracao de estados reproduzivel
    simbolos = sorted(gramatica.terminais) + sorted(gramatica.nao_terminais)

    fila = [estado_inicial]
    while fila:
        atual = fila.pop(0)
        i = indice_de[atual]
        for simbolo in simbolos:
            destino = ir_para(atual, simbolo, gramatica)
            if not destino:
                continue
            if destino not in indice_de:
                indice_de[destino] = len(estados)
                estados.append(destino)
                fila.append(destino)
            transicoes[(i, simbolo)] = indice_de[destino]

    return estados, transicoes
