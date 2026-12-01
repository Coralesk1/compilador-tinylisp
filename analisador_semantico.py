from analisador_sintatico import NoAST
from gerador_mepa import rotulo_funcao


class ErroSemantico(Exception):
    pass


OP_ARITMETICOS = {"+", "-", "*", "/", "%"}
OP_RELACIONAIS = {"<", ">", "<=", ">=", "==", "!=", "="}


class TabelaSimbolos:
    def __init__(self):
        self.simbolos = []

    def TS_insere(self, nome, categoria, tipo, escopo, nivel, endereco=None, num_param=0, linha=0):
        simbolo = {
            "nome": nome, "categoria": categoria, "tipo": tipo, "escopo": escopo,
            "nivel": nivel, "endereco": endereco, "num_param": num_param,
            "linha": linha, "ativo": True,
        }
        self.simbolos.append(simbolo)
        return simbolo

    def TS_consulta(self, nome, nivel_atual):
        for s in reversed(self.simbolos):
            if s["ativo"] and s["nome"] == nome and (s["categoria"] == "funcao" or s["nivel"] in (0, nivel_atual)):
                return s
        return None

    def TS_tipo(self, nome, nivel_atual):
        s = self.TS_consulta(nome, nivel_atual)
        return s["tipo"] if s else None

    def TS_remove(self, simbolo):
        simbolo["ativo"] = False


