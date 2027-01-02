#!/usr/bin/env python3
"""Gera as páginas "Onde descartar <resíduo> em <cidade>" do Desvia.

Lê dados/pontos.csv (exportado da aba Pontos da planilha Desvia - Base Mestra)
e escreve em residuos/:
  residuos/index.html                          lista de cidades
  residuos/<cidade>/index.html                 resíduos da cidade
  residuos/<cidade>/<residuo>/index.html       uma página por combinação
Também reescreve sitemap.xml mantendo as páginas fixas do site.

Uso: python3 gerador/gerar.py
"""
import csv
import html
import json
import re
import shutil
import unicodedata
from urllib.parse import quote
from datetime import date, datetime
from pathlib import Path

import hub
import paginas as site_desvia

RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "dados" / "pontos.csv"
SAIDA = RAIZ / "residuos"
BASE_URL = "https://desvia.eco.br"
HOJE = date.today()

# Cidades publicadas (status "Verificado" ou "Publicado" na Fila de cidades).
# Uma cidade só entra aqui quando a Jen aprova a lista dela.
def _cidades():
    """Cidades publicadas: aba "Fila de cidades" da planilha (dados/cidades.csv), coluna Publicar = Sim."""
    import csv as _csv
    import unicodedata as _ud
    arq = Path(__file__).resolve().parent.parent / "dados" / "cidades.csv"
    out = {}
    for c in _csv.DictReader(open(arq, encoding="utf-8")):
        nome = (c.get("Município") or "").strip()
        if nome and (c.get("Publicar") or "").strip().lower() in ("sim", "s", "x", "true"):
            slug = _ud.normalize("NFD", nome).encode("ascii", "ignore").decode().lower().replace(" ", "-")
            out[slug] = nome
    return out


CIDADES = _cidades()

# Centro aproximado de cada cidade, só para achar cidades próximas (links "em cidades próximas")
CENTRO_CIDADE = {
    "londrina": (-23.3045, -51.1696), "cambe": (-23.2766, -51.2798), "ibipora": (-23.2659, -51.0480),
    "rolandia": (-23.3101, -51.3659), "arapongas": (-23.4153, -51.4259), "apucarana": (-23.5508, -51.4608),
    "mandaguari": (-23.5478, -51.6710), "sarandi": (-23.4441, -51.8740), "maringa": (-23.4205, -51.9333),
}


def cidades_proximas(cid_slug, raio_km=40):
    import math
    if cid_slug not in CENTRO_CIDADE:
        return []
    a = CENTRO_CIDADE[cid_slug]
    out = []
    for s, b in CENTRO_CIDADE.items():
        if s == cid_slug or s not in CIDADES:
            continue
        dx = (b[1] - a[1]) * 111.32 * math.cos(math.radians(a[0])); dy = (b[0] - a[0]) * 110.57
        d = math.hypot(dx, dy)
        if d <= raio_km:
            out.append((d, s))
    return [s for _, s in sorted(out)]
UF = "PR"

# Token do teste de origem do WebMCP no Chrome (deixe vazio até cadastrar o site).
ORIGIN_TRIAL = ""
# Contador de visitas GoatCounter (gratuito, sem cookies). Ex.: "desvia" para desvia.goatcounter.com
GOATCOUNTER = "projetodesvia"
# Google Analytics 4 (ID de medição). Vazio desliga.
GA4 = "G-2SCQNPX98Z"

# Páginas fixas do site que continuam no sitemap.
PAGINAS_FIXAS = [("", "1.0"), ("placa-de-coleta-seletiva/", "0.8")]

# slug, nome na frase ("Onde descartar ..."), nome curto, palavras-chave
CATEGORIAS = [
    ("pneus", "pneus", "Pneus", ["pneu"]),
    ("eletronicos", "eletrônicos", "Eletrônicos", ["eletro", "eletronic", "lixo tecnologic"]),
    ("lampadas", "lâmpadas", "Lâmpadas", ["lampad"]),
    ("pilhas-e-baterias", "pilhas e baterias", "Pilhas e baterias", ["pilha", "bateria", "acumulador"]),
    ("oleo-de-cozinha", "óleo de cozinha", "Óleo de cozinha", ["oleo vegetal", "oleo de cozinha", "oleo de fritura"]),
    ("oleo-lubrificante", "óleo lubrificante", "Óleo lubrificante", ["oleo lubrificante"]),
    ("entulho", "entulho e resíduos de construção", "Entulho (RCC)", ["entulho", "rcc", "construcao civil", "cacamba", "construtora"]),
    ("moveis-e-volumosos", "móveis, colchões e volumosos", "Móveis e volumosos", ["movei", "volumoso", "colch", "sofa"]),
    ("poda-e-galhos", "poda e galhos", "Poda e galhos", ["poda", "galho"]),
    ("madeira", "madeira", "Madeira", ["madeira"]),
    ("medicamentos", "medicamentos vencidos", "Medicamentos", ["medicament"]),
    ("residuos-de-saude", "resíduos de serviços de saúde", "Resíduos de saúde", ["saude", "hospitalar", "raio-x"]),
    ("reciclaveis", "recicláveis (papel, plástico, metal e vidro)", "Recicláveis", ["reciclav", "papel", "plastic", "vidro", "isopor"]),
    ("sucata-metalica", "sucata metálica", "Sucata metálica", ["sucata", "metai", "metal", "ferro", "alumin"]),
    ("organicos", "resíduos orgânicos", "Orgânicos", ["organic", "compostag", "alimento", "sebo"]),
    ("texteis", "roupas e resíduos têxteis", "Roupas e têxteis", ["textil", "texteis", "estopa", "roupa", "brecho"]),
    ("tintas-e-solventes", "tintas e solventes", "Tintas e solventes", ["tinta", "solvente", "thinner"]),
    ("limpa-fossa", "esgoto de fossa e efluentes", "Fossa e efluentes", ["fossa", "esgoto", "efluente", "despejo", "banheiros quimicos"]),
    ("embalagens-de-agrotoxico", "embalagens de agrotóxico", "Embalagens de agrotóxico", ["defensivo", "agrotox"]),
    ("escovas-e-esponjas", "escovas de dente e esponjas", "Escovas e esponjas", ["escova", "esponja"]),
    ("residuos-perigosos", "resíduos perigosos (Classe I)", "Perigosos (Classe I)", ["perigos", "tanques", "oleos/solventes", "coprocess"]),
    ("residuos-classe-ii", "resíduos industriais não perigosos (Classe II)", "Industriais (Classe II)", ["nao perigos", "embalagens industriais", "transbordo"]),
]

# Serviços (quem vem buscar ou compra): slug, nome, aviso no topo, regra sobre o ponto
def _txt(p):
    return norm(" ".join(p.get(k, "") for k in ("Nome", "Resíduos aceitos", "Obs", "Serviço", "Tipo de ponto")))
EMPRESA = ("Coleta e transporte", "Tratamento/destinação final")
SERVICOS = [
    ("cacamba-de-entulho", "Caçamba de entulho",
     "Quem gera o entulho responde pelo destino dele. Prefira empresa com licença válida e peça o comprovante de onde a caçamba foi descarregada.",
     lambda p: (p["Tipo de ponto"] == "Coleta e transporte" and "entulho" in p["_cats"]) or any(k in norm(p["Nome"]) for k in ("cacamba", "disk entulho"))),
    ("limpa-fossa-e-desentupidora", "Limpa-fossa e desentupidora",
     "O caminhão precisa levar o esgoto para uma estação de tratamento licenciada. Peça o comprovante de descarte.",
     lambda p: p["Tipo de ponto"] in EMPRESA and ("limpa-fossa" in p["_cats"] or "desentup" in _txt(p))),
    ("coleta-de-residuos-para-empresas", "Coleta de resíduos para empresas",
     "Empresa que contrata coleta continua responsável pelo resíduo até a destinação final. Confira a licença, emita o MTR e guarde o CDF.",
     lambda p: p["Tipo de ponto"] == "Coleta e transporte" or (p["Tipo de ponto"] in EMPRESA and p["Serviço"] in ("Coleta", "Transporte", "Coleta + destinação"))),
    ("brecho-e-consignacao", "Brechós e consignação",
     "Roupas, calçados e acessórios em bom estado podem ser vendidos, trocados ou deixados em consignação antes de virar resíduo.",
     lambda p: any(k in _txt(p) for k in ("brecho", "consign"))),
    ("compra-de-sucata-e-reciclaveis", "Compra de sucata e recicláveis",
     "Sucata e recicláveis têm valor. Para empresas, exija nota e comprovante de destinação de quem compra.",
     lambda p: p["Serviço"] == "Compra de recicláveis" or p["Tipo de ponto"] == "Comprador informal" or any(k in norm(p["Nome"]) for k in ("sucata", "ferro velho", "ferro-velho", "aparas"))),
]

# Limite de pequeno gerador (coleta pública) por cidade, informado pela Jen
# Limite do pequeno gerador por cidade: (limite, observação, fonte, link). Informado pela Jen em 12 e 17/11/2026.
LIMITE_GERADOR = {
    "londrina": ("600 litros por semana",
                 "Acima desse volume, o estabelecimento é grande gerador e contrata a coleta e a destinação por conta própria.",
                 "Decreto Municipal nº 1.001/2019, art. 2º",
                 "https://repositorio.londrina.pr.gov.br/index.php/menu-ambiente/legislacao-16/31558-decreto-municipal-n-1001-2019/file"),
    "cambe": ("200 litros por dia ou 1.000 litros por semana",
              "O grande gerador entrega o PGRS à Secretaria de Agricultura e Meio Ambiente (SAMA), pelo PGRS Digital, com taxa de análise de R$ 319 (valor de dez/2026). O plano é elaborado e implantado por responsável técnico habilitado, e cada envio de resíduo sai com MTR. Mesmo abaixo desse volume, quem gera resíduo perigoso (Classe I) continua responsável pelo destino dele.",
              "Decreto Municipal nº 545/2026 (PGRS Digital)", "https://www.cambe.pr.gov.br/index.php/pgrs-digital/"),
    "ibipora": ("600 litros por semana", "",
                "Lei Municipal nº 2.449/2011, com redação da Lei nº 2.726/2014",
                "https://leis.org/municipais/pr/ibipora/lei/lei-ordinaria/2011/2449/lei-ordinaria-n-2449-2011-institui-a-politica-municipal-de-residuos-solidos-de-ibipora-e-da-outras"),
    "maringa": ("100 litros ou 50 kg por dia",
                "Também é grande gerador quem se encaixa em pelo menos dois destes casos: área construída acima de 500 m²; mais de 30 funcionários no local; shopping, galeria ou condomínio comercial; vários serviços no mesmo espaço. O grande gerador contrata a própria coleta e pode pedir isenção da taxa de coleta.",
                "Lei Complementar nº 1.090/2017", "https://sapl.cmm.pr.gov.br/ta/59/text"),
    "mandaguari": ("300 litros por dia",
                   "Para condomínios não residenciais ou mistos, o limite é de 1.000 litros por dia.",
                   "Lei Municipal nº 4.419/2025 (Política Municipal de Resíduos Sólidos)",
                   "https://www.controlemunicipal.com.br/inga/sistema/arquivos/68/270226110249_lei_municipal_44192025__politica_municipal_de_residuos_solidospmgirs_pdf.pdf"),
    "rolandia": ("600 litros por semana",
                 "Para entulho, o limite é de 1 metro cúbico (m³) a cada 30 dias.",
                 "Decreto Municipal nº 8.020/2015",
                 "https://leis.org/municipais/pr/rolandia/lei/decreto/2015/8020/decreto-n-8020-2015-regulamenta-a-gestao-dos-residuos-orgnicos-inorgnicos-e-rejeitos-de-responsabilidade-publica-e-privada-no-municipio-de-rolndia-e-da-outras"),
    # Cidades ainda não publicadas: o limite já fica pronto para quando entrarem.
    "sarandi": ("600 litros por semana", "",
                "Lei Municipal nº 3.042/2024 (Plano Municipal de Gestão Integrada de Resíduos Sólidos)",
                "https://sapl.sarandi.pr.leg.br/ta/1447/text"),
    "arapongas": ("200 litros por dia",
                  "Quem gera resíduo perigoso, industrial, de serviço de saúde ou outro resíduo especial é grande gerador, qualquer que seja o volume. O grande gerador precisa se cadastrar na Secretaria Municipal de Meio Ambiente e apresentar o PGRS.",
                  "Decreto Municipal nº 665/2024",
                  "https://www.arapongas.pr.gov.br/editais/2024/ago/23.08_assinado.pdf"),
    "apucarana": ("200 litros ou 50 kg por dia",
                  "A lei trata dos condomínios não residenciais e mistos: acima desse volume, precisam separar recicláveis, orgânicos e rejeitos.",
                  "Lei nº 103/2017 (Plano de Gestão Integrada de Resíduos Sólidos)",
                  "https://leis.org/camara/pr/apucarana/lei/lei-ordinaria/2017/103/lei-ordinaria-n-103-2017-institui-o-plano-de-gestao-integrada-de-residuos-solidos-pgirs-como/"),
}

# Termo mais buscado por tipo de resíduo (Google Keyword Planner, Londrina, out/2025 a set/2026): vai no <title>
TERMO_BUSCA = {
    "eletronicos": "Lixo eletrônico", "entulho": "Descarte de entulho e caçamba", "pilhas-e-baterias": "Descarte de pilhas e baterias",
    "oleo-de-cozinha": "Descarte de óleo de cozinha", "medicamentos": "Descarte de remédios vencidos",
    "moveis-e-volumosos": "Descarte de móveis, sofá e colchão", "lampadas": "Descarte de lâmpadas", "pneus": "Descarte de pneus",
    "reciclaveis": "Coleta seletiva e recicláveis", "texteis": "Doação e descarte de roupas", "poda-e-galhos": "Descarte de galhos e poda",
    "sucata-metalica": "Venda e descarte de sucata", "oleo-lubrificante": "Descarte de óleo lubrificante", "limpa-fossa": "Limpa-fossa e desentupidora",
}

# Localizadores oficiais dos programas nacionais de logística reversa (link, sem copiar os pontos).
LOCALIZADOR = {
    "pneus": ("Ver todos os pontos de coleta da Reciclanip", "https://www.reciclanip.org.br/pontos-de-coleta/coleta-no-brasil/"),
    "lampadas": ("Procurar pontos de entrega de lâmpadas na Reciclus", "https://reciclus.org.br/onde-descartar/"),
    "pilhas-e-baterias": ("Procurar pontos de entrega de pilhas e baterias na Green Eletron", "https://greeneletron.org.br/onde-descartar/"),
    "eletronicos": ("Procurar pontos de entrega de eletrônicos na Green Eletron", "https://greeneletron.org.br/onde-descartar/"),
    "medicamentos": ("Procurar farmácias que recebem remédios no LogMed", "https://logmed.org.br/onde-descartar"),
}

# Orientação curta por categoria (aparece no topo e no FAQ).
DICAS = {
    "pneus": "Pneus velhos têm logística reversa obrigatória: fabricantes e importadores precisam recolher. Não descarte em terreno baldio nem na coleta comum, porque acumulam água e viram criadouro do Aedes aegypti.",
    "eletronicos": "Eletrônicos e eletrodomésticos têm logística reversa obrigatória. Leve inteiros, sem desmontar, porque placas e baterias internas contêm metais pesados.",
    "lampadas": "Lâmpadas fluorescentes contêm mercúrio. Entregue inteiras, embaladas na caixa original ou em jornal, para não quebrar no transporte.",
    "pilhas-e-baterias": "Pilhas e baterias têm logística reversa obrigatória e não podem ir para o lixo comum. Baterias de carro e moto voltam para a loja que vende a nova.",
    "oleo-de-cozinha": "Espere o óleo esfriar, coe e guarde em garrafa PET bem fechada. Nunca jogue na pia: um litro de óleo contamina milhares de litros de água.",
    "oleo-lubrificante": "Óleo lubrificante usado é resíduo perigoso e deve ir para rerrefino, que transforma o óleo usado em óleo novo. A troca de óleo em oficina já inclui a destinação; peça o comprovante.",
    "entulho": "Pequenas reformas podem usar os pontos de entrega da prefeitura, dentro do limite permitido. Obras maiores precisam contratar caçamba ou transportadora licenciada.",
    "moveis-e-volumosos": "Móveis, colchões e sofás não vão na coleta comum. Use o serviço da prefeitura ou os pontos de entrega, dentro do limite permitido.",
    "poda-e-galhos": "Galhos e poda podem ir para os pontos de entrega da prefeitura ou para a coleta específica da prefeitura. Corte em pedaços menores para facilitar o transporte.",
    "madeira": "Madeira limpa (paletes, sobras) pode ser reaproveitada. Madeira tratada ou pintada precisa de destino específico.",
    "medicamentos": "Medicamentos vencidos ou sem uso devem voltar para farmácias com ponto de coleta. Não jogue no lixo comum nem no vaso sanitário.",
    "residuos-de-saude": "Resíduos de serviços de saúde (clínicas, consultórios, farmácias) exigem empresa licenciada para coleta e tratamento e Plano de Gerenciamento de Resíduos de Serviços de Saúde (PGRSS).",
    "reciclaveis": "Separe recicláveis limpos e secos. Cooperativas e associações de catadores dão destino aos materiais e geram renda local.",
    "sucata-metalica": "Sucata metálica tem valor de mercado. Para empresas, exija nota e comprovante de destinação do comprador.",
    "organicos": "Restos de alimentos e poda podem virar adubo por compostagem. Empresas geradoras de grande volume precisam de destinação licenciada.",
    "texteis": "Roupas em bom estado podem ser doadas. Retalhos e estopas industriais vão para empresas de reaproveitamento.",
    "tintas-e-solventes": "Tintas, thinner e solventes são resíduos perigosos. Guarde na embalagem original fechada e destine com empresa licenciada.",
    "limpa-fossa": "Fossas e caixas de gordura devem ser esvaziadas por empresa licenciada, que leva o esgoto para tratamento.",
    "embalagens-de-agrotoxico": "Embalagens vazias de agrotóxico devem passar pela tríplice lavagem e voltar para a central indicada na nota fiscal de compra.",
    "residuos-perigosos": "Resíduos Classe I (perigosos) exigem transportador e destinador licenciados, Manifesto de Transporte de Resíduos (MTR) e Certificado de Destinação Final (CDF).",
    "residuos-classe-ii": "Resíduos industriais não perigosos (Classe II) também exigem transportador e destinador licenciados, o Manifesto de Transporte de Resíduos (MTR) e o Certificado de Destinação Final (CDF).",
}

