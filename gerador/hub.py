import urllib.parse
"""Página da cidade: mapa com filtros (estilo da ferramenta de Londrina) + obrigações das empresas."""
import json
import re
from sinonimos import SINONIMOS
from html import escape as _esc


# Formulário "Atualizar informações da empresa" (vazio = link escondido). entry.538366619 = nome, entry.1658842514 = código do Desvia
CONFIRMAR_EMPRESA = "https://docs.google.com/forms/d/e/1FAIpQLScwb1620oIh00a6M1IuVfj6LyKuDf-_8MAaNulNlHGW8ho1Bg/viewform?usp=pp_url"
PEDIR_RESIDUO = "https://docs.google.com/forms/d/e/1FAIpQLSdVWXuT2sFSa57aPxEIei0YLQuAFriagAevpUHBohCyu9sAWQ/viewform?usp=pp_url"  # formulário "Pedir um resíduo ou ponto" (entry.2064153661 = resíduo, entry.1952163065 = cidade)


def esc(t):
    return _esc(t or "", quote=True)


WHATSAPP = "https://wa.me/5543920024725"

# Conteúdo "Para empresas". Partes comuns valem para qualquer cidade do PR;
# LOCAL acrescenta o que é específico de cada município.
COMUM = [
    ("📋", "MTR — Obrigatório", "Manifesto de Transporte de Resíduos",
     "Toda movimentação de resíduo da sua empresa para fora do estabelecimento precisa de MTR. Ele registra o tipo de resíduo, a quantidade, o transportador e o destino final.",
     ["Obrigatório para resíduos Classe I (perigosos) e Classe II",
      "Emitido no sistema MTR Online do SINIR",
      "Transportador e destinador também assinam o MTR",
      "Guarde os MTRs por no mínimo 5 anos"],
     ("Acessar MTR Online (SINIR)", "https://mtr.sinir.gov.br/")),
    ("📊", "Inventário — Anual", "Inventário Anual de Resíduos Sólidos",
     "Empresas geradoras de resíduos perigosos declaram todo ano no SINIR quais resíduos geraram, quanto e para onde foram destinados.",
     ["Prazo: geralmente até 31 de março do ano seguinte",
      "Feito no sistema SINIR",
      "Inclui resíduos industriais, de saúde e perigosos"],
     ("Acessar SINIR", "https://sinir.gov.br/")),
    ("🏛️", "Licença — IAT/PR", "Licença ambiental (IAT)",
     "Algumas atividades exigem licença ou autorização do IAT antes de operar, como gerar, transportar ou tratar resíduos perigosos.",
     ["Licença Prévia (LP), de Instalação (LI) e de Operação (LO)",
      "Transportadoras de resíduos perigosos precisam de autorização do IAT",
      "Operar sem licença é crime ambiental (Lei 9.605/1998)"],
     ("Portal do IAT", "https://www.iat.pr.gov.br/")),
    ("♻️", "Logística reversa", "Devolução obrigatória após o uso",
     "Fabricantes, importadores, distribuidores e comerciantes são obrigados a receber de volta estes produtos depois do uso.",
     ["Pilhas, baterias e acumuladores", "Lâmpadas fluorescentes, de vapor e LED",
      "Óleos lubrificantes e embalagens", "Medicamentos e embalagens",
      "Eletrônicos e eletrodomésticos", "Pneus", "Embalagens de agrotóxicos"],
     ("Ver acordos setoriais no SINIR", "https://sinir.gov.br/")),
    ("🏭", "Destinação final", "Aterro ou empresa licenciada",
     "O que não tem reciclagem viável vai para aterro licenciado ou empresa de tratamento autorizada. O gerador continua responsável pelo destino final.",
     ["Aterro Classe I: resíduos perigosos", "Aterro Classe II: resíduos não perigosos",
      "Exija sempre o Certificado de Destinação Final (CDF) e guarde-o: ele prova que você cumpriu a lei"],
     None),
]

