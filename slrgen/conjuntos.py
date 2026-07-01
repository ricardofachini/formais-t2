# Algoritmos First e Follow (secao 4.4.2 do livro do Aho), usados pela
# construcao da tabela SLR. Trabalham sobre a gramatica ja aumentada.
#
# Convencao: epsilon e o simbolo EPSILON ("&"); ele aparece dentro dos
# conjuntos First (nunca dentro de Follow).

from slrgen.gramatica import EPSILON, FIM


def first_de_sequencia(sequencia, first):
    # First de uma cadeia de simbolos X1 X2 ... Xk (figura 4.4.2):
    # acumula First(X1), e so segue para o proximo simbolo enquanto o atual
    # puder derivar epsilon. Sequencia vazia => {epsilon}.
    resultado = set()
    for simbolo in sequencia:
        fs = first.get(simbolo, {simbolo})
        resultado |= (fs - {EPSILON})
        if EPSILON not in fs:
            return resultado
    resultado.add(EPSILON)
    return resultado


def calcular_first(gramatica):
    # First de cada simbolo. Para terminal a, First(a) = {a}. Para
    # nao-terminais, itera ate o ponto fixo aplicando as regras do livro.
    first = {t: {t} for t in gramatica.terminais}
    for nt in gramatica.nao_terminais:
        first[nt] = set()

    mudou = True
    while mudou:
        mudou = False
        for cabeca, corpo in gramatica.producoes:
            antes = len(first[cabeca])
            first[cabeca] |= first_de_sequencia(corpo, first)
            if len(first[cabeca]) != antes:
                mudou = True
    return first


def calcular_follow(gramatica, first):
    # Follow de cada nao-terminal. Follow(inicial) contem $; para cada
    # producao A ::= alfa B beta, First(beta)\{epsilon} entra em Follow(B),
    # e se beta deriva epsilon entao Follow(A) tambem entra. Itera ate o
    # ponto fixo.
    follow = {nt: set() for nt in gramatica.nao_terminais}
    follow[gramatica.inicial].add(FIM)

    mudou = True
    while mudou:
        mudou = False
        for cabeca, corpo in gramatica.producoes:
            for i, B in enumerate(corpo):
                if B not in gramatica.nao_terminais:
                    continue
                beta = corpo[i + 1:]
                first_beta = first_de_sequencia(beta, first)
                antes = len(follow[B])
                follow[B] |= (first_beta - {EPSILON})
                if EPSILON in first_beta:
                    follow[B] |= follow[cabeca]
                if len(follow[B]) != antes:
                    mudou = True
    return follow