G_NOMES = {s: n for s, n, _, _ in CATEGORIAS}
GUIAS_RELACIONADOS = {
    "pneus": ("oleo-lubrificante", "entulho", "sucata-metalica"), "eletronicos": ("pilhas-e-baterias", "lampadas", "sucata-metalica"),
    "lampadas": ("pilhas-e-baterias", "eletronicos", "residuos-perigosos"), "pilhas-e-baterias": ("eletronicos", "lampadas", "residuos-perigosos"),
    "oleo-de-cozinha": ("organicos", "reciclaveis", "limpa-fossa"), "oleo-lubrificante": ("residuos-perigosos", "pneus", "tintas-e-solventes"),
    "entulho": ("madeira", "moveis-e-volumosos", "poda-e-galhos"), "moveis-e-volumosos": ("entulho", "texteis", "madeira"),
    "poda-e-galhos": ("organicos", "madeira", "entulho"), "madeira": ("entulho", "poda-e-galhos", "moveis-e-volumosos"),
    "medicamentos": ("residuos-de-saude", "pilhas-e-baterias", "lampadas"), "residuos-de-saude": ("medicamentos", "residuos-perigosos", "residuos-classe-ii"),
    "reciclaveis": ("sucata-metalica", "organicos", "oleo-de-cozinha"), "sucata-metalica": ("reciclaveis", "eletronicos", "entulho"),
    "organicos": ("poda-e-galhos", "oleo-de-cozinha", "reciclaveis"), "texteis": ("moveis-e-volumosos", "reciclaveis", "organicos"),
    "tintas-e-solventes": ("residuos-perigosos", "oleo-lubrificante", "entulho"), "limpa-fossa": ("oleo-de-cozinha", "residuos-classe-ii", "residuos-perigosos"),
    "embalagens-de-agrotoxico": ("residuos-perigosos", "reciclaveis", "oleo-lubrificante"), "residuos-perigosos": ("residuos-classe-ii", "tintas-e-solventes", "oleo-lubrificante"),
    "residuos-classe-ii": ("residuos-perigosos", "reciclaveis", "sucata-metalica"),
}

# Números de geração e desvio de resíduos por cidade (informados pela Jen).
NUMEROS_COLETA = {}  # substituído pelo bloco do SINISA (17/11/2026)


# ── Indicadores do SNIS (até 2022) e do SINISA (2023 em diante), em dados/sinisa.csv ──
SINISA_CIDADES = {"mandaguari", "londrina", "maringa", "cambe", "ibipora", "rolandia", "apucarana", "sarandi", "arapongas"}  # cidades com o bloco de gráficos ligado (Jen aprova cidade a cidade)


def ler_sinisa():
    arq = RAIZ / "dados" / "sinisa.csv"
    if not arq.exists():
        return {}
    serie = {}
    with open(arq, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = {k: (float(r[k]) if r[k] not in ("", None) else None)
                 for k in ("kg_hab_dia", "recuperacao_pct", "cobertura_seletiva_pct", "despesa_hab_ano", "catadores_mil_hab")}
            serie.setdefault(r["cidade"], []).append({"ano": int(r["ano"]), "fonte": r["fonte"], **v})
    for c in serie:
        serie[c].sort(key=lambda x: x["ano"])
    return serie


def fmt_br(v, casas=2):
    return f"{v:.{casas}f}".replace(".", ",")


def grafico_linha(pontos, titulo, unidade, casas=2):
    """SVG simples: linha por ano, buracos onde falta dado, linha pontilhada na troca SNIS → SINISA."""
    pts = [(p["ano"], p["v"], p["fonte"]) for p in pontos]
    validos = [p for p in pts if p[1] is not None]
    if len(validos) < 2:
        return ""
    anos = [p[0] for p in pts]
    a0, a1 = min(anos), max(anos)
    vmax = max(v for _, v, _ in validos) * 1.25 or 1
    W, H, ml, mr, mt, mb = 640, 230, 16, 16, 28, 34
    x = lambda a: ml + (a - a0) * (W - ml - mr) / max(1, a1 - a0)
    y = lambda v: mt + (H - mt - mb) * (1 - v / vmax)
    partes, atual = [], []
    for i, (a, v, fo) in enumerate(pts):
        quebra = v is None or (atual and atual[-1][2] != fo)
        if quebra and atual:
            partes.append(atual); atual = []
        if v is not None:
            atual.append((a, v, fo))
    if atual:
        partes.append(atual)
    svg = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(titulo)}">']
    svg.append(f'<line x1="{ml}" y1="{H-mb}" x2="{W-mr}" y2="{H-mb}" class="g-eixo"/>')
    troca = [a for a, _, fo in pts if fo == "SINISA"]
    if troca and min(troca) > a0:
        xt = (x(min(troca)) + x(min(troca) - 1)) / 2
        svg.append(f'<line x1="{xt:.1f}" y1="{mt-14}" x2="{xt:.1f}" y2="{H-mb}" class="g-troca"/>'
                   f'<text x="{xt-4:.1f}" y="{mt-6}" text-anchor="end" class="g-nota">SNIS</text>'
                   f'<text x="{xt+4:.1f}" y="{mt-6}" class="g-nota">SINISA</text>')
    for parte in partes:
        d = " ".join(f"{x(a):.1f},{y(v):.1f}" for a, v, _ in parte)
        svg.append(f'<polyline points="{d}" class="g-linha"/>')
    for a, v, _ in validos:
        svg.append(f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="4" class="g-ponto"><title>{a}: {fmt_br(v, casas)} {esc(unidade)}</title></circle>'
                   f'<text x="{x(a):.1f}" y="{y(v)-9:.1f}" text-anchor="middle" class="g-valor">{fmt_br(v, casas)}</text>')
    passo = 1 if a1 - a0 <= 8 else 2
    for a in range(a0, a1 + 1):
        if (a - a0) % passo == 0 or a == a1:
            svg.append(f'<text x="{x(a):.1f}" y="{H-12}" text-anchor="middle" class="g-ano">{a}</text>')
    svg.append("</svg>")
    return f'<figure class="grafico"><figcaption><b>{esc(titulo)}</b> <span>({esc(unidade)})</span></figcaption>{"".join(svg)}</figure>'


def bloco_sinisa(cid_slug, cidade, serie):
    dados = serie.get(cid_slug)
    if cid_slug not in SINISA_CIDADES or not dados:
        return ""
    ult = dados[-1]
    num = []
    if ult["kg_hab_dia"] is not None:
        num.append((fmt_br(ult["kg_hab_dia"]) + " kg", "de lixo doméstico por morador, por dia"))
    if ult["recuperacao_pct"] is not None:
        num.append((fmt_br(ult["recuperacao_pct"]) + "%", "do lixo coletado foi reciclado ou virou adubo"))
    if ult["cobertura_seletiva_pct"] is not None:
        num.append((fmt_br(ult["cobertura_seletiva_pct"], 0) + "%", "dos moradores atendidos pela coleta seletiva"))
    if ult["catadores_mil_hab"]:
        num.append((fmt_br(ult["catadores_mil_hab"]), "catadores em cooperativas a cada mil moradores"))
    elif ult["catadores_mil_hab"] == 0:
        num.append(("Nenhuma", "cooperativa de catadores na cidade"))
    numeros = "".join(f'<div class="stat"><b>{n}</b><span>{esc(t)}</span></div>' for n, t in num)
    g1 = grafico_linha([{"ano": d["ano"], "v": d["kg_hab_dia"], "fonte": d["fonte"]} for d in dados],
                       "Lixo doméstico por morador", "kg por dia")
    g2 = grafico_linha([{"ano": d["ano"], "v": d["recuperacao_pct"], "fonte": d["fonte"]} for d in dados],
                       "Lixo coletado que deixou de ir para o aterro", "%", 1)
    return f"""<section class="sinisa">
<h2>Quanto lixo {esc(cidade)} gera</h2>
<div class="sinisa-stats">{numeros}</div>
<p class="nota">Dados de {ult["ano"]} informados pela prefeitura ao Sistema Nacional de Informações em Saneamento Básico (SINISA).</p>
<div class="graficos">{g1}{g2}</div>
<p>Quase todo o resto vai para o aterro sanitário, inclusive muito material que poderia ser reciclado ou virar adubo. Separar em casa é o primeiro passo para mudar esse número.</p>
<p class="nota">Até 2022 os dados vêm do sistema anterior (SNIS), que calculava de outro jeito: o lixo por morador incluía o da varrição das ruas, e a reciclagem não contava os orgânicos. Por isso pode haver um salto na linha pontilhada. Anos sem ponto: a prefeitura não informou. Fontes: <a href="https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa" target="_blank" rel="noopener">SINISA</a> e <a href="https://app4.cidades.gov.br/serieHistorica/" target="_blank" rel="noopener">série histórica do SNIS</a>.</p>
</section>
"""

SERIE_SINISA = ler_sinisa()

# Informações próprias de cada cidade na página de coleta (fonte oficial informada pela Jen).
# Setores da coleta por cidade (dados/setores-<cidade>.geojson): caixa "Em que dia passa a coleta na sua rua?"
DIA_COLETA = {
    "maringa": ("setores-maringa.geojson", -23.4205, -51.9333,
                "Prefeitura de Maringá (IPPLAM), mapa Descarte Regular de Resíduos, atualizado em 05/06/2025"),
    # gerado por coleta/setores_londrina.py
    "londrina": ("setores-londrina.geojson", -23.3045, -51.1696,
                 "CMTU Londrina (GeoLondrina, setores da coleta domiciliar e da coleta seletiva), consulta em 26/11/2026"),
    # coleta comum: KMZ da Prefeitura de Cambé (2025); seletiva: mapas da prefeitura vetorizados e conferidos pela Jen (10/12/2026)
    # coleta comum: Mapa Coleta de Lixo 2021 (IDEPPLAN) vetorizado e conferido pela Jen; dias do edital do Pregão 47/2026 (16/12/2026)
    "apucarana": ("setores-apucarana.geojson", -23.5508, -51.4608,
                  "Prefeitura de Apucarana: dias pelo último edital da coleta (Pregão Eletrônico 47/2026) e setores do Mapa Coleta de Lixo 2021 (IDEPPLAN), vetorizados pelo Desvia e conferidos em 16/12/2026"),
    # comum e seletiva: mapas da prefeitura no Google My Maps, baixados pela ação "Baixar mapa do Google My Maps" (16/12/2026)
    "arapongas": ("setores-arapongas.geojson", -23.4153, -51.4259,
                  "Prefeitura de Arapongas (mapas da coleta domiciliar e da coleta seletiva), consulta em 16/12/2026"),
    # comum (orgânicos e rejeito) e seletiva: mapas da prefeitura em PDF (2021), georreferenciados em 17/12/2026
    "mandaguari": ("setores-mandaguari.geojson", -23.5225, -51.6780,
                   "Prefeitura de Mandaguari (mapas da coleta de orgânicos e de recicláveis, 2021), consulta em 17/12/2026"),
    # comum: mapa da prefeitura em PDF; seletiva: itinerário ReciclaSarandi (2022) sobre o shape de bairros (17/12/2026)
    "sarandi": ("setores-sarandi.geojson", -23.4441, -51.8740,
                "Prefeitura de Sarandi (mapa da coleta convencional e itinerário da coleta seletiva ReciclaSarandi, 2022), consulta em 17/12/2026"),
    # comum e seletiva: mapas do termo de referência da coleta (PDF enviado pela Jen), vetorizados sobre as ruas do OpenStreetMap (30/12/2026)
    "marialva": ("setores-marialva.geojson", -23.4843, -51.7920,
                 "Prefeitura de Marialva, mapa da coleta seletiva e orgânicos (19/12/2022), lista de dias por bairro (04/10/2023) e termo de referência do Pregão Eletrônico 24/2026 (29/07/2026), consulta em 30/12/2026. Os setores foram redesenhados pelo Desvia a partir dos mapas da prefeitura, e os limites são aproximados"),
    "cambe": ("setores-cambe.geojson", -23.2766, -51.2779,
              "Prefeitura de Cambé (mapas da coleta domiciliar 2025 e da coleta seletiva por cooperativa), vetorizados pelo Desvia e conferidos em 10/12/2026"),
}


# Aviso acima da caixa, para cidade em que a prefeitura não publicou um calendário recente
AVISO_COLETA = {
    "marialva": ('<p class="regra"><b>Na dúvida, confirme com a prefeitura:</b> <a href="tel:+554432328383">(44) 3232-8383</a>. '
                 'O mapa oficial é de 2022. Os mesmos dias aparecem na licitação da coleta que a prefeitura abriu em 2026.</p>\n'),
}


def aviso_feriado(cid_slug, pagina="coleta-de-lixo"):
    """Aviso de mudança na coleta por feriado (dados/avisos-feriado.csv).
    A coluna 'pagina' diz onde ele aparece (ex.: "entulho"); vazia = página de coleta.
    Some sozinho depois da data 'fim' (no build e no navegador)."""
    import csv as _csv, datetime as _dt
    arq = RAIZ / "dados" / "avisos-feriado.csv"
    if not arq.exists():
        return ""
    hoje = (_dt.datetime.utcnow() - _dt.timedelta(hours=3)).date().isoformat()
    out = []
    for r in _csv.DictReader(open(arq, encoding="utf-8")):
        if r.get("cidade", "").strip() != cid_slug or not r.get("fim") or r["fim"] < hoje:
            continue
        if (r.get("pagina") or "coleta-de-lixo").strip() != pagina:
            continue
        fonte = (f' <a href="{esc(r["fonte_url"])}" target="_blank" rel="noopener">Fonte: {esc(r.get("fonte_nome") or "prefeitura")} ↗</a>'
                 if r.get("fonte_url") else "")
        out.append(f'<div class="aviso-feriado" data-fim="{esc(r["fim"])}"><b>{esc(r.get("titulo") or "Feriado")}:</b> {esc(r["texto"])}{fonte}</div>')
    if not out:
        return ""
    return ("".join(out) + "<script>(function(){var h=new Date();h=new Date(h.getTime()-3*3600e3).toISOString().slice(0,10);"
            "document.querySelectorAll('.aviso-feriado').forEach(function(e){if(e.dataset.fim<h)e.remove();});})();</script>\n")


# Coleta seletiva por bairro (lista da cooperativa), quando a cidade não tem mapa de setores atualizado.
# dados/seletiva-bairros.csv: cidade, dia, horario, bairros (separados por ";")
SELETIVA_FONTE = {
    "apucarana": ("COCAP, lista de dias e horários da coleta seletiva por bairro, consulta em 16/12/2026",
                  "https://www.eco-cocap.com.br/dia-e-bairro/"),
    "sarandi": ("Prefeitura de Sarandi, projeto ReciclaSarandi, itinerário da coleta de recicláveis (25/10/2022), consulta em 17/12/2026",
                "https://www.sarandi.pr.gov.br/web/index.php/secretarias/meio-ambiente/reciclasarandi"),
}