PGRS_GERAL = ("📁", "PGRS — Obrigatório", "Plano de Gerenciamento de Resíduos Sólidos",
              "O PGRS descreve como a empresa gera, separa, armazena e destina seus resíduos (Lei 12.305/2010, art. 20).",
              ["Indústrias, serviços de saúde e mineração",
               "Construtoras (PGRCC)",
               "Empresas que geram resíduos perigosos",
               "Comércios e serviços com resíduos que não se equiparam aos domiciliares"],
              None)

LOCAL = {
    "mandaguari": {
        "pgrs": ("📁", "PGRS — Obrigatório", "Plano de Gerenciamento de Resíduos Sólidos",
                 "Em Mandaguari, apresentar o PGRS é condição para obter alvará e certidões municipais (Lei Municipal 4.419/2025, art. 18).",
                 ["Indústrias, serviços de saúde e mineração, independente do volume",
                  "Comércios e serviços que geram resíduos perigosos (Classe I)",
                  "Grandes geradores: mais de 300 L/dia de resíduos equiparados aos domiciliares",
                  "Condomínios não residenciais acima de 1.000 L/dia",
                  "Construtoras: PGRCC para grandes geradores de RCC",
                  "Microempresas e EPP sem resíduo perigoso têm procedimento simplificado"],
                 None),
        "extra": [
            ("🧱", "Entulho e construção", "Descarte de entulho de obras",
             "Grandes geradores (acima de 1 m³/mês) contratam transportadora licenciada e garantem destinação em local licenciado. Mandaguari não tem usina própria de reciclagem de entulho: a destinação pode ser feita em municípios vizinhos. Resíduos Classe A (concreto, cerâmica) podem ser doados à prefeitura mediante laudo técnico e termo de doação junto à SMDEMAT.",
             ["Base legal: Lei Municipal 4.419/2025 e Resolução CONAMA 307/2002",
              "Caçambas: no máximo 72 horas na via pública (Lei Municipal 450/1999)"], None),
            ("🫙", "Óleo de cozinha", "Óleo de fritura usado",
             "A ACAMAN recebe óleo de fritura de residências e estabelecimentos em Mandaguari. Nunca despeje na pia ou no esgoto.",
             [], None),
        ],
        "orgao": "Secretaria de Meio Ambiente de Mandaguari",
    },
    "londrina": {
        "extra": [
            ("🧱", "Entulho e construção", "Descarte de entulho de obras",
             "Os pontos de entrega da prefeitura (PEVs) recebem até 1 metro cúbico (m³) por pessoa por mês. Obras maiores contratam caçamba ou transportadora licenciada e garantem destinação em local licenciado.",
             ["Base legal: Resolução CONAMA 307/2002"], None),
            ("🫙", "Óleo de cozinha", "Óleo de fritura usado",
             "O Projeto Óleo Solidário, da Cáritas Arquidiocesana, e empresas licenciadas recebem óleo de fritura. Nunca despeje na pia ou no esgoto.",
             [], None),
        ],
        "orgao": "Secretaria Municipal do Ambiente (SEMA) de Londrina",
        "licenciador": "Em Londrina, a licença ambiental pode ser da prefeitura ou do estado: a Secretaria Municipal do Ambiente (SEMA) licencia as atividades de impacto local, e o Instituto Água e Terra (IAT), as demais.",
        "licenca": ("🏛️", "Licença — SEMA ou IAT", "Licença ambiental (SEMA Londrina ou IAT)",
                    "Em Londrina, a prefeitura também dá licença ambiental. Atividades de impacto local são licenciadas pela SEMA; as de impacto maior, pelo IAT. Gerar, transportar ou tratar resíduos perigosos costuma exigir licença ou autorização antes de operar.",
                    ["Licença Prévia (LP), de Instalação (LI) e de Operação (LO), ou licença simplificada",
                     "Confira na SEMA se a atividade é de impacto local; se não for, o processo é no IAT",
                     "Operar sem licença é crime ambiental (Lei 9.605/1998)"],
                    ("Licenciamento ambiental municipal (SEMA)", "https://portal.londrina.pr.gov.br/licenciamento-ambiental-municipal")),
    },
    "maringa": {
        "licenciador": "Em Maringá, a licença ambiental pode ser da prefeitura ou do estado: a prefeitura licencia as atividades de impacto local, e o Instituto Água e Terra (IAT), as demais.",
        "licenca": ("🏛️", "Licença — Município ou IAT", "Licença ambiental (Prefeitura de Maringá ou IAT)",
                    "Em Maringá, a prefeitura também dá licença ambiental. Atividades de impacto local são licenciadas pela Prefeitura; as de impacto maior, pelo IAT. Gerar, transportar ou tratar resíduos perigosos costuma exigir licença ou autorização antes de operar.",
                    ["Licença Prévia (LP), de Instalação (LI) e de Operação (LO), ou licença simplificada",
                     "Confira na Secretaria Municipal de Meio Ambiente se a atividade é de impacto local; se não for, o processo é no IAT",
                     "Operar sem licença é crime ambiental (Lei 9.605/1998)"],
                    ("Licenciamento ambiental (Prefeitura de Maringá)", "https://www3.maringa.pr.gov.br/meioambiente/?cod=licenciamento")),
        "extra": [
            ("♻️", "Recicláveis", "Ecopontos Ecolix",
             "Os ecopontos Ecolix, espalhados pela cidade, recebem recicláveis separados (papel, plástico, metal e vidro). Leve limpos e secos.",
             [], None),
        ],
    },
    "cambe": {
        "extra": [
            ("🏭", "Empresas", "PGRS exigido pela prefeitura",
             "Cambé não emite licença ambiental: o licenciamento é feito pelo IAT. Mas a prefeitura exige o Plano de Gerenciamento de Resíduos Sólidos (PGRS) das empresas. Contrate só coletores e destinadores licenciados e guarde os comprovantes (MTR e CDF).",
             ["Base legal: Lei 12.305/2010 (PNRS), arts. 20 a 24"], None),
        ],
    },
    "ibipora": {
        "extra": [
            ("💊", "Medicamentos", "Remédios vencidos",
             "Ibiporã não tem ponto público de entrega de medicamentos. Nas unidades de saúde públicas, eles seguem com os resíduos de saúde, recolhidos pela empresa contratada. Para descartar em casa, procure uma farmácia participante da logística reversa de medicamentos (há várias em Londrina) e nunca jogue no lixo comum ou no vaso sanitário.",
             ["Base legal: Decreto federal 10.388/2020 (logística reversa de medicamentos)"], None),
            ("🧱", "Entulho e construção", "Entulho de pequenos geradores",
             "A Central de RCC da Prefeitura (estrada antiga para Jataizinho, lote 66) ainda não está em funcionamento. Quando abrir, vai receber entulho, volumosos, poda e limpeza de quintal de pequenos geradores, até 3 m³. Por enquanto, contrate caçamba ou transportadora licenciada e confirme com a prefeitura.",
             ["Base legal: Resolução CONAMA 307/2002 e PMGIRS de Ibiporã (2023)"], None),
            ("🫙", "Óleo de cozinha", "Óleo de fritura usado",
             "O SAMAE recebe óleo de cozinha usado na sede (Av. Santos Dumont, 565) e nas escolas municipais. Leve frio, em garrafa PET bem fechada. Nunca despeje na pia ou no esgoto.",
             [], None),
        ],
    },
}


