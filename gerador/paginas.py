import urllib.parse
"""Página inicial (busca única, estilo agregador) e guias por tipo de resíduo."""
import json
from sinonimos import SINONIMOS
from html import escape as _esc

import hierarquia as H
import guias as G
import guias_empresa as GE
import hub

WHATSAPP = hub.WHATSAPP
PREFEITURA = WHATSAPP + "?text=" + "Ol%C3%A1!%20Sou%20de%20uma%20prefeitura%20e%20quero%20saber%20mais%20sobre%20o%20Desvia."
CADASTRO = "https://docs.google.com/forms/d/e/1FAIpQLSdV7aBhtu6Lx6uHXM5MxB13WXaX9or0uAkJa9rJz395m_Rj4Q/viewform"  # formulário Google (cadastro de empresa / incluir cidade / correção)


def esc(t):
    return _esc(t or "", quote=True)


# Fontes públicas e programas de logística reversa consultados (palavra-chave na coluna Fonte -> nome)
FONTES = [("iat", "IAT"), ("ibama", "Ibama (CTF)"), ("ctf", "Ibama (CTF)"), ("receita", "Receita Federal"),
          ("sema", "SEMA Londrina"), ("sga", "SEMA Londrina"), ("prefeitura", "Prefeituras"), ("cmtu", "Prefeituras"),
          ("samae", "Prefeituras"), ("abree", "ABREE"), ("green eletron", "Green Eletron"), ("reciclus", "Reciclus"),
          ("reciclanip", "Reciclanip"), ("ecomed", "EcoMed"), ("logmed", "LogMed")]


def fontes_usadas(pontos):
    achadas = {"SINISA"}  # indicadores das páginas de coleta
    for p in pontos:
        f = (p.get("Fonte") or "").lower()
        for chave, nome in FONTES:
            if chave in f:
                achadas.add(nome)
    return sorted(achadas)


GUIA_ICONES = {
 "embalagens-de-agrotoxico": ('#7CB518','<path d="M16 14h16l2 6v20H14V20zM20 8h8v6h-8zM18 28h12M18 34h12"/>'),
 "limpa-fossa": ('#8A5A33','<rect x="6" y="24" width="30" height="14" rx="3"/><path d="M36 28h6M36 34h6M12 24v-6h10v6M10 38v3M32 38v3"/>'),
 "madeira": ('#B07A3C','<ellipse cx="24" cy="14" rx="14" ry="6"/><path d="M10 14v20c0 3 6 6 14 6s14-3 14-6V14M18 14c0 2 3 3 6 3"/>'),
 "oleo-lubrificante": ('#222','<path d="M12 36h24l-3-16H15zM20 20v-6h8v6M30 12l8-4M24 28c3 3 3 5 0 6-3-1-3-3 0-6z"/>'),
 "organicos": ('#2E9A5B','<path d="M10 38c0-16 10-26 28-28 0 18-10 28-28 28zM10 38l16-16"/>'),
 "poda-e-galhos": ('#2E9A5B','<path d="M24 42V22M24 30l-9-8M24 26l9-9M24 22V8M15 22l-5-5M33 17l5-5"/><circle cx="24" cy="8" r="3"/>'),
 "residuos-classe-ii": ('#8E98A3','<path d="M14 14h20l-2 26H16zM10 14h28M20 8h8v6M20 22v12M28 22v12"/>'),
 "residuos-de-saude": ('#E94B4B','<rect x="8" y="14" width="32" height="26" rx="4"/><path d="M24 20v14M17 27h14M18 14v-4h12v4"/>'),
 "residuos-perigosos": ('#F2C230','<path d="M24 6l19 34H5zM24 18v10M24 32v3"/>'),
 "tintas-e-solventes": ('#F28C30','<path d="M10 20h28l-3 20H13zM14 20v-4a10 10 0 0 1 20 0v4M10 28h28"/>'),
 "como-separar-o-lixo": ('#2F6FDE','<path d="M12 12h10v10H12zM26 12h10v10H26zM12 26h10v10H12zM26 26h10v10H26z"/>'),
 "reciclaveis": ('#2F6FDE','<path d="M16 10l8-4 8 8M32 14l-4 8h10M34 36l-8 4-6-8M20 32l8-2-2 10M12 34l-4-8 12-2"/>'),
 "sucata-metalica": ('#8E98A3','<path d="M8 30l8-10h20l4 10zM8 30v8h32v-8M16 30v8M24 30v8M32 30v8"/>'),
 "texteis": ('#E94B8B','<path d="M16 8l-10 8 6 6 4-3v21h16V19l4 3 6-6-10-8c-1 4-4 6-8 6s-7-2-8-6z"/>'),
 "pilhas-e-baterias": ('#E94B4B','<rect x="14" y="16" width="20" height="26" rx="3"/><path d="M20 12h8v4h-8zM19 26l6-5v5h4l-6 6v-5z"/>'),
 "eletronicos": ('#2F6FDE','<rect x="8" y="12" width="32" height="20" rx="3"/><path d="M18 40h12M24 32v8"/>'),
 "oleo-de-cozinha": ('#8A5A33','<path d="M24 8c6 8 11 14 11 21a11 11 0 0 1-22 0c0-7 5-13 11-21z"/><path d="M19 30a5 5 0 0 0 5 5"/>'),
 "entulho": ('#8E98A3','<path d="M6 38h36M10 38V28h12v10M22 38V24h14v14M16 28v-4h8"/>'),
 "lampadas": ('#F2C230','<path d="M24 7a11 11 0 0 0-6 20v5h12v-5a11 11 0 0 0-6-20zM19 37h10M21 41h6"/>'),
 "pneus": ('#222','<circle cx="24" cy="24" r="16"/><circle cx="24" cy="24" r="6"/><path d="M24 8v10M24 30v10M8 24h10M30 24h10"/>'),
 "medicamentos": ('#E94B8B','<rect x="8" y="17" width="32" height="14" rx="7" transform="rotate(-35 24 24)"/><path d="M19 12l10 24" transform="rotate(-35 24 24) translate(0 0)"/>'),
 "moveis-e-volumosos": ('#2E9A5B','<path d="M10 22v-6a4 4 0 0 1 4-4h20a4 4 0 0 1 4 4v6M6 24a4 4 0 0 1 8 0v4h20v-4a4 4 0 0 1 8 0v10H6zM12 38v4M36 38v4"/>'),
}
def guia_icone(s):
    cor, d = GUIA_ICONES.get(s, ("#145C43", '<circle cx="24" cy="24" r="14"/><path d="M18 24l5 5 8-10"/>'))
    return (f'<svg class="gi" viewBox="0 0 48 48" width="56" height="56" aria-hidden="true" fill="none" stroke="#0D2A21" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="24" cy="24" r="23" fill="{cor}" fill-opacity=".22" stroke="none"/>{d}</svg>')

GUIA_FOTOS = {
 "pilhas-e-baterias": ("baterias", "Mão com luva amarela separando pilhas usadas em uma caixa de papelão", 900, 597),
 "entulho": ("entulho", "Pilha grande de tijolos quebrados sob um céu azul", 1016, 666),
 "reciclaveis": ("plastico", "Homem separando garrafas plásticas ao lado de lixeiras verde e azul", 1018, 677),
 "texteis": ("roupas", "Voluntários separando roupas doadas em caixas plásticas, em um salão com luz natural", 1020, 674),
}
def guia_visual(s):
    if s in GUIA_FOTOS:
        n, alt, w, h = GUIA_FOTOS[s]
        return f'<figure class="guia-fig"><div class="moldura guia-foto"><img src="../../imagens/{n}.webp" alt="{alt}" width="{w}" height="{h}" decoding="async"></div></figure>'
    return f'<div class="guia-band">{guia_icone(s)}</div>'