def seletiva_bairros(cid_slug, cidade):
    import csv as _csv
    arq = RAIZ / "dados" / "seletiva-bairros.csv"
    if cid_slug not in SELETIVA_FONTE or not arq.exists():
        return ""
    linhas = [r for r in _csv.DictReader(open(arq, encoding="utf-8")) if r["cidade"] == cid_slug]
    if not linhas:
        return ""
    blocos, dia_atual = [], None
    for r in linhas:
        if r["dia"] != dia_atual:
            if dia_atual is not None:
                blocos.append("</div>")
            blocos.append(f'<div class="sb-dia"><h3>{esc(r["dia"])}</h3>')
            dia_atual = r["dia"]
        itens = "".join(f"<li>{esc(b.strip())}</li>" for b in r["bairros"].split(";") if b.strip())
        blocos.append(f'<p class="sb-hora">{esc(r["horario"][0].upper() + r["horario"][1:])}</p><ul class="sb-lista">{itens}</ul>')
    blocos.append("</div>")
    nome, url = SELETIVA_FONTE[cid_slug]
    return f"""<section class="dia-coleta sel-bairros" id="seletiva-bairros">
<h2>Dia da coleta seletiva por bairro em {esc(cidade)}</h2>
<p>A coleta dos recicláveis (papel, plástico, metal e vidro, limpos e secos) passa uma vez por semana em cada bairro. Digite o nome do seu bairro:</p>
<p><input type="search" id="sb-busca" placeholder="Ex.: Jardim Tarobá" aria-label="Nome do seu bairro" autocomplete="off"></p>
<p id="sb-nada" class="sb-nada" hidden>Não achamos esse bairro na lista. Tente só uma parte do nome ou confira no link da fonte.</p>
<div id="sb-dias">{"".join(blocos)}</div>
<p class="fonte">Fonte: <a href="{esc(url)}" target="_blank" rel="noopener">{esc(nome)} ↗</a>. Os dias mudam quando muda o contrato: confirme com a cooperativa.</p>
<script>(function(){{var c=document.getElementById('sb-busca'),n=document.getElementById('sb-nada');
function t(s){{return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();}}
c.addEventListener('input',function(){{var q=t(c.value.trim()),achou=0;
document.querySelectorAll('#sb-dias .sb-dia').forEach(function(d){{var vis=0;
d.querySelectorAll('li').forEach(function(li){{var ok=!q||t(li.textContent).indexOf(q)>=0;li.hidden=!ok;if(ok)vis++;}});
d.querySelectorAll('.sb-lista').forEach(function(u){{var v=[].some.call(u.children,function(li){{return !li.hidden;}});u.hidden=!v;u.previousElementSibling.hidden=!v;}});
d.hidden=!vis;achou+=vis;}});n.hidden=!q||achou>0;}});}})();</script>
</section>
"""


def caixa_dia_coleta(cid_slug):
    if cid_slug not in DIA_COLETA:
        return ""
    arq, lat, lng, fonte = DIA_COLETA[cid_slug]
    src = Path(__file__).resolve().parent.parent / "dados" / arq
    (SAIDA / cid_slug).mkdir(parents=True, exist_ok=True)
    shutil.copy(src, SAIDA / cid_slug / "setores.geojson")
    return f"""<section class="dia-coleta" id="dia-coleta" data-setores="../setores.geojson" data-lat="{lat}" data-lng="{lng}">
<h2>Em que dia passa a coleta na sua rua?</h2>
<p>Use a localização do celular ou toque na sua casa no mapa. Mostramos os dias da coleta comum e da coleta seletiva do seu setor.</p>
<p class="dc-botoes"><button type="button" id="dc-gps" class="principal">Usar minha localização</button><button type="button" id="dc-mapa-btn">Marcar no mapa</button></p>
<div id="dc-mapa" class="dc-mapa" hidden></div>
<div id="dc-res" class="dc-res" aria-live="polite" hidden></div>
<p class="fonte">Fonte: {esc(fonte)}. Sua localização não é guardada.</p>
<script src="../../dia-coleta.js" defer></script>
</section>
"""


# Em quantas partes o morador separa o lixo em cada cidade (conferido com a fonte oficial)
SEPARACAO = {
    "londrina": """<h2 id="separar">Em Londrina, o lixo de casa é separado em duas partes</h2>
<table class="tabela"><thead><tr><th>Parte</th><th>O que vai</th><th>Quem coleta</th></tr></thead><tbody>
<tr><td><b>1. Recicláveis</b></td><td>Papel, papelão, plástico, metal e vidro, limpos e secos</td><td>Coleta seletiva das cooperativas, no dia do seu setor</td></tr>
<tr><td><b>2. Orgânicos e rejeitos, juntos</b></td><td>Restos de comida, cascas, papel higiênico, fraldas, guardanapos sujos e o que não é reciclável</td><td>Coleta comum da CMTU, que leva ao aterro</td></tr>
</tbody></table>
<p>Londrina <b>não tem coleta separada de orgânicos</b> para as casas. Se quiser tirar o orgânico do lixo comum, faça compostagem em casa: <a href="../../../guias/organicos/">veja como</a>. A separação em três partes (recicláveis, orgânicos e rejeitos) que você pode ver em escolas e condomínios é regra interna desses lugares, não da coleta da cidade.</p>
<p class="fonte">Fonte: Prefeitura de Londrina, relatório de implementação do PMGIRS (2024), que trata a compostagem como ação descentralizada.</p>
""",
}

EXTRA_COLETA = {
    "marialva": """<h2 id="distritos">Dias da coleta nos distritos e na área rural de Marialva</h2>
<table class="tabela"><thead><tr><th>Lugar</th><th>Lixo comum</th><th>Recicláveis</th></tr></thead><tbody>
<tr><td>Distritos de São Luiz, Santa Fé do Pirapó, Aquidaban e São Miguel do Cambuí</td><td>Segunda, quarta e sexta</td><td>Terça, quinta e sábado</td></tr>
<tr><td>Estradas rurais</td><td>Terça e quinta</td><td>A prefeitura não informa</td></tr>
</tbody></table>
<p>A prefeitura avisa que os dias dos distritos e das estradas rurais podem mudar. Confirme pelo telefone <a href="tel:+554432328383">(44) 3232-8383</a>.</p>
<p class="fonte">Fonte: Prefeitura de Marialva, termo de referência do Pregão Eletrônico 24/2026, publicado em 29/07/2026 (licitação suspensa em 14/10/2026).</p>
""",
    "mandaguari": """<h2 id="bairros">Quem faz a coleta seletiva em Mandaguari</h2>
<p>A coleta seletiva de recicláveis em Mandaguari é feita pela ACAMAN (Associação dos Catadores de Mandaguari). Para saber o dia na sua rua, use a busca "Em que dia passa a coleta na sua rua?" no começo desta página.</p>
<p>Às quartas-feiras, a ACAMAN faz coleta só em locais específicos, quando alguém pede. Se tiver dúvida sobre o dia, fale com a ACAMAN.</p>
""",
    "sarandi": """<h2>Recicláveis em Sarandi: cooperativa de catadores</h2>
<p>Em Sarandi, os recicláveis são triados pela Cooperecológica, a cooperativa de catadores da cidade, no Parque Industrial (Rua 25 de Dezembro, s/n). Telefone: <a href="tel:+554430262525">(44) 3026-2525</a>. Separe os recicláveis limpos e secos e coloque para fora no dia da coleta do seu bairro.</p>
<h2>Ecoponto de Sarandi: móveis, colchões, galhos e recicláveis</h2>
<p>O Ecoponto da prefeitura fica na Rua José Galindo Garcia, 805-B, Jardim Verão, em frente à Secretaria de Saneamento e Meio Ambiente. Funciona das 7h às 11h30 e das 13h às 17h (o horário pode mudar).</p>
<p>Recebe de graça, só de moradores de Sarandi:</p>
<ul class="lista-texto">
<li>recicláveis: plástico, papel e metal;</li>
<li>lâmpadas e eletrônicos;</li>
<li>colchões, sofás e móveis de madeira;</li>
<li>galhos e restos de poda;</li>
<li>pneus.</li>
</ul>
<p>Leve documento com foto e comprovante de residência. O cadastro é feito na hora.</p>
<h2>A coleta não passou ou tem lixo acumulado na rua?</h2>
<p>Avise a Secretaria de Meio Ambiente pelo WhatsApp <a href="https://wa.me/554432169530">(44) 3216-9530</a>.</p>
""",
    "rolandia": """<h2>Em que dia passa a coleta na sua rua em Rolândia?</h2>
<p>A Sanambi, empresa que faz a coleta em Rolândia, tem uma ferramenta em que você digita o CEP ou usa a localização do celular e vê o dia e o horário da coleta comum e da seletiva no seu endereço. Os horários mudam entre a baixa e a alta temporada.</p>
<p><a class="btn-ajuda" href="https://sanambi.com.br/localizador/" target="_blank" rel="noopener">Ver o horário da coleta no meu endereço</a></p>
<h2>Recolhimento de galhadas e volumosos em Rolândia</h2>
<p>A prefeitura passa por bairro, num calendário que muda todo mês, recolhendo:</p>
<ul class="lista-texto">
<li>móveis, como sofás;</li>
<li>eletrodomésticos da linha branca, como geladeira e fogão;</li>
<li>restos de jardinagem e galhos de árvore.</li>
</ul>
<p class="regra"><b>Não recolhe entulho nem restos de construção.</b> Quem gera o entulho é responsável pelo descarte.</p>
<p>Para saber quando passa no seu bairro, veja o calendário do mês nas redes da Prefeitura de Rolândia ou ligue <a href="tel:+554332554742">(43) 3255-4742</a> ou <a href="tel:+554331560333">(43) 3156-0333</a>.</p>
""",
    "londrina": """<h2>Coleta seletiva em Londrina: feita por cooperativas</h2>
<p>Em Londrina, quem faz a coleta seletiva (recicláveis) são 7 cooperativas de catadores, de segunda a sexta-feira: Cepeve, Cooper Refum, Cooper Região, Coopermudança, Coopernorth, Cooperoeste e Ecorecin. Separe os recicláveis limpos e secos e coloque para fora no dia da coleta seletiva do seu bairro.</p>

<h2>Entulho, poda, madeira e móveis: pontos de entrega da prefeitura (PEV)</h2>
<p>Os pontos de entrega voluntária (PEV) são áreas da Companhia Municipal de Trânsito e Urbanização (CMTU) onde o morador deixa, <b>de graça</b>, até <b>1 metro cúbico (m³) por mês</b>, cerca de 8 carrinhos de pedreiro. Acima disso, você é grande gerador e precisa contratar o transporte e o destino do resíduo.</p>
<div class="tabela-rolar"><table class="tabela">
<thead><tr><th>Ponto</th><th>Endereço</th><th>O que recebe</th><th>Horário</th></tr></thead>
<tbody>
<tr><td>PEV Zona Norte</td><td>Rua Helmuth Fischer com Rua Annibal Balaroti, Jd. Vista Bela</td><td>Entulho, poda e resíduos verdes, madeira, 1 colchão e 1 sofá por vez</td><td>Segunda a sexta, 8h às 16h45; sábado, 8h às 11h45</td></tr>
<tr><td>PEV Zona Leste</td><td>Rua Capitão João Busse, Jd. Califórnia (Nova Conquista)</td><td>Entulho, madeira, 1 colchão e 1 sofá por vez. <b>Não recebe poda.</b></td><td>Segunda a sexta, 8h às 16h45; sábado, 8h às 11h45</td></tr>
<tr><td>PEV Zona Sul</td><td>Rua Mara Rocha, s/n, Conjunto São Lourenço</td><td><b>Só poda e resíduos verdes</b></td><td>Segunda a sexta, 8h às 19h30; sábado, 8h às 15h30</td></tr>
</tbody></table></div>
<h3>O que você precisa para usar o PEV</h3>
<ol class="lista-texto">
<li>Levar documento com foto: RG, CPF ou CNH.</li>
<li>Preencher o cadastro na entrada.</li>
<li>Informar de onde vem o resíduo: rua, número e bairro.</li>
<li>Levar no máximo 1 m³.</li>
<li>Levar o resíduo já separado por tipo.</li>
</ol>
<p class="regra"><b>Não pode deixar no PEV:</b> lixo orgânico, resíduo industrial, resíduo de saúde, telha de amianto (Eternit), gesso, pilhas e baterias, lâmpadas e pneus. Veja abaixo onde levar cada um.</p>

<h2 id="taxa-de-lixo">Taxa de coleta de lixo em Londrina: o cálculo mudou</h2>
<p>Uma lei publicada em 30/12/2026 mudou a conta da taxa. A prefeitura divide o custo previsto do serviço no ano pelo total de coletas possíveis na cidade. Cada imóvel paga esse valor multiplicado pelo número de coletas previstas para ele no ano.</p>
<p>A regra nova só vale 90 dias depois da publicação. O Desvia ainda não encontrou o valor oficial de 2027.</p>
<p class="fonte">Fonte: <a href="https://portal.londrina.pr.gov.br/images/stories/jornalOficial/Jornal-5952-Assinado.pdf" target="_blank" rel="noopener">Lei Municipal nº 14.338/2026, Jornal Oficial de Londrina nº 5952, de 30/12/2026</a>. Consulta em 02/01/2027.</p>

<h2>Viu alguém jogando lixo ou entulho na rua? Denuncie</h2>
<p>Jogar lixo, entulho ou qualquer resíduo na rua, em terreno vazio, em boca de lobo ou em fundo de vale é proibido pelo Código de Posturas de Londrina (Lei 13.903/2024, art. 181) e dá multa.</p>
<p>Denuncie ao Serviço de Atendimento (SAC) da CMTU: <a href="tel:+554333797946">(43) 3379-7946</a>, de segunda a sexta, das 8h às 17h, ou pelo e-mail <a href="mailto:sac.cmtu@gmail.com">sac.cmtu@gmail.com</a>. Se puder, mande fotos do descarte e da placa do veículo.</p>
<p>Você também pode denunciar à Fiscalização Ambiental da Secretaria Municipal do Ambiente (SEMA): telefone <a href="tel:+554333724770">(43) 3372-4770</a> ou <a href="tel:+554333724771">(43) 3372-4771</a>, e-mail <a href="mailto:fiscalizacao.sema@londrina.pr.gov.br">fiscalizacao.sema@londrina.pr.gov.br</a> ou o <a href="https://portal.londrina.pr.gov.br/denuncia-de-danos-ambientais" target="_blank" rel="noopener">formulário de denúncia de danos ambientais</a>.</p>
<p class="nota">Fontes: <a href="https://cmtu.londrina.pr.gov.br/index.php/limpeza-urbana/pev.html" target="_blank" rel="noopener">CMTU, página dos PEVs</a>; <a href="https://portal.londrina.pr.gov.br/fiscalizacao-ambiental-sema" target="_blank" rel="noopener">SEMA, fiscalização ambiental</a>.</p>
""",
    "cambira": """<h2 id="bairros">Dias da coleta seletiva por setor em Cambira</h2>
<p>A coleta seletiva de recicláveis em Cambira é feita de porta em porta pela ASCAMAR, a associação de catadores da cidade, em parceria com a Prefeitura. A cidade é dividida em quatro setores:</p>
<table class="tabela"><thead><tr><th>Setor</th><th>Dias</th><th>Onde</th></tr></thead><tbody>
<tr><td>Verde</td><td>Segunda e quarta</td><td>Parque Industrial, Pérola, São José, Danielle, Centro, Vila Formosa, São Francisco e outros</td></tr>
<tr><td>Vermelho</td><td>Terça e quinta</td><td>Jardim Tiradentes, Jardim das Flores, Jardim Brasil, Jardim Primavera, Jardim Sanchez e outros</td></tr>
<tr><td>Amarelo</td><td>Todos os dias</td><td>Área comercial das avenidas Brasil, Belo Horizonte e Canadá</td></tr>
<tr><td>Azul</td><td>Sexta-feira</td><td>Distrito de Sete de Maio</td></tr>
</tbody></table>
<p>Atenção: este cronograma foi publicado pela Prefeitura em fevereiro de 2021. Confirme os dias pelo telefone da Prefeitura, <a href="tel:+554334368000">(43) 3436-8000</a>.</p>""",
}

# Informações próprias de um serviço numa cidade (fonte oficial informada pela Jen): (html, perguntas frequentes extras).
LOCAL_SERVICO = {
    ("londrina", "cacamba-de-entulho"): ("""<h2>Caçamba na rua precisa de autorização da CMTU</h2>
<p>Em Londrina, a caçamba só pode ficar em área pública (rua ou calçada) com autorização da Companhia Municipal de Trânsito e Urbanização (CMTU). O pedido é feito em nome da <b>empresa que aluga a caçamba</b>, pelo sistema SEI da prefeitura. Antes de contratar, combine com a empresa quem vai pedir a autorização.</p>
<ul class="lista-texto">
<li><b>Quem pode pedir:</b> pessoa física ou jurídica de Londrina.</li>
<li><b>Documento:</b> formulário próprio, com nome, RG, CPF, telefone, endereço completo e e-mail, preenchido de forma clara e completa.</li>
<li><b>Vaga:</b> a CMTU avalia se há vaga no local pedido.</li>
<li><b>Prazo:</b> primeira resposta em até 48 horas, por ordem de protocolo.</li>
<li><b>Taxa:</b> há taxa, reajustada todo ano.</li>
</ul>
<p><a class="pq-btn" href="https://servicos.londrina.pr.gov.br/Servico/Details/50?banner=true" target="_blank" rel="noopener">Ver o serviço na Prefeitura de Londrina ↗</a></p>""",
     [("Precisa de autorização para colocar caçamba na rua em Londrina?",
       "Sim. Caçamba em rua ou calçada precisa de autorização da CMTU, pedida pelo sistema SEI da prefeitura em nome da empresa que aluga a caçamba. A primeira resposta sai em até 48 horas e há taxa.")]),
}

# Regras locais por cidade e categoria.
DICAS_LOCAIS = {
    # Fonte: publicação do Instituto Ambiental de Maringá com a Secretaria de Limpeza Urbana (18/08/2026); aprovado pela Jen em 26/12/2026
    ("maringa", "entulho"): "Em Maringá, a prefeitura não coleta entulho de obra (tijolo, piso, cimento, gesso, vaso sanitário). Contrate uma empresa de caçamba ou transporte, ou pergunte antes à empresa se recebe pequena quantidade. Dúvidas: Instituto Ambiental de Maringá, (44) 3293-8777.",
}

