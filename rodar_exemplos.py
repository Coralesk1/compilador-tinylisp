from pathlib import Path
from main import compilar

for pasta in ("positivos", "negativos"):
    for arquivo in sorted(Path("exemplos", pasta).glob("*.lsp")):
        print(f"\n################ {arquivo} ################")
        print(arquivo.read_text(encoding="utf-8"))
        compilar(arquivo, Path("saida") / arquivo.stem, executa=True, dosbox=(pasta == "positivos"))
