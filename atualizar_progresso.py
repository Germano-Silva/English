"""Atualiza os hexagonos (SVG) e o README com o progresso marcado em Progresso-Interchange.md.

O nivel A1 sobe com os exercicios e as avaliacoes das 16 unidades do Interchange Intro.
Para marcar, troque [ ] por [x] e rode de novo.
"""
import json, re, subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NIVEIS = {"A1": "A1-Iniciante.svg", "A2": "A2-Elementar.svg", "B1": "B1-Intermediario.svg",
          "B2": "B2-Pos-Intermediario.svg", "C1": "C1-Avancado.svg"}
TEMAS = [
    ("What's your name?", "apresentações, cumprimentos, verbo *to be* e *my, your, his, her*"),
    ("Where are my keys?", "objetos, *a/an*, *this/these* e preposições de lugar"),
    ("Where are you from?", "países, nacionalidades, idiomas e números"),
    ("Is this coat yours?", "roupas, cores, clima e possessivos"),
    ("What time is it?", "horas e o que as pessoas estão fazendo (*present continuous*)"),
    ("I ride my bike to school.", "transporte, família e rotina (*simple present*)"),
    ("Does it have a view?", "casa, móveis e *there is / there are*"),
    ("Where do you work?", "profissões, locais de trabalho e adjetivos"),
    ("I always eat breakfast.", "comida, refeições e advérbios de frequência"),
    ("What sports do you like?", "esportes, habilidades e *can*"),
    ("I'm going to have a party.", "datas, comemorações e *going to*"),
    ("How do you feel?", "corpo, saúde e imperativos"),
    ("How do I get there?", "lugares da cidade e direções"),
    ("I had a good time.", "fim de semana e *simple past*"),
    ("Where were you born?", "biografias e o passado de *to be*"),
    ("Can I take a message?", "telefonemas, convites e pronomes objeto"),
]
INI, FIM = "<!-- progresso:inicio -->", "<!-- progresso:fim -->"


def ler(nome):
    return (RAIZ / nome).read_text(encoding="utf-8")


def gravar(nome, texto):
    destino = RAIZ / nome
    antigo = destino.read_bytes() if destino.exists() else b""
    if b"\r\n" in antigo:
        texto = texto.replace("\n", "\r\n")
    if texto.encode("utf-8") != antigo:  # nao regrava o que nao mudou
        destino.write_bytes(texto.encode("utf-8"))


def pintar(svg, pct):
    # O recorte comeca em y=145 (0%) e sobe ate y=21 (100%).
    y = 145 - round(124 * pct / 100)
    svg = re.sub(r'(<rect x="0" y=")\d+(")', rf'\g<1>{y}\g<2>', svg)
    svg = re.sub(r'(d="M0 )\d+(h200)', rf'\g<1>{y}\g<2>', svg)
    return re.sub(r'>(\s*)\d+%(\s*)</text>', rf'>\g<1>{pct}%\g<2></text>', svg)


def porcentagem(feitas, total):
    return round(100 * feitas / total) if total else 0


def do_github():
    """Estado de cada exercicio/avaliacao nas sub-issues, se o gh existir e elas ja tiverem sido criadas."""
    try:
        r = subprocess.run(["gh", "api", "--paginate", "--slurp",
                            "repos/Germano-Silva/English/issues?state=all&per_page=100"],
                           capture_output=True, text=True, encoding="utf-8", check=True)
        issues = [i for pagina in json.loads(r.stdout) for i in pagina]
    except Exception:
        return []
    partes = []
    for i in sorted(issues, key=lambda i: i["title"]):
        etiquetas = {e["name"] for e in i["labels"]}
        m = re.match(r"U(\d\d) ", i["title"])
        if m and etiquetas & {"exercicio", "avaliacao"}:
            partes.append(("x" if i["state"] == "closed" else " ", f"Unidade {int(m[1])}",
                           "avaliação" if "avaliacao" in etiquetas else "exercícios"))
    return partes


def main():
    partes = do_github() or re.findall(
        r"^- \[([ xX])\] (.+?) - (exerc\S+|avalia\S+)\s*$", ler("Progresso-Interchange.md"), re.M)
    unidades = {}
    for marca, nome, parte in partes:
        chave = parte[0]  # uma coluna fica marcada so quando todos os itens dela estao feitos
        u = unidades.setdefault(nome, {})
        u[chave] = u.get(chave, True) and marca != " "
    feitas = sum(marca != " " for marca, _, _ in partes)
    pct = porcentagem(feitas, len(partes))
    for n, arquivo in NIVEIS.items():
        gravar(arquivo, pintar(ler(arquivo), pct if n == "A1" else 0))

    linhas, atual = [], None
    for n, (titulo, tema) in enumerate(TEMAS, 1):
        p = unidades.get(f"Unidade {n}: {titulo}") or unidades.get(f"Unidade {n}") or {}
        pronta = bool(p.get("e") and p.get("a"))
        if not pronta and atual is None:
            atual = n
        estado = "✅ concluída" if pronta else "📖 **estou aqui**" if n == atual else "⬜"
        linhas.append(f"| {n} | {titulo} | {tema} | {estado} |")
    if atual:
        titulo, tema = TEMAS[atual - 1]
        foco = f"### 🎯 Foco atual: Unidade {atual} · *{titulo}*\n\nEstou estudando {tema}."
    else:
        foco = "### 🎉 Interchange Intro concluído"
    barra = "█" * round(pct / 5) + "░" * (20 - round(pct / 5))
    tabela = "\n".join(linhas)
    bloco = f"""{INI}
{foco}

`{barra}` **{pct}%** do Interchange Intro ({feitas} de {len(partes)} etapas)

<div align="center">
<img src="A1-Iniciante.svg" width="200" alt="Nível A1: {pct}%" />
</div>

## 🗺️ Trilha do livro

| # | Unidade | O que aprendo | Estado |
|:-:|:--|:--|:-:|
{tabela}
{FIM}"""
    readme = ler("README.md")
    gravar("README.md", re.sub(rf"{INI}.*?{FIM}", lambda _: bloco, readme, flags=re.S))
    print(f"A1: {pct}% ({feitas} de {len(partes)} etapas)")


if __name__ == "__main__":
    main()