def home(pontos, cidades, nomes, cats_ordem, contagens, ctx, hoje):
    total = len(pontos)
    fontes = fontes_usadas(pontos)
    n_lic = sum(1 for p in pontos if p["_status"] in ("valida", "vencendo"))
    opcoes_cidade = "".join(f'<option value="{s}">{esc(c)}</option>' for s, c in cidades.items())
    chips = "".join(
        f'<button type="button" class="chip" data-cat="{s}" aria-pressed="false">{esc(nomes[s][1])} <span class="n">{n}</span></button>'
        for s, n in cats_ordem)
    atalhos = ["pilhas-e-baterias", "eletronicos", "oleo-de-cozinha", "entulho", "lampadas", "pneus", "medicamentos", "moveis-e-volumosos"]
    atalhos_html = "".join(f'<button type="button" data-atalho="{s}">{esc(nomes[s][1])}</button>'
                           for s in atalhos if s in dict(cats_ordem))
    guias_html = "".join(
        f'<li><a href="guias/{s}/"><span>{esc(nomes[s][1])}</span><small>{esc(G.GUIAS[s]["intro"][:80].rsplit(" ", 1)[0])}…</small></a></li>'
        for s in atalhos if s in G.GUIAS and s in dict(cats_ordem))
    cidades_html = "".join(
        f'<li><a href="residuos/{s}/"><span>{esc(c)}</span><small>{len(contagens[s])} tipos de resíduo</small></a></li>'
        for s, c in cidades.items())
    n_pts = {cs: sum(1 for p in pontos if cs in p["_cidades"]) for cs in cidades}
    REGIOES = [("Região de Londrina", ["londrina", "cambe", "ibipora", "rolandia", "arapongas", "apucarana", "cambira", "jandaia-do-sul"]),
               ("Região de Maringá", ["maringa", "sarandi", "marialva", "mandaguari"])]
    regioes_html = "".join(
        f'<div class="regiao"><h3>{esc(nome)}</h3><ul>'
        + "".join(f'<li><a href="residuos/{s}/"><span>{esc(cidades[s])}</span><small>{n_pts[s]} pontos</small></a></li>'
                  for s in lista if s in cidades)
        + "</ul></div>" for nome, lista in REGIOES)
    FONTES_TXT = [
        ("IAT", "Instituto Água e Terra: licença ambiental das empresas no Paraná."),
        ("Ibama (CTF)", "Cadastro Técnico Federal: quem declara atividade com resíduos."),
        ("Receita Federal", "CNPJ, atividade, endereço e situação de cada empresa."),
        ("Prefeituras", "Ecopontos, coleta, cooperativas e regras de cada cidade."),
        ("SINISA", "Quanto lixo cada cidade gera e quanto recicla."),
        ("Programas de logística reversa", "Reciclus, Green Eletron, ABREE, Reciclanip, Jogue Limpo e LogMed: onde entregar lâmpadas, pilhas, eletrônicos, pneus, embalagens e remédios."),
    ]
    fontes_html = "".join(f'<li><b>{esc(n)}</b><span>{esc(t)}</span></li>' for n, t in FONTES_TXT)
    opcoes_tipo = "".join(f'<option value="{s}">{esc(nomes[s][1])}</option>' for s, _ in cats_ordem)
    cats_js = json.dumps({s: nomes[s][1] for s, _ in cats_ordem}, ensure_ascii=False)
    faq = [
        ("De onde vêm os dados?", "De fontes públicas: o Instituto Água e Terra (IAT), que dá a licença ambiental no Paraná; o Cadastro Técnico Federal do Ibama; a Receita Federal; as prefeituras; e os programas oficiais de logística reversa. Cada local mostra de qual fonte veio a informação e em que data consultamos."),
        ("Por que aparecem empresas sem licença?", "Porque elas funcionam e você pode encontrá-las de qualquer jeito. O Desvia mostra todas e deixa claro a situação de cada uma: licença válida, vencida ou não localizada nas bases consultadas. Não localizada quer dizer que não achamos a licença nas fontes públicas; a empresa pode ter licença em outro órgão. Antes de contratar, peça a licença atual."),
        ("Sou empresa de coleta ou destinação. Como apareço com licença verificada?", "Mande sua licença pelo WhatsApp. Conferimos com o órgão que emitiu a licença e atualizamos o seu cadastro."),
        ("O Desvia é da prefeitura?", "Não. O Desvia é um projeto independente que reúne informações públicas. As regras oficiais de cada cidade são as da prefeitura e do órgão ambiental."),
    ]
    faq_html = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in faq)
    corpo = f"""<section class="hero-busca">
  <h1>Onde descartar, doar ou reciclar no norte do Paraná</h1>
  <p>Pontos de entrega, brechós, cooperativas e empresas de coleta em {len(cidades)} cidades, com a situação da licença ambiental de cada empresa.</p>
  <form class="busca" id="busca" role="search" toolname="buscar_onde_descartar_formulario" tooldescription="Busca onde descartar um resíduo em uma cidade, com a licença ambiental de cada empresa.">
    <label class="campo"><span>O que você tem?</span><input id="q" name="q" type="search" toolparamdescription="Resíduo a descartar, por exemplo pilha, óleo, entulho" placeholder="sofá, roupa, pilha, remédio, entulho…" autocomplete="off"></label>
    <label class="campo campo-cidade"><span>Cidade</span><select id="cidade" name="cidade" toolparamdescription="Cidade"><option value="">Todas as cidades</option>{opcoes_cidade}</select></label>
    <button type="submit">Buscar</button>
    <button type="button" class="btn-perto" data-perto>📍 Perto de mim</button>
    <details class="mais-filtros mf-home" id="maisFiltros"><summary>Filtros <span class="n-filtros" id="nFiltros"></span></summary><div class="busca-filtros">
      <label class="filtro"><span>O que você quer fazer</span><select id="fQuem" name="quem">
        <option value="todos">Tudo</option><option value="doar">Doar</option><option value="vender">Vender ou trocar</option>
        <option value="reciclar">Reciclar</option><option value="descartar">Descartar com segurança</option>
        <option value="empresa">Empresas: coleta e destinação</option></select></label>
      <label class="filtro"><span>Tipo de resíduo</span><select id="fTipo" name="tipo"><option value="">Todos os tipos</option>{opcoes_tipo}</select></label>
      <label class="filtro-lic"><input type="checkbox" id="fLic"> Esconder empresas com licença ambiental vencida ou não localizada</label>
    </div></details>
  <button type="button" class="limpar limpar-form" data-limpar>✕ Limpar filtros</button>
  </form>
  <button type="button" class="btn-ajuda" data-ajuda>🧭 Não sabe se doa, vende ou descarta? Me ajude a decidir</button>
  <ul class="selos"><li>{total} pontos e empresas</li><li>{len(cidades)} cidades</li><li title="{esc(", ".join(fontes))}">{len(fontes)} fontes consultadas</li><li>Licença ambiental conferida</li></ul>
</section>

<section class="ferramenta" id="resultados" data-esperar hidden aria-label="Resultados">
  <aside class="painel">
    <div class="listhead"><span><b id="count">0</b> resultados</span><button type="button" class="limpar" id="limpar" data-limpar>Limpar filtros</button></div>
    <div class="lista-js" id="lista" aria-live="polite"></div>
  </aside>
  <div class="mapa-wrap"><div id="mapa" role="region" aria-label="Mapa"></div>
    <div class="legenda" role="group" aria-label="Filtrar pela situação da licença"><b>Cor dos pontos</b><small>Toque para mostrar ou esconder</small><button type="button" data-st="valida" aria-pressed="true"><i style="background:#2A7A2A"></i>Licença ambiental válida</button><button type="button" data-st="vencida" aria-pressed="true"><i style="background:#C77700"></i>Licença ambiental vencendo ou vencida</button><button type="button" data-st="publico" aria-pressed="true"><i style="background:#1A3A8F"></i>Serviço público</button><button type="button" data-st="entrega" aria-pressed="true"><i style="background:#2B7A8C"></i>Ponto de entrega</button><button type="button" data-st="nao_localizada" aria-pressed="true"><i style="background:#7A7F8C"></i>Licença ambiental não localizada</button></div>
  </div>
</section>

<section class="fontes-sec" id="como-funciona">
  <h2>De onde vêm os dados</h2>
  <p class="sub">Informações públicas que hoje ficam espalhadas em vários sites, reunidas numa só busca e conferidas todo mês.</p>
  <ul class="fontes-grade">{fontes_html}</ul>
</section>

<section class="cidades-sec">
  <h2>Cidades</h2>
  <div class="regioes">{regioes_html}</div>
  {pedir_cidade()}
</section>

<section class="blocos">
  <div><h2>Guias de descarte</h2><p class="sub">Como descartar cada resíduo em casa e na empresa: onde levar e o que diz a lei.</p><ul class="grade">{guias_html}</ul><p><a href="guias/">Ver todos os guias →</a></p></div>
</section>

<section class="para-quem" id="empresas">
  <h2>Para quem é o Desvia</h2>
  <p class="sub">Hoje, a informação sobre resíduos fica espalhada. A Receita Federal mostra o que a empresa faz, mas não mostra a licença. A licença fica no Ibama, no Instituto Água e Terra (IAT) ou na prefeitura, cada um com o seu sistema. E as regras para o morador ficam no plano municipal de resíduos. O Desvia junta tudo em uma só busca.</p>
  <div class="pq-grade">
    <article class="pq"><span class="pq-tag">Quem precisa descartar</span><h3>Moradores, empresas e técnicos</h3>
      <p>Saiba se é melhor doar, vender, reciclar ou descartar, qual é a sua obrigação e onde levar. Em cada local, veja se ele tem licença.</p>
      <div class="pq-acoes"><button type="button" class="pq-btn" data-ajuda>Me ajude a decidir</button><a href="empresas/">Sua empresa está em dia? →</a></div></article>
    <article class="pq"><span class="pq-tag">Quem presta serviço</span><h3>Reuso, reciclagem, coleta, transporte e destinação</h3>
      <p>Apareça para quem procura o seu serviço. Conferimos a sua licença ambiental e mostramos no seu cadastro. Se houver pendência, você fica sabendo o que corrigir.</p>
      <div class="pq-acoes"><a class="pq-btn" href="{CADASTRO}" target="_blank" rel="noopener">Cadastrar minha empresa</a></div></article>
    <article class="pq"><span class="pq-tag">Prefeituras</span><h3>Gestão de resíduos e plano municipal (PMGIRS)</h3>
      <p>Veja quem trabalha com resíduos na cidade, com que licença, onde há pontos de entrega e onde faltam. Use no plano municipal, na fiscalização e para orientar a população.</p>
      <div class="pq-acoes"><a class="pq-btn" href="residuos/">Veja os dados da sua cidade</a></div></article>
  </div>
</section>



<section class="faq"><h2>Perguntas frequentes</h2>{faq_html}</section>

<script>
var PONTOS = {hub.dados_js(pontos, "", ctx)};
var CATS = {cats_js};
var SINONIMOS = {json.dumps(SINONIMOS, ensure_ascii=False)};
var DESVIA_FORM = "{CADASTRO}";
var PEDIR_RESIDUO = "{hub.PEDIR_RESIDUO}";
var GRUPOS = {json.dumps(hub.grupos(ctx), ensure_ascii=False)};
var DESVIA_CIDADES = {json.dumps(cidades, ensure_ascii=False)};
</script>
<script src="residuos/hub.js" defer></script>
<script src="residuos/webmcp.js" defer></script>"""
    jsonld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Desvia",
               "url": ctx["base"] + "/",
               "potentialAction": {"@type": "SearchAction", "target": ctx["base"] + "/?q={search_term_string}",
                                   "query-input": "required name=search_term_string"}},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}]
    return corpo, jsonld


