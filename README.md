# compilador-tinylisp — Compilador Mini-Lisp → MEPA

Trabalho de **Compiladores (UTP — Prof. Diógenes Cogo Furlan)**, Estudo Dirigido 1 e 2 / 2026
(enunciado em `CO-Estudo Dirigido 1 e 2-2026 (1).pdf`).

O compilador lê um programa Mini-Lisp (`.lsp`) e o traduz para **MEPA** (P-Code da Máquina de
Execução para Pascal, de Kowaltowski), passando pelos 4 módulos pedidos:

| Etapa | Módulo | Arquivo gerado |
|---|---|---|
| 1. Analisador Léxico (verificação textual) | `analisador_lexico.py` | `<nome>.1-lexico.txt` — lista de tokens/lexemas |
| 2. Analisador Sintático (regras gramaticais) | `analisador_sintatico.py` | `<nome>.2-sintatico.txt` — árvore sintática (AST) |
| 3. Analisador Semântico (Tabela de Símbolos) | `analisador_semantico.py` | `<nome>.3-semantico.txt` — tabela de símbolos |
| 4. Gerador de código intermediário | `gerador_mepa.py` | `<nome>.mep` — código MEPA |
| 5. Execução (opcional, `--executar`) | `interpretador_mepa.py` | `<nome>.5-execucao.txt` — saída do programa |
| Erro em qualquer etapa | — | `<nome>.erro.txt` — mensagem de erro |

Com `--dosbox` também é gerado `dosbox/<NOME>.MEP` com o cabeçalho/rodapé fixo do kit DosBox
do professor (MASM + `MACROS.ASM`), pronto para `comp <NOME>`.

Os formatos de todos os arquivos ficam em `saidas.py` (uma função por etapa), para facilitar
ajustes caso o professor peça outro layout.

## Requisitos

Python 3.9 ou superior. Não há dependências externas.

## Como executar

```bash
# compila, mostra as etapas no terminal e grava os arquivos em saida/<nome>/
python main.py exemplos/positivos/p06-funcoes-let.lsp

# compila e executa a MEPA gerada no interpretador
python main.py exemplos/positivos/p06-funcoes-let.lsp --executar

# execução passo a passo (pilha a cada instrução) gravada em <nome>.5-execucao.txt
python main.py exemplos/positivos/p05-repeticao.lsp --trace

# gera também o .MEP para o kit DosBox (MASM)
python main.py exemplos/positivos/p05-repeticao.lsp --dosbox

# outras opções: -o PASTA (pasta de saída) e --silencioso (não imprime as etapas)
python main.py meu_programa.lsp -o saidas_teste --executar

# compila e executa todos os exemplos (positivos e negativos) de uma vez
python rodar_exemplos.py

# executar um .mep já gerado
python interpretador_mepa.py saida/p05-repeticao/p05-repeticao.mep
```

### Testes automáticos

```bash
python -m unittest discover -s testes -v
```

São 15 testes que cobrem as 4 etapas, os exemplos do enunciado, os exemplos negativos e
os arquivos gerados por etapa.

## Exemplos

A pasta `saida/` já vem com os arquivos de todas as etapas gerados por `python rodar_exemplos.py`
(úteis para as capturas de tela / caderno de respostas).

`exemplos/positivos/` (todos compilam e executam):

| Arquivo | Conteúdo | Saída |
|---|---|---|
| `p01-print.lsp` | Exemplo 1 do enunciado (print básico) | `10` |
| `p02-operacoes.lsp` | Exemplo 2 (operações básicas) | `25`, `90` |
| `p03-variaveis.lsp` | Exemplo 3 (variáveis) | `30` |
| `p04-condicional.lsp` | Exemplo 4 (if) | `1` |
| `p05-repeticao.lsp` | Exemplo 5 (while) | `1` a `10` |
| `p06-funcoes-let.lsp` | defun, recursão (fatorial), let, escopo | `49 120 25 100 1` |
| `p07-completo.lsp` | MDC, primos < 20, soma 1..100, ponto flutuante | `6`, primos, `5050`, `19.625`, `-10` |

`exemplos/negativos/` (cada um gera uma mensagem de erro):

| Arquivo | Mensagem |
|---|---|
| `n01-lexico-caractere.lsp` | `Erro Léxico: Caractere inválido '@' na linha 3.` |
| `n02-lexico-numero.lsp` | `Erro Léxico: Número malformado '12abc' na linha 2.` |
| `n03-sintatico-parentese.lsp` | `Erro Sintático na linha 1: Fim de arquivo inesperado. Esperava-se ')'.` |
| `n04-sintatico-if.lsp` | `Erro Sintático: Estrutura 'if' malformada. Omitido argumento de 'else'.` |
| `n05-semantico-variavel.lsp` | `Erro Semântico na linha 1: Variável 'a' não foi inicializada.` |
| `n06-semantico-parametros.lsp` | `Erro Semântico na linha 2: Função 'soma' espera 2 parâmetro(s), mas recebeu 1.` |
| `n07-semantico-funcao.lsp` | `Erro Semântico na linha 3: Função 'dobro' não foi declarada.` |
| `n08-semantico-modulo.lsp` | `Erro Semântico na linha 1: Operador '%' só trabalha com operandos inteiros.` |

