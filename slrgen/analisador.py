# Interface de execucao: o algoritmo de analise LR (algoritmo 4.44 /
# figura 4.36) dirigido pela tabela SLR.
#
# A entrada e a lista de tokens produzida pelo analisador lexico do
# trabalho 1, no formato "<lexema,categoria>" (uma por linha). Cada token e
# convertido em um simbolo terminal da gramatica pela tabela de simbolos
# (palavras reservadas -> a propria palavra; identificadores -> "id"; demais
# -> a categoria lexica). O parser entao consome essa sequencia de
# terminais, acrescida do marcador de fim "$".

from slrgen.gramatica import FIM
from slrgen.tabela import ACEITAR, DESLOCAR, REDUZIR


class ResultadoParse:
    def __init__(self, aceito, derivacao, passos, erro=None,
                 simbolo_erro=None, posicao_erro=None):
        self.aceito = aceito
        self.derivacao = derivacao    # indices das producoes reduzidas (ordem da reducao)
        self.passos = passos          # tracado da pilha/entrada/acao, passo a passo
        self.erro = erro
        self.simbolo_erro = simbolo_erro
        self.posicao_erro = posicao_erro


def _render_pilha(estados, simbolos):
    # Intercala estados e simbolos: "0 id 5 + 6 T 9".
    partes = [str(estados[0])]
    for simbolo, estado in zip(simbolos, estados[1:]):
        partes.append(simbolo)
        partes.append(str(estado))
    return " ".join(partes)


def analisar(tabela, terminais):
    # terminais: lista de simbolos terminais da gramatica (sem o $).
    entrada = list(terminais) + [FIM]
    pilha_estados = [0]
    pilha_simbolos = []
    derivacao = []
    passos = []
    pos = 0

    while True:
        estado = pilha_estados[-1]
        simbolo = entrada[pos]
        acao = tabela.acao(estado, simbolo)
        pilha_txt = _render_pilha(pilha_estados, pilha_simbolos)
        entrada_txt = " ".join(entrada[pos:])

        if acao is None:
            esperados = sorted(
                t for (e, t) in tabela.acoes if e == estado
            )
            erro = (
                f"erro sintatico: simbolo inesperado '{simbolo}' "
                f"(posicao {pos + 1}); esperava um de: {{{', '.join(esperados)}}}"
            )
            passos.append((pilha_txt, entrada_txt, "ERRO"))
            return ResultadoParse(False, derivacao, passos, erro, simbolo, pos)

        tipo = acao[0]
        if tipo == DESLOCAR:
            destino = acao[1]
            passos.append((pilha_txt, entrada_txt, f"deslocar (shift) -> estado {destino}"))
            pilha_simbolos.append(simbolo)
            pilha_estados.append(destino)
            pos += 1

        elif tipo == REDUZIR:
            indice = acao[1]
            cabeca, corpo = tabela.producoes[indice]
            passos.append(
                (pilha_txt, entrada_txt,
                 f"reduzir (reduce) por ({indice}) {tabela.formatar_producao(indice)}")
            )
            for _ in range(len(corpo)):
                pilha_estados.pop()
                pilha_simbolos.pop()
            topo = pilha_estados[-1]
            destino = tabela.goto(topo, cabeca)
            pilha_simbolos.append(cabeca)
            pilha_estados.append(destino)
            derivacao.append(indice)

        elif tipo == ACEITAR:
            passos.append((pilha_txt, entrada_txt, "aceitar (accept)"))
            return ResultadoParse(True, derivacao, passos)


def ler_tokens(caminho):
    # Le a lista de tokens "<lexema,categoria>" (saida do trabalho 1).
    # Devolve uma lista de (lexema, categoria). O ultimo separador ',' e o
    # que divide lexema e categoria, para suportar lexemas como ','.
    tokens = []
    with open(caminho, encoding="utf-8") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            conteudo = linha
            if conteudo.startswith("<") and conteudo.endswith(">"):
                conteudo = conteudo[1:-1]
            if "," not in conteudo:
                raise ValueError(f"linha {numero}: token fora do formato <lexema,categoria>")
            lexema, categoria = conteudo.rsplit(",", 1)
            tokens.append((lexema.strip(), categoria.strip()))
    return tokens