# Formulário de e-mail para empresas (Mailchimp). Endereço do "action" do formulário incorporado
# do público "Desvia empresas". Vazio = o bloco não aparece.
def home_v2(pontos, cidades, nomes, cats_ordem, contagens, ctx, hoje):
    total = len(pontos)
    fontes = fontes_usadas(pontos)
    n_lic = sum(1 for p in pontos if p["_status"] in ("valida", "vencendo"))
    opcoes_cidade = "".join(f'<option value="{s}">{esc(c)}</option>' for s, c in cidades.items())
    chips = "".join(
        f'<button type="button" class="chip" data-cat="{s}" aria-pressed="false">{esc(nomes[s][1])} <span class="n">{n}</span></button>'
        for s, n in cats_ordem)
    atalhos = ["pilhas-e-baterias", "eletronicos", "oleo-de-cozinha", "entulho", "lampadas", "pneus", "medicamentos", "moveis-e-volumosos"]
    atalhos_html = "".join(f'<button type="button" data-atalho="{s}">{esc(nomes[s][1])}</button>'
                           for s in atalhos if s in dict(cats_ordem))
    guias_html = "".join(
        f'<li><a href="guias/{s}/">{guia_icone(s)}<span>{esc(nomes[s][1])}</span><small>{esc(G.GUIAS[s]["intro"][:80].rsplit(" ", 1)[0])}…</small></a></li>'
        for s in atalhos if s in G.GUIAS and s in dict(cats_ordem))
    cidades_html = "".join(
        f'<li><a href="residuos/{s}/"><span>{esc(c)}</span><small>{len(contagens[s])} tipos de resíduo</small></a></li>'
        for s, c in cidades.items())
    n_pts = {cs: sum(1 for p in pontos if cs in p["_cidades"]) for cs in cidades}
    REGIOES = [("Região de Londrina", ["londrina", "cambe", "ibipora", "rolandia", "arapongas", "apucarana", "cambira", "jandaia-do-sul"]),
               ("Região de Maringá", ["maringa", "sarandi", "marialva", "mandaguari"])]
    pin = '<svg class="pin" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="#0D2A21" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z" fill="#CFF36B"/><circle cx="12" cy="9" r="2.5"/></svg>'
    regioes_html = "".join(
        f'<h3 class="regiao-t">{esc(nome)}</h3><ul class="fontes-grade cid-cards">'
        + "".join(f'<li><a href="residuos/{s}/">{pin}<b>{esc(cidades[s])}</b><span>{n_pts[s]} pontos</span></a></li>'
                  for s in lista if s in cidades)
        + "</ul>" for nome, lista in REGIOES)
    FONTES_TXT = [
        ("IAT", "Instituto Água e Terra: licença ambiental das empresas no Paraná."),
        ("Ibama (CTF)", "Cadastro Técnico Federal: quem declara atividade com resíduos."),
        ("Receita Federal", "CNPJ, atividade, endereço e situação de cada empresa."),
        ("Prefeituras", "Ecopontos, coleta, cooperativas e regras de cada cidade."),
        ("SINISA", "Quanto lixo cada cidade gera e quanto recicla."),
        ("Programas de logística reversa", "Reciclus, Green Eletron, ABREE, Reciclanip, Jogue Limpo e LogMed: onde entregar lâmpadas, pilhas, eletrônicos, pneus, embalagens e remédios."),
    ]
    fontes_html = "".join(f'<li><b>{esc(n)}</b><span>{esc(t)}</span></li>' for n, t in FONTES_TXT)
    opcoes_tipo = "".join(f'<option value="{s}">{esc(nomes[s][1])}</option>' for s, _ in cats_ordem)
    cats_js = json.dumps({s: nomes[s][1] for s, _ in cats_ordem}, ensure_ascii=False)
    faq = [
        ("De onde vêm os dados?", "De fontes públicas: o Instituto Água e Terra (IAT), que dá a licença ambiental no Paraná; o Cadastro Técnico Federal do Ibama; a Receita Federal; as prefeituras; e os programas oficiais de logística reversa. Cada local mostra de qual fonte veio a informação e em que data consultamos."),
        ("Por que aparecem empresas sem licença?", "Porque elas funcionam e você pode encontrá-las de qualquer jeito. O Desvia mostra todas e deixa claro a situação de cada uma: licença válida, vencida ou não localizada nas bases consultadas. Não localizada quer dizer que não achamos a licença nas fontes públicas; a empresa pode ter licença em outro órgão. Antes de contratar, peça a licença atual."),
        ("Sou empresa de coleta ou destinação. Como apareço com licença verificada?", "Mande sua licença pelo WhatsApp. Conferimos com o órgão que emitiu a licença e atualizamos o seu cadastro."),
        ("O Desvia é da prefeitura?", "Não. O Desvia é um projeto independente que reúne informações públicas. As regras oficiais de cada cidade são as da prefeitura e do órgão ambiental."),
    ]
    faq_html = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in faq)
    total_fmt = f"{total:,}".replace(",", ".")
    n_valida_fmt = f"{sum(1 for p in pontos if p['_status'] == 'valida'):,}".replace(",", ".")
    atalhos_hero = "".join(f'<button type="button" data-atalho="{s}">{esc(nomes[s][1])}</button>'
                           for s in ['pilhas-e-baterias', 'eletronicos', 'oleo-de-cozinha', 'entulho', 'moveis-e-volumosos'] if s in dict(cats_ordem))
    corpo = f"""<section class="hero-busca hero-c">
 <div class="hero-txt">
  <p class="eyebrow">Pra onde vai isso?</p>
  <h1>Onde <em>descartar, doar ou reciclar</em> no norte do Paraná</h1>
  <p class="lead">Pontos de entrega, brechós, cooperativas e empresas de coleta em {len(cidades)} cidades, com a situação da licença ambiental.</p>
  <form class="busca" id="busca" role="search" toolname="buscar_onde_descartar_formulario" tooldescription="Busca onde descartar um resíduo em uma cidade, com a licença ambiental de cada empresa.">
    <label class="campo"><span>O que você tem?</span><input id="q" name="q" type="search" toolparamdescription="Resíduo a descartar, por exemplo pilha, óleo, entulho" placeholder="sofá, roupa, pilha, remédio, entulho…" autocomplete="off"></label>
    <label class="campo campo-cidade"><span>Cidade</span><select id="cidade" name="cidade" toolparamdescription="Cidade"><option value="">Todas</option>{opcoes_cidade}</select></label>
    <button type="submit" class="btn-lupa" aria-label="Buscar" title="Buscar"><svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg></button>
  <button type="button" class="limpar limpar-form" data-limpar>✕ Limpar filtros</button>
  </form>
  <button type="button" class="btn-ajuda btn-ajuda-fora" data-ajuda>🧭 Não sabe se doa, vende ou descarta? Me ajude a decidir</button>
  <div class="atalhos-hero"><span>Mais buscados:</span>{atalhos_hero}</div>
 </div>
 <figure class="hero-foto"><div class="moldura"><picture><source type="image/webp" srcset="imagens/hero-mascara-640.webp 640w, imagens/hero-mascara.webp 1024w" sizes="(max-width: 860px) 100vw, 560px"><img src="imagens/hero-mascara.webp" alt="Moça de máscara deixando um copo descartável em uma lixeira de coleta em um parque" width="1024" height="681" fetchpriority="high" decoding="async"></picture></div><figcaption class="etq">Cada coisa, um destino</figcaption></figure>
</section>
<section class="numeros" aria-label="O Desvia em números"><div><b>{len(cidades)}</b><span>cidades</span></div><div><b>{total_fmt}</b><span>pontos e empresas</span></div><div><b>{n_valida_fmt}</b><span>empresas com licença ambiental válida</span></div><div><b>{len(cats_ordem)}</b><span>guias de descarte</span></div></section>
<div class="tira-cores" aria-hidden="true"><i style="background:var(--c-perigoso)"></i><i style="background:var(--c-papel)"></i><i style="background:var(--c-plastico)"></i><i style="background:var(--c-vidro)"></i><i style="background:var(--c-metal)"></i><i style="background:#1B1B1B"></i><i style="background:var(--c-organico)"></i><i style="background:var(--c-outros)"></i></div>

<section class="ferramenta" id="resultados" data-esperar hidden aria-label="Resultados">
  <aside class="painel">
    <div class="listhead"><span><b id="count">0</b> resultados</span><button type="button" class="limpar" id="limpar" data-limpar>Limpar filtros</button></div>
    <div class="res-ferr">
    <button type="button" class="btn-perto btn-perto-res" data-perto>📍 Perto de mim</button>
    <details class="mais-filtros mf-home" id="maisFiltros"><summary aria-label="Filtros" title="Filtros"><span class="n-filtros" id="nFiltros"></span></summary><div class="busca-filtros">
      <label class="filtro"><span>O que você quer fazer</span><select id="fQuem" name="quem">
        <option value="todos">Tudo</option><option value="doar">Doar</option><option value="vender">Vender ou trocar</option>
        <option value="reciclar">Reciclar</option><option value="descartar">Descartar com segurança</option>
        <option value="empresa">Empresas: coleta e destinação</option></select></label>
      <label class="filtro"><span>Tipo de resíduo</span><select id="fTipo" name="tipo"><option value="">Todos os tipos</option>{opcoes_tipo}</select></label>
      <label class="filtro-lic"><input type="checkbox" id="fLic"> Esconder empresas com licença ambiental vencida ou não localizada</label>
    </div></details>
    </div>

    <div class="lista-js" id="lista" aria-live="polite"></div>
  </aside>
  <div class="mapa-wrap"><div id="mapa" role="region" aria-label="Mapa"></div>
    <div class="legenda" role="group" aria-label="Filtrar pela situação da licença"><b>Cor dos pontos</b><small>Toque para mostrar ou esconder</small><button type="button" data-st="valida" aria-pressed="true"><i style="background:#2A7A2A"></i>Licença ambiental válida</button><button type="button" data-st="vencida" aria-pressed="true"><i style="background:#C77700"></i>Licença ambiental vencendo ou vencida</button><button type="button" data-st="publico" aria-pressed="true"><i style="background:#1A3A8F"></i>Serviço público</button><button type="button" data-st="entrega" aria-pressed="true"><i style="background:#2B7A8C"></i>Ponto de entrega</button><button type="button" data-st="nao_localizada" aria-pressed="true"><i style="background:#7A7F8C"></i>Licença ambiental não localizada</button></div>
  </div>
</section>

<section class="blocos">
  <div><h2>O que você tem em casa?</h2><p class="sub">Escolha o resíduo e veja como descartar e onde levar na sua cidade.</p><ul class="grade">{guias_html}</ul><p><a href="guias/">Ver todos os guias →</a></p></div>
</section>

<section class="cidades-sec">
  <h2>Escolha sua cidade</h2>
  <p class="sub">Coleta de lixo, pontos de entrega e empresas de cada cidade.</p>
  <div class="regioes">{regioes_html}</div>
  {pedir_cidade()}
</section>

<section class="mosaico-sec" aria-labelledby="h-mosaico">
  <h2 class="sec-h" id="h-mosaico">Cada coisa no seu caminho, com gente no caminho</h2>
  <div class="mosaico">
    <a class="m-a" href="guias/pilhas-e-baterias/"><img src="imagens/baterias.webp" alt="Mão com luva amarela separando pilhas usadas em uma caixa de papelão" width="900" height="597" loading="lazy" style="object-position:55% 60%"><span class="lb" style="background:var(--c-perigoso)">Perigosos</span></a>
    <a class="m-b" href="guias/reciclaveis/"><img src="imagens/papel.webp" alt="Mão deixando um papelão dobrado em uma lixeira azul de reciclagem" width="453" height="682" loading="lazy"><span class="lb" style="background:var(--c-papel);color:#fff">Papel</span></a>
    <a class="m-c" href="guias/reciclaveis/"><img src="imagens/vidro.webp" alt="Mão pegando uma garrafa de vidro dentro de uma pia com outras garrafas" width="494" height="666" loading="lazy"><span class="lb" style="background:var(--c-vidro)">Vidro</span></a>
    <a class="m-d" href="guias/oleo-de-cozinha/"><img src="imagens/oleo.webp" alt="Duas garrafas PET com óleo de cozinha usado" width="450" height="679" loading="lazy"><span class="lb" style="background:var(--c-organico);color:#fff">Óleo</span></a>
    <a class="m-e" href="guias/reciclaveis/"><img src="imagens/plastico.webp" alt="Homem separando garrafas plásticas ao lado de lixeiras verde e azul" width="1018" height="677" loading="lazy" style="object-position:55% 45%"><span class="lb" style="background:var(--c-plastico);color:#fff">Plástico</span></a>
    <a class="m-f" href="guias/entulho/"><img src="imagens/entulho.webp" alt="Pilha grande de tijolos quebrados sob um céu azul" width="1016" height="666" loading="lazy" style="object-position:50% 70%"><span class="lb" style="background:var(--c-outros)">Entulho</span></a>
    <a class="m-g" href="guias/sucata-metalica/"><img src="imagens/metal.webp" alt="Mão amassando uma lata de alumínio sobre uma pia com outras latas" width="450" height="678" loading="lazy"><span class="lb" style="background:var(--c-metal)">Metal</span></a>
  </div>
</section>

<section class="metade" aria-labelledby="h-pessoas">
  <div class="foto"><img src="imagens/coop.webp" alt="Equipe de uniforme azul separando materiais recicláveis em uma esteira de triagem" width="906" height="683" loading="lazy"></div>
  <div class="txt"><span class="mono">Quem faz acontecer</span><h2 class="sec-h" id="h-pessoas">Atrás de cada ponto, uma pessoa</h2><p>Cooperativas, comerciantes e técnicos que recebem o que você leva. O Desvia reúne dados de fontes públicas e mostra o contato e a situação da licença de cada um. Ligue antes de levar.</p><a class="pq-btn" href="residuos/">Conhecer os pontos</a></div>
</section>

<section class="escada-sec" aria-labelledby="h-escada">
  <div><h2 class="sec-h" id="h-escada">Antes de jogar fora, nesta ordem</h2>
    <ol class="degraus"><li>1 Reusar</li><li>2 Consertar</li><li>3 Reciclar</li><li>4 Tratar</li><li>5 Aterro</li></ol>
    <p class="nota">Ordem da Lei 12.305/2010, a Política Nacional de Resíduos Sólidos.</p></div>
  <div class="escada-foto"><div class="moldura"><img src="imagens/roupas.webp" alt="Voluntários separando roupas doadas em caixas plásticas, em um salão com luz natural" width="1020" height="674" loading="lazy" style="object-position:35% 50%"></div>
    <div class="num-flutua"><b>{total_fmt}</b>pontos em {len(cidades)} cidades do Paraná</div></div>
</section>

<section class="fontes-sec" id="como-funciona">
  <h2>De onde vêm os dados</h2>
  <p class="sub">Informações públicas que hoje ficam espalhadas em vários sites, reunidas numa só busca, com a data da consulta em cada ponto.</p>
  <ul class="fontes-grade">{fontes_html}</ul>
</section>

<section class="para-quem" id="empresas">
  <div class="pq-topo">
    <div class="pq-intro"><h2>Para quem é o Desvia</h2>
    <p class="sub">Hoje, a informação sobre resíduos fica espalhada. A Receita Federal mostra o que a empresa faz, mas não mostra a licença. A licença fica no Ibama, no Instituto Água e Terra (IAT) ou na prefeitura, cada um com o seu sistema. E as regras para o morador ficam no plano municipal de resíduos. O Desvia junta tudo em uma só busca.</p></div>
    <figure class="empresas-foto"><img src="imagens/tecnico.webp" alt="Técnico de capacete e colete refletivo anotando em uma prancheta dentro de um galpão" width="1021" height="677" loading="lazy"><figcaption class="etq"><a href="empresas/">Sua empresa está em dia? →</a></figcaption></figure>
  </div>
  <div class="pq-grade">
    <article class="pq"><span class="pq-tag">Quem precisa descartar</span><h3>Moradores, empresas e técnicos</h3>
      <p>Saiba se é melhor doar, vender, reciclar ou descartar, qual é a sua obrigação e onde levar. Em cada local, veja se ele tem licença.</p>
      <div class="pq-acoes"><button type="button" class="pq-btn" data-ajuda>Me ajude a decidir</button><a href="empresas/">Sua empresa está em dia? →</a></div></article>
    <article class="pq"><span class="pq-tag">Quem presta serviço</span><h3>Reuso, reciclagem, coleta, transporte e destinação</h3>
      <p>Apareça para quem procura o seu serviço. Conferimos a sua licença ambiental e mostramos no seu cadastro. Se houver pendência, você fica sabendo o que corrigir.</p>
      <div class="pq-acoes"><a class="pq-btn" href="{CADASTRO}" target="_blank" rel="noopener">Cadastrar minha empresa</a></div></article>
    <article class="pq"><span class="pq-tag">Prefeituras</span><h3>Gestão de resíduos e plano municipal (PMGIRS)</h3>
      <p>Veja quem trabalha com resíduos na cidade, com que licença, onde há pontos de entrega e onde faltam. Use no plano municipal, na fiscalização e para orientar a população.</p>
      <div class="pq-acoes"><a class="pq-btn" href="residuos/">Veja os dados da sua cidade</a></div></article>
  </div>
</section>



<section class="faixa-emp"><div><h2>Sua empresa recebe ou recolhe resíduos?</h2><p>Apareça para quem procura onde descartar. O cadastro é gratuito.</p></div><div class="faixa-bt"><a class="pq-btn" href="{CADASTRO}" target="_blank" rel="noopener" data-goatcounter-click="cadastro-home-faixa">Cadastre sua empresa</a><a class="faixa-sec" href="empresas/">Para empresas</a></div></section>

<section class="faq"><h2>Perguntas frequentes</h2>{faq_html}</section>

<script>
var PONTOS = {hub.dados_js(pontos, "", ctx)};
var CATS = {cats_js};
var SINONIMOS = {json.dumps(SINONIMOS, ensure_ascii=False)};
var DESVIA_FORM = "{CADASTRO}";
var PEDIR_RESIDUO = "{hub.PEDIR_RESIDUO}";
var GRUPOS = {json.dumps(hub.grupos(ctx), ensure_ascii=False)};
var DESVIA_CIDADES = {json.dumps(cidades, ensure_ascii=False)};
</script>
<script src="residuos/hub-v2.js" defer></script>
<script src="residuos/webmcp.js" defer></script>"""
    jsonld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Desvia",
               "url": ctx["base"] + "/",
               "potentialAction": {"@type": "SearchAction", "target": ctx["base"] + "/?q={search_term_string}",
                                   "query-input": "required name=search_term_string"}},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}]
    return corpo, jsonld


