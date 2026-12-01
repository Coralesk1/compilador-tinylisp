import argparse
import sys
from pathlib import Path

from analisador_lexico import AnalisadorLexico, ErroLexico
from analisador_sintatico import AnalisadorSintatico, ErroSintatico
from analisador_semantico import AnalisadorSemantico, ErroSemantico
from gerador_mepa import GeradorMEPA
from interpretador_mepa import executar, ErroExecucao
import saidas


def titulo(texto, silencioso):
    if not silencioso:
        print(f"\n===== {texto} =====")


def compilar(caminho: Path, pasta_saida: Path, executa=False, trace=False, dosbox=False, silencioso=False) -> int:
    codigo = caminho.read_text(encoding="utf-8")
    gravador = saidas.GravadorSaidas(caminho, pasta_saida)

    def mostra(conteudo):
        if not silencioso:
            print(conteudo, end="")

    try:
        tokens = AnalisadorLexico(codigo).tokenizar()
        texto = saidas.formatar_tokens(tokens)
        gravador.grava(".1-lexico.txt", texto)
        titulo("1. ANÁLISE LÉXICA", silencioso); mostra(texto)

        ast = AnalisadorSintatico(tokens).parse()
        texto = saidas.formatar_arvore(ast)
        gravador.grava(".2-sintatico.txt", texto)
        titulo("2. ANÁLISE SINTÁTICA", silencioso); mostra(texto)

        ts = AnalisadorSemantico().analisar(ast)
        texto = saidas.formatar_tabela_simbolos(ts)
        gravador.grava(".3-semantico.txt", texto)
        titulo("3. ANÁLISE SEMÂNTICA", silencioso); mostra(texto)

        instrucoes = GeradorMEPA().programa(ast)
        texto = saidas.formatar_mepa(instrucoes)
        gravador.grava(".mep", texto)
        if dosbox:
            gravador.grava_dosbox(instrucoes)
            if any(i.startswith("CRCT") and "." in i for i in instrucoes):
                print("Aviso: o kit DosBox (MACROS.ASM) só trabalha com inteiros de 16 bits; "
                      "constantes de ponto flutuante não serão montadas pelo MASM.")
        titulo("4. CÓDIGO MEPA", silencioso); mostra(texto)

        if not silencioso:
            print("\nCompilação concluída com sucesso!")

        if executa:
            titulo("5. EXECUÇÃO DA MEPA", silencioso)
            linhas_trace = [] if trace else None
            try:
                resultado = executar(texto, trace=linhas_trace, saida=None if silencioso else sys.stdout)
                conteudo = "SAÍDA DA EXECUÇÃO DA MEPA\n\n" + resultado
            except ErroExecucao as e:
                if not silencioso:
                    print(f"Erro de Execução: {e}")
                conteudo = f"SAÍDA DA EXECUÇÃO DA MEPA\n\nErro de Execução: {e}\n"
            if linhas_trace is not None:
                conteudo += "\nRASTREAMENTO (passo, endereço, instrução, topo da pilha)\n" + "\n".join(linhas_trace) + "\n"
            gravador.grava(".5-execucao.txt", conteudo)
        status = 0

    except (ErroLexico, ErroSintatico, ErroSemantico) as e:
        if not silencioso:
            print(e)
        gravador.grava(".erro.txt", f"{e}\n")
        status = 1

    if not silencioso:
        print("\nArquivos gerados:")
        for g in gravador.gerados:
            print(f"  {g}")
    return status


def main():
    parser = argparse.ArgumentParser(description="Compilador Mini-Lisp -> MEPA")
    parser.add_argument("arquivo", help="arquivo fonte .lsp")
    parser.add_argument("-o", "--saida", help="pasta de saída (padrão: saida/<nome>/)")
    parser.add_argument("--executar", action="store_true", help="executa a MEPA gerada no interpretador")
    parser.add_argument("--trace", action="store_true", help="grava o passo a passo da execução (com --executar)")
    parser.add_argument("--dosbox", action="store_true", help="gera também o .MEP com cabeçalho do MASM (kit DosBox)")
    parser.add_argument("--silencioso", action="store_true", help="não imprime as etapas no terminal")
    args = parser.parse_args()

    caminho = Path(args.arquivo)
    if not caminho.is_file():
        print(f"Erro: O arquivo '{caminho}' não foi encontrado.")
        sys.exit(1)
    pasta = Path(args.saida) if args.saida else Path("saida") / caminho.stem
    sys.exit(compilar(caminho, pasta, args.executar or args.trace, args.trace, args.dosbox, args.silencioso))


if __name__ == "__main__":
    main()
