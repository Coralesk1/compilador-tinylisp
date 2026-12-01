import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from analisador_lexico import AnalisadorLexico, ErroLexico
from analisador_sintatico import AnalisadorSintatico, ErroSintatico
from analisador_semantico import AnalisadorSemantico, ErroSemantico
from gerador_mepa import GeradorMEPA
from interpretador_mepa import executar
from main import compilar


def compila(codigo):
    ast = AnalisadorSintatico(AnalisadorLexico(codigo).tokenizar()).parse()
    AnalisadorSemantico().analisar(ast)
    return "\n".join(GeradorMEPA().programa(ast))


def roda(codigo):
    return executar(compila(codigo)).split()


class TestLexico(unittest.TestCase):
    def test_tokens(self):
        toks = AnalisadorLexico("(set x 3.14) ; comentario\n(print (>= x 10))").tokenizar()
        tipos = [t.tipo for t in toks]
        self.assertEqual(tipos, ["AP", "PR_SET", "ID", "NUM_FLOAT", "FP", "AP", "PR_PRINT",
                                 "AP", "OP_MAI", "ID", "NUM_INT", "FP", "FP", "FIM"])
        self.assertEqual(toks[5].linha, 2)

    def test_operadores(self):
        tipos = [t.tipo for t in AnalisadorLexico("+ - * / % > < == != <= >=").tokenizar()][:-1]
        self.assertEqual(tipos, ["OP_SOMA", "OP_SUB", "OP_MULT", "OP_DIV", "OP_MOD", "OP_MA",
                                 "OP_ME", "OP_II", "OP_DIFF", "OP_MEI", "OP_MAI"])

    def test_erros(self):
        with self.assertRaisesRegex(ErroLexico, r"Caractere inválido '@' na linha 3"):
            AnalisadorLexico("(begin\n (set valor 100)\n (print (valor @ 2)))").tokenizar()
        with self.assertRaisesRegex(ErroLexico, "Número malformado '12abc'"):
            AnalisadorLexico("(set x 12abc)").tokenizar()


class TestSintatico(unittest.TestCase):
    def erro(self, codigo, msg):
        with self.assertRaises(ErroSintatico) as c:
            AnalisadorSintatico(AnalisadorLexico(codigo).tokenizar()).parse()
        self.assertIn(msg, str(c.exception))

    def test_erros_enunciado(self):
        self.erro("(begin\n  (print (+ 1 2)\n)", "Fim de arquivo inesperado. Esperava-se ')'.")
        self.erro("(if (> x 10) (print 1))", "Erro Sintático: Estrutura 'if' malformada. Omitido argumento de 'else'.")

    def test_outros_erros(self):
        self.erro("(print)", "Estrutura 'print' malformada")
        self.erro("(set 3 4)", "Esperava-se identificador após 'set'")
        self.erro("(print 1))", "Conteúdo inesperado")
        self.erro("(defun f x)", "lista de parâmetros")


class TestSemantico(unittest.TestCase):
    def erro(self, codigo, msg):
        with self.assertRaises(ErroSemantico) as c:
            compila(codigo)
        self.assertIn(msg, str(c.exception))

    def test_erros(self):
        self.erro("(print a)", "Variável 'a' não foi inicializada.")
        self.erro("(print (f 1))", "Função 'f' não foi declarada.")
        self.erro("(defun f (x) x) (print (f 1 2))", "espera 1 parâmetro(s), mas recebeu 2")
        self.erro("(defun f (x) x) (defun f (y) y)", "declarada mais de uma vez")
        self.erro("(defun f (x x) x)", "Parâmetro 'x' repetido")
        self.erro("(print (1 2 3))", "não pode ser avaliada")
        self.erro("(print (% 7.5 2))", "só trabalha com operandos inteiros")
        self.erro("(print (< 1 2 3))", "exatamente 2 operandos")
        self.erro("(let ((a 1)) a) (print a)", "Variável 'a' não foi inicializada.")
        self.erro("(defun f () (defun g () 1))", "nível global")

    def test_tabela_simbolos(self):
        ast = AnalisadorSintatico(AnalisadorLexico("(defun f (p) (set loc p) loc) (set g 1.5)").tokenizar()).parse()
        ts = AnalisadorSemantico().analisar(ast)
        resumo = [(s["nome"], s["categoria"], s["tipo"], s["nivel"], s["endereco"]) for s in ts.simbolos]
        self.assertEqual(resumo, [("f", "funcao", "int", 0, "f"), ("g", "variavel", "float", 0, 0),
                                  ("p", "parametro", "int", 1, -4), ("loc", "variavel", "int", 1, 0)])


