"""Cria no GitHub uma issue por unidade do Interchange Intro e uma sub-issue por exercicio.

Usa o GitHub CLI (gh), ja com login feito. Pode rodar de novo: o que ja existe nao e duplicado.
Nao envia audios nem textos do livro, so o titulo do exercicio e o nome dos arquivos no seu PC.
    python criar_issues.py --simular   (so mostra o que seria criado)
"""
import json, re, subprocess, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
INTRO = RAIZ / "Interchange_Intro" / "intro"
REPO = "Germano-Silva/English"
sys.dont_write_bytecode = True
sys.path.insert(0, str(INTRO))
import vincular_audios as va


def secao(cabecalho):
    """So o nome da secao (Conversation, Listening...), para nao publicar texto do livro."""
    m = re.match(r"(Conversation|Snapshot|Grammar focus|Grammar plus|Speaking|Listening|Pronunciation|Word power|"
                 r"Reading|Writing|Role play|Interchange|Discussion|Perspectives|Game)", cabecalho, re.I)
    return m[1].capitalize() if m else ""


def plano():
    """{unidade: [(titulo, corpo, etiqueta), ...]}"""
    audios = {}
    for a in va.carregar():
        tipo, u, ex = va.destino(a["onde"])
        audios.setdefault((u + 1, "rev") if tipo == "revisao" else (u, ex), []).append(a)

    exercicios = {u: {} for u in range(1, 17)}
    for md in sorted(INTRO.glob("Modulo *.md")):
        unidade = None
        for linha in md.read_text(encoding="utf-8").splitlines():
            m = re.match(r"## Unidade (\d+)", linha)
            if m:
                unidade = int(m[1])
            elif linha.startswith("## "):
                unidade = None
            m = re.match(r"### (\d+)\.\s*(.*)", linha)
            if m and unidade:
                exercicios[unidade].setdefault(int(m[1]), (secao(m[2]), md.name))

    def lista(chave):
        linhas = [f"- {a['cd']}, faixa {int(a['nome'][6:8])}: `{a['nome']}.mp3`" for a in audios.get(chave, [])]
        return ("\n\n**Áudios (no computador, pasta Interchange_Intro):**\n" + "\n".join(linhas)) if linhas else ""

    saida = {}
    for u, exs in exercicios.items():
        itens = []
        numeros = sorted(set(exs) | {ex for (uu, ex) in audios if uu == u and ex != "rev"})
        for n in numeros:
            titulo, arquivo = exs.get(n, ("", ""))
            onde = f" Instruções em `{arquivo}`." if arquivo else ""
            itens.append((f"U{u:02d} Ex{n:02d}" + (f" - {titulo}" if titulo else ""),
                          f"Fazer o exercício {n} da unidade {u}.{onde}{lista((u, n))}", "exercicio"))
        if (u, "rev") in audios:
            itens.append((f"U{u:02d} Revisão das unidades {u - 1}-{u}",
                          f"Fazer o progress check das unidades {u - 1} e {u}.{lista((u, 'rev'))}", "exercicio"))
        itens.append((f"U{u:02d} Avaliação", f"Avaliação da unidade {u}, feita com o Claude.", "avaliacao"))
        saida[u] = itens
    return saida


def gh(*args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit("Erro do GitHub: " + (r.stderr or r.stdout).strip() + "\nRode de novo mais tarde; ele continua de onde parou.")
    return json.loads(r.stdout or "null")


def criar(titulo, corpo, etiqueta):
    time.sleep(3)  # o GitHub limita criacoes muito rapidas
    return gh(f"repos/{REPO}/issues", "-f", f"title={titulo}", "-f", f"body={corpo}", "-f", f"labels[]={etiqueta}")


def main():
    p = plano()
    total = sum(len(v) for v in p.values())
    if "--simular" in sys.argv:
        for u, itens in p.items():
            print(f"Unidade {u}: {len(itens)} sub-issues")
        print(f"Total: {len(p)} issues e {total} sub-issues")
        print("\nExemplo:", p[1][1][0], p[1][1][1], sep="\n")
        return

    paginas = gh("--paginate", "--slurp", f"repos/{REPO}/issues?state=all&per_page=100")
    existentes = {i["title"]: i for pagina in paginas for i in pagina}
    feitas = 0
    for u, itens in p.items():
        titulo_pai = f"Unidade {u:02d} - Interchange Intro"
        pai = existentes.get(titulo_pai) or criar(titulo_pai, f"Exercícios e avaliação da unidade {u}.", "unidade")
        ligadas = {i["id"] for i in gh(f"repos/{REPO}/issues/{pai['number']}/sub_issues?per_page=100")}
        for titulo, corpo, etiqueta in itens:
            filha = existentes.get(titulo) or criar(titulo, corpo, etiqueta)
            if filha["id"] not in ligadas:
                time.sleep(1)
                gh(f"repos/{REPO}/issues/{pai['number']}/sub_issues", "-F", f"sub_issue_id={filha['id']}")
            feitas += 1
            print(f"[{feitas}/{total}] {titulo}", flush=True)
    print("Pronto.")


if __name__ == "__main__":
    main()
