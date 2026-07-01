# Trabalho 2 - Gerador de Analisadores Sintáticos SLR

Arcabouço (framework) para gerar analisadores sintáticos do tipo **SLR**, da
disciplina de Linguagens Formais e Compiladores. Segue o livro do Aho,
seção 4.6 (*Introduction to LR Parsing: Simple LR*), e reusa a ideia do
trabalho 1: separação entre **interface de projeto** e **interface de
execução**, que só se comunicam por um arquivo (`tabela_slr.json`).

## Estrutura

```
main.py                 ponto de entrada da CLI
slrgen/
  gramatica.py          leitura da GLC (<NT> ::= corpo) e gramática aumentada
  conjuntos.py          algoritmos First e Follow            (a)
  itens.py              itens LR(0), Closure e coleção canônica (b, c)
  tabela.py             construção da tabela SLR + salvar/carregar/imprimir (e)
  analisador.py         analisador LR dirigido pela tabela    (d)
  tabela_simbolos.py    tabela de símbolos com palavras reservadas
  gerador.py            pipeline da interface de projeto
  cli.py                linha de comando (gerar / executar / mostrar)
exemplos/               gramáticas, palavras reservadas e listas de tokens
```

## Os algoritmos do enunciado

| # | Algoritmo (Aho)                       | Onde está                               |
|---|---------------------------------------|-----------------------------------------|
| a | First e Follow (4.4.2)                | `conjuntos.py` (`calcular_first`, `calcular_follow`) |
| b | Closure (figura 4.32)                 | `itens.py` (`fechamento`)               |
| c | Coleção canônica (figura 4.33)        | `itens.py` (`colecao_canonica`, `ir_para`) |
| d | LR Parsing (algoritmo 4.44/fig. 4.36) | `analisador.py` (`analisar`)            |
| e | Tabela SLR (algoritmo 4.38)           | `tabela.py` (`construir_tabela`)        |

O `gerador.py` chama (a) → (c) → (e) na ordem certa, sempre sobre a
**gramática aumentada** (acrescenta `S' ::= S` como produção 0, exigência do
método LR).

## Como rodar

### Interface de projeto — gerar a tabela SLR

A partir de uma Gramática Livre de Contexto (e, opcionalmente, da lista de
palavras reservadas):

```
python main.py gerar exemplos/expressao.glc -o tabela_slr.json --mostrar
python main.py gerar exemplos/comandos.glc -r exemplos/comandos.pr --mostrar
```

`--mostrar` exibe as produções, First/Follow, a coleção canônica de itens
LR(0) e a tabela ACTION/GOTO. Se a gramática **não for SLR**, o comando
aponta os conflitos (shift/reduce ou reduce/reduce) e termina com erro.

### Interface de execução — analisar uma lista de tokens

A entrada é a lista de tokens produzida pelo **analisador léxico do
trabalho 1** (uma linha `<lexema,categoria>` por token):

```
python main.py executar tabela_slr.json exemplos/comandos_ok.tokens
python main.py executar tabela_slr.json exemplos/comandos_erro.tokens
```

A execução mostra os tokens já passados pela tabela de símbolos, o traçado
passo a passo da pilha LR (use `--sem-tracado` para omitir), a tabela de
símbolos final e o resultado (cadeia **aceita** ou **rejeitada**, com a
derivação à direita reversa quando aceita).

### Visualizar uma tabela já gerada

```
python main.py mostrar tabela_slr.json
```

## Formato dos arquivos

### Gramática (`.glc`)

Uma produção por linha, no formato do enunciado:

```
<Não terminal> ::= <Corpo da produção>
```

- Um símbolo é **não-terminal** se aparece como cabeça de alguma produção
  (ou se vier escrito entre `< >`); os demais são **terminais**.
- Alternativas na mesma linha são separadas por `|`.
- Produção vazia (epsilon): use `&` (ou deixe o corpo vazio).
- Linhas começando com `#` são comentários.
- O símbolo inicial é a cabeça da primeira produção.