class AnalisadorSemantico:
    def __init__(self):
        self.TS = TabelaSimbolos()
        self.nivel = 0
        self.escopo = "global"
        self.num_vars = 0

    def erro(self, no, msg):
        raise ErroSemantico(f"Erro Semântico na linha {no.linha}: {msg}")

    def consulta(self, nome):
        return self.TS.TS_consulta(nome, self.nivel)

    def nova_variavel(self, nome, tipo, linha, escopo=None):
        s = self.TS.TS_insere(nome, "variavel", tipo, escopo or self.escopo, self.nivel, self.num_vars, linha=linha)
        self.num_vars += 1
        return s

    def analisar(self, ast: NoAST) -> TabelaSimbolos:
        funcoes = [no for no in ast.filhos if no.tipo == "DEFUN"]
        comandos = [no for no in ast.filhos if no.tipo != "DEFUN"]

        for f in funcoes:
            if self.consulta(f.valor):
                self.erro(f, f"Função '{f.valor}' declarada mais de uma vez.")
            f.simbolo = self.TS.TS_insere(f.valor, "funcao", "int", "global", 0,
                                          endereco=rotulo_funcao(f.valor), num_param=len(f.filhos[0].filhos), linha=f.linha)

        for no in comandos:
            self.exp(no)
        ast.num_globais = self.num_vars

        for f in funcoes:
            self.defun(f)
        return self.TS

    def defun(self, no: NoAST):
        params, corpo = no.filhos[0].filhos, no.filhos[1].filhos
        n = len(params)
        self.nivel, self.escopo, self.num_vars = 1, no.valor, 0
        inseridos = []
        for i, p in enumerate(params):
            if p.valor in [s["nome"] for s in inseridos]:
                self.erro(p, f"Parâmetro '{p.valor}' repetido na função '{no.valor}'.")
            p.simbolo = self.TS.TS_insere(p.valor, "parametro", "int", no.valor, 1, i - n - 3, linha=p.linha)
            inseridos.append(p.simbolo)
        tipo = self.bloco(corpo)
        no.simbolo["tipo"] = tipo
        no.num_locais = self.num_vars
        for s in self.TS.simbolos:
            if s["nivel"] == 1:
                self.TS.TS_remove(s)
        self.nivel, self.escopo, self.num_vars = 0, "global", 0

    def bloco(self, lista):
        tipo = "int"
        for no in lista:
            tipo = self.exp(no)
        return tipo

    def exp(self, no: NoAST) -> str:
        t = no.tipo
        if t == "NUMERO":
            return "float" if isinstance(no.valor, float) else "int"

        if t == "ID":
            s = self.consulta(no.valor)
            if s is None:
                self.erro(no, f"Variável '{no.valor}' não foi inicializada.")
            if s["categoria"] == "funcao":
                self.erro(no, f"'{no.valor}' é uma função; use ({no.valor} ...) para chamá-la.")
            no.simbolo = s
            return s["tipo"]

        if t == "SET":
            tipo = self.exp(no.filhos[0])
            s = self.consulta(no.valor)
            if s is None:
                s = self.nova_variavel(no.valor, tipo, no.linha)
            elif s["categoria"] == "funcao":
                self.erro(no, f"'{no.valor}' é uma função e não pode receber valor.")
            elif tipo == "float":
                s["tipo"] = "float"
            no.simbolo = s
            return s["tipo"]

        if t == "PRINT":
            self.exp(no.filhos[0])
            return "int"

        if t == "IF":
            self.exp(no.filhos[0])
            t1, t2 = self.exp(no.filhos[1]), self.exp(no.filhos[2])
            return "float" if "float" in (t1, t2) else "int"

        if t == "WHILE":
            self.exp(no.filhos[0])
            self.bloco(no.filhos[1].filhos)
            return "int"

        if t == "BEGIN":
            return self.bloco(no.filhos)

        if t == "LET":
            declaracoes = no.filhos[0].filhos
            tipos = [self.exp(d.filhos[0]) for d in declaracoes]
            nomes, simbolos = [], []
            escopo = f"let@{no.linha}" if self.nivel == 0 else f"{self.escopo}/let@{no.linha}"
            for d, tipo in zip(declaracoes, tipos):
                if d.valor in nomes:
                    self.erro(d, f"Variável '{d.valor}' repetida no 'let'.")
                nomes.append(d.valor)
                d.simbolo = self.nova_variavel(d.valor, tipo, d.linha, escopo)
                simbolos.append(d.simbolo)
            tipo = self.bloco(no.filhos[1].filhos)
            for s in simbolos:
                self.TS.TS_remove(s)
            return tipo

        if t == "OPERACAO":
            return self.operacao(no)

        if t == "CHAMADA_FUNCAO":
            s = self.consulta(no.valor)
            if s is None:
                self.erro(no, f"Função '{no.valor}' não foi declarada.")
            if s["categoria"] != "funcao":
                self.erro(no, f"'{no.valor}' não é uma função.")
            if len(no.filhos) != s["num_param"]:
                self.erro(no, f"Função '{no.valor}' espera {s['num_param']} parâmetro(s), mas recebeu {len(no.filhos)}.")
            for arg in no.filhos:
                self.exp(arg)
            no.simbolo = s
            return s["tipo"]

        if t == "LISTA_VAZIA":
            return "int"
        if t == "DEFUN":
            self.erro(no, "'defun' só pode ser usado no nível global do programa.")
        if t == "OPERADOR":
            self.erro(no, f"Operador '{no.valor}' fora de uma operação.")
        texto = " ".join(str(f.valor) for f in no.filhos)
        self.erro(no, f"A lista '({texto})' não pode ser avaliada: o primeiro elemento deve ser um operador ou uma função.")

    def operacao(self, no: NoAST) -> str:
        op, args = no.valor, no.filhos
        tipos = [self.exp(a) for a in args]
        if op in OP_RELACIONAIS:
            if len(args) != 2:
                self.erro(no, f"Operador '{op}' precisa de exatamente 2 operandos, mas recebeu {len(args)}.")
            return "int"
        if op in ("+", "*"):
            if not args:
                self.erro(no, f"Operador '{op}' sem operandos.")
        elif op == "-":
            if not args:
                self.erro(no, "Operador '-' sem operandos.")
        elif len(args) < 2:
            self.erro(no, f"Operador '{op}' precisa de pelo menos 2 operandos.")
        if op == "%" and "float" in tipos:
            self.erro(no, "Operador '%' só trabalha com operandos inteiros.")
        return "float" if "float" in tipos else "int"