### Amostra das saídas (`p03-variaveis.lsp`)

`p03-variaveis.1-lexico.txt`
```
   #  Linha  Token       Lexema
----  -----  ----------- ------------
   1      2  AP          (
   2      2  PR_BEGIN    begin
   3      3  AP          (
   4      3  PR_SET      set
   5      3  ID          a
   6      3  NUM_INT     10
 ...
```

`p03-variaveis.2-sintatico.txt`
```
- PROGRAMA (linha 2)
  - BEGIN (linha 2)
    - SET : a (linha 3)
      - NUMERO : 10 (linha 3)
    - SET : b (linha 4)
      - NUMERO : 20 (linha 4)
    - PRINT (linha 5)
      - OPERACAO : + (linha 5)
        - ID : a (linha 5)
        - ID : b (linha 5)
```

`p03-variaveis.3-semantico.txt`
```
#  Nome  Categoria  Tipo  Escopo  Nível  Endereço  NumPar  Linha
-  ----  ---------  ----  ------  -----  --------  ------  -----
1  a     variavel   int   global  0      0,0       -       3
2  b     variavel   int   global  0      0,1       -       4
```

`p03-variaveis.mep`
```
INPP
AMEM 2
CRCT 10
ARMZ 0,0
CRCT 20
ARMZ 0,1
CRVL 0,0
CRVL 0,1
SOMA
IMPR
IMPE
DMEM 2
PARA
```

## Gramática (BNF do enunciado)

```
<program>      ::= <expr_list>
<expr_list>    ::= <expr> <expr_list> | ε
<expr>         ::= <atom> | <generic_list> | <defun_expr> | <let_expr>
<atom>         ::= <number> | <symbol>
<number>       ::= <integer> | <float>
<symbol>       ::= <operator> | <keyword> | <id>
<generic_list> ::= "(" <expr_list> ")"
<defun_expr>   ::= "(" "defun" <id> "(" <param_list> ")" <expr_list> ")"
<param_list>   ::= <id> <param_list> | ε
<let_expr>     ::= "(" "let" "(" <binding_list> ")" <expr_list> ")"
<binding_list> ::= <binding> <binding_list> | ε
<binding>      ::= "(" <id> <expr> ")"
```

O analisador sintático é descendente recursivo LL(1) (um método por não-terminal). As formas
especiais `if`, `while`, `set`, `print` e `begin` são reconhecidas pelo token após o `(`:
`(if c então senão)`, `(while c corpo...)`, `(set id expr)`, `(print expr)`, `(begin expr...)`.

### Tokens (expressões regulares)

| Token | ER | Exemplo |
|---|---|---|
| `AP` / `FP` | `\(` / `\)` | `(` `)` |
| `NUM_INT` | `[0-9]+` | `10` |
| `NUM_FLOAT` | `[0-9]+\.[0-9]+` | `3.14` |
| `ID` | `[a-zA-Z_][a-zA-Z0-9_]*` | `contador` |
| `PR_IF`, `PR_WHILE`, `PR_BEGIN`, `PR_SET`, `PR_PRINT`, `PR_DEFUN`, `PR_LET` | palavras reservadas (ID consultado na tabela) | `while` |
| `OP_SOMA` `OP_SUB` `OP_MULT` `OP_DIV` `OP_MOD` | `\+` `-` `\*` `/` `%` | `+` |
| `OP_MA` `OP_ME` `OP_MAI` `OP_MEI` `OP_II` `OP_DIFF` | `>` `<` `>=` `<=` `==` `!=` | `>=` |
| espaços e comentários `; ...` | `\s+`, `;[^\n]*` | descartados |

## Análise semântica (Tabela de Símbolos)

Cada identificador entra na TS com nome, categoria (`variavel`, `parametro`, `funcao`), tipo
(`int`/`float`), escopo, nível léxico, endereço MEPA (k,n), nº de parâmetros e linha.
Operações: `TS_insere`, `TS_consulta`, `TS_tipo`, `TS_remove` (como na Apostila 03).

* `(set x e)` cria `x` na primeira atribuição (global no programa, local dentro de função);
* `let` cria variáveis que deixam de existir no fim do `let` (podem esconder outra de mesmo nome);
* parâmetros ficam em `1,-(n+3) … 1,-4` e o valor de retorno em `1,-(n+4)`.

Erros verificados: variável não inicializada, função não declarada / redeclarada, número de
parâmetros incorreto, parâmetro ou variável do `let` repetidos, função usada como variável
(e vice-versa), `%` com ponto flutuante, operador relacional sem exatamente 2 operandos,
`defun` fora do nível global e listas que não podem ser avaliadas, ex. `(1 2 3)`.