# Formulário de e-mail para empresas (Mailchimp). Endereço do "action" do formulário incorporado
# do público "Desvia empresas". Vazio = o bloco não aparece.


MAILCHIMP_EMPRESAS = "https://projetomawe.us13.list-manage.com/subscribe/post?u=41376a1190b5d4c5fcb210b51&id=aa45047ff7&f_id=001592eaf0"
# Etiqueta que o Mailchimp põe em cada contato deste formulário (campo "tags" do código incorporado, 31/12/2026).
MAILCHIMP_ETIQUETA = "7237360"
# O visual dos guias só muda depois de 19/01/2027 (decisão da Jen, 26/12/2026). True = o formulário
# aparece também nos guias para empresas (perigosos, saúde e Classe II).
EMAIL_NOS_GUIAS = False



def oferta_implantacao(origem):
    """Serviço de escopo fechado da Mawé: implantação de coleta seletiva (decisão da Jen, 10/12/2026)."""
    msg = urllib.parse.quote("Olá! Vi no Desvia a implantação de coleta seletiva e quero um orçamento. Local (condomínio, escola ou empresa) e cidade: ")
    itens = ["<b>Visita e diagnóstico:</b> o que vocês geram e onde o lixo nasce.",
             "<b>Layout das lixeiras:</b> quantas, de que tipo e em que lugar.",
             "<b>Placas com o seu logo e as suas cores</b>, prontas para a gráfica.",
             "<b>Contato com a cooperativa</b> ou a coleta seletiva da cidade.",
             "<b>Treinamento curto</b> com a equipe, os alunos ou os moradores.",
             "<b>Retorno em 30 dias:</b> olhamos os coletores e ajustamos o que não funcionou."]
    return (f'<section class="oferta" id="implantacao"><span class="pq-tag">Serviço da Mawé, que mantém o Desvia</span>'
            f'<h2>Implantação de coleta seletiva</h2>'
            f'<p>Para condomínios, escolas e empresas de Londrina e região. A gente monta a separação com vocês, do diagnóstico à rotina funcionando.</p>'
            f'<ol>{"".join(f"<li>{i}</li>" for i in itens)}</ol>'
            f'<p class="oferta-pgrs">Na empresa, a implantação pode fazer parte do PGRS, com MTR e Certificado de Destinação Final em dia.</p>'
            f'<a class="oferta-btn" href="{WHATSAPP}?text={msg}" target="_blank" rel="noopener" data-goatcounter-click="mawe-implantacao-{origem}">Pedir orçamento pelo WhatsApp</a></section>')

