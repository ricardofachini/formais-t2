# Tabela de analise sintatica SLR: as funcoes ACTION (acoes sobre
# terminais) e GOTO (sobre nao-terminais), construidas pelo algoritmo 4.38.
# Tambem cuida de salvar/carregar em JSON (para separar a interface de
# projeto da de execucao) e de imprimir First/Follow, a colecao canonica e
# a propria tabela.

import json

from slrgen.gramatica import FIM, SEPARADOR

# Tipos de acao guardados em ACTION:
DESLOCAR = "d"   # shift: empilha o estado destino
REDUZIR = "r"    # reduce: reduz pela producao de indice dado
ACEITAR = "acc"  # accept


class ConflitoSLR(Exception):
    # A gramatica nao e SLR: uma celula de ACTION recebeu duas acoes.
    pass


class TabelaSLR:
    def __init__(self, producoes, terminais, nao_terminais, inicial,
                 inicial_original, acoes, ir_para, num_estados,
                 estados_itens=None, first=None, follow=None,
                 palavras_reservadas=None, categoria_id="id"):
        self.producoes = producoes              # [(cabeca, [corpo...]), ...] (0 = aumentada)
        self.terminais = terminais              # lista ordenada (sem $)
        self.nao_terminais = nao_terminais      # lista ordenada (inclui o inicial aumentado)
        self.inicial = inicial                  # inicial aumentado (S')
        self.inicial_original = inicial_original
        self.acoes = acoes                      # (estado, terminal) -> (tipo, valor)
        self.ir_para = ir_para                  # (estado, nao_terminal) -> estado
        self.num_estados = num_estados
        self.estados_itens = estados_itens or []  # por estado: [(indice_prod, ponto), ...]
        self.first = first or {}
        self.follow = follow or {}
        self.palavras_reservadas = list(palavras_reservadas or [])
        self.categoria_id = categoria_id

    # ----- consulta (usada pelo analisador) -----------------------------

    def acao(self, estado, terminal):
        return self.acoes.get((estado, terminal))

    def goto(self, estado, nao_terminal):
        return self.ir_para.get((estado, nao_terminal))

    def formatar_producao(self, indice):
        cabeca, corpo = self.producoes[indice]
        corpo_txt = " ".join(corpo) if corpo else "&"
        return f"{cabeca} {SEPARADOR} {corpo_txt}"

    # ----- impressao (interface de projeto) -----------------------------

    def imprimir_producoes(self):
        print("Producoes (gramatica aumentada):")
        for i in range(len(self.producoes)):
            print(f"  ({i}) {self.formatar_producao(i)}")

    def imprimir_first_follow(self):
        if not self.first:
            return
        print("\nFirst e Follow:")
        for nt in self.nao_terminais:
            first = ", ".join(sorted(self.first.get(nt, [])))
            follow = ", ".join(sorted(self.follow.get(nt, [])))
            print(f"  {nt:<6} First = {{{first}}}   Follow = {{{follow}}}")

    def _item_para_texto(self, indice, ponto):
        cabeca, corpo = self.producoes[indice]
        corpo = list(corpo)
        marcado = corpo[:ponto] + ["."] + corpo[ponto:]
        return f"{cabeca} {SEPARADOR} {' '.join(marcado) if marcado != ['.'] else '.'}"

    def imprimir_colecao(self):
        if not self.estados_itens:
            return
        print("\nColecao canonica de itens LR(0):")
        for i, itens in enumerate(self.estados_itens):
            print(f"  I{i}:")
            for indice, ponto in itens:
                print(f"     {self._item_para_texto(indice, ponto)}")

    def imprimir_tabela(self):
        colunas_acao = self.terminais + [FIM]
        colunas_goto = [nt for nt in self.nao_terminais if nt != self.inicial]
        cabecalho = ["estado"] + colunas_acao + colunas_goto

        linhas = [cabecalho]
        for estado in range(self.num_estados):
            linha = [str(estado)]
            for t in colunas_acao:
                linha.append(self._acao_texto(self.acoes.get((estado, t))))
            for nt in colunas_goto:
                destino = self.ir_para.get((estado, nt))
                linha.append(str(destino) if destino is not None else "")
            linhas.append(linha)

        larguras = [max(len(l[i]) for l in linhas) for i in range(len(cabecalho))]
        sep = "-+-".join("-" * w for w in larguras)
        print("\nTabela SLR (ACTION | GOTO):")
        for k, linha in enumerate(linhas):
            print(" | ".join(c.ljust(w) for c, w in zip(linha, larguras)))
            if k == 0:
                print(sep)
        print("\n  s=shift, r=reduce, acc=accept; r<n> reduz pela producao n.")

    @staticmethod
    def _acao_texto(acao):
        if acao is None:
            return ""
        tipo, valor = acao if len(acao) == 2 else (acao[0], None)
        if tipo == DESLOCAR:
            return f"s{valor}"
        if tipo == REDUZIR:
            return f"r{valor}"
        if tipo == ACEITAR:
            return "acc"
        return "?"

    # ----- persistencia -------------------------------------------------

    def salvar(self, caminho):
        dados = {
            "producoes": [[cabeca, list(corpo)] for cabeca, corpo in self.producoes],
            "terminais": self.terminais,
            "nao_terminais": self.nao_terminais,
            "inicial": self.inicial,
            "inicial_original": self.inicial_original,
            "acoes": [[e, t, *acao] for (e, t), acao in self.acoes.items()],
            "ir_para": [[e, nt, destino] for (e, nt), destino in self.ir_para.items()],
            "num_estados": self.num_estados,
            "estados_itens": [[[i, p] for (i, p) in itens] for itens in self.estados_itens],
            "first": {nt: sorted(s) for nt, s in self.first.items()},
            "follow": {nt: sorted(s) for nt, s in self.follow.items()},
            "palavras_reservadas": self.palavras_reservadas,
            "categoria_id": self.categoria_id,
        }
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2)

    @classmethod
    def carregar(cls, caminho):
        with open(caminho, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        producoes = [(cabeca, tuple(corpo)) for cabeca, corpo in dados["producoes"]]
        acoes = {}
        for registro in dados["acoes"]:
            estado, terminal, tipo = registro[0], registro[1], registro[2]
            valor = registro[3] if len(registro) > 3 else None
            acoes[(estado, terminal)] = (tipo, valor) if valor is not None else (tipo,)
        ir_para = {(e, nt): destino for e, nt, destino in dados["ir_para"]}
        estados_itens = [[(i, p) for i, p in itens] for itens in dados.get("estados_itens", [])]

        return cls(
            producoes=producoes,
            terminais=dados["terminais"],
            nao_terminais=dados["nao_terminais"],
            inicial=dados["inicial"],
            inicial_original=dados["inicial_original"],
            acoes=acoes,
            ir_para=ir_para,
            num_estados=dados["num_estados"],
            estados_itens=estados_itens,
            first={nt: set(s) for nt, s in dados.get("first", {}).items()},
            follow={nt: set(s) for nt, s in dados.get("follow", {}).items()},
            palavras_reservadas=dados.get("palavras_reservadas", []),
            categoria_id=dados.get("categoria_id", "id"),
        )


def _definir_acao(acoes, estado, terminal, nova, conflitos):
    # Insere uma acao em ACTION[estado, terminal]; se ja houver outra acao
    # diferente, registra um conflito (a gramatica nao seria SLR).
    existente = acoes.get((estado, terminal))
    if existente is not None and existente != nova:
        conflitos.append((estado, terminal, existente, nova))
        return
    acoes[(estado, terminal)] = nova


def construir_tabela(gramatica, first, follow, estados, transicoes):
    # Algoritmo 4.38: a partir da colecao canonica monta ACTION e GOTO.
    #   [A ::= a . b B], b terminal, GOTO(Ii,b)=Ij  -> ACTION[i,b] = shift j
    #   [A ::= a .], A != S'                          -> ACTION[i,t] = reduce A::=a
    #                                                    para todo t em Follow(A)
    #   [S' ::= S .]                                  -> ACTION[i,$] = accept
    #   GOTO(Ii, A) = Ij (A nao-terminal)             -> GOTO[i,A] = j
    acoes = {}
    ir_para = {}
    conflitos = []

    for i, itens in enumerate(estados):
        for indice, ponto in itens:
            cabeca, corpo = gramatica.producoes[indice]
            if ponto < len(corpo):
                simbolo = corpo[ponto]
                if simbolo in gramatica.terminais:
                    destino = transicoes.get((i, simbolo))
                    if destino is not None:
                        _definir_acao(acoes, i, simbolo, (DESLOCAR, destino), conflitos)
            else:
                if indice == 0:                       # S' ::= S .
                    _definir_acao(acoes, i, FIM, (ACEITAR,), conflitos)
                else:
                    for terminal in follow[cabeca]:   # reduce em todo Follow(A)
                        _definir_acao(acoes, i, terminal, (REDUZIR, indice), conflitos)

        for nt in gramatica.nao_terminais:
            destino = transicoes.get((i, nt))
            if destino is not None:
                ir_para[(i, nt)] = destino

    tabela = TabelaSLR(
        producoes=list(gramatica.producoes),
        terminais=sorted(gramatica.terminais),
        nao_terminais=[gramatica.inicial] + sorted(gramatica.nao_terminais - {gramatica.inicial}),
        inicial=gramatica.inicial,
        inicial_original=None,  # preenchido pelo gerador
        acoes=acoes,
        ir_para=ir_para,
        num_estados=len(estados),
        estados_itens=[sorted(itens) for itens in estados],
        first=first,
        follow=follow,
    )
    return tabela, conflitos