def cartao_obrigacao(item):
    icone, tag, titulo, texto, lista, link = item
    ul = "".join(f"<li>{esc(x)}</li>" for x in lista)
    a = f'<a href="{esc(link[1])}" target="_blank" rel="noopener">{esc(link[0])} →</a>' if link else ""
    return (f'<article class="obr"><span class="obr-tag">{icone} {esc(tag)}</span><h3>{esc(titulo)}</h3>'
            f'<p>{esc(texto)}</p>{f"<ul>{ul}</ul>" if ul else ""}{a}</article>')


def licenciamento_municipal(cidade):
    """(sim/não, link) da aba Fila de cidades (dados/cidades.csv)."""
    import csv
    from pathlib import Path
    arq = Path(__file__).resolve().parent.parent / "dados" / "cidades.csv"
    for c in csv.DictReader(open(arq, encoding="utf-8")):
        if (c.get("Município") or "").strip() == cidade:
            return (c.get("Licenciamento municipal") or "").strip().lower() == "sim", (c.get("Link licenciamento") or "").strip()
    return False, ""


def secao_empresas(cid_slug, cidade):
    loc = dict(LOCAL.get(cid_slug, {}))
    municipal, link = licenciamento_municipal(cidade)
    if municipal and "licenca" not in loc:
        loc["licenciador"] = f"Em {cidade}, a licença ambiental pode ser da prefeitura ou do estado: a prefeitura licencia as atividades de impacto local, e o Instituto Água e Terra (IAT), as demais."
        loc["licenca"] = ("🏛️", "Licença — Município ou IAT", f"Licença ambiental (Prefeitura de {cidade} ou IAT)",
                          f"Em {cidade}, a prefeitura também dá licença ambiental. Atividades de impacto local são licenciadas pela Prefeitura; as de impacto maior, pelo IAT.",
                          ["Licença Prévia (LP), de Instalação (LI) e de Operação (LO), ou licença simplificada",
                           "Confira na Prefeitura se a atividade é de impacto local; se não for, o processo é no IAT",
                           "Operar sem licença é crime ambiental (Lei 9.605/1998)"],
                          ("Licenciamento ambiental municipal", link) if link else None)
    itens = COMUM[:3] + [loc.get("pgrs", PGRS_GERAL)] + COMUM[3:] + loc.get("extra", [])
    if loc.get("licenca"):
        itens = [loc["licenca"] if i[2].startswith("Licença ambiental") else i for i in itens]
    licenciador = loc.get("licenciador", "O órgão estadual é o IAT (Instituto Água e Terra).")
    orgao = loc.get("orgao", f"Secretaria de Meio Ambiente de {cidade}")
    cards = "".join(cartao_obrigacao(i) for i in itens)
    return f"""<section class="empresas hub-sec" id="empresas">
<span class="section-tag">Para empresas</span>
<h2 class="section-title">Sua empresa tem obrigações com os resíduos que gera</h2>
<p class="resposta">A Lei Federal 12.305/2010 (Política Nacional de Resíduos Sólidos) define responsabilidades claras para empresas. Quem descumpre pode receber multa, ter a atividade embargada e responder criminalmente.</p>
<p class="regra">Isto é obrigação legal, não recomendação. Vale para comércios, indústrias, prestadores de serviço e construtoras em {esc(cidade)}. {esc(licenciador)} Dúvidas sobre o que se aplica à sua empresa: {esc(orgao)}.</p>
<div class="obr-grade">{cards}
<article class="obr obr-cta"><span class="obr-tag">💬 Precisa de orientação?</span><h3>Não sabe por onde começar?</h3><p>O Projeto Desvia ajuda a entender o que se aplica ao seu caso. Mande uma mensagem.</p><a href="{WHATSAPP}" target="_blank" rel="noopener">Chamar no WhatsApp →</a></article>
</div>
</section>"""


