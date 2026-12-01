from pathlib import Path


def formatar_tokens(tokens) -> str:
    linhas = ["LISTA DE TOKENS / LEXEMAS", "",
              f"{'#':>4}  {'Linha':>5}  {'Token':<12}{'Lexema'}",
              f"{'-' * 4}  {'-' * 5}  {'-' * 11} {'-' * 12}"]
    for k, t in enumerate(tokens, 1):
        lexema = t.lexema if t.tipo != "FIM" else "<fim de arquivo>"
        linhas.append(f"{k:>4}  {t.linha:>5}  {t.tipo:<12}{lexema}")
    linhas += ["", f"Total: {len(tokens)} tokens."]
    return "\n".join(linhas) + "\n"


def formatar_arvore(ast) -> str:
    linhas = ["ÁRVORE SINTÁTICA (AST)", ""]

    def visita(no, nivel):
        valor = f" : {no.valor}" if no.valor is not None else ""
        linhas.append(f"{'  ' * nivel}- {no.tipo}{valor} (linha {no.linha})")
        for f in no.filhos:
            visita(f, nivel + 1)

    visita(ast, 0)
    return "\n".join(linhas) + "\n"


def formatar_tabela_simbolos(ts) -> str:
    colunas = ["#", "Nome", "Categoria", "Tipo", "Escopo", "Nível", "Endereço", "NumPar", "Linha"]
    linhas_tab = []
    for k, s in enumerate(ts.simbolos, 1):
        if s["categoria"] == "funcao":
            nivel, end, npar = "-", f"{s['endereco']}:", str(s["num_param"])
        else:
            nivel, end, npar = str(s["nivel"]), f"{s['nivel']},{s['endereco']}", "-"
        linhas_tab.append([str(k), s["nome"], s["categoria"], s["tipo"], s["escopo"], nivel, end, npar, str(s["linha"])])
    larg = [max([len(c)] + [len(l[j]) for l in linhas_tab]) for j, c in enumerate(colunas)]
    fmt = lambda campos: "  ".join(c.ljust(larg[j]) for j, c in enumerate(campos)).rstrip()
    linhas = ["TABELA DE SÍMBOLOS", "", fmt(colunas), fmt(["-" * w for w in larg])]
    linhas += [fmt(l) for l in linhas_tab]
    if not ts.simbolos:
        linhas.append("(vazia - o programa não usa identificadores)")
    linhas += ["", "Endereço k,n = nível léxico k e deslocamento n no registro de ativação (CRVL/ARMZ k,n);",
               "para funções, o endereço é o rótulo de entrada usado em CHPR."]
    return "\n".join(linhas) + "\n"


def formatar_mepa(instrucoes) -> str:
    return "\n".join(instrucoes) + "\n"


CABECALHO_DOSBOX = """include macros.asm
pilha SEGMENT PARA STACK 'STACK'
 dw  100  dup (?)
 pilha ENDS

 dados   SEGMENT PARA 'DATA'
 dw  10  dup (0)
 buffer db 5 dup (' ')
 mesg   db  10, ?, 11 dup (0)
 dados   ENDS

 procs   SEGMENT PARA 'DATA'
 dw  32000 dup (0)
 procs   ENDS

 codigo  SEGMENT PARA 'CODE'
 ASSUME SS:pilha, CS:codigo, DS:dados, ES:dados

 inicio PROC  FAR
 ; ---------- Inicio das Instrucoes MEPA
"""

RODAPE_DOSBOX = """; ---------- Fim das Instrucoes MEPA
 inicio  ENDP
 codigo  ENDS
 END    inicio
"""


def formatar_mepa_dosbox(instrucoes) -> str:
    return CABECALHO_DOSBOX + formatar_mepa(instrucoes) + RODAPE_DOSBOX


class GravadorSaidas:
    def __init__(self, arquivo_fonte: Path, pasta_saida: Path):
        self.nome = arquivo_fonte.stem
        self.pasta = pasta_saida
        self.pasta.mkdir(parents=True, exist_ok=True)
        for antigo in self.pasta.glob(f"{self.nome}.*"):
            antigo.unlink()
        self.gerados = []

    def grava(self, sufixo: str, conteudo: str) -> Path:
        caminho = self.pasta / f"{self.nome}{sufixo}"
        caminho.write_text(conteudo, encoding="utf-8")
        self.gerados.append(caminho)
        return caminho

    def grava_dosbox(self, instrucoes) -> Path:
        pasta = self.pasta / "dosbox"
        pasta.mkdir(exist_ok=True)
        caminho = pasta / f"{self.nome[:8].upper()}.MEP"
        caminho.write_text(formatar_mepa_dosbox(instrucoes), encoding="ascii", newline="\r\n")
        self.gerados.append(caminho)
        return caminho
