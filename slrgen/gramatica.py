# Leitura e representacao de uma Gramatica Livre de Contexto (GLC), no
# formato do enunciado:
#   <Nao terminal> ::= <Corpo da producao>
# e uma producao por linha. Alternativas podem ser separadas por '|' na
# mesma linha. Um simbolo escrito entre <> e sempre tratado como
# nao-terminal; um simbolo "nu" e nao-terminal se aparecer como cabeca de
# alguma producao, caso contrario e terminal.

EPSILON = "&"          # producao vazia (epsilon): A ::= &
FIM = "$"              # marcador de fim de entrada usado por First/Follow/parser
SEPARADOR = "::="      # separa cabeca e corpo de uma producao

_EPSILONS = {EPSILON, "ε", "eps", "epsilon", "vazio"}


class ErroGramatica(Exception):
    pass


class Gramatica:
    def __init__(self, producoes, inicial, nao_terminais, terminais):
        # producoes: lista de (cabeca, corpo) onde corpo e uma tupla de
        #   simbolos; tupla vazia () representa a producao epsilon.
        self.producoes = producoes
        self.inicial = inicial
        self.nao_terminais = set(nao_terminais)
        self.terminais = set(terminais)

    def aumentada(self):
        # Gramatica aumentada do algoritmo SLR: acrescenta S' ::= S como
        # producao de indice 0, deixando as originais nos indices 1..n.
        novo_inicial = self.inicial + "'"
        while novo_inicial in self.nao_terminais:
            novo_inicial += "'"
        producoes = [(novo_inicial, (self.inicial,))] + list(self.producoes)
        nao_terminais = self.nao_terminais | {novo_inicial}
        return Gramatica(producoes, novo_inicial, nao_terminais, self.terminais)

    def producoes_de(self, cabeca):
        # indices das producoes cuja cabeca e `cabeca`
        return [i for i, (c, _) in enumerate(self.producoes) if c == cabeca]

    def formatar_producao(self, indice):
        cabeca, corpo = self.producoes[indice]
        corpo_txt = " ".join(corpo) if corpo else EPSILON
        return f"{cabeca} {SEPARADOR} {corpo_txt}"


def _limpar_cabeca(texto):
    texto = texto.strip()
    if texto.startswith("<") and texto.endswith(">"):
        texto = texto[1:-1].strip()
    return texto


def _tokenizar_corpo(corpo, numero):
    # Quebra um corpo (uma alternativa) em simbolos. Respeita <...> como um
    # unico simbolo (nao-terminal, podendo conter espacos). Retorna a lista
    # de (simbolo, eh_nao_terminal_explicito).
    simbolos = []
    i, n = 0, len(corpo)
    while i < n:
        c = corpo[i]
        if c.isspace():
            i += 1
            continue
        if c == "<":
            j = corpo.find(">", i)
            if j == -1:
                raise ErroGramatica(f"linha {numero}: '<' sem '>' correspondente")
            simbolos.append((corpo[i + 1:j].strip(), True))
            i = j + 1
        else:
            j = i
            while j < n and not corpo[j].isspace() and corpo[j] != "<":
                j += 1
            simbolos.append((corpo[i:j], False))
            i = j
    return simbolos


def ler_gramatica(caminho):
    # Primeira passada: separa cabeca/corpo de cada linha e descobre o
    # conjunto de nao-terminais (todo simbolo que e cabeca de producao).
    linhas = []
    with open(caminho, encoding="utf-8") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            if SEPARADOR not in linha:
                raise ErroGramatica(
                    f"linha {numero}: esperado o formato 'NaoTerminal {SEPARADOR} corpo'"
                )
            esq, dir = linha.split(SEPARADOR, 1)
            cabeca = _limpar_cabeca(esq)
            if not cabeca:
                raise ErroGramatica(f"linha {numero}: cabeca da producao vazia")
            linhas.append((numero, cabeca, dir))

    if not linhas:
        raise ErroGramatica("a gramatica nao contem nenhuma producao")

    cabecas = {cabeca for _, cabeca, _ in linhas}
    inicial = linhas[0][1]

    # Segunda passada: monta as producoes resolvendo terminais x nao-terminais.
    producoes = []
    nao_terminais = set(cabecas)
    terminais = set()

    for numero, cabeca, corpo in linhas:
        for alternativa in corpo.split("|"):
            simbolos = _tokenizar_corpo(alternativa, numero)

            # corpo vazio, ou um unico simbolo de epsilon, viram producao vazia
            so_epsilon = len(simbolos) == 1 and simbolos[0][0] in _EPSILONS
            if not simbolos or so_epsilon:
                producoes.append((cabeca, ()))
                continue

            corpo_final = []
            for simbolo, explicito_nt in simbolos:
                if not simbolo:
                    raise ErroGramatica(f"linha {numero}: simbolo vazio no corpo")
                if explicito_nt or simbolo in cabecas:
                    nao_terminais.add(simbolo)
                    if simbolo not in cabecas:
                        raise ErroGramatica(
                            f"linha {numero}: nao-terminal '{simbolo}' usado mas sem producao"
                        )
                elif simbolo in _EPSILONS:
                    continue  # epsilon no meio de um corpo: ignora (nao adiciona simbolo)
                else:
                    terminais.add(simbolo)
                corpo_final.append(simbolo)
            producoes.append((cabeca, tuple(corpo_final)))

    return Gramatica(producoes, inicial, nao_terminais, terminais)