DESCARTE_SEGURO = {"medicamentos", "pilhas-e-baterias", "lampadas", "eletronicos", "pneus", "entulho", "oleo-de-cozinha",
                   "oleo-lubrificante", "moveis-e-volumosos", "poda-e-galhos", "madeira", "residuos-de-saude",
                   "tintas-e-solventes", "embalagens-de-agrotoxico", "limpa-fossa"}
RECICLA = {"reciclaveis", "sucata-metalica", "organicos", "escovas-e-esponjas"}


def acoes(p, norm):
    """O que a pessoa pode fazer neste ponto: doar, vender, reciclar, descartar ou (empresas) contratar."""
    tp, sv = p["Tipo de ponto"], p["Serviço"]
    txt = norm(" ".join([p["Nome"], p["Resíduos aceitos"]]))
    obs = norm(p.get("Obs", ""))
    cats = set(p.get("_cats", []))
    a = []
    if re.search(r"\bdoac|\bong\b|bazar", txt) or obs.startswith("recebe doac"):
        a.append("doar")
    if re.search(r"brecho|\bcompra|ferro velho|consigna", txt) or sv == "Compra de recicláveis":
        a.append("vender")
    publico = tp in ("PEV público", "PEV privado", "Cooperativa/associação", "Programa logística reversa")
    if (cats & RECICLA or tp == "Cooperativa/associação" or "recicl" in txt) and (publico or sv == "Compra de recicláveis"):
        a.append("reciclar")
    if (publico or sv == "Recebimento") and cats & DESCARTE_SEGURO:
        a.append("descartar")
    if tp in ("Tratamento/destinação final", "Coleta e transporte") and sv != "Compra de recicláveis":
        a.append("empresa")
    if not a:
        a.append("descartar" if publico else "empresa")
    return a