FONTES_LOCAIS = {
    ("maringa", "entulho"): ("publicação do Instituto Ambiental de Maringá e da Secretaria de Limpeza Urbana, de 18/08/2026", "https://www.instagram.com/p/DcMJkJ5SQT2/"),
}

REGRAS_LOCAIS = {
    ("rolandia", "entulho"): "Em Rolândia, é grande gerador de entulho quem gera mais de 1 metro cúbico (m³) a cada 30 dias, ou faz construção a partir de 300 m², reforma a partir de 100 m² ou demolição a partir de 50 m². O recolhimento de galhadas e volumosos da prefeitura não leva entulho.",
    ("rolandia", "moveis-e-volumosos"): "Em Rolândia, a prefeitura recolhe sofás, móveis e eletrodomésticos da linha branca (geladeira, fogão) por bairro, em calendário mensal. Dúvidas: (43) 3255-4742 ou (43) 3156-0333.",
    ("rolandia", "poda-e-galhos"): "Em Rolândia, a prefeitura recolhe galhos e restos de jardinagem por bairro, em calendário mensal. Dúvidas: (43) 3255-4742 ou (43) 3156-0333.",
    ("mandaguari", "entulho"): 'Em Mandaguari, o pequeno gerador pode levar até 1 m³ de entulho a cada 30 dias aos locais indicados pela prefeitura, com os resíduos classe A (concreto, tijolo, areia) separados dos de classe C (os que ainda não têm reciclagem viável) (Lei Municipal nº 4.419/2025, art. 37). Caçambas podem ficar no máximo 72 horas na via pública (Lei Municipal nº 450/1999). Quem gera muito entulho precisa de Plano de Gerenciamento de Resíduos da Construção Civil (PGRCC).',
    ("mandaguari", "moveis-e-volumosos"): 'Em Mandaguari, a prefeitura recebe até 0,5 m³ de móveis e volumosos do pequeno gerador a cada 30 dias. Acima disso, pode cobrar uma taxa (preço público) (Lei Municipal nº 4.419/2025, art. 36). Agende com a Secretaria de Obras antes de deixar na calçada.',
    ("mandaguari", "*"): "Em Mandaguari, empresas obrigadas a ter PGRS precisam apresentá-lo para obter alvará e certidões municipais (Lei Municipal nº 4.419/2025, art. 17 e 18).",
    ("cambe", "moveis-e-volumosos"): "Em Cambé, a prefeitura recolhe de graça móveis velhos e sucatas, até 1 metro cúbico (m³). A coleta passa por bairro, em cronograma publicado toda semana no site da Secretaria de Agricultura e Meio Ambiente (mambiente.cambe.pr.gov.br). Acima de 1 m³, quem gerou o resíduo paga e providencia o destino. Dúvidas: (43) 3174-2895.",
    ("cambe", "poda-e-galhos"): "Em Cambé, a prefeitura recolhe de graça galhos e poda, até 1 metro cúbico (m³), por bairro, em cronograma publicado toda semana no site da Secretaria de Agricultura e Meio Ambiente (mambiente.cambe.pr.gov.br). Acima de 1 m³, a coleta não leva, mas você pode levar direto ao aterro municipal. Dúvidas: (43) 3174-2895.",
    ("cambe", "entulho"): "Em Cambé, o pequeno gerador pode levar até 1 metro cúbico (m³) de entulho por obra ao aterro municipal, separado e sem gesso, amianto, tinta ou solvente. Acima disso, quem gerou o entulho contrata caçamba ou empresa licenciada e precisa de Plano de Gerenciamento de Resíduos da Construção Civil (PGRCC). Desde 2023 o aterro não recebe caçambas de empresas. Dúvidas: (43) 3174-2895.",
    ("cambe", "reciclaveis"): "Em Cambé, a coleta seletiva é feita pelas cooperativas, em roteiro semanal por bairro. Separe os recicláveis limpos e secos no saco de ráfia entregue pela cooperativa e coloque na calçada no dia da coleta. A cooperativa não recebe isopor, espuma, espelho, embalagem metalizada (de bolacha e salgadinho), pilhas, fralda, papel higiênico nem restos de comida.",
    ("cambe", "residuos-de-saude"): "Em Cambé, a prefeitura só recolhe o resíduo de saúde das unidades públicas. Clínicas, consultórios e farmácias particulares precisam de Plano de Gerenciamento de Resíduos de Serviços de Saúde (PGRSS) e de empresa licenciada para coleta e tratamento.",
    ("londrina", "entulho"): "Em Londrina, os pontos de entrega da prefeitura (PEVs) recebem de graça até 1 metro cúbico (m³) por pessoa por mês, cerca de 8 carrinhos de pedreiro. Leve documento com foto e o resíduo separado. Gesso e telha de amianto não são aceitos. Caçamba na rua precisa de autorização da CMTU, pedida pela empresa que aluga.",
    ("londrina", "poda-e-galhos"): "Em Londrina, os pontos de entrega da prefeitura (PEVs) das zonas Norte e Sul recebem de graça até 1 metro cúbico (m³) de poda por pessoa por mês. O PEV Zona Leste não recebe poda. Leve documento com foto.",
}

SERV_CONT = {}  # cidade -> serviço -> nº de empresas (para a página do PGRS)
ORDEM_STATUS = {"valida": 0, "vencendo": 1, "publico": 2, "entrega": 2, "vencida": 3, "nao_localizada": 4}
EMPRESA_TOKENS = ["ltda", " me", "eireli", "s/a", " sa", "epp", "coop", "associa", "ong ", "programa", "pev ",
                  "cmtu", "prefeitura", "projeto", "central", "ambiental", "comerc", "industr", "recicla",
                  "estopa", "catador", "supermercado", "farmacia", "magazine", "eletro", "vigilancia", "almoxarifado"]


def norm(txt):
    txt = unicodedata.normalize("NFD", txt or "")
    return "".join(c for c in txt if unicodedata.category(c) != "Mn").lower()


def esc(txt):
    return html.escape(txt or "", quote=True)


def data_br(txt):
    try:
        t = txt.strip()
        return datetime.strptime(t, "%Y/%m/%d" if re.match(r"^\d{4}/", t) else "%d/%m/%Y").date()
    except (ValueError, AttributeError):
        return None


def categorias_do_ponto(p):
    # "não perigosos" não é Classe I: troca antes de procurar "perigos"
    texto = re.sub(r"\bnao[ -]perigos\w*", "classe ii", norm(p["Resíduos aceitos"]))
    achadas = []
    for slug, _, _, chaves in CATEGORIAS:
        if any(c in texto for c in chaves):
            achadas.append(slug)
    # Classe I (sem confundir com Classe II)
    classe = re.sub(r"\bnao[ -]perigos\w*", "classe ii", norm(p["Classe NBR 10004"] + " " + p["Resíduos aceitos"]))
    if p["Tipo de ponto"] not in ("Coleta e transporte", "Tratamento/destinação final"):
        return achadas
    if re.search(r"classes? i\b(?! ?i)|classe i a|classes i e|hospitalar", classe) and "residuos-perigosos" not in achadas:
        achadas.append("residuos-perigosos")
    if re.search(r"classes? ii|classe ii", classe) and "residuos-classe-ii" not in achadas:
        achadas.append("residuos-classe-ii")
    return achadas


def status_licenca(p):
    tipo_ponto = p["Tipo de ponto"]
    validade = data_br(p["Validade licença"])
    # Ponto de entrega em loja (farmácia, mercado): só mostra a licença quando está válida.
    # Vencida ou vencendo aparece como ponto de entrega comum (decisão da Jen, 11/12/2026);
    # a licença de balcão (quase sempre DLAM) não diz se o ponto recebe o resíduo.
    if tipo_ponto == "PEV privado" and (not validade or (validade - HOJE).days < 60):
        return "entrega", None
    if validade:
        if validade < HOJE:
            return "vencida", validade
        if (validade - HOJE).days < 60:
            return "vencendo", validade
        return "valida", validade
    if tipo_ponto in ("PEV público", "Programa logística reversa"):
        return "publico", None
    if tipo_ponto == "PEV privado":
        return "entrega", None  # farmácia, mercado, loja: só recebe e repassa; licença não se aplica ao balcão
    return "nao_localizada", None


def pessoa_fisica(p):
    if p["CNPJ"].strip():
        return False
    # loja, farmácia, shopping e ponto público de entrega são estabelecimentos abertos ao público: o endereço aparece
    if p.get("Tipo de ponto", "") in ("PEV privado", "PEV público"):
        return False
    nome = " " + norm(p["Nome"]) + " "
    return not any(t in nome for t in EMPRESA_TOKENS)


def selo_licenca(p):
    st, validade = status_licenca(p)
    verif = p["Data verificação"].strip() or "data não registrada"
    tipo = p["Tipo licença"].strip()
    num = p["Nº licença"].strip()
    orgao = p["Órgão licença"].strip().replace("SEMA- Londrina", "SEMA Londrina")
    ident = " ".join(x for x in [tipo, num] if x)
    if orgao:
        ident = f"{ident} ({orgao})" if ident else orgao
    aviso_lp = " É licença prévia ou de instalação: ainda não permite que a empresa funcione." if tipo.upper() in ("LP", "LI", "LI-A") else ""
    if st == "valida":
        return "ok", f"Licença ambiental {ident} válida até {validade:%d/%m/%Y}.{aviso_lp}"
    if st == "vencendo":
        return "alerta", f"Licença ambiental {ident} vence em {validade:%d/%m/%Y}.{aviso_lp}"
    if st == "vencida":
        return "alerta", f"Licença ambiental {ident} venceu em {validade:%d/%m/%Y}. Renovação não localizada nas bases consultadas em {verif}."
    if st == "publico":
        if p["Tipo de ponto"] == "Programa logística reversa":
            return "neutro", "Programa de logística reversa."
        return "neutro", "Serviço público municipal."
    if st == "entrega":
        return "neutro", "Ponto de entrega: o estabelecimento recebe o material e repassa para o programa ou a empresa de destinação."
    return "aviso", f"Licença ambiental não localizada nas bases consultadas em {verif}."


def aviso_cnpj(p):
    obs = norm(p["Obs"])
    m = re.search(r"cnpj (inapto|inapta|baixado|baixada|suspenso|suspensa) na receita(?: federal)? (desde|em) (\d{2}/\d{2}/\d{4})", obs)
    if m:
        sit = {"inapta": "inapto", "baixada": "baixado", "suspensa": "suspenso"}.get(m.group(1), m.group(1))
        return f"CNPJ {sit} na Receita Federal " + (f"desde {m.group(3)}." if m.group(2) == "desde" else f"(consulta em {m.group(3)}).")
    return ""


def obs_publica(p):
    if p["Tipo de ponto"] in ("PEV público", "PEV privado", "Cooperativa/associação", "Programa logística reversa"):
        o = p["Obs"].strip()
        bloqueios = ["so no ctf", "pedir licenca", "sem licenca", "cnpj", "divergente", "confirm", "conferir", "coordenada"]
        if o and not any(b in norm(o) for b in bloqueios):
            return o
    return ""


def _ajustes():
    """Ajustes automáticos da revisão mensal (dados/ajustes.csv): ocultar, aviso de CNPJ e licença renovada."""
    arq = Path(__file__).resolve().parent.parent / "dados" / "ajustes.csv"
    out = {}
    if arq.exists():
        with open(arq, encoding="utf-8") as f:
            for a in csv.DictReader(f):
                out.setdefault(a["ID"], []).append(a)
    return out


def ocultados():
    """CNPJs que o titular pediu para ocultar: linhas de coleta/recusados.csv com Motivo começando em "Ocultado"."""
    arq = RAIZ / "coleta" / "recusados.csv"
    if not arq.exists():
        return set()
    with open(arq, encoding="utf-8") as f:
        return {re.sub(r"\D", "", r["CNPJ"]) for r in csv.DictReader(f)
                if (r.get("Motivo") or "").strip().lower().startswith("ocultado") and re.sub(r"\D", "", r["CNPJ"])}


def carregar():
    with open(CSV, newline="", encoding="utf-8") as f:
        pontos = [p for p in csv.DictReader(f) if (p.get("ID") or "").strip()]
    # coluna Situação: em vez de apagar linhas, marcar removido / duplicado / fechado (vazio = ativo)
    pontos = [p for p in pontos if norm(p.get("Situação") or "ativo") in ("ativo", "")]
    # empresa que pediu para ser ocultada (LGPD) fica fora mesmo se a Situação não foi mudada na planilha
    oc = ocultados()
    pontos = [p for p in pontos if re.sub(r"\D", "", p.get("CNPJ") or "") not in oc]
    # nunca publicar CPF (11 dígitos soltos) nem o número do MEI no começo do nome
    for p in pontos:
        p["Nome"] = re.sub(r"\s*\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b\s*", " ", re.sub(r"^\d{2}\.\d{3}\.\d{3}\s+", "", p["Nome"])).strip()
    aj = _ajustes()
    for p in pontos:
        for a in aj.get(p["ID"], []):
            if a["Campo"] == "ocultar":
                p["_ocultar"] = True
            elif a["Campo"] == "aviso_cnpj":
                if "cnpj" not in (p.get("Obs") or "").lower():
                    p["Obs"] = ((p.get("Obs") or "") + " " + a["Valor"].replace("(consulta em", "em").replace(")", "") + ".").strip()
            elif a["Campo"] in p:
                p[a["Campo"]] = a["Valor"]
    # Obs começando com "Ainda não está em funcionamento" tira o ponto do site até a Jen mudar a planilha
    # Regra da Jen (02/11/2026): CNPJ baixado sai; inapto/suspenso sai depois de 6 meses (data "desde" da Receita)
    for p in pontos:
        m = re.search(r"cnpj (inapt|baixad|suspens)\w* na receita(?: federal)? desde (\d{2}/\d{2}/\d{4})", norm(p.get("Obs") or ""))
        if m:
            desde = data_br(m.group(2))
            if m.group(1) == "baixad" or (desde and (HOJE - desde).days >= 180):
                p["_ocultar"] = True
    pontos = [p for p in pontos if not p.get("_ocultar")
              and not (p.get("Obs") or "").strip().lower().startswith("ainda não está em funcionamento")]
    for p in pontos:
        for k in p:
            p[k] = (p[k] or "").strip()
        p["_cats"] = categorias_do_ponto(p)
        p["_cidades"] = {norm(c).strip().replace(" ", "-") for c in p["Municípios atendidos"].split(";") if c.strip()}
        p["_status"] = status_licenca(p)[0]
        try:
            p["_lat"], p["_lng"] = float(p["Lat"].replace(",", ".")), float(p["Lng"].replace(",", "."))
        except ValueError:
            p["_lat"] = p["_lng"] = None
            c = COORD_CACHE.get(p["ID"])  # coordenada achada pela ação semanal (dados/coordenadas.csv)
            if c and c.get("Endereço usado") == p["Endereço"]:
                p["_lat"], p["_lng"] = float(c["Lat"]), float(c["Lng"])
    return pontos


def _cache_coord():
    arq = Path(__file__).resolve().parent.parent / "dados" / "coordenadas.csv"
    if not arq.exists():
        return {}
    with open(arq, encoding="utf-8") as f:
        return {r["ID"]: r for r in csv.DictReader(f) if r.get("Lat")}


COORD_CACHE = _cache_coord()


CSS_LINK = '<link rel="stylesheet" href="{raiz}residuos/estilo.css">'
FONTES = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
          '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
          '<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Source+Sans+3:wght@400;500;600&display=swap" rel="stylesheet">')


def compartilhar(url, titulo):
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(titulo.split(" | ")[0], safe="")
    redes = [("WhatsApp", f"https://wa.me/?text={t}%20{u}"),
             ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
             ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}"),
             ("Telegram", f"https://t.me/share/url?url={u}&text={t}"),
             ("X", f"https://twitter.com/intent/tweet?url={u}&text={t}"),
             ("E-mail", f"mailto:?subject={t}&body={u}")]
    links = "".join(f'<a href="{h}" target="_blank" rel="noopener">{n}</a>' for n, h in redes)
    return (f'<section class="compartilhar" aria-label="Compartilhar esta página"><p>Conhece alguém que precisa descartar algo? Compartilhe esta página</p>'
            f'<div class="compartilhar-bt"><button type="button" class="nativo" hidden>Compartilhar…</button>{links}'
            f'<button type="button" class="copiar" data-url="{esc(url)}">Copiar link</button></div></section>'
            '<script>(function(){var s=document.currentScript.previousElementSibling,n=s.querySelector(".nativo"),c=s.querySelector(".copiar");'
            'if(navigator.share){n.hidden=false;n.onclick=function(){navigator.share({title:document.title,url:c.dataset.url}).catch(function(){})}}'
            'c.onclick=function(){(navigator.clipboard?navigator.clipboard.writeText(c.dataset.url):Promise.reject()).then(function(){c.textContent="Link copiado ✓"},function(){prompt("Copie o link:",c.dataset.url)})}})();</script>')