Exemplo (`exemplos/expressao.glc`):

```
E ::= E + T | T
T ::= T * F | F
F ::= ( E ) | id
```

### Palavras reservadas (`.pr`)

Lista separada por espaços/quebras de linha. São carregadas na tabela de
símbolos como categoria `PR`. Cada palavra reservada deve ser também um
terminal da gramática.

### Lista de tokens (`.tokens`)

Saída do analisador léxico do trabalho 1, uma linha `<lexema,categoria>` por
token. A correspondência entre token e terminal da gramática segue o
enunciado (tabela de símbolos):

- se o lexema **já está** na tabela de símbolos (palavra reservada), devolve
  o token de lá, p.ex. `<for,PR>`, e o terminal usado pelo parser é a própria
  palavra (`for`);
- caso contrário, o lexema é **incluído** e devolvido como `<id, n>`, onde
  `n` é a linha da tabela de símbolos; o terminal usado é `id`;
- números, operadores e pontuação usam a própria categoria léxica como
  terminal (por isso, nos exemplos, `+` vem como `<+,+>`, etc.).

> As categorias emitidas pelo léxico devem casar com os terminais da
> gramática. Os arquivos `.tokens` dos exemplos já estão nesse formato.

## Exemplos incluídos

Cada gramática vem com sentenças que **compilam** e sentenças com **erro**,
prontas para a apresentação. As tabelas geradas com `--mostrar` exibem
First/Follow, a coleção canônica e a tabela ACTION/GOTO.

| Gramática | Conceito demonstrado | Sentenças |
|-----------|----------------------|-----------|
| `expressao.glc` | precedência/associatividade (exemplo clássico do Aho) | `expressao_ok.tokens` (`x + y * z`) / `expressao_erro.tokens` (`x + + y`) |
| `comandos.glc` + `comandos.pr` | bloco `begin … end`, palavras reservadas | `comandos_ok.tokens` / `comandos_erro.tokens` (falta `end`) |
| `lista.glc` | recursão e **aninhamento** (listas em colchetes) | `lista_ok.tokens` (`[ x ; 10 ; [ y ; z ] ]`) / `lista_erro.tokens` |
| `chamada.glc` | **produção vazia** (`A ::= &`): lista de argumentos opcional | `chamada_vazia.tokens` (`f ( )`), `chamada_ok.tokens` (`soma ( a ; b ; c )`) / `chamada_erro.tokens` |
| `cond.glc` + `cond.pr` | mini-linguagem com `if/then/end` e `while/do/end`, várias reservadas | `cond_ok.tokens` / `cond_erro.tokens` (falta `end`) |
| `dangling_else.glc` | gramática **não-SLR**: o gerador acusa o conflito shift/reduce no `else` | — (não gera tabela) |

Exemplos de comandos para a apresentação:

```
# gramática SLR clássica, com a tabela completa
python main.py gerar exemplos/expressao.glc --mostrar

# produção vazia: a chamada "f ( )" reduz por A ::= &
python main.py gerar exemplos/chamada.glc -o chamada.json
python main.py executar chamada.json exemplos/chamada_vazia.tokens

# palavras reservadas viram <palavra,PR> e ids viram <id,n>
python main.py gerar exemplos/cond.glc -r exemplos/cond.pr -o cond.json
python main.py executar cond.json exemplos/cond_ok.tokens

# gramática não-SLR: o gerador detecta e explica o conflito
python main.py gerar exemplos/dangling_else.glc
```

## Ligação com o trabalho 1

O trabalho 1 (gerador de analisadores léxicos) produz, ao executar, um
arquivo de tokens no formato `<lexema,padrão>`. Esse mesmo arquivo é a
entrada da interface de execução deste trabalho. Os identificadores e
palavras reservadas saem do léxico com a categoria `id`; é a tabela de
símbolos daqui que os separa em `<id,n>` e `<palavra,PR>`, como pede o
enunciado.