def form_email(origem):
    """Captura de e-mail para empresas: boletim mensal. Sempre nas páginas para empresas (pedido da Jen, 07/12/2026)."""
    if not MAILCHIMP_EMPRESAS:
        return ""
    from urllib.parse import urlparse, parse_qs
    q = parse_qs(urlparse(MAILCHIMP_EMPRESAS).query)
    isca = f"b_{q.get('u', [''])[0]}_{q.get('id', [''])[0]}"
    return f"""<form class="news" action="{esc(MAILCHIMP_EMPRESAS)}" method="post" target="_blank">
<p><b>Receba por e-mail o que muda para empresas</b> em resíduos e licenciamento no Paraná: prazos, normas novas e licenças vencendo. Um e-mail por mês.</p>
<div class="news-campos"><label for="news-email" class="visivel-leitor">Seu e-mail</label><input type="email" name="EMAIL" id="news-email" required placeholder="seu e-mail profissional" autocomplete="email">
<input type="hidden" name="tags" value="{esc(MAILCHIMP_ETIQUETA)}"><input type="hidden" name="FONTE" value="Desvia"><input type="hidden" name="ORIGEM" value="desvia.eco.br/{esc(origem)}"><div aria-hidden="true" style="position:absolute;left:-5000px"><input type="text" name="{esc(isca)}" tabindex="-1" value=""></div>
<button type="submit" data-goatcounter-click="email-empresas-{esc(origem)}">Quero receber</button></div>
<p class="news-lgpd">Ao se inscrever, você concorda em receber e-mails do Desvia. Dá para sair a qualquer momento pelo link no fim de cada e-mail. <a href="{'../' * origem.count('/')}../privacidade/">Privacidade</a>.</p>
</form>"""


def _validas_html(slug, cidades, validas):
    itens = "".join(f'<li><a href="../../residuos/{c}/{slug}/"><span>{esc(nome)}</span><small>{validas[c]} com licença válida</small></a></li>'
                    for c, nome in cidades.items() if validas.get(c))
    return itens


def ordem_3r(slug, acoes_cat):
    h = H.HIERARQUIA.get(slug)
    if not h:
        return ""
    itens = []
    for k, tit, filtro, rot in H.PASSOS:
        if not h.get(k):
            continue
        n = (acoes_cat or {}).get(filtro, 0)
        link = f' <a href="../../?r={slug}&amp;p={filtro}#resultados">{esc(rot)}</a>' if filtro and n else ""
        itens.append(f"<li><b>{esc(tit)}</b> {esc(h[k])}{link}</li>")
    sep = H.ACONDICIONAR.get(slug)
    sep_html = ('<h2 id="separar">Como separar e guardar até levar</h2><ul>' + "".join(f"<li>{esc(t)}</li>" for t in sep) + '</ul>') if sep else ""
    return ('<h2 id="ordem">Antes de jogar fora, nesta ordem</h2>'
            '<p>A Política Nacional de Resíduos Sólidos (Lei 12.305/2010, art. 9º) manda, nesta ordem: evitar e reduzir o lixo, reutilizar, reciclar, tratar e, só no fim, mandar para o aterro. Na prática:</p>'
            f'<ol class="passos-3r">{"".join(itens)}</ol>' + sep_html)


def guia(slug, nomes, contagens, cidades, validas=None, acoes_cat=None):
    g = G.GUIAS[slug]
    x = GE.EXTRA.get(slug, {})
    frase, curto = nomes[slug]
    casa = "".join(f"<li>{esc(x)}</li>" for x in g["casa"])
    lei = "".join(f"<li>{esc(x)}</li>" for x in g["lei"])
    lei = lei.replace("Resolução CONAMA", "Resolução do Conselho Nacional do Meio Ambiente (CONAMA)", 1)
    lei = lei.replace("RDC ANVISA", "Resolução da Diretoria Colegiada (RDC) da Agência Nacional de Vigilância Sanitária (Anvisa)", 1)
    onde = "".join(
        f'<li><a href="../../residuos/{c}/{slug}/"><span>{esc(nome)}</span><small>{contagens[c][slug]} {"opção" if contagens[c][slug] == 1 else "opções"}</small></a></li>'
        for c, nome in cidades.items() if slug in contagens[c])
    faq = g["faq"] + x.get("faq_extra", [])
    faq_html = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in faq)
    corpo = f"""<nav class="trilha" aria-label="Você está em"><a href="../../">Início</a> › <a href="../">Guias</a> › {esc(curto)}</nav>
<article class="guia">
<h1>Como descartar {esc(frase)}</h1>
<p class="resposta">{esc(g['intro'])}</p>
<h2 id="onde">Onde levar: escolha a sua cidade</h2>
{f'<ul class="grade-mini">{onde}</ul>' if onde else '<p>Ainda não temos pontos cadastrados para este resíduo nas cidades atendidas.</p>'}
<nav class="sumario" aria-label="Neste guia">{'<a href="#ordem">Nesta ordem</a>' if slug in H.HIERARQUIA else ""}{'<a href="#separar">Separar e guardar</a>' if slug in H.ACONDICIONAR else ""}<a href="#casa">Em casa</a><a href="#empresa">Na empresa</a>{"".join(f'<a href="#{i}">{esc(t)}</a>' for i, t, _ in x.get("secoes", [])[:2])}<a href="#lei">O que diz a lei</a><a href="#duvidas">Dúvidas</a></nav>
{ordem_3r(slug, acoes_cat)}
<h2 id="casa">Em casa</h2><ul>{casa}</ul>
<h2 id="empresa">Na empresa</h2><p>{esc(g['empresa'])}</p>
{"".join(f'<h2 id="{i}">{esc(t)}</h2>{h}' for i, t, h in x.get("secoes", []))}
<h2 id="lei">O que diz a lei</h2><ul>{lei}</ul>
{(f'<h3>Empresas com licença válida, por cidade</h3><ul class="grade">{_validas_html(slug, cidades, validas)}</ul>') if x and validas and _validas_html(slug, cidades, validas) else ""}
<div class="cta-inline"><p><b>Precisa de ajuda com o PGRS ou com a destinação da sua empresa?</b> Fale com uma engenheira ambiental.</p><a href="{WHATSAPP}" target="_blank" rel="noopener" data-goatcounter-click="mawe-guia-{slug}">Falar no WhatsApp</a></div>
{form_email("guias/" + slug) if x and EMAIL_NOS_GUIAS else ""}
<h2 id="duvidas">Perguntas frequentes</h2>
<section class="faq">{faq_html}</section>
</article>"""
    jsonld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": f"Como descartar {frase}",
         "author": {"@type": "Organization", "name": "Projeto Desvia"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]},
    ]
    titulo = x.get("titulo") or f"Como descartar {frase}: em casa, na empresa e onde levar | Desvia"
    descricao = x.get("descricao") or f"Guia completo para descartar {frase}: passo a passo em casa, obrigações da empresa, o que diz a lei e pontos de entrega por cidade."
    return titulo, descricao, corpo, jsonld