def artigo(html_pg, raiz, leia=()):
    """Páginas de leitura (coleta, guias): data e tempo de leitura, perguntas abertas e 'Leia também'."""
    ini, fim = html_pg.find("<main>"), html_pg.find("</main>")
    texto = re.sub(r"<[^>]+>", " ", html_pg[ini:fim])
    minutos = max(1, round(len(texto.split()) / 200))
    byline = f'<p class="byline">Atualizado em {HOJE:%d/%m/%Y} · Leitura de {minutos} min</p>'
    html_pg = html_pg.replace("</h1>", "</h1>\n" + byline, 1).replace("<details>", "<details open>")
    if leia:
        G = site_desvia.G
        cards = "".join(f'<li><a href="{raiz}guias/{s}/"><b>Como descartar {esc(G_NOMES.get(s, s))}</b>'
                        f'<span>{esc(G.GUIAS[s]["intro"][:110].rsplit(" ", 1)[0])}…</span></a></li>'
                        for s in leia if s in G.GUIAS)
        html_pg = html_pg.replace("</main>", f'<section class="leia"><h2>Leia também</h2><ul>{cards}</ul></section>\n</main>', 1)
    return html_pg.replace("<main>", '<main class="artigo">', 1)



PRIORIDADE_GUIAS = ["eletronicos", "pilhas-e-baterias", "medicamentos", "oleo-de-cozinha",
                    "moveis-e-volumosos", "entulho", "lampadas", "texteis"]
_GUIAS_TOPO = None


def guias_topo(n=8):
    """Os guias mais procurados: visitas às páginas de resíduo (metricas/paginas-residuo.csv)
    mais um peso fixo para a ordem padrão, para a lista não mudar toda semana."""
    global _GUIAS_TOPO
    if _GUIAS_TOPO is None:
        vis = {}
        try:
            with open(RAIZ / "metricas" / "paginas-residuo.csv", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    vis[r["residuo"]] = vis.get(r["residuo"], 0) + int(r["visitas"] or 0)
        except (OSError, ValueError, KeyError):
            pass
        nomes = {s: c for s, _, c, _ in CATEGORIAS}
        def nota(sl):
            pr = len(PRIORIDADE_GUIAS) - PRIORIDADE_GUIAS.index(sl) if sl in PRIORIDADE_GUIAS else 0
            return vis.get(sl, 0) + 3 * pr
        cand = [s for s in nomes if (RAIZ / "guias" / s).exists() or s in PRIORIDADE_GUIAS]
        _GUIAS_TOPO = [(s, nomes[s]) for s in sorted(cand, key=lambda s: -nota(s))[:n]]
    return _GUIAS_TOPO


def menu_guias(raiz, classe, rotulo, extra=False):
    itens = "".join(f'<a href="{raiz}guias/{s}/">{esc(nm)}</a>' for s, nm in guias_topo())
    itens = f'<a class="m-dest" href="{raiz}guias/como-separar-o-lixo/">Como separar o lixo</a>' + itens
    total = len([s for s, _, _, _ in CATEGORIAS])
    mais = (f'<a class="m-sep" href="{raiz}residuos/">Cidades</a>'
            f'<a href="{raiz}empresas/">Para empresas</a><a href="{site_desvia.CADASTRO}" target="_blank" rel="noopener">Cadastre sua empresa</a>') if extra else ""
    aria = ' aria-label="Menu"' if extra else ""
    tit = '<span class="m-tit">Guias mais procurados</span>' if extra else ""
    return (f'<details class="{classe}"><summary{aria}>{rotulo}</summary><div class="m-drop">{tit}{itens}'
            f'<a class="m-todos" href="{raiz}guias/">Ver todos os {total} guias</a>{mais}</div></details>')


def menu_cidade(url):
    m = re.search(r"/residuos/([a-z-]+)/", url or "")
    atual = m.group(1) if m and m.group(1) in CIDADES else ""
    ops = ('<option value="">Cidade</option>' if not atual else "") + "".join(
        f'<option value="{c}"{" selected" if c == atual else ""}>{esc(n)}</option>' for c, n in sorted(CIDADES.items(), key=lambda x: norm(x[1])))
    return f'<select class="cid-sel" data-cid-sel aria-label="Escolher cidade">{ops}</select>'



def cabecalho(raiz, url):
    return (f'<header><nav><a class="logo" href="{raiz or "./"}">♻ <i class="lp">Projeto </i><span>Desvia</span></a><div class="menu">'
            f'{menu_cidade(url)}{menu_guias(raiz, "m-guias", "Guias")}'
            f'<a class="menu-emp" href="{raiz}empresas/"><i class="lp">Para&nbsp;</i>empresas</a>{menu_guias(raiz, "m-mob", "☰", extra=True)}</div></nav></header>')


JS_MENU = ('<script>(function(){var s=document.querySelector("[data-cid-sel]");if(s)s.addEventListener("change",function(){var c=s.value;if(!c)return;'
           'var m=location.pathname.match(/\\/residuos\\/[^\\/]+\\/(.*)$/),r=m?m[1]:"",base="/residuos/"+c+"/";if(!r){location.href=base;return}'
           'fetch(base+r,{method:"HEAD"}).then(function(x){location.href=x.ok?base+r:base}).catch(function(){location.href=base})});'
           'document.addEventListener("click",function(e){document.querySelectorAll(".menu details[open]").forEach(function(d){if(!d.contains(e.target))d.removeAttribute("open")})})})();</script>')


OFERTA_CSS = (".oferta{background:#F3F8F4;border:1.5px solid #2E8B57;border-radius:12px;padding:20px 22px;margin:28px 0;font-family:inherit}"
              ".oferta h2{margin:6px 0 8px}.oferta ol{padding-left:1.3em;margin:10px 0}.oferta li{margin:6px 0;line-height:1.5}"
              ".oferta .oferta-pgrs{font-size:.92rem;color:#3d4f44}.oferta .pq-tag{font-size:.8rem;color:#2E6B4A;font-weight:700}"
              ".oferta-btn{display:inline-block;background:#155E45;color:#fff !important;font-weight:700;padding:12px 18px;border-radius:8px;text-decoration:none;margin-top:6px}"
              ".oferta-btn:hover{background:#0f4a36}.oferta-wrap{max-width:900px;margin:0 auto;padding:0 16px}")

def atualizar_menu_placa():
    """A página de placas é feita à mão: troca só o cabeçalho pelo menu do site, com o CSS do menu junto."""
    arq = RAIZ / "placa-de-coleta-seletiva" / "index.html"
    if not arq.exists():
        return
    css = (RAIZ / "gerador" / "estilo.css").read_text(encoding="utf-8")
    regras, media, dentro = [], None, []
    sel_ok = re.compile(r"\s*(header(\s|\{)|header nav|\.logo|\.menu|i\.lp)")
    for linha in css.splitlines():
        if media is None and linha.startswith("@media") and linha.rstrip().endswith("{"):
            media, dentro = linha, []
        elif media is not None and linha.strip() == "}":
            if dentro:
                regras.append(media + "\n" + "\n".join(dentro) + "\n}")
            media = None
        elif media is not None:
            if sel_ok.match(linha) and "menu-cta" not in linha:
                dentro.append(linha)
        elif sel_ok.match(linha) and "menu-cta" not in linha and "{" in linha:
            regras.append(linha)
    regras.append(".menu summary, .menu > a, .menu .menu-emp { white-space: nowrap; }")
    regras.append("@media print { header, .menu, .oferta-wrap, #implantacao, #cookies { display: none !important; } }")
    estilo = "\n".join(regras).replace("var(--verde-claro)", "#2E8B57").replace("var(--verde)", "#155E45")
    bloco_html = f'<!--menu-desvia--><style>{estilo}</style>{cabecalho("../", "")}{JS_MENU}<!--/menu-desvia-->'
    h = arq.read_text(encoding="utf-8")
    oferta = f'<!--oferta-desvia--><style>{OFERTA_CSS}</style><div class="oferta-wrap">{site_desvia.oferta_implantacao("placa")}</div><!--/oferta-desvia-->'
    if "<!--oferta-desvia-->" in h:
        h = re.sub(r"<!--oferta-desvia-->.*?<!--/oferta-desvia-->", lambda m: oferta, h, count=1, flags=re.S)
    else:
        h = h.replace('<footer class="seo-footer">', oferta + '\n<footer class="seo-footer">', 1)
    if "<!--menu-desvia-->" in h:
        h = re.sub(r"<!--menu-desvia-->.*?<!--/menu-desvia-->", lambda m: bloco_html, h, count=1, flags=re.S)
    else:
        h = re.sub(r'<header class="dv-header">.*?</header>', lambda m: bloco_html, h, count=1, flags=re.S)
    arq.write_text(h, encoding="utf-8")


ICONES_REDES = {'WhatsApp': 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z', 'Facebook': 'M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z', 'LinkedIn': 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z', 'Telegram': 'M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z', 'X': 'M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z', 'E-mail': 'M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z'}


def compartilhar_v2(url, titulo):
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(titulo.split(" | ")[0], safe="")
    redes = [("WhatsApp", f"https://wa.me/?text={t}%20{u}"),
             ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
             ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}"),
             ("Telegram", f"https://t.me/share/url?url={u}&text={t}"),
             ("X", f"https://twitter.com/intent/tweet?url={u}&text={t}"),
             ("E-mail", f"mailto:?subject={t}&body={u}")]
    links = "".join(f'<a class="rede" href="{h}" target="_blank" rel="noopener" aria-label="Compartilhar no {n}" title="{n}"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="{ICONES_REDES[n]}"/></svg></a>' for n, h in redes)
    return (f'<section class="compartilhar" aria-label="Compartilhar esta página"><p>Conhece alguém que precisa descartar algo? Compartilhe esta página</p>'
            f'<div class="compartilhar-bt"><button type="button" class="nativo" hidden>Compartilhar…</button>{links}'
            f'<button type="button" class="copiar" data-url="{esc(url)}" aria-label="Copiar link" title="Copiar link"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg></button></div></section>'
            '<script>(function(){var s=document.currentScript.previousElementSibling,n=s.querySelector(".nativo"),c=s.querySelector(".copiar");'
            'if(navigator.share){n.hidden=false;n.onclick=function(){navigator.share({title:document.title,url:c.dataset.url}).catch(function(){})}}'
            'c.onclick=function(){(navigator.clipboard?navigator.clipboard.writeText(c.dataset.url):Promise.reject()).then(function(){c.title="Link copiado ✓";c.classList.add("ok")},function(){prompt("Copie o link:",c.dataset.url)})}})();</script>')


def util_pagina(url):
    """Pergunta "Esta página ajudou?" no fim das páginas de cidade e resíduo (medida com GoatCounter)."""
    if "/residuos/" not in url:
        return ""
    caminho = url.split("/residuos/", 1)[1].strip("/")
    if not caminho:
        return ""
    return (f'\n<section class="util" id="util" data-pg="{esc(caminho)}"><p><b>Esta página ajudou você a resolver?</b></p>'
            '<p class="util-bt"><button type="button" data-v="sim">Sim</button><button type="button" data-v="nao">Não</button></p>'
            f'<p class="util-ok" hidden></p><p class="util-nao" hidden>Conte o que faltou ou qual contato não funcionou, para corrigirmos: '
            f'<a href="{site_desvia.WHATSAPP}" target="_blank" rel="noopener" data-goatcounter-click="util-whatsapp">falar pelo WhatsApp</a>.</p></section>'
            '<script>document.getElementById("util").addEventListener("click",function(e){var b=e.target.closest("button[data-v]");if(!b)return;'
            'var s=this,v=b.getAttribute("data-v");try{window.goatcounter&&goatcounter.count&&goatcounter.count({path:"util/"+s.getAttribute("data-pg")+"/"+v,title:"util/"+v,event:true})}catch(x){}'
            's.querySelector(".util-bt").hidden=true;var o=s.querySelector(".util-ok");o.textContent="Obrigado pela resposta!";o.hidden=false;'
            'if(v==="nao")s.querySelector(".util-nao").hidden=false;});</script>')


def pagina(titulo, descricao, url, raiz, corpo, jsonld, mapa=False, v2=False):
    leaflet = ('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">'
               '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin="" defer></script>'
               '<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css" integrity="sha256-YU3qCpj/P06tdPBJGPax0bm6Q1wltfwjsho5TR4+TYc=" crossorigin="">'
               '<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js" integrity="sha256-Hk4dIpcqOSb0hZjgyvFOP+cEmDXUKKNE/tT542ZbNQg=" crossorigin="" defer></script>') if mapa else ""
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="{"#F3EEDF" if v2 else "#155E45"}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="text/markdown" title="llms.txt" href="{BASE_URL}/llms.txt">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="pt_BR">
{f'<meta http-equiv="origin-trial" content="{ORIGIN_TRIAL}">' if ORIGIN_TRIAL else ""}
{FONTES_V2 if v2 else FONTES}
{CSS_LINK.format(raiz=raiz).replace("estilo.css","estilo-v2.css") if v2 else CSS_LINK.format(raiz=raiz)}
{leaflet}
{ld}
{f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}var _ok=false;try{{_ok=localStorage.getItem("desvia-cookies")==="sim"}}catch(e){{}}gtag("consent","default",{{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:_ok?"granted":"denied"}});gtag("js",new Date());gtag("config","{GA4}");function desviaGA(){{gtag("consent","update",{{analytics_storage:"granted"}})}}</script>' if GA4 else ""}
</head>
<body>
{cabecalho_v2(raiz, url) if v2 else cabecalho(raiz, url)}
<main>
{corpo}{util_pagina(url)}
</main>
{compartilhar_v2(url, titulo) if v2 else compartilhar(url, titulo)}
<footer><p>O Desvia reúne, em uma só busca, dados públicos do Instituto Água e Terra (IAT), do Cadastro Técnico Federal do Ibama e das prefeituras. A situação da licença vale para a data da consulta, mostrada em cada empresa. Para ter certeza, consulte o órgão ambiental.</p>
<nav class="rodape-links" aria-label="Rodapé">
  <div><b>Desvia</b><a href="{raiz}">Buscar onde descartar</a><a href="{raiz}guias/">Guias por resíduo</a><a href="{raiz}empresas/">Para empresas</a><a href="{raiz}sobre/">Sobre o Desvia</a><a href="{raiz}privacidade/">Cookies e privacidade</a></div>
{"" if v2 else '  <div><b>Cidades</b>' + "".join(f'<a href="{raiz}residuos/{c}/">{esc(n)}</a>' for c, n in CIDADES.items()) + '</div>'}
  <div><b>Contato</b><a href="{site_desvia.WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a><a href="{site_desvia.CADASTRO}" target="_blank" rel="noopener">Cadastre sua empresa</a></div>
