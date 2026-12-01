from analisador_sintatico import NoAST

OP_ARITMETICO = {"+": "SOMA", "-": "SUBT", "*": "MULT", "/": "DIVI", "%": "MODI"}
OP_RELACIONAL = {"<": "CMME", ">": "CMMA", "==": "CMIG", "=": "CMIG",
                 "!=": "CMDG", ">=": "CMAG", "<=": "CMEG"}

RESERVADOS_MEPA = {
    "INPP", "AMEM", "DMEM", "CRCT", "CRVL", "ARMZ", "CREN", "CRVI", "ARMI", "ARMD", "CRDN",
    "SOMA", "SUBT", "MULT", "DIVI", "MODI", "INVR", "CONJ", "DISJ", "NEGA",
    "CMME", "CMMA", "CMIG", "CMDG", "CMEG", "CMAG", "DSVS", "DSVF", "DSVR", "NADA",
    "LEIT", "LECH", "IMPR", "IMPC", "IMPE", "CHPR", "ENPR", "ENRT", "RTPR", "PARA", "MAIN",
}


def rotulo_funcao(nome: str) -> str:
    n = nome.upper()
    if n in RESERVADOS_MEPA or (n.startswith("R") and n[1:].isdigit()):
        return f"F_{nome}"
    return nome


class GeradorMEPA:
    def __init__(self):
        self.mepa = []
        self.rotulo = 0

    def gera(self, instrucao: str):
        self.mepa.append(instrucao)

    def geraRotulo(self) -> str:
        self.rotulo += 1
        return f"R{self.rotulo}"

    @staticmethod
    def endereco(simbolo) -> str:
        return f"{simbolo['nivel']},{simbolo['endereco']}"

    def programa(self, ast: NoAST) -> list:
        funcoes = [no for no in ast.filhos if no.tipo == "DEFUN"]
        comandos = [no for no in ast.filhos if no.tipo != "DEFUN"]

        self.gera("INPP")
        if ast.num_globais:
            self.gera(f"AMEM {ast.num_globais}")
        if funcoes:
            self.gera("DSVS main")
            for f in funcoes:
                self.decl_funcao(f)
            self.gera("main: NADA")
        for no in comandos:
            self.comando(no)
        if ast.num_globais:
            self.gera(f"DMEM {ast.num_globais}")
        self.gera("PARA")
        return self.mepa

    def decl_funcao(self, no: NoAST):
        n = no.simbolo["num_param"]
        self.gera(f"{rotulo_funcao(no.valor)}: NADA")
        self.gera("ENPR 1")
        if no.num_locais:
            self.gera(f"AMEM {no.num_locais}")
        self.bloco_exp(no.filhos[1].filhos)
        self.gera(f"ARMZ 1,{-(n + 4)}")
        if no.num_locais:
            self.gera(f"DMEM {no.num_locais}")
        self.gera(f"RTPR 1,{n}")

    def comando(self, no: NoAST):
        t = no.tipo
        if t == "SET":
            self.exp(no.filhos[0])
            self.gera(f"ARMZ {self.endereco(no.simbolo)}")
        elif t == "PRINT":
            self.exp(no.filhos[0])
            self.gera("IMPR")
            self.gera("IMPE")
        elif t == "IF":
            self.selecao(no, self.comando)
        elif t == "WHILE":
            r1, r2 = self.geraRotulo(), self.geraRotulo()
            self.gera(f"{r1}: NADA")
            self.exp(no.filhos[0])
            self.gera(f"DSVF {r2}")
            for c in no.filhos[1].filhos:
                self.comando(c)
            self.gera(f"DSVS {r1}")
            self.gera(f"{r2}: NADA")
        elif t == "BEGIN":
            for c in no.filhos:
                self.comando(c)
        elif t == "LET":
            self.let(no, lambda corpo: [self.comando(c) for c in corpo])
        else:
            self.exp(no)
            self.gera("DMEM 1")

    def selecao(self, no: NoAST, gera_ramo):
        r1, r2 = self.geraRotulo(), self.geraRotulo()
        self.exp(no.filhos[0])
        self.gera(f"DSVF {r1}")
        gera_ramo(no.filhos[1])
        self.gera(f"DSVS {r2}")
        self.gera(f"{r1}: NADA")
        gera_ramo(no.filhos[2])
        self.gera(f"{r2}: NADA")

    def let(self, no: NoAST, gera_corpo):
        declaracoes = no.filhos[0].filhos
        for d in declaracoes:
            self.exp(d.filhos[0])
        for d in reversed(declaracoes):
            self.gera(f"ARMZ {self.endereco(d.simbolo)}")
        gera_corpo(no.filhos[1].filhos)

    def exp(self, no: NoAST):
        t = no.tipo
        if t == "NUMERO":
            self.gera(f"CRCT {no.valor}")
        elif t == "ID":
            self.gera(f"CRVL {self.endereco(no.simbolo)}")
        elif t == "SET":
            self.comando(no)
            self.gera(f"CRVL {self.endereco(no.simbolo)}")
        elif t == "OPERACAO":
            self.operacao(no)
        elif t == "CHAMADA_FUNCAO":
            self.gera("AMEM 1")
            for arg in no.filhos:
                self.exp(arg)
            self.gera(f"CHPR {rotulo_funcao(no.valor)},1")
        elif t == "IF":
            self.selecao(no, self.exp)
        elif t == "BEGIN":
            self.bloco_exp(no.filhos)
        elif t == "LET":
            self.let(no, self.bloco_exp)
        elif t in ("PRINT", "WHILE"):
            self.comando(no)
            self.gera("CRCT 0")
        elif t == "LISTA_VAZIA":
            self.gera("CRCT 0")

    def bloco_exp(self, lista: list):
        if not lista:
            self.gera("CRCT 0")
            return
        for no in lista[:-1]:
            self.comando(no)
        self.exp(lista[-1])

    def operacao(self, no: NoAST):
        op, args = no.valor, no.filhos
        if op in OP_RELACIONAL:
            self.exp(args[0])
            self.exp(args[1])
            self.gera(OP_RELACIONAL[op])
            return
        self.exp(args[0])
        if len(args) == 1:
            if op == "-":
                self.gera("INVR")
            return
        for arg in args[1:]:
            self.exp(arg)
            self.gera(OP_ARITMETICO[op])

    def codigo(self) -> str:
        return "\n".join(self.mepa) + "\n"