def pagina_empresa(slug, cidades, limites, contagens_emp):
    """Páginas em /empresas/<slug>/ (PGRS, MTR e CDF)."""
    pg = GE.PAGINAS[slug]
    secoes = "".join(f'<h2 id="{i}">{esc(t)}</h2>{h}' for i, t, h in pg["secoes"])
    tab = ""
    if pg.get("cidades"):
        linhas = []
        for c, nome in cidades.items():
            if c not in limites:
                continue
            lim, obs, fonte, link = limites[c]
            fonte_html = (f'<a href="{esc(link)}" target="_blank" rel="noopener">{esc(fonte)}</a>' if link else esc(fonte)) if fonte else "Prefeitura"
            n = contagens_emp.get(c, 0)
            emp = f'<a href="../../residuos/{c}/servicos/coleta-de-residuos-para-empresas/">{n} {"empresa" if n == 1 else "empresas"}</a>' if n else "–"
            linhas.append(f"<tr><td>{esc(nome)}</td><td>Acima de {esc(lim)}{('. ' + esc(obs)) if obs else ''}</td><td>{fonte_html}</td><td>{emp}</td></tr>")
        tab = (f'<h2 id="cidades">Limite de grande gerador e empresas de coleta por cidade</h2>'
               f'<p>Quem gera mais que o limite do pequeno gerador não pode usar a coleta da prefeitura: contrata a própria coleta e, em geral, precisa de PGRS. '
               f'Quem gera resíduo perigoso precisa de PGRS em qualquer volume.</p>'
               f'<div class="tabela-rolar"><table class="tabela"><thead><tr><th>Cidade</th><th>É grande gerador quem gera</th><th>Fonte</th><th>Coleta para empresas</th></tr></thead>'
               f'<tbody>{"".join(linhas)}</tbody></table></div>')
    faq_html = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>' for q, r in pg["faq"])
    corpo = f"""<nav class="trilha" aria-label="Você está em"><a href="../../">Início</a> › <a href="../">Empresas</a> › {esc(pg['h1'].split(':')[0])}</nav>
<article class="guia">
<h1>{esc(pg['h1'])}</h1>
<p class="resposta">{esc(pg['intro'])}</p>
<nav class="sumario" aria-label="Nesta página">{"".join(f'<a href="#{i}">{esc(t)}</a>' for i, t, _ in pg["secoes"])}{'<a href="#cidades">Por cidade</a>' if tab else ''}<a href="#duvidas">Dúvidas</a></nav>
{secoes}
{tab}
<div class="cta-inline"><p><b>Precisa fazer ou atualizar o PGRS, ou organizar MTR e CDF?</b> Fale com uma engenheira ambiental.</p><a href="{WHATSAPP}" target="_blank" rel="noopener" data-goatcounter-click="mawe-empresas-{slug}">Falar no WhatsApp</a></div>
{form_email("empresas/" + slug)}
<p>Veja também: <a href="../">checklist para empresas</a>, <a href="../../guias/residuos-perigosos/">resíduos perigosos</a>, <a href="../../guias/residuos-de-saude/">resíduos de saúde</a> e <a href="../../guias/residuos-classe-ii/">resíduos Classe II</a>.</p>
<h2 id="duvidas">Perguntas frequentes</h2>
<section class="faq">{faq_html}</section>
</article>"""
    jsonld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": pg["h1"], "author": {"@type": "Organization", "name": "Projeto Desvia"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in pg["faq"]]},
    ]
    return pg["titulo"], pg["descricao"], corpo, jsonld


def indice_guias(nomes, cats_ordem):
    itens = "".join(
        f'<li><a href="{s}/"><span>{esc(nomes[s][1])}</span><small>{esc(G.GUIAS[s]["intro"][:90].rsplit(" ", 1)[0])}…</small></a></li>'
        for s, _ in cats_ordem if s in G.GUIAS)
    return f"""<nav class="trilha" aria-label="Você está em"><a href="../">Início</a> › Guias</nav>
<h1>Guias de descarte</h1>
<p class="resposta">Como descartar cada tipo de resíduo em casa e na empresa, o que diz a lei e onde levar em cada cidade.</p>
<p class="cta-inline"><span><b>Como fazer as pessoas separarem o lixo:</b> o que funciona em casa, no condomínio, na escola e na empresa.</span><a href="como-separar-o-lixo/">Ler o guia</a></p>
<ul class="grade">{itens}</ul>"""


# ── Página para empresas: checklist + calendário + serviços técnicos ──
MAWE = "https://wa.me/5543920024725"
PERGUNTAS = [
    ("licenca", "Sua empresa tem licença ambiental válida (ou dispensa) para a atividade que exerce?",
     "Licença ambiental", "Sem licença válida, a operação pode ser embargada e multada (Lei 9.605/1998). A renovação deve ser pedida até 120 dias antes do vencimento (LC 140/2011)."),
    ("pgrs", "Tem um PGRS (Plano de Gerenciamento de Resíduos Sólidos) atualizado?",
     "PGRS", "Obrigatório para indústrias, serviços de saúde, construtoras, grandes geradores e quem gera resíduo perigoso (Lei 12.305/2010, art. 20). Muitos municípios exigem o PGRS para alvará."),
    ("mtr", "Emite o MTR (Manifesto de Transporte de Resíduos) no SINIR sempre que um resíduo sai da empresa?",
     "MTR", "O MTR acompanha cada transporte de resíduo e é obrigatório em todo o país desde 2021 (Portaria MMA 280/2020)."),
    ("cdf", "Destina só para empresas licenciadas e guarda os CDFs (Certificados de Destinação Final)?",
     "Destinação e CDF", "O gerador continua responsável pelo resíduo até a destinação final correta. O CDF é a prova de que ele chegou a um destino licenciado."),
    ("relatorios", "Entrega as declarações periódicas (DMR no SINIR e, se tiver CTF, o RAPP do IBAMA até 31 de março)?",
     "Declarações e relatórios", "A falta das declarações gera pendência no CTF/IBAMA e no SINIR, e pode impedir certidões e renovações."),
    ("lr", "Se vende pilhas, pneus, lâmpadas, eletrônicos, óleo lubrificante, agrotóxicos, medicamentos ou produtos embalados: participa de um sistema de logística reversa?",
     "Logística reversa", "Quem vende esses produtos também é obrigado, mesmo sem precisar de licença ambiental (Lei 12.305/2010, art. 33). No Paraná, a Resolução Conjunta SEDEST/IAT 22/2021 vale também para o comércio."),
    ("equipe", "A equipe sabe separar, armazenar e registrar os resíduos?",
     "Treinamento da equipe", "Separação e armazenamento errados contaminam recicláveis, aumentam o custo da destinação e geram autuação em fiscalização."),
]

CALENDARIO = [
    ("A cada saída de resíduo", "Emitir o MTR no SINIR e receber o resíduo só com transportador licenciado."),
    ("A cada destinação", "Receber e arquivar o CDF do destinador."),
    ("Quando a licença exigir (Paraná)", "Ter a Autorização Ambiental do IAT para destinar resíduos (Portaria IAP 212/2019, arts. 13 a 16). Ela costuma valer de 6 meses a 2 anos, ou menos, se a quantidade autorizada acabar antes. Algumas saem pelo SGA em até 3 dias depois do pagamento da taxa. Na renovação, anexe os MTRs da autorização anterior (Portaria IAT 37/2023, art. 4º)."),
    ("Periodicamente", "Declarar no SINIR a movimentação de resíduos (DMR), no prazo do sistema."),
    ("Até 31 de março", "Entregar o RAPP do IBAMA referente ao ano anterior (empresas com CTF)."),
    ("120 dias antes do vencimento", "Pedir a renovação da licença ambiental, para que ela continue valendo durante a análise."),
    ("Todo ano (Paraná)", "Enviar o Relatório Comprobatório do Plano de Logística Reversa (RCPLR) na plataforma Contabilizando Resíduos, se a empresa fabrica, importa, distribui ou vende produtos com logística reversa."),
    ("Quando mudar o processo", "Atualizar o PGRS e treinar a equipe."),
]

SERVICOS = ["Licenciamento ambiental (IAT e municípios)", "Autorização ambiental do IAT para destinar resíduos", "PGRS: elaboração e atualização", "MTR e declarações no SINIR",
            "Inventário e relatórios de resíduos (RAPP/CTF)", "Logística reversa: adesão a entidade gestora e plano no Contabilizando Resíduos", "Treinamento de equipes", "Regularização de pendências e renovações"]