def papel(p):
    sv, tp = p["Serviço"], p["Tipo de ponto"]
    if tp in ("PEV público", "PEV privado", "Cooperativa/associação") and sv in ("Recebimento", "Triagem", "Coleta"):
        return ["entrega"]
    if tp == "Programa logística reversa":
        return ["entrega"]
    r = []
    if sv in ("Coleta", "Transporte", "Coleta + destinação"):
        r.append("transporta")
    if sv in ("Destinação final", "Tratamento", "Triagem", "Compra de recicláveis", "Coleta + destinação", "Recebimento"):
        r.append("recebe")
    if tp == "Cooperativa/associação":
        r.append("entrega")
    return r or ["recebe"]


# Fonte mostrada no cartão: nomes públicos das bases (decisão da Jen, 16/11/2026)
def fonte_publica(p):
    t = (p.get("Fonte") or "").lower()
    regras = [("abree", "ABREE"), ("green eletron", "Green Eletron"), ("reciclanip", "Reciclanip"),
              (("iat", "geopr", "sga"), "IAT"), ("ctf", "CTF/Ibama"), ("receita", "Receita Federal"),
              ("sema", "SEMA"), ("cmtu", "CMTU"), ("prefeitura", "prefeitura")]
    nomes = []
    for chave, nome in regras:
        chaves = chave if isinstance(chave, tuple) else (chave,)
        if any(re.search(r"\b" + re.escape(c), t) for c in chaves) and nome not in nomes:
            nomes.append(nome)
    if not nomes:
        nomes = ["Levantamento do Desvia"]
    txt = nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]
    data = (p.get("Data verificação") or "").strip()
    txt = txt[0].upper() + txt[1:]
    return f"Fonte: {txt}" + (f" · consulta em {data}" if data else "")


_RAPP = None


def rapp_selo(p):
    """Papéis em que a empresa aparece no RAPP/IBAMA (dados/ibama-rapp-selo.csv), com o ano mais recente."""
    global _RAPP
    import csv
    from pathlib import Path
    if _RAPP is None:
        _RAPP = {}
        arq = Path(__file__).resolve().parent.parent / "dados" / "ibama-rapp-selo.csv"
        if arq.exists():
            for l in csv.DictReader(open(arq, encoding="utf-8")):
                _RAPP.setdefault(l["CNPJ"], []).append((l["Papel"], l["Ano"]))
    if p["Tipo de ponto"] not in EMPRESA_TIPOS:
        return ""
    c = re.sub(r"\D", "", p["CNPJ"])
    if not c:
        return ""
    nomes = {"destinador": "destinadora", "armazenador": "armazenadora", "transportador": "transportadora"}
    itens = [(nomes[k], a) for k, a in _RAPP.get(c, []) if k in nomes]
    if not itens:
        return ""
    return "; ".join(f"{k} ({a})" for k, a in sorted(itens))


