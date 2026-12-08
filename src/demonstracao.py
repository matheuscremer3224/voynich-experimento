"""Demonstração rápida: lê as saídas guardadas em results/, imprime os números principais
e desenha os dois gráficos do README em docs/graficos/.

Não baixa nada e só usa a biblioteca padrão do Python:
    python3 src/demonstracao.py

Não refaz os experimentos. Para isso, veja src/README.md."""
import json
import re
import statistics as st
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RES, SAIDA = RAIZ / "results", RAIZ / "docs" / "graficos"
AZUL, CINZA, TEXTO = "#1f6feb", "#9aa4b2", "#24292f"


def br(x, casas=1):
    return f"{x:.{casas}f}".replace(".", ",")


def diferenca(arquivo, trecho):
    """Pontos entre o texto na ordem real e o embaralhado, na linha que contém `trecho`."""
    for linha in (RES / arquivo).read_text(encoding="utf-8").splitlines():
        if trecho in linha:
            return float(re.search(r"diferença ([+-][\d.]+) pts", linha).group(1))
    raise ValueError(f"'{trecho}' não está em {arquivo}")


def teste_da_ordem():
    """(língua, cifra conhecida, Voynich). None = sem controle registrado em results/."""
    s2, ling = "fase-08/out_controles_s2.txt", "fase-09/out_controles_linguas.txt"
    s8, s9 = "fase-08/out_sprime_{}.txt", "fase-09/out_ordem_{}.txt"
    return [
        ("Latim", diferenca(s2, "(latim), chave verdadeira"), diferenca(s8.format("voynich"), "(chave final)")),
        ("Italiano", diferenca(s2, "italiano, chave verdadeira"), diferenca(s8.format("it"), "fora do treino")),
        ("Catalão", diferenca(ling, "positivo ca,"), diferenca(s9.format("ca"), "contínua")),
        ("Francês antigo", diferenca(ling, "positivo fro,"), diferenca(s9.format("fro"), "contínua")),
        ("Occitano", diferenca(ling, "positivo oc,"), diferenca(s9.format("oc"), "contínua")),
        ("Alemão", None, diferenca(s8.format("de"), "fora do treino")),
    ]


def comparacao():
    """Três medidas da Fase 18 em quatro textos (medianas, como na tabela final)."""
    ler = lambda nome: json.loads((RES / "fase-18" / nome).read_text(encoding="utf-8"))
    cif = ler("cifrador_resultados.json")
    latinos = ["isidoro17", "plinio16", "apicius", "hyginus", "cesar"]
    mediana = lambda tipo, k: st.median(cif[t][tipo][k] for t in latinos)
    chaves = ("h2", "razao", "hapax")
    return {
        "Voynich (dialeto B)": ler("comparador_resultados.json")["medidas"]["B"],
        "Gerador sem mensagem": ler("controle_resultados.json")["medianas"]["regras-deriva mediana B"],
        "Cifra Naibbe": {k: mediana("naibbe_mediana", k) for k in chaves},
        "Latim comum": {k: mediana("claro", k) for k in chaves},
    }


def svg(nome, altura, titulo, corpo):
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / nome).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {altura}" role="img" '
        f'font-family="Arial, sans-serif" font-size="14" fill="{TEXTO}"><title>{titulo}</title>'
        f'<rect width="760" height="{altura}" fill="#fff"/>'
        f'<text x="20" y="30" font-size="18" font-weight="bold">{titulo}</text>{"".join(corpo)}</svg>\n',
        encoding="utf-8")


def barra(x, y, largura, cor, rotulo):
    return (f'<rect x="{x}" y="{y}" width="{max(largura, 1):.1f}" height="16" fill="{cor}"/>'
            f'<text x="{x + largura + 6:.1f}" y="{y + 13}">{rotulo}</text>')


def grafico_ordem(dados):
    corpo = ['<text x="20" y="52">Pontos a mais de palavras válidas na ordem real do que na embaralhada</text>',
             f'<rect x="150" y="66" width="12" height="12" fill="{CINZA}"/><text x="168" y="77">Texto cifrado de propósito</text>',
             f'<rect x="370" y="66" width="12" height="12" fill="{AZUL}"/><text x="388" y="77">Voynich</text>']
    for i, (lingua, controle, voynich) in enumerate(dados):
        y = 96 + i * 50
        corpo.append(f'<text x="140" y="{y + 22}" text-anchor="end">{lingua}</text>')
        corpo.append(barra(150, y, controle * 9.5, CINZA, "+" + br(controle)) if controle is not None
                     else f'<text x="150" y="{y + 13}" fill="#57606a">sem controle registrado</text>')
        corpo.append(barra(150, y + 18, voynich * 9.5, AZUL, "+" + br(voynich)))
    svg("teste-da-ordem.svg", 400, "O teste enxerga uma cifra conhecida, mas não vê sinal dela no Voynich", corpo)


def grafico_comparacao(textos):
    paineis = [("razao", "Ligação entre palavras vizinhas ÷ ligação dentro da palavra", 1, 2),
               ("h2", "Imprevisibilidade da próxima letra (entropia h2, em bits)", 1, 2),
               ("hapax", "Formas que aparecem uma única vez (%)", 100, 1)]
    corpo = []
    for p, (chave, nome, fator, casas) in enumerate(paineis):
        y0, maximo = 64 + p * 126, max(m[chave] for m in textos.values())
        corpo.append(f'<text x="20" y="{y0}" font-weight="bold">{nome}</text>')
        for i, (texto, m) in enumerate(textos.items()):
            y = y0 + 12 + i * 22
            corpo.append(f'<text x="180" y="{y + 13}" text-anchor="end">{texto}</text>')
            corpo.append(barra(190, y, m[chave] / maximo * 480, AZUL if i == 0 else CINZA, br(m[chave] * fator, casas)))
    svg("voynich-comparado.svg", 440, "Nestas medidas, um gerador sem mensagem imita melhor que a cifra", corpo)


if __name__ == "__main__":
    ordem, textos = teste_da_ordem(), comparacao()
    print("Teste da ordem (pontos entre texto real e embaralhado)")
    for lingua, controle, voynich in ordem:
        print(f"  {lingua:15} cifra conhecida {'sem registro' if controle is None else '+' + br(controle):>12}   Voynich +{br(voynich)}")
    print("\nVoynich comparado               vizinhas/dentro   h2     formas únicas")
    for texto, m in textos.items():
        print(f"  {texto:30}{br(m['razao'], 2):>10}{br(m['h2'], 2):>10}{br(m['hapax'] * 100):>12}%")
    grafico_ordem(ordem)
    grafico_comparacao(textos)
    print("\nGráficos gravados em docs/graficos/")