def empresas():
    perguntas = "".join(
        f'<li><p>{esc(t)}</p><div class="ck-op" data-q="{k}">'
        f'<label><input type="radio" name="{k}" value="sim"> Sim</label>'
        f'<label><input type="radio" name="{k}" value="nao"> Não</label>'
        f'<label><input type="radio" name="{k}" value="ns"> Não sei</label></div></li>'
        for k, t, _, _ in PERGUNTAS)
    explica = json.dumps({k: [n, e] for k, _, n, e in PERGUNTAS}, ensure_ascii=False)
    cal = "".join(f"<li><b>{esc(q)}</b><span>{esc(o)}</span></li>" for q, o in CALENDARIO)
    serv = "".join(f"<li>{esc(s)}</li>" for s in SERVICOS)
    return f"""<nav class="trilha" aria-label="Você está em"><a href="../">Início</a> › Para empresas</nav>
<h1>Sua empresa está em dia com os resíduos?</h1>
<p class="resposta">Responda 7 perguntas e veja o que falta para cumprir a Política Nacional de Resíduos Sólidos. Leva um minuto e nada é enviado sem você pedir.</p>

<form class="checklist" id="checklist">
<ol>{perguntas}</ol>
<button type="submit">Ver resultado</button>
</form>
<div class="ck-resultado" id="ck-resultado" hidden></div>


<section class="calendario" id="logistica-reversa">
<h2>Quem vende também precisa fazer a logística reversa</h2>
<p>Logística reversa é o caminho de volta do produto depois do uso: o consumidor devolve, e o setor que fabricou e vendeu dá o destino certo. A lei obriga fabricantes, importadores, distribuidores <b>e comerciantes</b> de alguns produtos a participar (Lei 12.305/2010, art. 33).</p>
<p><b>Ser dispensado de licença ambiental não dispensa a logística reversa.</b> Muitas lojas não precisam de licença, e por isso a informação não chega até elas. Mas a obrigação vale do mesmo jeito.</p>
<div class="tabela-rolar"><table class="tabela tabela-quebra">
<thead><tr><th style="width:24%">Se a sua loja vende</th><th>O que fazer</th><th>Entidade do setor</th></tr></thead>
<tbody>
<tr><td>Pilhas e baterias portáteis</td><td>Receber dos clientes as pilhas e baterias usadas do mesmo tipo que a loja vende e manter um ponto de recolhimento adequado (Resolução CONAMA 401/2008, arts. 4º e 19). Receber outras marcas é opcional.</td><td>Green Eletron</td></tr>
<tr><td>Eletroeletrônicos</td><td>Participar do sistema do setor e informar o cliente onde devolver (Decreto 10.240/2020).</td><td>Green Eletron, ABREE</td></tr>
<tr><td>Lâmpadas fluorescentes e de vapor de mercúrio</td><td>Receber as lâmpadas usadas e entregar ao sistema do setor.</td><td>Reciclus</td></tr>
<tr><td>Pneus</td><td>Na troca por pneu novo ou reformado, receber e guardar o pneu usado sem cobrar do cliente (Resolução CONAMA 416/2009, art. 9º). Receber pneus sem troca, como ponto de coleta, é opcional.</td><td>Reciclanip</td></tr>
<tr><td>Óleo lubrificante</td><td>Receber o óleo usado dos clientes, guardar em instalação segura e entregar só a coletor autorizado (Resolução CONAMA 362/2005, art. 17). As embalagens vazias seguem o sistema do setor.</td><td>Jogue Limpo (embalagens); coletor autorizado e rerrefino (óleo usado)</td></tr>
<tr><td>Agrotóxicos</td><td>Receber de volta as embalagens vazias, em local próprio ou numa central de recebimento, e informar o cliente onde devolver (Lei 14.785/2023, art. 41).</td><td>inpEV (Sistema Campo Limpo)</td></tr>
<tr><td>Medicamentos</td><td>Nas cidades com mais de 100 mil habitantes, farmácias e drogarias mantêm coletores de remédios vencidos, no mínimo um para cada 10 mil habitantes (Decreto 10.388/2020, art. 10).</td><td>Sistema do setor farmacêutico</td></tr>
<tr><td>Produtos embalados</td><td>Alimentos, bebidas, cosméticos, produtos de limpeza e latas de aço: aderir a uma entidade gestora de embalagens ou ter plano próprio.</td><td>No Paraná são 14 entidades gestoras; latas de aço: Prolata</td></tr>
</tbody></table></div>
<h3>Como provar que cumpre no Paraná</h3>
<ol class="lista-texto">
<li>Aderir à entidade gestora do seu setor (ou montar um sistema próprio).</li>
<li>Ter o Plano de Logística Reversa (PLR) aprovado pela SEDEST, na plataforma Contabilizando Resíduos.</li>
<li>Enviar todo ano o Relatório Comprobatório (RCPLR) na mesma plataforma.</li>
</ol>
<p>Para empresas com licença ambiental, a licença de operação depende do plano aprovado (Resolução Conjunta SEDEST/IAT 22/2021). Descumprir obrigação de um sistema de logística reversa é infração ambiental (Decreto 6.514/2008, art. 62, XII, na redação atualizada). O valor da multa depende do enquadramento de cada caso.</p>
<p class="sub">Dica para o cliente: nem toda entidade mostra onde ficam os pontos dos associados. Se a sua loja recebe, <a href="{CADASTRO}" target="_blank" rel="noopener">cadastre o ponto no Desvia</a> para que as pessoas encontrem.</p>
</section>

<section class="calendario">
<h2>Calendário de obrigações</h2>
<ul class="cal">{cal}</ul>
<p class="sub">Encontre transportadores e destinadores licenciados na sua cidade: <a href="../residuos/">ver cidades</a>.</p>
</section>

<section class="leia"><h2>Guias para empresas</h2><ul>
<li><a href="pgrs/"><b>PGRS: quem precisa e como fazer</b><span>Quem é obrigado, o que o plano tem e o limite de grande gerador de cada cidade.</span></a></li>
<li><a href="pgrs-cambe/"><b>PGRS em Cambé</b><span>Quem entrega na SAMA, a taxa de análise e o que é exigido.</span></a></li>
<li><a href="mtr-e-cdf/"><b>MTR e CDF: como funcionam</b><span>Quem emite o manifesto e o certificado, como conferir e quanto tempo guardar.</span></a></li>
<li><a href="../guias/residuos-perigosos/"><b>Resíduos perigosos (Classe I)</b><span>Exemplos, transporte licenciado e empresas com licença por cidade.</span></a></li>
<li><a href="../guias/residuos-de-saude/"><b>Resíduos de serviços de saúde</b><span>Os grupos A a E, PGRSS e coleta licenciada.</span></a></li>
<li><a href="../guias/residuos-classe-ii/"><b>Resíduos não perigosos (Classe II)</b><span>Quando a prefeitura não leva e como contratar.</span></a></li>
</ul></section>
{form_email("empresas")}
{oferta_implantacao("empresas")}

<section class="servicos" id="servicos">
<div class="serv-box">
<span class="pq-tag">Serviços técnicos: Mawé Consultoria Ambiental</span>
<h2>Precisa de ajuda para regularizar?</h2>
<p>A equipe técnica por trás do Desvia faz:</p>
<ul class="serv-lista">{serv}</ul>
<a class="pq-btn" href="{MAWE}?text={DIAG_TXT}" target="_blank" rel="noopener">Pedir diagnóstico gratuito</a>
<p class="sub">WhatsApp da Mawé: (43) 92002-4725</p>
<p class="nota">O Desvia é independente: a ordem das empresas e a situação das licenças vêm só de dados públicos (IAT, IBAMA e prefeituras). Contratar serviços técnicos não muda nada na listagem.</p>
</div>
</section>

<script>
(function () {{
  var EXPLICA = {explica};
  var f = document.getElementById('checklist'), out = document.getElementById('ck-resultado');
  f.addEventListener('submit', function (e) {{
    e.preventDefault();
    var falta = [], duvida = [], resp = 0;
    Object.keys(EXPLICA).forEach(function (k) {{
      var v = (f.querySelector('input[name="' + k + '"]:checked') || {{}}).value;
      if (v) resp++;
      if (v === 'nao') falta.push(k); else if (v === 'ns' || !v) duvida.push(k);
    }});
    var ok = Object.keys(EXPLICA).length - falta.length - duvida.length;
    var item = function (k) {{ return '<li><b>' + EXPLICA[k][0] + ':</b> ' + EXPLICA[k][1] + '</li>'; }};
    var txt = 'Olá! Fiz o checklist do Desvia. ' + (falta.length ? 'Pendências: ' + falta.map(function (k) {{ return EXPLICA[k][0]; }}).join(', ') + '. ' : '') +
      (duvida.length ? 'Não sei: ' + duvida.map(function (k) {{ return EXPLICA[k][0]; }}).join(', ') + '. ' : '') + 'Quero um diagnóstico gratuito.';
    out.innerHTML = '<h2>' + (falta.length || duvida.length ? ok + ' de ' + Object.keys(EXPLICA).length + ' em dia' : 'Tudo em dia. Parabéns!') + '</h2>' +
      (falta.length ? '<h3>O que falta</h3><ul>' + falta.map(item).join('') + '</ul>' : '') +
      (duvida.length ? '<h3>Vale conferir</h3><ul>' + duvida.map(item).join('') + '</ul>' : '') +
      (falta.length || duvida.length ? '<a class="pq-btn" target="_blank" rel="noopener" href="{MAWE}?text=' + encodeURIComponent(txt) + '">Pedir diagnóstico gratuito com estas respostas</a>' : '<p>Mantenha o calendário abaixo em dia.</p>');
    out.hidden = false; out.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }});
}})();
</script>"""


DIAG_TXT = "Ol%C3%A1!%20Vim%20pelo%20Desvia%20e%20quero%20um%20diagn%C3%B3stico%20gratuito%20dos%20res%C3%ADduos%20da%20minha%20empresa."


FORM = CADASTRO