class TestGeracaoExecucao(unittest.TestCase):
    def test_mepa_print(self):
        self.assertEqual(compila("(print 10)").split("\n"), ["INPP", "CRCT 10", "IMPR", "IMPE", "PARA"])

    def test_aritmetica(self):
        self.assertEqual(roda("(print (- 10 1 2)) (print (/ 7 2)) (print (% 17 5)) (print (- 3)) (print (+ 1 2 3 4))"),
                         ["7", "3", "2", "-3", "10"])
        self.assertEqual(roda("(print (* 2.5 2)) (print (/ 7.0 2))"), ["5.0", "3.5"])

    def test_relacionais(self):
        self.assertEqual(roda("(print (< 1 2)) (print (> 1 2)) (print (== 2 2)) (print (!= 2 2)) (print (<= 2 2)) (print (>= 1 2))"),
                         ["1", "0", "1", "0", "1", "0"])

    def test_controle(self):
        self.assertEqual(roda("(set i 0) (set s 0) (while (< i 5) (set s (+ s i)) (set i (+ i 1))) (print s)"), ["10"])
        self.assertEqual(roda("(print (if (> 3 2) 100 200))"), ["100"])

    def test_funcoes_e_escopo(self):
        self.assertEqual(roda("(defun fib (n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2))))) (print (fib 10))"), ["55"])
        self.assertEqual(roda("(set g 5) (defun usa () (+ g 1)) (print (usa))"), ["6"])
        self.assertEqual(roda("(print (let ((a 1) (b 2)) (let ((a 10)) (+ a b))))"), ["12"])
        self.assertEqual(roda("(defun soma (a b) (+ a b)) (print (soma 2 3))"), ["5"])

    def test_exemplos(self):
        esperado = {
            "p01-print": ["10"], "p02-operacoes": ["25", "90"], "p03-variaveis": ["30"],
            "p04-condicional": ["1"], "p05-repeticao": [str(i) for i in range(1, 11)],
            "p06-funcoes-let": ["49", "120", "25", "100", "1"],
            "p07-completo": ["6", "2", "3", "5", "7", "11", "13", "17", "19", "5050", "19.625", "-10"],
        }
        for nome, saida in esperado.items():
            with self.subTest(nome):
                codigo = (RAIZ / "exemplos" / "positivos" / f"{nome}.lsp").read_text(encoding="utf-8")
                self.assertEqual(roda(codigo), saida)


class TestArquivosDeSaida(unittest.TestCase):
    def test_positivo_gera_todas_as_etapas(self):
        with tempfile.TemporaryDirectory() as d:
            status = compilar(RAIZ / "exemplos/positivos/p03-variaveis.lsp", Path(d), executa=True, dosbox=True, silencioso=True)
            self.assertEqual(status, 0)
            nomes = sorted(p.name for p in Path(d).rglob("*") if p.is_file())
            self.assertEqual(nomes, ["P03-VARI.MEP", "p03-variaveis.1-lexico.txt", "p03-variaveis.2-sintatico.txt",
                                     "p03-variaveis.3-semantico.txt", "p03-variaveis.5-execucao.txt", "p03-variaveis.mep"])
            self.assertIn("30", (Path(d) / "p03-variaveis.5-execucao.txt").read_text(encoding="utf-8"))
            self.assertEqual(executar((Path(d) / "dosbox" / "P03-VARI.MEP").read_text()).split(), ["30"])

    def test_negativos(self):
        esperado = {
            "n01-lexico-caractere": "Erro Léxico: Caractere inválido '@' na linha 3.",
            "n02-lexico-numero": "Erro Léxico: Número malformado '12abc' na linha 2.",
            "n03-sintatico-parentese": "Fim de arquivo inesperado. Esperava-se ')'.",
            "n04-sintatico-if": "Erro Sintático: Estrutura 'if' malformada. Omitido argumento de 'else'.",
            "n05-semantico-variavel": "Variável 'a' não foi inicializada.",
            "n06-semantico-parametros": "Função 'soma' espera 2 parâmetro(s), mas recebeu 1.",
            "n07-semantico-funcao": "Função 'dobro' não foi declarada.",
            "n08-semantico-modulo": "Operador '%' só trabalha com operandos inteiros.",
        }
        for nome, msg in esperado.items():
            with self.subTest(nome), tempfile.TemporaryDirectory() as d:
                status = compilar(RAIZ / "exemplos" / "negativos" / f"{nome}.lsp", Path(d), silencioso=True)
                self.assertEqual(status, 1)
                self.assertIn(msg, (Path(d) / f"{nome}.erro.txt").read_text(encoding="utf-8"))
                self.assertFalse((Path(d) / f"{nome}.mep").exists())


if __name__ == "__main__":
    unittest.main()