def dados_js(pts, cid_slug, ctx):
    norm, selo, aviso_cnpj, obs_publica, pessoa_fisica = ctx["norm"], ctx["selo"], ctx["aviso_cnpj"], ctx["obs_publica"], ctx["pessoa_fisica"]
    out = []
    for p in pts:
        cls, lic = selo(p)
        end = p["Endereço"]
        if pessoa_fisica(p) or end.startswith("www."):
            end = ""
        site = p["Site/rede"] or (p["Endereço"] if p["Endereço"].startswith("www.") else "")
        out.append({
            "id": p["ID"].lower(), "n": p["Nome"], "t": p["Tipo de ponto"], "sv": p["Serviço"],
            "r": p["Resíduos aceitos"], "c": p["_cats"], "e": end, "m": p["Município sede"],
            "loc": norm(p["Município sede"]).replace(" ", "-") == cid_slug,
            "fo": fonte_publica(p),
            "a": p["_lat"], "o": p["_lng"], "tel": p["Telefone"], "site": site,
            "st": p["_status"], "lic": lic, "lc": cls, "cnpj": aviso_cnpj(p), "obs": obs_publica(p),
            "pp": acoes(p, norm), "cs": sorted(p["_cidades"]),
            "ck": conferido(p, norm, aviso_cnpj)[0], "cf": conferido(p, norm, aviso_cnpj)[1],
            "emp": p["Tipo de ponto"] in EMPRESA_TIPOS, "rp": rapp_selo(p),
            "doc": p["CNPJ"].strip() if p["Tipo de ponto"] in EMPRESA_TIPOS else "",
        })
    return json.dumps(out, ensure_ascii=False, separators=(",", ":"))


# Empresas (não lojas nem pontos públicos): o que o Desvia conferiu, em fatos, e se a própria empresa confirmou.
EMPRESA_TIPOS = ("Coleta e transporte", "Tratamento/destinação final", "Cooperativa/associação")


def conferido(p, norm, aviso_cnpj):
    if p["Tipo de ponto"] not in EMPRESA_TIPOS:
        return [], ""
    ck = []
    if p["CNPJ"].strip() and not aviso_cnpj(p):
        ck.append("CNPJ ativo")
    cf = ""
    if "confirmado pela empresa" in norm(p["Fonte"]):
        cf = p["Data verificação"].strip() or "s/d"
    return ck, cf


def grupos(ctx):
    """Grupos e canais de doação por cidade (dados/grupos.csv), chave = slug da cidade."""
    import csv
    from pathlib import Path
    arq = Path(__file__).resolve().parent.parent / "dados" / "grupos.csv"
    out = {}
    if arq.exists():
        for g in csv.DictReader(open(arq, encoding="utf-8")):
            out.setdefault(ctx["norm"](g["Cidade"]).replace(" ", "-"), []).append({"n": g["Nome"], "l": g["Link"], "t": g["Tipo"]})
    return out


def secao_doar(cid_slug, cidade, ctx):
    gs = grupos(ctx).get(cid_slug, [])
    if not gs:
        return ""
    lis = "".join(f'<li><a href="{esc(g["l"])}" target="_blank" rel="noopener nofollow">{esc(g["n"])} ↗</a></li>' for g in gs)
    return f"""<section class="doar hub-sec" id="doar">
<span class="section-tag">Doação</span>
<h2 class="section-title">Doar ou desapegar em {esc(cidade)}</h2>
<p class="resposta">Móveis, roupas, eletrônicos que funcionam e utensílios em bom estado costumam ir mais rápido por doação direta, em grupos da cidade, do que para um ponto de coleta. Anuncie com foto, bairro e se precisa retirar.</p>
<ul class="doar-links">{lis}</ul>
<p class="sub">Conhece um grupo ou instituição que recebe doações em {esc(cidade)}? <a href="{WHATSAPP}" target="_blank" rel="noopener">Indique para o Desvia</a>.</p>
</section>"""


def link_coleta(cidade):
    import csv
    from pathlib import Path
    arq = Path(__file__).resolve().parent.parent / "dados" / "cidades.csv"
    for c in csv.DictReader(open(arq, encoding="utf-8")):
        if (c.get("Município") or "").strip() == cidade and (c.get("Link coleta") or "").strip():
            return f'<a class="btn-ajuda" href="coleta-de-lixo/">🗓️ Dia da coleta de lixo no seu bairro</a>'
    return ""