## Tradução para MEPA

| Mini-Lisp | MEPA |
|---|---|
| programa | `INPP` / `AMEM n` / … / `DMEM n` / `PARA` |
| número / variável | `CRCT k` / `CRVL k,n` |
| `(set x e)` | `e` / `ARMZ k,n` |
| `(print e)` | `e` / `IMPR` / `IMPE` |
| `(+ a b c)` | `a` / `b` / `SOMA` / `c` / `SOMA` (idem `SUBT`, `MULT`, `DIVI`, `MODI`); `(- a)` → `INVR` |
| `(< a b)` | `a` / `b` / `CMME` (idem `CMMA`, `CMEG`, `CMAG`, `CMIG`, `CMDG`) |
| `(if c a b)` | `c` / `DSVF R1` / `a` / `DSVS R2` / `R1: NADA` / `b` / `R2: NADA` |
| `(while c corpo)` | `R1: NADA` / `c` / `DSVF R2` / corpo / `DSVS R1` / `R2: NADA` |
| `(defun f (p...) corpo)` | `f: NADA` / `ENPR 1` / `AMEM l` / corpo / `ARMZ 1,-(n+4)` / `DMEM l` / `RTPR 1,n` |
| `(f a...)` | `AMEM 1` / argumentos / `CHPR f,1` |

As funções ficam entre `DSVS main` e `main: NADA`. Como em Lisp, toda expressão tem valor: a
última expressão do corpo é o retorno da função; uma expressão usada como comando tem o valor
descartado com `DMEM 1`.

## Alterações realizadas

1. **Correção de bug que impedia o programa de rodar**: `analisador_sintatico.py` tinha linhas
   duplicadas/quebradas em `lista_generica` (`IndentationError` ao importar).
2. **Analisador léxico**: inclusão do token `NUM_FLOAT` (o enunciado pede inteiros e ponto
   flutuante), comentários `;` (descartados), mensagem com acentos igual ao enunciado
   (`Erro Léxico: Caractere inválido '@' na linha 3.`) e erro para número malformado (`12abc`, `3.`).
3. **Analisador sintático**: mensagens específicas para argumentos omitidos em `print`, `set`,
   `while`, `if` e `let` (mantida a mensagem do enunciado para o `else` omitido).
4. **Novo `analisador_semantico.py`** (módulo 3): Tabela de Símbolos com escopos global, de
   função e de `let`, endereços MEPA e as verificações semânticas listadas acima.
5. **Novo `gerador_mepa.py`** (módulo 4): geração de MEPA para todas as construções da linguagem,
   seguindo os esquemas das aulas de MEPA (rótulos `R1: NADA`, funções com `ENPR`/`CHPR`/`RTPR`).
6. **Novo `saidas.py` + `main.py` reescrito**: grava um arquivo por etapa (tokens, árvore, TS,
   MEPA, execução, erro), opções `--executar`, `--trace`, `--dosbox`, `-o` e `--silencioso`.
7. **Novo `interpretador_mepa.py`**: simulador da MEPA para executar e conferir o código gerado
   (também lê o `.MEP` com cabeçalho do DosBox).
8. **Exemplos**: os 5 positivos e os 4 negativos do enunciado + exemplos próprios
   (`exemplos/positivos`, `exemplos/negativos`), `rodar_exemplos.py` e testes em `testes/`.
9. `entrada.lsp` passou a imprimir os resultados; `.vscode/launch.json` aponta para um exemplo;
   `.gitignore` ignora a pasta `saida/`.

## Observações e decisões

* **Validação no kit do professor**: os `.MEP` gerados com `--dosbox` para os exemplos p01–p06
  foram montados com o `MASM 5.00` + `MACROS.ASM` do kit e executados no DOSBox, com a mesma
  saída do interpretador.
* **Ponto flutuante**: o léxico, o sintático e o semântico aceitam `3.14` e o interpretador
  executa (`CRCT 3.14`), mas a MEPA do kit DosBox só trabalha com inteiros de 16 bits — o
  compilador avisa quando um programa com `float` é gerado com `--dosbox`.
* No kit DosBox o `IMPR` imprime sem sinal (ex.: `-10` aparece como `65526`); é limitação do
  `MACROS.ASM`, não do código gerado.
* Exemplo negativo 2 do enunciado: a mensagem informa a linha do `(` que ficou sem fechar
  (`begin`, linha 1); o enunciado mostra "linha 2". O texto da mensagem é o mesmo.
* Função cujo nome coincide com uma instrução MEPA (ex.: `mult`, `soma`) ou com `main` recebe o
  rótulo `F_nome`, porque o MASM não diferencia maiúsculas de minúsculas.
* Recursos fora do enunciado (`and`, `or`, `not`, leitura de teclado, strings) não foram
  incluídos, como pede a especificação.
