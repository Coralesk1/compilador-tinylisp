import sys

MAX_PASSOS = 1_000_000


class ErroExecucao(Exception):
    pass


def carregar(texto: str):
    linhas = texto.splitlines()
    if any("Inicio das Instrucoes MEPA" in l for l in linhas):
        ini = next(k for k, l in enumerate(linhas) if "Inicio das Instrucoes MEPA" in l)
        fim = next(k for k, l in enumerate(linhas) if "Fim das Instrucoes MEPA" in l)
        linhas = linhas[ini + 1:fim]
    programa, rotulos = [], {}
    for l in linhas:
        l = l.split(";")[0].strip()
        if not l:
            continue
        if ":" in l:
            rot, l = l.split(":", 1)
            rotulos[rot.strip()] = len(programa)
            l = l.strip() or "NADA"
        partes = l.split(None, 1)
        args = [a.strip() for a in partes[1].split(",")] if len(partes) > 1 else []
        programa.append((partes[0].upper(), args))
    return programa, rotulos


def numero(txt):
    return float(txt) if "." in txt else int(txt)


def executar(texto: str, entrada=None, trace=None, saida=None):
    programa, rotulos = carregar(texto)
    entrada = list(entrada or [])
    M, D = {}, {}
    s, i, passos, out = -1, 0, 0, []

    def desvio(rot):
        if rot not in rotulos:
            raise ErroExecucao(f"Rótulo '{rot}' não definido.")
        return rotulos[rot]

    def emite(txt):
        out.append(txt)
        if saida:
            saida.write(txt)
            saida.flush()

    while True:
        if i >= len(programa):
            raise ErroExecucao("Fim do código sem a instrução PARA.")
        passos += 1
        if passos > MAX_PASSOS:
            raise ErroExecucao(f"Execução interrompida após {MAX_PASSOS} instruções (laço infinito?).")
        op, a = programa[i]
        i_atual = i
        i += 1
        if op == "INPP":   s = -1; D[0] = 0
        elif op == "AMEM": s += int(a[0])
        elif op == "DMEM": s -= int(a[0])
        elif op == "CRCT": s += 1; M[s] = numero(a[0])
        elif op == "CRVL": s += 1; M[s] = M.get(D[int(a[0])] + int(a[1]), 0)
        elif op == "ARMZ": M[D[int(a[0])] + int(a[1])] = M[s]; s -= 1
        elif op == "CREN": s += 1; M[s] = D[int(a[0])] + int(a[1])
        elif op == "CRVI": s += 1; M[s] = M[M[D[int(a[0])] + int(a[1])]]
        elif op == "ARMI": M[M[D[int(a[0])] + int(a[1])]] = M[s]; s -= 1
        elif op in ("SOMA", "SUBT", "MULT", "DIVI", "MODI", "CONJ", "DISJ",
                    "CMME", "CMMA", "CMIG", "CMDG", "CMEG", "CMAG"):
            x, y = M[s - 1], M[s]
            if op in ("DIVI", "MODI") and y == 0:
                raise ErroExecucao(f"Divisão por zero (instrução {i_atual}: {op}).")
            if op == "SOMA":   r = x + y
            elif op == "SUBT": r = x - y
            elif op == "MULT": r = x * y
            elif op == "DIVI": r = int(x / y) if isinstance(x, int) and isinstance(y, int) else x / y
            elif op == "MODI": r = x - y * int(x / y)
            elif op == "CONJ": r = int(x == 1 and y == 1)
            elif op == "DISJ": r = int(x == 1 or y == 1)
            elif op == "CMME": r = int(x < y)
            elif op == "CMMA": r = int(x > y)
            elif op == "CMIG": r = int(x == y)
            elif op == "CMDG": r = int(x != y)
            elif op == "CMEG": r = int(x <= y)
            else:              r = int(x >= y)
            s -= 1; M[s] = r
        elif op == "INVR": M[s] = -M[s]
        elif op == "NEGA": M[s] = 1 - M[s]
        elif op == "DSVS": i = desvio(a[0])
        elif op == "DSVF":
            if M[s] == 0:
                i = desvio(a[0])
            s -= 1
        elif op == "NADA": pass
        elif op == "LEIT":
            if not entrada:
                try:
                    entrada.append(numero(input()))
                except EOFError:
                    raise ErroExecucao("LEIT sem valor de entrada.")
            s += 1; M[s] = entrada.pop(0)
        elif op == "IMPR": emite(str(M[s])); s -= 1
        elif op == "IMPC": emite(chr(int(M[s]))); s -= 1
        elif op == "IMPE": emite("\n")
        elif op == "CHPR": M[s + 1] = i; M[s + 2] = int(a[1]); s += 2; i = desvio(a[0])
        elif op == "ENPR": k = int(a[0]); s += 1; M[s] = D.get(k, 0); D[k] = s + 1
        elif op == "RTPR":
            k, n = int(a[0]), int(a[1]) if len(a) > 1 else 0
            D[k] = M[s]; i = M[s - 2]; s -= n + 3
        elif op == "PARA":
            if trace is not None:
                trace.append(f"{passos:>6}  {i_atual:>4}  {'PARA':<16} s={s}")
            return "".join(out)
        else:
            raise ErroExecucao(f"Instrução MEPA desconhecida: '{op}'.")
        if trace is not None:
            instr = f"{op} {','.join(a)}".strip()
            topo = [M.get(k) for k in range(max(0, s - 4), s + 1)]
            trace.append(f"{passos:>6}  {i_atual:>4}  {instr:<16} s={s:<4} topo={topo}")


def main():
    if len(sys.argv) < 2:
        print("Uso: python interpretador_mepa.py <arquivo.mep> [--trace]")
        sys.exit(1)
    texto = open(sys.argv[1], encoding="utf-8").read()
    trace = [] if "--trace" in sys.argv else None
    try:
        executar(texto, trace=trace, saida=sys.stdout)
    except ErroExecucao as e:
        print(f"\nErro de Execução: {e}")
        sys.exit(1)
    if trace is not None:
        print("\n".join(trace))


if __name__ == "__main__":
    main()