# Ícones dos cartões de tipo de resíduo (mesmos da página de Mandaguari)
ICONES = {"reciclaveis": "♻️", "eletronicos": "💻", "pilhas-e-baterias": "🔋", "lampadas": "💡", "medicamentos": "💊",
          "oleo-de-cozinha": "🫙", "oleo-lubrificante": "🛢️", "pneus": "🚗", "entulho": "🧱", "moveis-e-volumosos": "🛋️",
          "madeira": "🪵", "poda-e-galhos": "🌿", "organicos": "🥦", "texteis": "👕", "sucata-metalica": "🔩",
          "tintas-e-solventes": "🎨", "residuos-perigosos": "☢️", "residuos-de-saude": "🩺", "embalagens-de-agrotoxico": "🧪",
          "limpa-fossa": "🚽", "residuos-classe-ii": "🏭", "escovas-e-esponjas": "🧽"}


def corpo_hub(cid_slug, cidade, pts, cats_ordem, nomes, por_cat, ctx):
    chips = "".join(
        f'<button type="button" class="chip" data-cat="{s}" aria-pressed="false">{esc(nomes[s][1])} <span class="n">{len(por_cat[s])}</span></button>'
        for s in cats_ordem)
    cats_js = json.dumps({s: nomes[s][1] for s in cats_ordem}, ensure_ascii=False)
    n_val = sum(1 for p in pts if ctx["selo"](p)[0] == "ok")
    cards = "".join(f'<a class="cat-card" href="{s}/"><span class="cat-icon" aria-hidden="true">{ICONES.get(s, "♻️")}</span>'
                    f'<span>{esc(nomes[s][1])}</span><small>{len(por_cat[s])} {"local" if len(por_cat[s]) == 1 else "locais"}</small></a>' for s in cats_ordem)
    return f"""<section class="hub-hero">
 <div class="hub-hero-inner">
  <nav class="trilha" aria-label="Você está em"><a href="../">Cidades</a> › {esc(cidade)}</nav>
  <span class="hero-badge">{esc(cidade)} · PR</span>
  <h1>Onde doar, reciclar e descartar <em>em {esc(cidade)}</em></h1>
  <p class="resposta">Pontos de entrega, brechós, cooperativas e empresas de {esc(cidade)}, com a situação da licença de cada uma.</p>
  <div class="hero-btns"><a class="btn-primary" href="#categorias">O que você quer descartar?</a><a class="btn-secondary" href="#pontos">Ver mapa de pontos</a></div>
  <figure class="hub-foto"><div class="moldura"><img src="../../imagens/coop.webp" alt="Equipe de uniforme azul separando materiais recicláveis em uma esteira de triagem" width="906" height="683" fetchpriority="high" decoding="async"></div></figure>
 </div>
</section>
<div class="hub-stats">
 <div class="stat"><b>{len(pts)}</b><span>locais no mapa</span></div>
 <div class="stat"><b>{n_val}</b><span>com licença válida</span></div>
 <div class="stat"><b>{len(cats_ordem)}</b><span>tipos de resíduo</span></div>
 <div class="stat"><b>100%</b><span>grátis e sem cadastro</span></div>
</div>

<section class="hub-sec" id="categorias">
 <span class="section-tag">O que descartar</span>
 <h2 class="section-title">O que você quer descartar?</h2>
 <p class="section-desc">Escolha o tipo de resíduo e veja onde levar em {esc(cidade)}.</p>
 <div class="cat-grid">{cards}</div>
 <div class="atalhos-topo"><button type="button" class="btn-ajuda" data-ajuda>🧭 Não sei se doo, vendo ou descarto</button>
 {link_coleta(cidade)}</div>
</section>

<section class="hub-sec hub-sec-pontos" id="pontos">
 <span class="section-tag">Mapa de pontos</span>
 <h2 class="section-title">Pontos de descarte em {esc(cidade)}</h2>
 <p class="section-desc">Busque pelo resíduo ou pelo nome. Clique num ponto para ver endereço, telefone e a situação da licença.</p>
</section>
<section class="ferramenta" aria-label="Mapa e lista com filtros">
  <aside class="painel">
    <div class="filtros">
      <input id="q" type="search" placeholder="O que você tem? sofá, roupa, pilha, remédio, nome da empresa…" autocomplete="off" aria-label="Buscar">
      <button type="button" class="btn-perto" data-perto>📍 Perto de mim</button>
      <details class="mais-filtros" id="maisFiltros"><summary>Filtros <span class="n-filtros" id="nFiltros"></span></summary>
      <div>
        <div class="flabel">O que você quer fazer</div>
        <div class="seg" role="group" aria-label="Tipo de atendimento" id="seg">
          <button type="button" data-p="todos" aria-pressed="true">Todos</button>
          <button type="button" data-p="doar" aria-pressed="false">Doar</button>
          <button type="button" data-p="vender" aria-pressed="false">Vender ou trocar</button>
          <button type="button" data-p="reciclar" aria-pressed="false">Reciclar</button>
          <button type="button" data-p="descartar" aria-pressed="false">Descartar com segurança</button>
          <button type="button" data-p="empresa" aria-pressed="false">Empresas: coleta e destinação</button>
        </div>
      </div>
      <div>
        <div class="flabel">Tipo de resíduo</div>
        <div class="chips" id="chips">{chips}</div>
      </div>
      <div class="checks">
        <label><input type="checkbox" id="fLic"> Esconder licença ambiental vencida ou não localizada</label>
        <label><input type="checkbox" id="fLoc"> Só com sede em {esc(cidade)}</label>
      </div>
      </details>
    </div>
    <div class="listhead"><span><b id="count">0</b> resultados</span><button type="button" class="limpar" id="limpar" data-limpar>Limpar filtros</button></div>
    <div class="lista-js" id="lista" aria-live="polite"></div>
  </aside>
  <div class="mapa-wrap"><div id="mapa" role="region" aria-label="Mapa"></div>
    <div class="legenda" role="group" aria-label="Filtrar pela situação da licença"><b>Cor dos pontos</b><small>Toque para mostrar ou esconder</small><button type="button" data-st="valida" aria-pressed="true"><i style="background:#2A7A2A"></i>Licença ambiental válida</button><button type="button" data-st="vencida" aria-pressed="true"><i style="background:#C77700"></i>Licença ambiental vencendo ou vencida</button><button type="button" data-st="publico" aria-pressed="true"><i style="background:#1A3A8F"></i>Serviço público</button><button type="button" data-st="entrega" aria-pressed="true"><i style="background:#2B7A8C"></i>Ponto de entrega</button><button type="button" data-st="nao_localizada" aria-pressed="true"><i style="background:#7A7F8C"></i>Licença ambiental não localizada</button></div>
  </div>
</section>

{secao_doar(cid_slug, cidade, ctx)}

{secao_empresas(cid_slug, cidade)}

{ctx.get("servicos", "")}

<p class="pedir-cidade">Não achou o resíduo que procurava em {esc(cidade)}? <a href="{PEDIR_RESIDUO}&entry.1952163065={urllib.parse.quote(cidade)}" target="_blank" rel="noopener">Peça para incluir</a>. Os pedidos mais frequentes entram primeiro.</p>

<script>
var PONTOS = {dados_js(pts, cid_slug, ctx)};
var CATS = {cats_js};
var SINONIMOS = {json.dumps(SINONIMOS, ensure_ascii=False)};
var PEDIR_RESIDUO = "https://docs.google.com/forms/d/e/1FAIpQLSdVWXuT2sFSa57aPxEIei0YLQuAFriagAevpUHBohCyu9sAWQ/viewform?usp=pp_url";
var DESVIA_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdV7aBhtu6Lx6uHXM5MxB13WXaX9or0uAkJa9rJz395m_Rj4Q/viewform";
var CONFIRMAR_EMPRESA = "{CONFIRMAR_EMPRESA}";
var GRUPOS = {json.dumps(grupos(ctx), ensure_ascii=False)};
var DESVIA_CIDADES = {json.dumps({cid_slug: cidade}, ensure_ascii=False)};
</script>
<script src="../hub.js" defer></script>
<script src="../webmcp.js" defer></script>"""