def pedir_cidade():
    link = FORM or (WHATSAPP + "?text=" + "Ol%C3%A1!%20Quero%20pedir%20que%20o%20Desvia%20inclua%20a%20minha%20cidade%3A%20")
    return (f'<p class="pedir-cidade">Sua cidade ainda não está no Desvia? '
            f'<a href="{link}" target="_blank" rel="noopener">Peça para incluir</a>. As mais pedidas entram primeiro.</p>')


def sobre(hoje, cidades):
    lista = ", ".join(cidades[:-1]) + " e " + cidades[-1] if len(cidades) > 1 else "".join(cidades)
    return f"""<nav class="trilha" aria-label="Você está em"><a href="../">Início</a> › Sobre o Desvia</nav>
<h1>Sobre o Desvia</h1>
<p class="resposta">O Desvia mostra onde levar cada resíduo e se o local tem licença ambiental. É gratuito e você não precisa se cadastrar.</p>
<section class="texto">
<h2>O que o Desvia faz</h2>
<p>Hoje, a informação sobre resíduos fica espalhada. A Receita Federal mostra o que a empresa faz, mas não mostra a licença. A licença fica no Ibama, no Instituto Água e Terra (IAT) ou na prefeitura, cada um com o seu sistema. As regras para o morador ficam no plano municipal de resíduos. O Desvia junta tudo em uma só busca.</p>
<p>Hoje o Desvia cobre {len(cidades)} cidades do norte do Paraná: {lista}.</p>

<h2>De onde vêm os dados</h2>
<p>Usamos só dados públicos. Cada local mostra a fonte e a data da consulta.</p>
<ul>
<li><b>Instituto Água e Terra (IAT):</b> licenças ambientais emitidas no Paraná.</li>
<li><b>Ibama:</b> Cadastro Técnico Federal (CTF), com as atividades que a empresa declara.</li>
<li><b>Receita Federal:</b> CNPJ, situação da empresa e endereço.</li>
<li><b>Prefeituras:</b> planos municipais de resíduos, pontos de entrega e coleta.</li>
<li><b>Programas de logística reversa:</b> pontos de entrega de pilhas, eletrônicos, lâmpadas, pneus, embalagens de óleo e medicamentos.</li>
<li><b>Instituto Brasileiro de Geografia e Estatística (IBGE):</b> localização no mapa a partir do endereço, pelo cadastro de endereços do Censo 2022.</li>
</ul>
<p>Empresas que se cadastram pelo formulário entram depois que verificamos o CNPJ e a licença nessas bases.</p>

<h2>Como mostramos a licença</h2>
<p>A licença é uma informação, não uma nota para a empresa. Quando não achamos a licença, escrevemos "licença não localizada nas bases consultadas". Isso não quer dizer que a empresa está irregular: a licença pode estar em outro órgão ou com outro número.</p>
<p>Ninguém paga para aparecer antes na lista nem para ter selo.</p>

<h2 id="linguagem-simples">Escrito em Linguagem Simples</h2>
<p>Linguagem Simples é escrever de um jeito que a pessoa encontre o que precisa, entenda e consiga usar a informação logo na primeira leitura.</p>
<p>A Lei 15.263/2025, a Política Nacional de Linguagem Simples, obriga os órgãos públicos a se comunicar assim com a população. O Desvia não é órgão público, mas segue a mesma lei por escolha, junto com a norma ABNT NBR ISO 24495-1:2024.</p>
<p>Na prática, isso quer dizer:</p>
<ul>
<li><b>O mais importante vem primeiro:</b> onde levar o resíduo aparece antes da explicação.</li>
<li><b>Títulos que dizem o que você vai encontrar</b> na página.</li>
<li><b>Frases curtas,</b> em ordem direta e com uma ideia por parágrafo.</li>
<li><b>Siglas e termos técnicos explicados</b> na primeira vez, como Plano de Gerenciamento de Resíduos Sólidos (PGRS), Manifesto de Transporte de Resíduos (MTR) e Certificado de Destinação Final (CDF).</li>
<li><b>Listas e tabelas</b> quando ajudam a comparar.</li>
</ul>
<p><b>Achou um texto difícil?</b> Avise pelo <a href="{WHATSAPP}?text={urllib.parse.quote('Olá! Achei um texto difícil no Desvia. Página: ')}" target="_blank" rel="noopener" data-goatcounter-click="sobre-texto-dificil">WhatsApp</a> e diga qual página. A gente reescreve.</p>

<h2>Quem mantém</h2>
<p>O Desvia é mantido pela Mawé, consultoria ambiental de Londrina. A consultoria é um serviço à parte: aparecer no Desvia não depende de contratar a Mawé.</p>
<p class="atualizado">Atualizada em {hoje:%d/%m/%Y}.</p>
</section>"""


def privacidade(hoje):
    return f"""<nav class="trilha" aria-label="Você está em"><a href="../">Início</a> › Cookies e privacidade</nav>
<h1>Política de cookies e privacidade</h1>
<p class="resposta">O Desvia é um site de consulta. Você não precisa se cadastrar nem informar dados pessoais para buscar onde descartar.</p>
<section class="texto">
<h2>O que medimos</h2>
<ul>
<li><b>GoatCounter (sempre ativo, sem cookies):</b> conta visitas, páginas vistas e os termos digitados na busca do site, sem identificar quem visitou. Serve para saber o que as pessoas procuram e não encontram.</li>
<li><b>Google Analytics:</b> só grava cookies se você aceitar. Sem o aceite, o Google recebe apenas um sinal anônimo de visita, sem cookie e sem identificar você. Com o aceite, mede de onde vêm as visitas, quanto tempo ficam e em que aparelho. O Desvia vê esses dados só de forma agregada.</li>
</ul>
<h2>O que não fazemos</h2>
<ul>
<li>Não usamos cookies de anúncios nem de redes sociais.</li>
<li>Não vendemos nem compartilhamos dados de visitantes.</li>
<li>Não guardamos o que você digita na busca junto com nenhum dado seu.</li>
</ul>
<h2>Formulários e contato</h2>
<p>Os formulários de cadastro de empresa e de pedido de cidade são do Google Forms: o que você preencher vai para o Google e para a planilha do Desvia, e é usado só para incluir ou corrigir pontos no site. O contato por WhatsApp segue as regras do próprio WhatsApp.</p>
<h2 id="boletim">E-mail mensal para empresas</h2>
<p>Se você se inscrever, guardamos o seu e-mail e a página do Desvia em que você fez a inscrição. Usamos esses dados só para enviar o e-mail mensal. Eles ficam no Mailchimp, serviço de envio de e-mails que guarda dados nos Estados Unidos e registra se a mensagem foi aberta. Para sair, use o link no fim de cada e-mail. Para apagar os seus dados, fale com a gente pelo WhatsApp.</p>
<h2 id="sua-empresa">Sua empresa aparece no Desvia?</h2>
<p>O Desvia mostra empresas que trabalham com resíduos, para que as pessoas saibam onde descartar do jeito certo. Os dados vêm de bases públicas: Receita Federal, Instituto Água e Terra (IAT), Cadastro Técnico Federal do Ibama e prefeituras. Nenhuma empresa paga para aparecer.</p>
<ul>
<li>De MEI e de pessoa física, não mostramos CPF nem endereço de casa.</li>
<li><b>Para corrigir os dados</b>, use o link <i>É desta empresa? Confirme ou corrija os dados</i>, no quadro da empresa.</li>
<li><b>Para ocultar a empresa</b>, peça pelo WhatsApp. Esse direito vale para o dono da empresa (Lei 13.709/2018, art. 18).</li>
</ul>
<p><a class="botao-ocultar" id="pedir-ocultar" href="{WHATSAPP}?text={urllib.parse.quote("Olá! Quero ocultar minha empresa do Desvia. CNPJ: ")}" target="_blank" rel="noopener">Pedir para ocultar pelo WhatsApp</a></p>
<h3>Como funciona o pedido</h3>
<ol>
<li>Informe o nome ou o CNPJ da empresa.</li>
<li>Para ter certeza de que o pedido é seu, respondemos pelo telefone ou e-mail que está no cadastro da Receita Federal. Se o cadastro não tiver contato, pedimos o cartão CNPJ ou o certificado do MEI.</li>
<li>Em até 15 dias, a empresa sai do site. Ela não volta nas atualizações automáticas da base.</li>
</ol>
<p>Pontos públicos, como ecopontos, unidades de saúde e pontos de entrega da prefeitura, não são ocultados, porque não são dados de uma pessoa.</p>
<script>(function(){{var id=new URLSearchParams(location.search).get("id");if(!id||!/^[A-Za-z]{{3}}-\\d+$/.test(id))return;var a=document.getElementById("pedir-ocultar");if(a)a.href="{WHATSAPP}?text="+encodeURIComponent("Olá! Quero ocultar minha empresa do Desvia. Código no Desvia: "+id.toUpperCase()+". CNPJ: ")}})();</script>
<h2>Seus direitos</h2>
<p>Pela Lei Geral de Proteção de Dados (Lei 13.709/2018), você pode pedir acesso, correção ou exclusão de dados que tenha enviado ou que apareçam no Desvia. Fale com a gente pelo <a href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a>. O Desvia é mantido pela Mawé, consultoria ambiental.</p>
<h2>Mudar sua escolha</h2>
<p>Você pode aceitar ou recusar o Google Analytics a qualquer momento. <a href="#" data-cookies-abrir class="localizador-link">Abrir o aviso de cookies</a></p>
<p class="atualizado">Atualizada em {hoje:%d/%m/%Y}.</p>
</section>"""