</nav>{('<p class="rod-cidades"><b>Cidades:</b> ' + " · ".join(f'<a href="{raiz}residuos/{c}/">{esc(n)}</a>' for c, n in CIDADES.items()) + '</p>') if v2 else ""}<p class="rod-mawe">O Desvia é mantido pela <a href="https://projetomawe.com.br/" target="_blank" rel="noopener" data-goatcounter-click="mawe-rodape">Mawé</a>, consultoria ambiental. Nenhuma empresa paga para aparecer na lista.</p>{'<div class="rod-marca" aria-hidden="true">desvia</div>' if v2 else ""}</footer>
{f'''<div id="cookies" class="cookies" hidden role="dialog" aria-label="Aviso de cookies"><p><b>Podemos medir sua visita?</b>Usamos o Google Analytics só para saber como o site é usado e melhorar o Desvia. Sem anúncios. <a href="{raiz}privacidade/">Saiba mais</a></p><div class="cookies-bt"><button type="button" data-c="nao">Recusar</button><button type="button" data-c="sim" class="cookies-ok">Aceitar</button></div></div>
<script>document.addEventListener("click",function(e){{var b=e.target.closest("[data-copiar]");if(!b)return;var t=b.getAttribute("data-copiar");(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){{b.classList.add("copiado");b.title="Copiado";setTimeout(function(){{b.classList.remove("copiado");b.title="Copiar"}},1500)}}).catch(function(){{}})}});</script>
<script>document.addEventListener("click",function(e){{var c=e.target.closest("article.ponto");if(!c)return;var a=e.target.closest("a,button");if(!a)return;var h=a.getAttribute("href")||"",k=a.hasAttribute("data-copiar")?"copiar":/^tel:/.test(h)?"ligar":/google\\.com\\/maps/.test(h)?"rota":a.hasAttribute("data-ver")?"mapa":a.classList.contains("informar")?"informar":/docs\\.google\\.com\\/forms/.test(h)?"confirmar":/^mailto:/.test(h)?"email":/wa\\.me/.test(h)?"whatsapp":/^http/.test(h)?"site":"";if(!k)return;var id=(c.getAttribute("data-id")||c.id||"").replace(/^[pv]-/,"").toUpperCase();try{{window.goatcounter&&goatcounter.count&&goatcounter.count({{path:"ponto/"+id+"/"+k,title:"ponto/"+id+"/"+k,event:true}})}}catch(x){{}}}});</script>
<script>(function(){{var b=document.getElementById("cookies");if(!b)return;var v=null;try{{v=localStorage.getItem("desvia-cookies")}}catch(e){{}}if(!v)b.hidden=false;b.addEventListener("click",function(e){{var c=e.target.getAttribute("data-c");if(!c)return;try{{localStorage.setItem("desvia-cookies",c)}}catch(x){{}}b.hidden=true;if(c==="sim"&&window.desviaGA)desviaGA()}});document.querySelectorAll("[data-cookies-abrir]").forEach(function(a){{a.addEventListener("click",function(ev){{ev.preventDefault();b.hidden=false}})}})}})();</script>''' if GA4 else ""}
{f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>' if GOATCOUNTER else ""}
<script>(function(){{var s=document.querySelector("[data-cid-sel]");if(!s)return;s.addEventListener("change",function(){{var c=s.value;if(!c)return;var m=location.pathname.match(/\/residuos\/[^\/]+\/(.*)$/),r=m?m[1]:"",base="/residuos/"+c+"/";if(!r){{location.href=base;return}}fetch(base+r,{{method:"HEAD"}}).then(function(x){{location.href=x.ok?base+r:base}}).catch(function(){{location.href=base}})}});document.addEventListener("click",function(e){{document.querySelectorAll(".menu details[open]").forEach(function(d){{if(!d.contains(e.target))d.removeAttribute("open")}})}})}})();</script>
</body>
</html>
"""


FONTES_V2 = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
          '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
          '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600..800&family=DM+Mono:wght@500&family=Source+Sans+3:wght@400;500;600&display=swap" rel="stylesheet">')


def cabecalho_v2(raiz, url):
    return (f'<header><nav><a class="logo" href="{raiz or "./"}" aria-label="desvia, página inicial"><svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="17" fill="#CFF36B" stroke="#0D2A21" stroke-width="3"/><path d="M8 26C14 10 22 30 32 14" fill="none" stroke="#0D2A21" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="1 6"/></svg>desvia</a><div class="menu">'
            f'{menu_cidade(url)}{menu_guias(raiz, "m-guias", "Guias")}'
            f'<a class="menu-emp" href="{raiz}empresas/"><i class="lp">Para&nbsp;</i>empresas</a>{menu_guias(raiz, "m-mob", "☰", extra=True)}</div></nav></header>')

ICONE_TEL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1z"/></svg>'
ICONE_COPIA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 1H4a2 2 0 0 0-2 2v14h2V3h12zm3 4H8a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2zm0 16H8V7h11z"/></svg>'


def linha_telefone(tel):
    """Telefone numa linha só: ícone, número, copiar e ligar (o número não se repete num botão)."""
    dig = re.sub(r"\D", "", tel)
    if len(dig) in (10, 11) and not dig.startswith("0"):
        tel = f"({dig[:2]}) {dig[2:-4]}-{dig[-4:]}"
    if len(dig) < 10:
        return f'<p class="tel-linha">{ICONE_TEL}<span>{esc(tel)}</span></p>'
    return (f'<p class="tel-linha">{ICONE_TEL}<a href="tel:+55{dig}">{esc(tel)}</a>'
            f'<button type="button" class="tel-bt" data-copiar="{esc(tel)}" aria-label="Copiar o telefone {esc(tel)}" title="Copiar">{ICONE_COPIA}</button>'
            f'<a class="tel-bt" href="tel:+55{dig}" aria-label="Ligar para {esc(tel)}" title="Ligar">{ICONE_TEL}</a></p>')


def cartao(p, cidade_slug):
    cls, texto_lic = selo_licenca(p)
    partes = [f'<article class="ponto" id="{esc(p["ID"].lower())}">',
              f'<h3>{esc(p["Nome"])}</h3>',
              f'<p class="tipo">{esc(p["Tipo de ponto"])} · {esc(p["Serviço"])}</p>',
              f'<p class="residuos">{esc(p["Resíduos aceitos"])}</p>']
    local = p["Município sede"]
    if p["Endereço"] and not pessoa_fisica(p) and not p["Endereço"].startswith("www."):
        local = f'{p["Endereço"]}, {local}' if local else p["Endereço"]
    if local:
        fora = "" if norm(p["Município sede"]).replace(" ", "-") == cidade_slug or not p["Município sede"] else ""
        partes.append(f'<p class="local">{esc(local)}{fora}</p>')
    for i, tel in enumerate(t.strip() for t in p["Telefone"].split("/") if t.strip()):
        partes.append(linha_telefone(tel))
    site = p["Site/rede"] or (p["Endereço"] if p["Endereço"].startswith("www.") else "")
    if site:
        href = site if site.startswith("http") else ("mailto:" + site if "@" in site else "https://" + site)
        partes.append(f'<p class="contato"><a href="{esc(href)}" rel="nofollow noopener" target="_blank">{esc(site)}</a></p>')
    emp = p["Tipo de ponto"] in hub.EMPRESA_TIPOS
    ck, cf = hub.conferido(p, norm, aviso_cnpj)
    if emp:
        selos = []
        if p.get("_status") in ("valida", "vencendo"):
            selos.append('<span class="selo ok" title="Licença ambiental válida nas bases consultadas">Licença válida</span>')
        selos += [f'<span class="selo ok" title="Situação cadastral ativa na Receita Federal">{esc(c)}</span>' for c in ck]
        if cf:
            selos.append('<span class="selo ok" title="A própria empresa conferiu os dados">Confirmado pela empresa</span>')
        if selos:
            partes.append(f'<p class="selos-ponto">{"".join(selos)}</p>')
        if p["CNPJ"].strip():
            partes.append(f'<p class="doc">CNPJ {esc(p["CNPJ"].strip())}</p>')
    partes.append(f'<p class="licenca {cls}">{esc(texto_lic)}</p>')
    cnpj = aviso_cnpj(p)
    if cnpj:
        partes.append(f'<p class="licenca aviso">{esc(cnpj)}</p>')
    if emp:
        partes.append(f'<p class="conferido conf-ok">Dados confirmados pela empresa em {esc(cf)}.</p>' if cf else
                      '<p class="conferido conf-nao">A empresa ainda não confirmou estes dados. Ligue antes de levar.</p>')
    fo = hub.fonte_publica(p)
    if fo:
        partes.append(f'<p class="fonte">{esc(fo)}</p>')
    o = obs_publica(p)
    if o:
        partes.append(f'<p class="obs">{esc(o)}</p>')
    lat, lng = (p.get("Lat") or "").replace(",", "."), (p.get("Lng") or "").replace(",", ".")
    if lat and lng and not pessoa_fisica(p):
        partes.append(f'<p class="acoes"><a class="principal" href="https://www.google.com/maps/dir/?api=1&amp;destination={esc(lat)},{esc(lng)}" target="_blank" rel="noopener">Como chegar</a></p>')
    if emp:
        ocultar = f'<a href="/privacidade/?id={quote(p["ID"])}#sua-empresa">pedir para ocultar</a>'
        if not cf and hub.CONFIRMAR_EMPRESA:
            url = hub.CONFIRMAR_EMPRESA + "&entry.538366619=" + quote(p["Nome"]) + "&entry.1658842514=" + quote(p["ID"])
            partes.append(f'<p class="sou-empresa"><a href="{esc(url)}" target="_blank" rel="noopener">É desta empresa? Confirme ou corrija os dados</a> · {ocultar}</p>')
        else:
            partes.append(f'<p class="sou-empresa">É desta empresa? {ocultar.replace(">pedir", ">Pedir")}</p>')
    partes.append("</article>")
    return "\n".join(partes)


def jsonld_negocio(p):
    item = {"@type": "LocalBusiness", "name": p["Nome"]}
    if p["Telefone"]:
        item["telephone"] = p["Telefone"].split("/")[0].strip()
    if not pessoa_fisica(p) and p["Endereço"] and not p["Endereço"].startswith("www."):
        item["address"] = {"@type": "PostalAddress", "streetAddress": p["Endereço"],
                           "addressLocality": p["Município sede"], "addressCountry": "BR"}
    if p["_lat"] is not None:
        item["geo"] = {"@type": "GeoCoordinates", "latitude": p["_lat"], "longitude": p["_lng"]}
    return item


def faq_categoria(cat_slug, frase, cidade, pts):
    validos = sum(1 for p in pts if p["_status"] in ("valida", "vencendo"))
    publicos = sum(1 for p in pts if p["Tipo de ponto"] in ("PEV público", "PEV privado", "Cooperativa/associação"))
    perguntas = [
        (f"Onde descartar {frase} em {cidade}?",
         f"O Desvia encontrou {len(pts)} {'opção' if len(pts) == 1 else 'opções'} para {frase} em {cidade}, "
         f"sendo {publicos} {'ponto de entrega' if publicos == 1 else 'pontos de entrega'} para a população e "
         f"{validos} com licença ambiental válida. {DICAS.get(cat_slug, '')}"),
        ("Como saber se a empresa tem licença ambiental?",
         "Cada empresa mostra o tipo, o número e a validade da licença encontrada no Instituto Água e Terra (IAT), na prefeitura ou no Ibama. "
         "Quando não encontramos nada, a empresa aparece com \"licença não localizada nas bases consultadas\" e a data da consulta. "
         "Antes de contratar, peça a licença atual à empresa."),
        ("Sou empresa. O que preciso exigir de quem leva meu resíduo?",
         "Transportador e destinador precisam de licença ambiental válida para o tipo de resíduo. Cada envio exige o Manifesto de "
         "Transporte de Resíduos (MTR, emitido no Sistema Nacional de Informações sobre Resíduos, o SINIR) e, depois, o Certificado de Destinação Final (CDF). Guarde os dois."),
    ]
    return perguntas


def mapa_js(pts):
    dados = [{"n": p["Nome"], "a": p["_lat"], "o": p["_lng"], "id": p["ID"].lower(), "s": p["_status"]}
             for p in pts if p["_lat"] is not None]
    if not dados:
        return ""
    return f"""<div id="mapa" role="region" aria-label="Mapa dos pontos"></div>
<script>
window.addEventListener('load', function () {{
  var pts = {json.dumps(dados, ensure_ascii=False)};
  var cores = {{valida: '#2A7A2A', vencendo: '#C77700', publico: '#1A3A8F', entrega: '#2B7A8C', vencida: '#C77700', nao_localizada: '#7A7F8C'}};
  var mapa = L.map('mapa', {{scrollWheelZoom: false}});
  L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{maxZoom: 18, attribution: '&copy; OpenStreetMap'}}).addTo(mapa);
  var grupo = L.featureGroup();
  pts.forEach(function (p) {{
    L.circleMarker([p.a, p.o], {{radius: 8, color: '#fff', weight: 2, fillColor: cores[p.s] || '#7A7F8C', fillOpacity: 0.95}})
      .bindPopup('<a href="#' + p.id + '">' + p.n.replace(/</g, '&lt;') + '</a>').addTo(grupo);
  }});
  grupo.addTo(mapa);
  mapa.fitBounds(grupo.getBounds().pad(0.15), {{maxZoom: 15}});
}});
</script>"""


def gerar():
    pontos = carregar()
    if SAIDA.exists():
        for item in SAIDA.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
    SAIDA.mkdir(exist_ok=True)
    shutil.copy(Path(__file__).with_name("estilo.css"), SAIDA / "estilo.css")
    shutil.copy(Path(__file__).with_name("hub.js"), SAIDA / "hub.js")
    shutil.copy(Path(__file__).with_name("estilo-v2.css"), SAIDA / "estilo-v2.css")
    shutil.copy(Path(__file__).with_name("hub-v2.js"), SAIDA / "hub-v2.js")
    shutil.copy(Path(__file__).with_name("webmcp.js"), SAIDA / "webmcp.js")
    shutil.copy(Path(__file__).with_name("dia-coleta.js"), SAIDA / "dia-coleta.js")
    urls = [(f"{BASE_URL}/{u}", pr) for u, pr in PAGINAS_FIXAS]
    nomes = {s: (f, c) for s, f, c, _ in CATEGORIAS}
    resumo_cidades = []
    contagens = {}
    cats_por_cidade = {cs: {c for p in pontos if cs in p["_cidades"] for c in p["_cats"]} for cs in CIDADES}

    for cid_slug, cidade in CIDADES.items():
        do_lugar = [p for p in pontos if cid_slug in p["_cidades"]]
        por_cat = {}
        for p in do_lugar:
            for c in p["_cats"]:
                por_cat.setdefault(c, []).append(p)
        cats_ordem = [s for s, _, _, _ in CATEGORIAS if s in por_cat]
        resumo_cidades.append((cid_slug, cidade, len(do_lugar), len(cats_ordem)))
        contagens[cid_slug] = {c: len(v) for c, v in por_cat.items()}

        for cat in cats_ordem:
            frase, curto = nomes[cat]
            pts = sorted(por_cat[cat], key=lambda p: (ORDEM_STATUS[p["_status"]],
                                                     norm(p["Município sede"]).replace(" ", "-") != cid_slug,
                                                     norm(p["Nome"])))
            url = f"{BASE_URL}/residuos/{cid_slug}/{cat}/"
            titulo = (f"{TERMO_BUSCA[cat]} em {cidade}: onde levar | Desvia" if cat in TERMO_BUSCA
                      else f"Onde descartar {frase} em {cidade}-{UF} | Desvia")
            n_val = sum(1 for p in pts if p["_status"] in ("valida", "vencendo"))
            descricao = (f"{len(pts)} {'opção' if len(pts) == 1 else 'opções'} para descartar {frase} em {cidade}: "
                         f"pontos de entrega e empresas, com a situação da licença ambiental de cada uma.")
            if cat == "entulho":  # buscas: "descarte de entulho <cidade>", "onde jogar entulho", "caçamba <cidade>"
                n_pub = sum(1 for p in pts if p["Tipo de ponto"] == "PEV público")
                n_emp = sum(1 for p in pts if p["Tipo de ponto"] in EMPRESA)
                titulo = f"Onde jogar entulho em {cidade}: prefeitura e caçambas | Desvia"
                descricao = ((f"Pequena reforma: {n_pub} {'ponto' if n_pub == 1 else 'pontos'} da prefeitura, com o limite permitido. "
                              if n_pub else "Pequena reforma: veja a regra da prefeitura. ")
                             + f"Obra maior: {n_emp} {'empresa' if n_emp == 1 else 'empresas'} de caçamba e transporte, com a situação da licença ambiental.")
            # Título e descrição ajustados às buscas do Search Console (aprovado pela Jen em 10/12/2026)
            if (cid_slug, cat) == ("londrina", "entulho"):
                titulo = "Descarte de entulho em Londrina: PEVs da prefeitura e caçambas | Desvia"
                descricao = (f"Pequena reforma: leve aos PEVs do Jd. Nova Conquista e do Residencial Vista Bela, dentro do limite. "
                             f"Obra maior: {n_emp} {'empresa' if n_emp == 1 else 'empresas'} de caçamba e transporte, com a situação da licença ambiental.")
            elif (cid_slug, cat) == ("londrina", "eletronicos"):
                titulo = "Descarte de lixo eletrônico em Londrina: onde levar | Desvia"
                # descrição nova aprovada pela Jen em 25/12/2026 (SEO quinzenal de 24/12: "lixo eletrônico" no começo, até 155 caracteres)
                descricao = (f"Onde descartar lixo eletrônico em Londrina: {len(pts)} lugares para celular, computador, TV e "
                             f"eletrodomésticos, como a ONG e-Letro, com endereço e licença.")
            dica = DICAS_LOCAIS.get((cid_slug, cat)) or DICAS.get(cat, '')
            if cat == "entulho" and (cid_slug, cat) not in DICAS_LOCAIS and not any(p["Tipo de ponto"] == "PEV público" for p in pts):
                # só fala em ponto de entrega da prefeitura quando há ponto cadastrado (Jen, 26/12/2026)
                dica = ("Obras e reformas precisam contratar caçamba ou transportadora licenciada." if (cid_slug, cat) in REGRAS_LOCAIS else
                        "Obras e reformas precisam contratar caçamba ou transportadora licenciada. Pergunte à prefeitura se há ponto de entrega para pequenas quantidades.")
            regra = REGRAS_LOCAIS.get((cid_slug, cat)) or REGRAS_LOCAIS.get((cid_slug, "*"), "")
            faq = faq_categoria(cat, frase, cidade, pts)
            if (cid_slug, cat) == ("londrina", "entulho"):  # aprovado pela Jen em 25/12/2026 (buscas "retirada/recolhe/disk entulho")
                faq.insert(1, ("Quem faz a retirada de entulho em Londrina?",
                               "Para obra maior, contrate uma empresa de caçamba ou transporte de entulho com licença ambiental válida. "
                               "As empresas estão listadas nesta página, com a situação da licença de cada uma. A caçamba na rua precisa "
                               "de autorização da CMTU, pedida pela empresa que aluga. Para pequena reforma, você mesmo pode levar até "
                               "1 m³ por mês, de graça, aos PEVs da prefeitura."))
            outras = "".join(f'<li><a href="../{s}/">{esc(nomes[s][1])}</a></li>' for s in cats_ordem if s != cat)
            viz = [s for s in cidades_proximas(cid_slug) if cat in cats_por_cidade.get(s, ())]
            proximas = (f'<section class="outras"><h2>{esc(curto)} em cidades próximas</h2><ul>'
                        + "".join(f'<li><a href="../../{s}/{cat}/">{esc(CIDADES[s])}</a></li>' for s in viz)
                        + "</ul></section>") if viz else ""
            corpo = f"""<nav class="trilha" aria-label="Você está em"><a href="../../">Cidades</a> › <a href="../">{esc(cidade)}</a> › {esc(curto)}</nav>
