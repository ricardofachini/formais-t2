# Tabela de simbolos da interface de execucao, atualizada conforme o
# enunciado do trabalho 2:
#
#   - parte ja carregada com a lista de palavras reservadas (categoria PR);
#   - ao processar um lexema vindo do analisador lexico (trabalho 1):
#       * se ja estiver na tabela, devolve o token la indicado
#         (ex.: palavra reservada -> <for,PR>);
#       * caso contrario, inclui o lexema e devolve <id, n>, onde n e a
#         linha da tabela de simbolos em que o id foi armazenado.
#
# O simbolo terminal entregue ao parser SLR e:
#   - a propria palavra reservada (ela e um terminal da gramatica),
#   - "id" para identificadores,
#   - a categoria lexica para os demais tokens (numeros, operadores, ...).

CATEGORIA_RESERVADA = "PR"


class TabelaSimbolos:
    def __init__(self, palavras_reservadas, categoria_id="id"):
        self.categoria_id = categoria_id
        self.linhas = []        # lista de (lexema, categoria)
        self.indice = {}        # lexema -> numero da linha (1-based)
        for palavra in palavras_reservadas:
            self._inserir(palavra, CATEGORIA_RESERVADA)

    def _inserir(self, lexema, categoria):
        self.linhas.append((lexema, categoria))
        linha = len(self.linhas)
        self.indice[lexema] = linha
        return linha

    def processar(self, lexema, categoria_lexica):
        # Retorna (terminal, token) onde terminal e o simbolo entregue ao
        # parser e token e a representacao "<a,b>" para exibir/registrar.
        if lexema in self.indice:
            linha = self.indice[lexema]
            categoria = self.linhas[linha - 1][1]
            if categoria == CATEGORIA_RESERVADA:
                return lexema, f"<{lexema},{CATEGORIA_RESERVADA}>"
            return self.categoria_id, f"<{self.categoria_id},{linha}>"

        if categoria_lexica == self.categoria_id:
            linha = self._inserir(lexema, self.categoria_id)
            return self.categoria_id, f"<{self.categoria_id},{linha}>"

        # numeros, operadores, pontuacao: o terminal e a propria categoria
        return categoria_lexica, f"<{lexema},{categoria_lexica}>"

    def imprimir(self):
        print("Tabela de simbolos:")
        largura = max((len(lex) for lex, _ in self.linhas), default=6)
        print(f"  {'linha':>5}  {'lexema'.ljust(largura)}  categoria")
        for numero, (lexema, categoria) in enumerate(self.linhas, start=1):
            print(f"  {numero:>5}  {lexema.ljust(largura)}  {categoria}")
