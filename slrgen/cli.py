import argparse
import sys

from slrgen.analisador import analisar, ler_tokens
from slrgen.gerador import descrever_conflitos, gerar_tabela
from slrgen.gramatica import ErroGramatica, ler_gramatica
from slrgen.tabela import TabelaSLR
from slrgen.tabela_simbolos import TabelaSimbolos


def ler_palavras_reservadas(caminho):
    # Arquivo com as palavras reservadas separadas por espaco/quebra de linha.
    if not caminho:
        return []
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read().split()


# ----- interface de projeto: gerar a tabela SLR ------------------------

def cmd_gerar(args):
    try:
        gramatica = ler_gramatica(args.gramatica)
        reservadas = ler_palavras_reservadas(args.reservadas)
    except (ErroGramatica, FileNotFoundError) as erro:
        print(f"erro ao ler a entrada: {erro}", file=sys.stderr)
        return 1

    tabela, conflitos = gerar_tabela(gramatica, reservadas)

    nao_terminais_ok = set(tabela.nao_terminais)
    for palavra in reservadas:
        if palavra not in tabela.terminais:
            print(
                f"aviso: a palavra reservada '{palavra}' nao e terminal da gramatica",
                file=sys.stderr,
            )

    if conflitos:
        print("a gramatica NAO e SLR: conflitos na tabela de analise:", file=sys.stderr)
        print(descrever_conflitos(tabela, conflitos), file=sys.stderr)
        return 1

    tabela.salvar(args.saida)
    print(f"tabela SLR salva em '{args.saida}' "
          f"({tabela.num_estados} estados, {len(tabela.producoes)} producoes)")
    if args.mostrar:
        print()
        _mostrar_tudo(tabela)
    return 0


# ----- interface de execucao: rodar o parser sobre os tokens -----------

def cmd_executar(args):
    try:
        tabela = TabelaSLR.carregar(args.tabela)
        tokens = ler_tokens(args.tokens)
    except (FileNotFoundError, ValueError) as erro:
        print(f"erro ao executar: {erro}", file=sys.stderr)
        return 1

    simbolos = TabelaSimbolos(tabela.palavras_reservadas, tabela.categoria_id)

    terminais = []
    reprs = []
    for lexema, categoria in tokens:
        if categoria == "erro!":
            print(f"erro: o token '<{lexema},erro!>' veio com erro lexico do trabalho 1",
                  file=sys.stderr)
            return 1
        terminal, repr_token = simbolos.processar(lexema, categoria)
        terminais.append(terminal)
        reprs.append(repr_token)

    print("Tokens reconhecidos (apos a tabela de simbolos):")
    print("  " + " ".join(reprs))
    print("  cadeia de terminais: " + " ".join(terminais) + " $\n")

    resultado = analisar(tabela, terminais)

    if not args.sem_tracado:
        _mostrar_tracado(resultado.passos)

    with open(args.saida, "w", encoding="utf-8") as arquivo:
        for repr_token in reprs:
            arquivo.write(repr_token + "\n")

    print()
    simbolos.imprimir()

    print()
    if resultado.aceito:
        print("RESULTADO: cadeia ACEITA pela gramatica.")
        print("Producoes reduzidas (derivacao mais a direita, em ordem reversa):")
        for indice in resultado.derivacao:
            print(f"  ({indice}) {tabela.formatar_producao(indice)}")
        print(f"\ntokens mapeados salvos em '{args.saida}'")
        return 0

    print("RESULTADO: cadeia REJEITADA.")
    print(f"  {resultado.erro}")
    return 1


# ----- visualizar uma tabela ja gerada ---------------------------------

def cmd_mostrar(args):
    try:
        tabela = TabelaSLR.carregar(args.tabela)
    except FileNotFoundError as erro:
        print(f"erro ao mostrar: {erro}", file=sys.stderr)
        return 1
    _mostrar_tudo(tabela)
    return 0


def _mostrar_tudo(tabela):
    tabela.imprimir_producoes()
    tabela.imprimir_first_follow()
    tabela.imprimir_colecao()
    tabela.imprimir_tabela()
    if tabela.palavras_reservadas:
        print("\nPalavras reservadas:", ", ".join(tabela.palavras_reservadas))


def _mostrar_tracado(passos):
    cabecalho = ("Pilha", "Entrada", "Acao")
    linhas = [cabecalho] + passos
    larguras = [max(len(linha[i]) for linha in linhas) for i in range(3)]
    print("Tracado da analise LR:")
    for k, (pilha, entrada, acao) in enumerate(linhas):
        print(f"  {pilha.ljust(larguras[0])} | {entrada.ljust(larguras[1])} | {acao}")
        if k == 0:
            print("  " + "-+-".join("-" * w for w in larguras))


def construir_parser():
    parser = argparse.ArgumentParser(
        prog="slrgen",
        description="Gerador de analisadores sintaticos SLR",
    )
    subcomandos = parser.add_subparsers(dest="comando", required=True)

    gerar = subcomandos.add_parser(
        "gerar", help="projeta a tabela SLR a partir de uma GLC (interface de projeto)")
    gerar.add_argument("gramatica", help="arquivo com a gramatica livre de contexto")
    gerar.add_argument("-r", "--reservadas", help="arquivo com a lista de palavras reservadas")
    gerar.add_argument("-o", "--saida", default="tabela_slr.json", help="arquivo de saida da tabela")
    gerar.add_argument("--mostrar", action="store_true",
                       help="exibe First/Follow, colecao canonica e tabela apos gerar")
    gerar.set_defaults(func=cmd_gerar)

    executar = subcomandos.add_parser(
        "executar", help="roda o parser SLR sobre a lista de tokens (interface de execucao)")
    executar.add_argument("tabela", help="tabela gerada pelo comando 'gerar'")
    executar.add_argument("tokens", help="lista de tokens (saida do analisador lexico do trabalho 1)")
    executar.add_argument("-o", "--saida", default="tokens_mapeados.txt",
                          help="arquivo de saida com os tokens apos a tabela de simbolos")
    executar.add_argument("--sem-tracado", action="store_true",
                          help="nao exibe o tracado passo a passo da analise")
    executar.set_defaults(func=cmd_executar)

    mostrar = subcomandos.add_parser("mostrar", help="exibe uma tabela SLR ja gerada")
    mostrar.add_argument("tabela", help="tabela gerada pelo comando 'gerar'")
    mostrar.set_defaults(func=cmd_mostrar)

    return parser


def main(argv=None):
    parser = construir_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