<h1>Onde descartar {esc(frase)} em {esc(cidade)}</h1>
{aviso_feriado(cid_slug, cat)}<p class="resposta"><strong>{len(pts)} {'opção' if len(pts) == 1 else 'opções'}</strong> em {esc(cidade)} e região, {n_val} com licença ambiental válida. {esc(dica)}</p>
{f'<p class="fonte-local">Fonte: <a href="{FONTES_LOCAIS[(cid_slug, cat)][1]}" target="_blank" rel="noopener">{esc(FONTES_LOCAIS[(cid_slug, cat)][0])}</a>.</p>' if (cid_slug, cat) in FONTES_LOCAIS else ''}
{f'<p class="regra">{esc(regra)}</p>' if regra else ''}
{f'<p class="localizador"><a href="{LOCALIZADOR[cat][1]}" target="_blank" rel="noopener">{esc(LOCALIZADOR[cat][0])} ↗</a></p>' if cat in LOCALIZADOR else ''}
<p class="atualizado">Dados atualizados em {HOJE:%d/%m/%Y}. Licença válida aparece primeiro. <a href="../?r={cat}#mapa">Abrir no mapa com filtros</a></p>
{mapa_js(pts)}
<section class="lista">
{''.join(cartao(p, cid_slug) for p in pts)}
</section>
<section class="faq"><h2>Perguntas frequentes</h2>
{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in faq)}
</section>
{proximas}<section class="outras"><h2>Outros resíduos em {esc(cidade)}</h2><ul>{outras}</ul></section>"""
            jsonld = [
                {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Cidades", "item": f"{BASE_URL}/residuos/"},
                    {"@type": "ListItem", "position": 2, "name": cidade, "item": f"{BASE_URL}/residuos/{cid_slug}/"},
                    {"@type": "ListItem", "position": 3, "name": curto, "item": url}]},
                {"@context": "https://schema.org", "@type": "ItemList", "name": f"Onde descartar {frase} em {cidade}",
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": jsonld_negocio(p)} for i, p in enumerate(pts)]},
                {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]},
            ]
            destino = SAIDA / cid_slug / cat / "index.html"
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(pagina(titulo, descricao, url, "../../../", corpo, jsonld, mapa=True), encoding="utf-8")
            urls.append((url, "0.7"))

        # dados do mapa da cidade em JSON (usado pela página antiga de Mandaguari e por quem quiser reaproveitar)
        _js = [{"n": p["Nome"], "a": p["_lat"], "o": p["_lng"], "e": "" if pessoa_fisica(p) else p["Endereço"],
                "r": p["Resíduos aceitos"], "t": p["Telefone"], "s": p["_status"]} for p in do_lugar]
        (SAIDA / cid_slug).mkdir(parents=True, exist_ok=True)
        (SAIDA / cid_slug / "pontos.json").write_text(json.dumps(_js, ensure_ascii=False), encoding="utf-8")
        if cid_slug == "mandaguari":
            _mg = RAIZ / "mandaguari.html"
            if _mg.exists():
                _n = sum(1 for x in _js if x["a"] is not None)
                _t = _mg.read_text(encoding="utf-8")
                _t2 = re.sub(r'(<span class="stat-num">)\d+\+?(</span>\s*<span class="stat-label">Pontos de descarte no mapa)', rf"\g<1>{_n}\2", _t)
                if _t2 != _t:
                    _mg.write_text(_t2, encoding="utf-8")

        # páginas de serviços
        serv_links = []
        _pags = []
        for sv_slug, sv_nome, sv_aviso, sv_regra in SERVICOS:
            pts = [p for p in do_lugar if sv_regra(p)]
            if not pts:
                continue
            pts.sort(key=lambda p: (ORDEM_STATUS[p["_status"]], norm(p["Nome"])))
            serv_links.append((sv_slug, sv_nome, len(pts)))
            SERV_CONT.setdefault(cid_slug, {})[sv_slug] = len(pts)
            url = f"{BASE_URL}/residuos/{cid_slug}/servicos/{sv_slug}/"
            n_val = sum(1 for p in pts if p["_status"] in ("valida", "vencendo"))
            faq = [(f"Como escolher {sv_nome.lower()} em {cidade}?",
                    "Prefira quem tem licença ambiental válida, peça o comprovante de destinação e desconfie de preço muito abaixo do mercado."),
                   ("A licença que aparece aqui é a atual?",
                    f"É a que consta nas bases públicas (IAT, CTF/IBAMA e prefeitura) em {HOJE:%d/%m/%Y}. Antes de contratar, peça a licença à empresa.")] + LOCAL_SERVICO.get((cid_slug, sv_slug), ("", []))[1]
            corpo = f"""<nav class="trilha" aria-label="Você está em"><a href="../../../">Cidades</a> › <a href="../../">{esc(cidade)}</a> › {esc(sv_nome)}</nav>
<h1>{esc(sv_nome)} em {esc(cidade)}</h1>
<p class="resposta"><strong>{len(pts)} {'opção' if len(pts) == 1 else 'opções'}</strong> em {esc(cidade)}, {n_val} com licença ambiental válida.</p>
<p class="regra">{esc(sv_aviso)}</p>
{LOCAL_SERVICO.get((cid_slug, sv_slug), ("", []))[0]}
<p class="atualizado">Dados atualizados em {HOJE:%d/%m/%Y}. Licença válida aparece primeiro.</p>
{mapa_js(pts)}
<section class="lista">
{''.join(cartao(p, cid_slug) for p in pts)}
</section>
<section class="faq"><h2>Perguntas frequentes</h2>
{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in faq)}
</section>
@@OUTROS@@"""
            jsonld = [
                {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Cidades", "item": f"{BASE_URL}/residuos/"},
                    {"@type": "ListItem", "position": 2, "name": cidade, "item": f"{BASE_URL}/residuos/{cid_slug}/"},
                    {"@type": "ListItem", "position": 3, "name": sv_nome, "item": url}]},
                {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]},
            ]
            if sv_slug == "cacamba-de-entulho":  # buscas: "caçamba <cidade>", "caçambas em <cidade>"
                t_sv = f"Caçamba de entulho em {cidade}: {len(pts)} {'empresa' if len(pts) == 1 else 'empresas'} e licença | Desvia"
                d_sv = (f"Telefone e situação da licença ambiental de {len(pts)} {'empresa' if len(pts) == 1 else 'empresas'} de caçamba em {cidade}"
                        f"{f', {n_val} com licença válida' if n_val else ''}. Veja antes de contratar e peça o comprovante de descarte.")
            else:
                t_sv = f"{sv_nome} em {cidade}: empresas e licença ambiental | Desvia"
                d_sv = f"{len(pts)} {'opção' if len(pts) == 1 else 'opções'} de {sv_nome.lower()} em {cidade}, com a situação da licença ambiental de cada empresa."
            serv_pag = (sv_slug, t_sv, d_sv,
                        url, corpo, jsonld)
            _pags.append(serv_pag)
        for sv_slug, titulo, descricao, url, corpo, jsonld in _pags:
            outros = "".join(f'<li><a href="../{s}/">{esc(n)}</a></li>' for s, n, _ in serv_links if s != sv_slug)
            corpo = corpo.replace("@@OUTROS@@", f'<section class="outras"><h2>Outros serviços em {esc(cidade)}</h2><ul>{outros}</ul></section>' if outros else "")
            destino = SAIDA / cid_slug / "servicos" / sv_slug / "index.html"
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(pagina(titulo, descricao, url, "../../../../", corpo, jsonld, mapa=True), encoding="utf-8")
            urls.append((url, "0.7"))
        servicos_html = ("<section class=\"servicos hub-sec\"><span class=\"section-tag\">Serviços</span><h2 class=\"section-title\">Serviços em " + esc(cidade) + "</h2><p class=\"section-desc\">Quem vem buscar, compra ou recebe.</p><ul>"
                         + "".join(f'<li><a href="servicos/{s}/">{esc(n)} <span class="n">{k}</span></a></li>' for s, n, k in serv_links)
                         + "</ul></section>") if serv_links else ""

        # página da cidade
        url = f"{BASE_URL}/residuos/{cid_slug}/"
        ctx = {"norm": norm, "selo": selo_licenca, "aviso_cnpj": aviso_cnpj, "obs_publica": obs_publica,
               "pessoa_fisica": pessoa_fisica, "servicos": servicos_html}
        corpo = hub.corpo_hub(cid_slug, cidade, do_lugar, cats_ordem, nomes, por_cat, ctx)
        jsonld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Cidades", "item": f"{BASE_URL}/residuos/"},
            {"@type": "ListItem", "position": 2, "name": cidade, "item": url}]}]
        (SAIDA / cid_slug / "index.html").write_text(
            pagina(f"Coleta e descarte de lixo em {cidade}: onde levar cada coisa | Desvia",
                   f"Onde descartar, doar ou reciclar em {cidade}: lixo eletrônico, entulho, pilhas, remédios, óleo, móveis e recicláveis, com mapa e a licença ambiental de cada empresa.",
                   url, "../../", corpo, jsonld, mapa=True), encoding="utf-8")
        urls.append((url, "0.8"))

    # página "Coleta de lixo: dias e horários" (quando a aba Fila de cidades tem o Link coleta)
    with open(RAIZ / "dados" / "cidades.csv", encoding="utf-8") as f:
        info_cid = {(c.get("Município") or "").strip(): c for c in csv.DictReader(f)}
    for cid_slug, cidade in CIDADES.items():
        c = info_cid.get(cidade, {})
        link, titular = (c.get("Link coleta") or "").strip(), (c.get("Titular coleta") or "").strip() or f"Prefeitura de {cidade}"
        if not link:
            continue
        # a coluna pode ter mais de um link (separados por espaço, vírgula ou |): o 1º é a coleta comum, o 2º a coleta seletiva
        links = [l for l in re.split(r"[\s,|]+", link) if l.startswith("http")]
        link = links[0]
        url = f"{BASE_URL}/residuos/{cid_slug}/coleta-de-lixo/"
        tipo_link = "o cronograma oficial (PDF)" if link.lower().endswith(".pdf") else "o mapa oficial da coleta"
        if len(links) > 1:
            tipo_link = "as páginas oficiais da coleta comum e da coleta seletiva"
        em_link = {"o ": "no ", "as ": "nas "}[tipo_link.split(" ")[0] + " "] + tipo_link.split(" ", 1)[1]
        cats_cid = [s_ for s_ in ("eletronicos", "pilhas-e-baterias", "lampadas", "medicamentos", "oleo-de-cozinha", "entulho", "moveis-e-volumosos", "poda-e-galhos", "pneus")
                    if (SAIDA / cid_slug / s_).exists()]
        # data-goatcounter-click: mede a "ponte" da página de coleta para as páginas de resíduo (análise mensal)
        nao_vai = "".join(f'<li><a href="../{s_}/" data-goatcounter-click="ponte-coleta/{cid_slug}/{s_}">{esc(nomes[s_][1])}</a></li>' for s_ in cats_cid)
        faq = [
            (f"Qual o dia da coleta de lixo no meu bairro em {cidade}?",
             f"Os dias e horários da coleta comum e da coleta seletiva em {cidade} são definidos pelo responsável pelo serviço: {titular}. Consulte {tipo_link}. Eles podem mudar quando há novo contrato (licitação), então confira sempre a fonte oficial."),
            (f"Que dia passa o caminhão da reciclagem na minha rua em {cidade}?",
             f"A coleta seletiva (recicláveis) tem dias próprios, diferentes da coleta comum. Procure o seu endereço ou bairro {em_link} e anote os dois dias: o do lixo comum e o da reciclagem."),
            (f"Qual o contato da coleta de lixo em {cidade}?",
             f"O responsável pelo serviço é: {titular}. Use os canais oficiais da prefeitura (ouvidoria ou central de atendimento) para pedir informações ou registrar reclamação."),
            ("O que não pode ir na coleta comum?",
             "Pilhas, baterias, lâmpadas, eletrônicos, remédios, óleo de cozinha, entulho, móveis, pneus e galhos têm destino próprio. Veja onde levar cada um no Desvia."),
            ("A coleta não passou. O que fazer?",
             f"Primeiro, registre a reclamação com {titular} ou na ouvidoria da prefeitura. Se o problema continuar, comunique a agência reguladora que fiscaliza o serviço de limpeza urbana no município (no Paraná, em muitos municípios, a AGEPAR). Ela fiscaliza o titular do serviço, não o morador. Se mesmo assim o serviço não for feito, procure o Ministério Público do Paraná (MPPR), pela Promotoria de Justiça da sua cidade ou pelo formulário de atendimento do MPPR (MP Atende)."),
        ]
        if cid_slug == "londrina":  # aprovado pela Jen em 25/12/2026 (buscas com "hoje" e "lixeiro")
            faq.insert(1, ("O lixeiro passa hoje na minha rua?",
                           "Depende do setor da sua rua. Use a caixa \"Em que dia passa a coleta na sua rua?\", no alto desta página: "
                           "ela mostra os dias e o turno da coleta comum e da coleta seletiva do seu endereço. Os dias podem mudar com "
                           "novo contrato ou em feriado, então confira também o mapa oficial da CMTU."))
        alvo = ' target="_blank" rel="noopener"'
        if "mandaguari.html" in link:  # página antiga: os bairros agora estão nesta página
            link, alvo = "#bairros", ""
        botoes = [f'<a class="pq-btn" href="{esc(link)}"{alvo}>Ver dias e horários da coleta em {esc(cidade)}{" ↗" if alvo else ""}</a>']
        botoes += [f'<a class="pq-btn" href="{esc(l)}" target="_blank" rel="noopener">Ver dias da coleta seletiva (recicláveis) ↗</a>' for l in links[1:2]]
        caixa = caixa_dia_coleta(cid_slug)
        if caixa:  # a caixa responde sem sair do site: vem primeiro; o mapa oficial fica como apoio
            caixa_topo, caixa_resto = caixa, ""
            discretos = " · ".join(x.replace('class="pq-btn" ', "") for x in botoes)
            botoes_oficiais = f'<p class="link-oficial">Prefere ver no mapa oficial? {discretos}</p>'
        else:
            caixa_topo, caixa_resto = "", ""
            botoes_oficiais = "\n".join(f"<p>{x}</p>" for x in botoes)
        perfis = (f'<nav class="perfis" aria-label="Para quem cuida de um lugar"><p>Você cuida de um comércio, condomínio ou escola?</p>'
                  f'<a href="#comercio" data-goatcounter-click="perfil-comercio-{cid_slug}">Comércio ou serviço</a>'
                  f'<a href="#condominio" data-goatcounter-click="perfil-condominio-{cid_slug}">Condomínio</a>'
                  f'<a href="#condominio" data-goatcounter-click="perfil-escola-{cid_slug}">Escola ou empresa</a></nav>')
        corpo = f"""<nav class="trilha" aria-label="Você está em"><a href="../../">Cidades</a> › <a href="../">{esc(cidade)}</a> › Coleta de lixo</nav>
<h1>Que dia passa o lixo na sua rua em {esc(cidade)}?</h1>
{aviso_feriado(cid_slug)}<p class="resposta">Os dias e horários da coleta comum e da coleta seletiva em {esc(cidade)} são definidos pelo responsável pelo serviço: <b>{esc(titular)}</b>. Consulte o seu bairro {em_link}:</p>
{AVISO_COLETA.get(cid_slug, "")}{caixa_topo}{botoes_oficiais}
{seletiva_bairros(cid_slug, cidade)}<p class="regra">Os setores e dias de coleta podem mudar quando há novo contrato do serviço (licitação). Confira sempre a fonte oficial antes de colocar o lixo para fora.</p>
{perfis}
{caixa_resto}{SEPARACAO.get(cid_slug, '')}<h2>Como descobrir o dia da coleta na sua rua</h2>
<ol class="lista-texto">
<li>Abra {tipo_link} {"pelo link acima" if caixa else "no botão acima"}.</li>
<li>Procure o seu endereço ou bairro.</li>
<li>Anote os <b>dois dias</b>: o da coleta comum (lixo orgânico e rejeito) e o da <b>coleta seletiva</b> (recicláveis), que costumam ser diferentes.</li>
</ol>

<section class="caixa-empresas" id="comercio">
<h2>Seu comércio pode deixar o lixo para a coleta da prefeitura?</h2>
<p>{(f"Pode, se gerar até <b>{LIMITE_GERADOR[cid_slug][0]}</b> de lixo parecido com o de casa: aí ele é <b>pequeno gerador</b>." if cid_slug in LIMITE_GERADOR else "Pode, se for <b>pequeno gerador</b> (o limite de volume é definido pela prefeitura: confirme antes).")} A coleta da prefeitura é feita para o resíduo doméstico. Acima desse volume, ou com resíduo de indústria, obra ou serviço de saúde, a empresa é <b>grande gerador</b> e precisa:</p>
<ul class="lista-texto">
<li>contratar coleta e destinação com empresa <b>licenciada</b>;</li>
<li>emitir o <b>MTR</b> (Manifesto de Transporte de Resíduos) e guardar o <b>CDF</b> (Certificado de Destinação Final) de cada envio;</li>
<li>ter o <b>PGRS</b> (Plano de Gerenciamento de Resíduos Sólidos), que é obrigatório para o grande gerador.</li>
</ul>
{(f'<p>{esc(LIMITE_GERADOR[cid_slug][1])}</p>' if LIMITE_GERADOR.get(cid_slug, ("", ""))[1] else "")}{('<p><a href="../../../empresas/pgrs-cambe/">Veja como entregar o PGRS em Cambé</a>.</p>' if cid_slug == "cambe" else "")}{(f'<p class="nota">Fonte: <a href="{LIMITE_GERADOR[cid_slug][3]}" target="_blank" rel="noopener">{esc(LIMITE_GERADOR[cid_slug][2])}</a>.</p>' if LIMITE_GERADOR.get(cid_slug, ("", "", "", ""))[3] else "")}
<p class="caixa-acoes"><a class="pq-btn" href="https://wa.me/5543920024725?text=Ol%C3%A1%2C%20vim%20pelo%20Desvia%20e%20quero%20um%20or%C3%A7amento%20de%20PGRS%20e%20MTR%20para%20o%20meu%20com%C3%A9rcio%20em%20{quote(cidade)}" target="_blank" rel="noopener" data-goatcounter-click="mawe-coleta-{cid_slug}">Pedir orçamento de PGRS e MTR pelo WhatsApp</a></p>
<p class="nota">Atendimento da Mawé, consultoria ambiental que mantém o Desvia. A conversa é sem compromisso.</p>
<p class="caixa-acoes">{f'<a href="../servicos/coleta-de-residuos-para-empresas/">Ver empresas de coleta em {esc(cidade)}</a>' if (SAIDA / cid_slug / "servicos" / "coleta-de-residuos-para-empresas").exists() else ""}<a href="../../../empresas/">Checklist para empresas</a></p>
</section>

<section class="caixa-predio" id="condominio">
<h2>Cuida de um condomínio, escola ou empresa?</h2>
<p>Em casa, separar o lixo é um hábito. Num prédio ou numa empresa, depende de lixeira no lugar certo, placa clara e combinado com todos. <a href="../../../placa-de-coleta-seletiva/" data-goatcounter-click="coleta-placa-{cid_slug}">Monte grátis a placa das lixeiras</a> e veja <a href="../../../guias/como-separar-o-lixo/">o passo a passo para as pessoas separarem</a>.</p>
</section>
{site_desvia.oferta_implantacao("coleta-" + cid_slug)}

<h2>Dicas para a coleta passar sem problema</h2>
<ul class="lista-texto">
<li>Coloque o lixo para fora perto do horário da coleta, em sacos bem fechados, para não atrair animais.</li>
<li>Separe os recicláveis (papel, plástico, metal e vidro) limpos e secos para a coleta seletiva.</li>
<li>Vidro quebrado e objetos cortantes: embrulhe em jornal ou caixa e avise com um bilhete.</li>
</ul>

{NUMEROS_COLETA.get(cid_slug, "")}{bloco_sinisa(cid_slug, cidade, SERIE_SINISA)}
<h2>Dicas para separar o lixo em casa</h2>
<ul class="lista-texto">
<li><b>Deixe um pote para restos de comida perto da pia.</b> Use um balde pequeno com tampa, só para o lixo orgânico, ao lado da pia ou da bancada. Quanto menos você precisar andar para jogar fora, mais fácil fica criar o hábito.</li>
<li><b>Combine metas com quem mora com você.</b> Escolham juntos uma meta pequena por semana, por exemplo: lavar e separar todas as embalagens. Quando todos se comprometem, a separação vira rotina.</li>
<li><b>Use os serviços do seu bairro.</b> Coloque os recicláveis na coleta seletiva ou leve a um ponto de entrega perto de você. <a href="../">Veja os pontos de {esc(cidade)} no mapa</a>.</li>
<li><b>Se tiver quintal, faça compostagem.</b> Uma composteira caseira, feita com caixas ou baldes empilhados, transforma restos de comida em adubo. <a href="../../../guias/organicos/">Veja como descartar orgânicos</a>.</li>
<li><b>Evite cheiro, moscas e bichos.</b> Use recipientes com tampa bem fechada. Na composteira, cubra os restos de comida com material seco, como folhas secas ou serragem.</li>
</ul>
<p>Quer levar a separação para o prédio, a escola ou o trabalho? Veja <a href="../../../guias/como-separar-o-lixo/">como fazer as pessoas separarem o lixo</a>.</p>
{EXTRA_COLETA.get(cid_slug, "")}
<h2>O que não vai na coleta comum</h2>
<p>Estes itens têm destino próprio em {esc(cidade)}:</p>
<div class="outras"><ul>{nao_vai}</ul></div>

<h2>A coleta não passou? Reclame na prefeitura, na agência reguladora ou no Ministério Público</h2>
<ol class="lista-texto">
<li><b>Reclame com o responsável pelo serviço:</b> {esc(titular)}, ou na ouvidoria da prefeitura. Anote o protocolo.</li>
<li><b>Se não resolver</b>, comunique a agência reguladora que fiscaliza a limpeza urbana no município. No Paraná, muitos municípios são regulados pela <b>AGEPAR</b>. A agência fiscaliza o titular do serviço (prefeitura, autarquia ou empresa contratada).</li>
<li><b>Se o serviço continuar sem ser feito</b>, procure o <b>Ministério Público do Paraná (MPPR)</b>: a Promotoria de Justiça da sua cidade ou o <a href="https://site.mppr.mp.br/atendimento/Pagina/MP-Atende-Formulario" target="_blank" rel="noopener">formulário de atendimento do MPPR</a>. A coleta de lixo é um serviço público obrigatório, e o Ministério Público pode cobrar da prefeitura que ele funcione. Leve os protocolos das reclamações anteriores.</li>
</ol>

<section class="faq"><h2>Perguntas frequentes</h2>{"".join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in faq)}</section>"""
        jsonld = [
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Cidades", "item": f"{BASE_URL}/residuos/"},
                {"@type": "ListItem", "position": 2, "name": cidade, "item": f"{BASE_URL}/residuos/{cid_slug}/"},
                {"@type": "ListItem", "position": 3, "name": "Coleta de lixo", "item": url}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]},
        ]
        destino = SAIDA / cid_slug / "coleta-de-lixo" / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        # buscas: "coleta de lixo <cidade>", "<cidade> hoje", "que dia passa o lixeiro na minha rua"
        desc_cl = (f"Digite seu endereço e veja o dia e o turno da coleta comum e da seletiva em {cidade}. Também: telefone e onde levar o que o caminhão não recolhe."
                   if cid_slug in DIA_COLETA and cid_slug not in AVISO_COLETA else
                   f"Veja no mapa os dias da coleta comum e da coleta seletiva na sua rua em {cidade}, os dias dos distritos e onde levar o que o caminhão não recolhe."
                   if cid_slug in AVISO_COLETA else
                   f"Dia e horário da coleta comum e da seletiva na sua rua em {cidade}, telefone do serviço e onde levar o que o caminhão não recolhe.")
        destino.write_text(artigo(pagina(f"Coleta de lixo em {cidade}: dia e horário na sua rua | Desvia", desc_cl,
                                  url, "../../../", corpo, jsonld), "../../../", ("pilhas-e-baterias", "eletronicos", "oleo-de-cozinha")), encoding="utf-8")
        urls.append((url, "0.8"))

    # índice de cidades
    itens = "".join(f'<li><a href="{s}/"><span>{esc(c)}</span><small>{n} pontos · {k} tipos de resíduo</small></a></li>'
                    for s, c, n, k in resumo_cidades)
    corpo = f"""<h1>Onde descartar resíduos</h1>
<p class="resposta">Pontos de entrega, cooperativas e empresas de coleta e destinação de resíduos, com a situação da licença ambiental, reunidos de várias fontes em uma só busca.</p>
<ul class="grade">{itens}</ul>
{site_desvia.pedir_cidade()}"""
    (SAIDA / "index.html").write_text(
        pagina("Onde descartar resíduos: cidades | Desvia",
               "Encontre onde descartar cada tipo de resíduo na sua cidade, com a situação da licença ambiental de quem recebe.",
               f"{BASE_URL}/residuos/", "../", corpo, []), encoding="utf-8")
    urls.insert(len(PAGINAS_FIXAS), (f"{BASE_URL}/residuos/", "0.9"))

    # guias por resíduo
    pasta_guias = RAIZ / "guias"
    if pasta_guias.exists():
        shutil.rmtree(pasta_guias)
    pasta_guias.mkdir()
    todas = {}
    for p in pontos:
        for c in p["_cats"]:
            todas[c] = todas.get(c, 0) + 1
    cats_geral = [(s, todas[s]) for s, _, _, _ in CATEGORIAS if s in todas]
    for slug, _ in cats_geral:
        if slug not in site_desvia.G.GUIAS:
            continue
        validas = {}
        for p in pontos:
            if slug in p["_cats"] and p["_status"] in ("valida", "vencendo") and p["Tipo de ponto"] in EMPRESA:
                for c in p["_cidades"] & set(CIDADES):
                    validas[c] = validas.get(c, 0) + 1
        acoes_cat = {}
        for p in pontos:
            if slug in p["_cats"] and p["_cidades"] & set(CIDADES):
                for a in hub.acoes(p, norm):
                    acoes_cat[a] = acoes_cat.get(a, 0) + 1
        titulo, descricao, corpo, jsonld = site_desvia.guia(slug, nomes, contagens, CIDADES, validas, acoes_cat)
        destino = pasta_guias / slug / "index.html"
        destino.parent.mkdir(parents=True)
        destino.write_text(artigo(pagina(titulo, descricao, f"{BASE_URL}/guias/{slug}/", "../../", corpo, jsonld), "../../",
                                  [x for x in GUIAS_RELACIONADOS.get(slug, ("reciclaveis", "eletronicos", "pilhas-e-baterias")) if x != slug][:3]), encoding="utf-8")
        urls.append((f"{BASE_URL}/guias/{slug}/", "0.8"))
    import guia_separar as GS
    (pasta_guias / GS.SLUG).mkdir(parents=True, exist_ok=True)
    (pasta_guias / GS.SLUG / "index.html").write_text(
        pagina(GS.TITULO, GS.DESCRICAO, f"{BASE_URL}/guias/{GS.SLUG}/", "../../", GS.corpo(), GS.jsonld()), encoding="utf-8")
    urls.append((f"{BASE_URL}/guias/{GS.SLUG}/", "0.8"))
    (pasta_guias / "index.html").write_text(
        pagina("Guias de descarte de resíduos | Desvia",
               "Como descartar cada tipo de resíduo em casa e na empresa, o que diz a lei e onde levar.",
               f"{BASE_URL}/guias/", "../", site_desvia.indice_guias(nomes, cats_geral), []), encoding="utf-8")
    urls.insert(len(PAGINAS_FIXAS), (f"{BASE_URL}/guias/", "0.9"))

    # política de cookies e privacidade
    pasta_priv = RAIZ / "privacidade"
    pasta_priv.mkdir(exist_ok=True)
    (pasta_priv / "index.html").write_text(
        pagina("Política de cookies e privacidade | Desvia",
               "Quais dados o Desvia coleta, para que usa os cookies do Google Analytics e como mudar sua escolha.",
               f"{BASE_URL}/privacidade/", "../", site_desvia.privacidade(HOJE), []), encoding="utf-8")
    urls.append((f"{BASE_URL}/privacidade/", "0.2"))

    # sobre o Desvia (fontes, licença, Linguagem Simples)
    pasta_sobre = RAIZ / "sobre"
    pasta_sobre.mkdir(exist_ok=True)
    (pasta_sobre / "index.html").write_text(
        pagina("Sobre o Desvia: fontes dos dados e Linguagem Simples | Desvia",
               "De onde vêm os dados do Desvia, como mostramos a licença ambiental e por que escrevemos em Linguagem Simples.",
               f"{BASE_URL}/sobre/", "../", site_desvia.sobre(HOJE, sorted(CIDADES.values())),
               [{"@context": "https://schema.org", "@type": "AboutPage", "name": "Sobre o Desvia",
                 "url": f"{BASE_URL}/sobre/", "inLanguage": "pt-BR"}]), encoding="utf-8")
    urls.append((f"{BASE_URL}/sobre/", "0.4"))

    # página para empresas (checklist, calendário, serviços)
    pasta_emp = RAIZ / "empresas"
    pasta_emp.mkdir(exist_ok=True)
    (pasta_emp / "index.html").write_text(
        pagina("Sua empresa está em dia com os resíduos? Checklist gratuito | Desvia",
               "Checklist de 6 perguntas sobre licença ambiental, PGRS, MTR, CDF e declarações, com o calendário de obrigações de resíduos para empresas.",
               f"{BASE_URL}/empresas/", "../", site_desvia.empresas(), []), encoding="utf-8")
    urls.insert(len(PAGINAS_FIXAS), (f"{BASE_URL}/empresas/", "0.8"))
    # páginas para empresas: PGRS, MTR e CDF (07/12/2026)
    for slug in site_desvia.GE.PAGINAS:
        titulo, descricao, corpo, jsonld = site_desvia.pagina_empresa(
            slug, CIDADES, LIMITE_GERADOR, {c: v.get("coleta-de-residuos-para-empresas", 0) for c, v in SERV_CONT.items()})
        destino = pasta_emp / slug / "index.html"
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(artigo(pagina(titulo, descricao, f"{BASE_URL}/empresas/{slug}/", "../../", corpo, jsonld), "../../",
                                  ("residuos-perigosos", "residuos-de-saude", "residuos-classe-ii")), encoding="utf-8")
        urls.append((f"{BASE_URL}/empresas/{slug}/", "0.8"))

    # página inicial (busca única)
    ctx = {"norm": norm, "selo": selo_licenca, "aviso_cnpj": aviso_cnpj, "obs_publica": obs_publica,
           "pessoa_fisica": pessoa_fisica, "base": BASE_URL}
    publicados = [p for p in pontos if p["_cidades"] & set(CIDADES)]
    # todos os pontos publicados, carregados sob demanda nas páginas de cidade ("perto de mim" em cidades vizinhas)
    (SAIDA / "todos.json").write_text(hub.dados_js(publicados, "", ctx), encoding="utf-8")
    corpo, jsonld = site_desvia.home_v2(publicados, CIDADES, nomes, cats_geral, contagens, ctx, HOJE)
    html_home = pagina("Onde descartar, doar ou reciclar em Londrina e região | Desvia",
                       "Onde levar pilha, eletrônico, óleo, entulho, remédio e móveis em Londrina, Maringá e região. Pontos de entrega, brechós e empresas com a licença ambiental.",
                       f"{BASE_URL}/", "", corpo, jsonld, mapa=True, v2=True)
    (RAIZ / "index.html").write_text(html_home.replace("<main>", '<main class="home">', 1), encoding="utf-8")

    # llms.txt: resumo do site para assistentes de IA
    linhas_llms = [
        "# Desvia",
        "",
        "> Onde descartar cada resíduo no Paraná: pontos de entrega, cooperativas e empresas de coleta, transporte e destinação, "
        "com a situação da licença ambiental de cada uma. Reúne dados públicos do IAT, do Cadastro Técnico Federal do IBAMA "
        "e das prefeituras municipais.",
        "",
        f"Dados atualizados em {HOJE:%d/%m/%Y}. A situação da licença reflete as bases públicas na data da consulta; "
        "\"licença não localizada\" significa que nada foi encontrado nas bases consultadas, não que a empresa seja irregular.",
        "",
        "## Busca",
        f"- [Busca por resíduo e cidade]({BASE_URL}/): mapa e lista com filtros. Aceita ?q=<resíduo>&cidade=<cidade>&r=<tipo>.",
        "",
        "## Cidades",
    ]
    for s_, c_, n_, k_ in resumo_cidades:
        linhas_llms.append(f"- [{c_}]({BASE_URL}/residuos/{s_}/): {n_} pontos e empresas, {k_} tipos de resíduo, obrigações das empresas")
        for cat_ in [s for s, _, _, _ in CATEGORIAS if s in contagens[s_]]:
            linhas_llms.append(f"  - [Onde descartar {nomes[cat_][0]} em {c_}]({BASE_URL}/residuos/{s_}/{cat_}/)")
    linhas_llms += ["", "## Guias de descarte"]
    for slug, _ in cats_geral:
        if slug in site_desvia.G.GUIAS:
            linhas_llms.append(f"- [Como descartar {nomes[slug][0]}]({BASE_URL}/guias/{slug}/): {site_desvia.G.GUIAS[slug]['intro']}")
    linhas_llms += ["", "## Opcional",
                    f"- [Coleta de lixo em Mandaguari]({BASE_URL}/residuos/mandaguari/coleta-de-lixo/): dias da coleta seletiva por bairro",
                    f"- [Contato]({site_desvia.WHATSAPP}): orientação gratuita e cadastro de empresas", ""]
    (RAIZ / "llms.txt").write_text("\n".join(linhas_llms), encoding="utf-8")

    linhas = "\n".join(f"  <url><loc>{u}</loc><lastmod>{HOJE.isoformat()}</lastmod><priority>{pr}</priority></url>" for u, pr in urls)
    atualizar_menu_placa()
    (RAIZ / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{linhas}\n</urlset>\n',
        encoding="utf-8")
    total = sum(1 for _ in SAIDA.rglob("index.html"))
    print(f"{total} páginas geradas; {len(urls)} URLs no sitemap")
    for s, c, n, k in resumo_cidades:
        print(f"  {c}: {n} pontos, {k} tipos de resíduo")


if __name__ == "__main__":
    gerar()
