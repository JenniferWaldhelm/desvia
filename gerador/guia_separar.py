"""Guia /guias/como-separar-o-lixo/: como fazer as pessoas separarem o lixo.
Base: McKenzie-Mohr, "Fostering Sustainable Behavior" (3ª ed.), e OCDE (2017),
"Enfrentando problemas ambientais com insights comportamentais". Linguagem Simples.
"""
from html import escape as esc

SLUG = "como-separar-o-lixo"
TITULO = "Como fazer as pessoas separarem o lixo: casa, condomínio, escola e empresa | Desvia"
DESCRICAO = "O que funciona para criar o hábito de separar o lixo: lixeira perto, placa com fotos, compromisso, exemplo dos vizinhos e resultado à vista. Passo a passo para casa, condomínio, escola e empresa."
H1 = "Como fazer as pessoas separarem o lixo"
INTRO = ("Cartaz e palestra sozinhos quase nunca mudam um hábito. O que funciona é deixar a separação fácil, "
         "lembrar no lugar e na hora certa, mostrar que os outros também separam e pedir um compromisso. "
         "Este guia mostra como fazer isso em casa, no condomínio, na escola e na empresa.")

PASSOS = [
    ("um", "Escolha um hábito por vez",
     "<p>Em vez de \"recicle mais\", escolha uma ação concreta, que dá para ver se aconteceu. Por exemplo: "
     "\"embalagens limpas e secas vão no contêiner azul da garagem\" ou \"pilhas vão na caixinha da recepção\". "
     "Quando esse hábito pegar, passe para o próximo.</p>"),
    ("barreiras", "Descubra o que atrapalha",
     "<p>Antes de fazer campanha, pergunte a umas 10 pessoas por que não separam. As respostas mais comuns:</p>"
     "<ul><li><b>Não sabe o que vai em cada lixeira.</b> Resolve com placa com fotos.</li>"
     "<li><b>A lixeira está longe.</b> Resolve mudando a lixeira de lugar.</li>"
     "<li><b>Não tem espaço ou tempo.</b> Resolve com um coletor pequeno e uma rotina simples.</li>"
     "<li><b>Acha que não adianta</b> (\"o caminhão mistura tudo\"). Resolve mostrando para onde vai e o resultado.</li></ul>"
     "<p>Cada barreira pede uma solução diferente. Informação só resolve a primeira.</p>"),
    ("facil", "Deixe fácil",
     "<ul><li>Coloque a lixeira de recicláveis <b>onde o lixo nasce</b>: na cozinha, na copa, ao lado da mesa.</li>"
     "<li>Ponha sempre <b>duas lixeiras lado a lado</b>, recicláveis e rejeito. Lixeira de reciclável sozinha vira lixeira de tudo.</li>"
     "<li>Use tampa e sacos de cores diferentes. Isso evita cheiro e confusão.</li>"
     "<li>Combine o dia de levar os recicláveis com o dia da coleta seletiva da rua. "
     "<a href=\"../../residuos/\">Veja o dia na sua cidade</a>.</li></ul>"),
    ("placa", "Coloque um lembrete no lugar certo",
     "<p>O lembrete funciona quando aparece <b>na hora do gesto</b>: em cima da lixeira, não no elevador. "
     "Use fotos dos itens que mais aparecem naquele lugar, poucas palavras e frases positivas "
     "(\"Embalagens limpas aqui\" funciona melhor que \"Proibido jogar lixo\").</p>"
     "<p><a href=\"../../placa-de-coleta-seletiva/\" data-goatcounter-click=\"guia-separar/placa\">Monte a placa da sua lixeira no gerador do Desvia</a>, de graça, pronta para imprimir.</p>"),
    ("compromisso", "Peça um compromisso",
     "<p>Quem diz \"sim, eu vou separar\" tende a cumprir, porque as pessoas gostam de agir de acordo com o que disseram. "
     "Funciona melhor quando o compromisso é:</p>"
     "<ul><li><b>Pequeno no começo:</b> \"vou separar as embalagens da cozinha\".</li>"
     "<li><b>Por escrito:</b> uma assinatura numa lista ou num formulário.</li>"
     "<li><b>Visível:</b> com permissão, o nome no mural do condomínio ou um adesivo \"Aqui separamos\" na porta.</li></ul>"),
    ("exemplo", "Mostre que os outros também separam",
     "<p>As pessoas copiam o que veem os vizinhos e colegas fazerem. Se a maioria já separa, diga isso com números: "
     "\"7 de cada 10 apartamentos já separam\".</p>"
     "<p><b>Cuidado:</b> nunca escreva \"quase ninguém separa\". Essa frase ensina que não separar é normal e piora o resultado. "
     "Se ainda são poucos, fale do que as pessoas aprovam: \"a maioria dos moradores acha importante separar\".</p>"),
    ("resultado", "Mostre o resultado",
     "<p>Coloque no mural quanto foi entregue à cooperativa no mês, ou uma foto do material separado. "
     "Ver o resultado mantém o hábito e responde a quem acha que \"não adianta\". "
     "Uma meta do grupo (\"chegar a 100 kg por mês\") também ajuda.</p>"),
    ("conversa", "Prefira a conversa ao panfleto",
     "<p>Panfleto e postagem chamam a atenção, mas quem muda hábito é a conversa com alguém de confiança: "
     "o síndico, uma professora, um colega de setor, um vizinho que já separa. "
     "Peça a essas pessoas que conversem com os outros.</p>"),
    ("teste", "Teste pequeno e meça",
     "<p>Comece por um andar, uma sala ou um setor. Antes e depois, olhe dentro do coletor de recicláveis: "
     "quanto rejeito está misturado? Se melhorou, amplie. Se não, volte às barreiras e ajuste.</p>"),
]

LUGARES = [
    ("Em casa", ["Um pote com tampa para restos de comida perto da pia e um cesto para recicláveis ao lado do lixo comum.",
                 "Combine com quem mora com você uma meta pequena por semana.",
                 "Recicláveis secos e limpos vão na coleta seletiva ou num ponto de entrega."]),
    ("No condomínio", ["Contêineres de recicláveis e de rejeito juntos, na garagem ou no hall, com placa e fotos.",
                       "Converse com a cooperativa ou a coleta seletiva da cidade sobre o dia e o tipo de material.",
                       "Lista de compromisso no mural, morador de referência em cada bloco e o resultado do mês no grupo do prédio."]),
    ("Na escola", ["Lixeiras pareadas em cada sala e no refeitório, com placa feita pelos próprios alunos.",
                   "Uma turma cuida da separação por semana e apresenta o resultado para as outras.",
                   "Visita à cooperativa ou ao ecoponto: ver para onde vai o material muda a percepção."]),
    ("Na empresa", ["Coletores perto dos postos de trabalho e na copa, com placa dos resíduos daquele setor.",
                    "Treinamento curto e prático, com o responsável de cada setor dando o exemplo.",
                    "Separação correta é parte do PGRS: a empresa precisa registrar o destino de cada resíduo, com MTR e CDF. "
                    "<a href=\"../../empresas/\">Veja as obrigações da empresa</a>."]),
    ("Em eventos", ["Estações de descarte com uma pessoa orientando nas primeiras horas.",
                    "Poucas opções, com placa grande e fotos dos itens do evento (copo, prato, guardanapo).",
                    "Combine antes com a cooperativa a retirada do material."]),
]

ERROS = [
    "Fazer só campanha de cartaz, sem mudar a lixeira de lugar.",
    "Usar mensagem de medo sem dizer o que fazer. Quem sente que não pode resolver prefere ignorar.<sup><a href=\"#ref-1\">[1]</a></sup>",
    "Espalhar muitas lixeiras coloridas onde a coleta da cidade só separa reciclável e rejeito. Siga o que a sua cidade recolhe.",
    "Mudar a regra toda hora. Hábito precisa de rotina.",
    "Deixar a lixeira de recicláveis sem a lixeira de rejeito ao lado.",
]

FAQ = [
    ("Preciso de cinco lixeiras coloridas?",
     "Não necessariamente. As cores da Resolução CONAMA 275/2001 servem para identificar os coletores. Em casa e na maioria dos condomínios, "
     "basta separar recicláveis secos do rejeito, como a coleta seletiva da cidade recolhe. Empresas e escolas com muitos tipos de resíduo podem usar mais cores."),
    ("Preciso lavar as embalagens?",
     "Basta tirar os restos e passar uma água. Não precisa de sabão. O importante é a embalagem ir seca, para não sujar o papel."),
    ("Como começar no condomínio?",
     "Converse com o síndico, descubra o dia da coleta seletiva, coloque os contêineres juntos com placa, peça compromisso aos moradores e divulgue o resultado do primeiro mês."),
    ("Isso funciona mesmo?",
     "As técnicas deste guia vêm do marketing social comunitário (Doug McKenzie-Mohr) e dos estudos de comportamento da OCDE. "
     "Testadas em programas de reciclagem, elas costumam dar mais resultado que campanhas só de informação. "
     "Cada passo traz o que a pesquisa encontrou, e as referências completas estão no fim da página."),
]


def r(*n):
    return "".join(f'<sup><a href="#ref-{i}">[{i}]</a></sup>' for i in n)

# O que a pesquisa diz, por passo (aparece no fim de cada passo)
BASE = {
    "um": f"Escolher um comportamento concreto, que não se divide em partes e que dá para observar, é o primeiro passo do marketing social comunitário.{r(1)}",
    "barreiras": f"Campanhas desenhadas a partir das barreiras reais do público dão mais resultado do que as baseadas em suposições.{r(1,2)} A inércia (\"sempre joguei tudo junto\") é um dos vieses que mais atrapalham.{r(3)}",
    "facil": f"Quando a ação exige esforço, informação não basta: é preciso tirar o obstáculo do caminho.{r(1)} Mudar o ambiente físico é uma das alavancas de comportamento apontadas pela OCDE.{r(3)}",
    "placa": f"Lembretes funcionam quando estão perto do lugar e da hora da ação, são autoexplicativos e pedem um comportamento positivo.{r(1)}",
    "compromisso": f"Num estudo, grupos que assumiram compromisso separaram 47% mais papel. Em outro, 42% das famílias visitadas por escoteiros que pediram um compromisso assinado participaram da reciclagem, contra 11% no grupo de comparação. Compromisso escrito dura mais que o verbal, e o público mais que o privado.{r(1)} Na Nova Escócia (Canadá), moradores colaram na lixeira um adesivo dizendo \"nós também compostamos\", e o hábito, que ninguém via, ficou visível para os vizinhos.{r(1)}",
    "exemplo": f"Num hotel, o pedido para reusar a toalha teve 37% de adesão com apelo ambiental, 44% citando o que os outros hóspedes faziam e 49% citando os hóspedes daquele quarto.{r(4)} Num parque, a placa que dizia que muita gente levava pedaços de madeira petrificada fez os furtos aumentarem.{r(5)} Juntar a norma com um sinal de aprovação evita esse efeito contrário.{r(6)}",
    "resultado": f"Retorno sobre o resultado (feedback) e metas do grupo estão entre as alavancas de comportamento da OCDE.{r(3)} Cidades com metas claras de reciclagem costumam reciclar mais.{r(1)}",
    "conversa": f"Vizinhos que já separavam e foram conversar com os outros dobraram a reciclagem em relação ao panfleto sozinho.{r(1)} Novos hábitos se espalham por conversas entre pessoas de confiança.{r(1,7)}",
    "teste": f"Testar com um grupo pequeno antes de ampliar é a quarta etapa do método, e a avaliação compara antes e depois.{r(1,2)}",
}

REFS = [
    "MCKENZIE-MOHR, Doug. <i>Fostering Sustainable Behavior: An Introduction to Community-Based Social Marketing</i>. 3. ed. Gabriola Island: New Society Publishers, 2011. Capítulos sobre compromisso (p. 80-89), normas sociais (p. 100-109), difusão social (p. 110-119), lembretes (p. 126-133) e comunicação (p. 134-155).",
    "MCKENZIE-MOHR, Doug; LEE, Nancy R.; SCHULTZ, P. Wesley; KOTLER, Philip. <i>Social Marketing to Protect the Environment: What Works</i>. Thousand Oaks: SAGE, 2012.",
    "OCDE. <i>Tackling Environmental Problems with the Help of Behavioural Insights</i>. Paris: OECD Publishing, 2017. Tradução: <i>Enfrentando problemas ambientais com insights comportamentais</i>.",
    "GOLDSTEIN, Noah J.; CIALDINI, Robert B.; GRISKEVICIUS, Vladas. A room with a viewpoint: using social norms to motivate environmental conservation in hotels. <i>Journal of Consumer Research</i>, v. 35, n. 3, p. 472-482, 2008.",
    "CIALDINI, Robert B. Crafting normative messages to protect the environment. <i>Current Directions in Psychological Science</i>, v. 12, n. 4, p. 105-109, 2003.",
    "SCHULTZ, P. Wesley et al. The constructive, destructive, and reconstructive power of social norms. <i>Psychological Science</i>, v. 18, n. 5, p. 429-434, 2007.",
    "ROGERS, Everett M. <i>Diffusion of Innovations</i>. 5. ed. New York: Free Press, 2003.",
]


def corpo():
    import paginas
    OFERTA = paginas.oferta_implantacao("guia-separar")
    passos = "".join(f'<li id="{i}"><h3>{esc(t)}</h3>{h}<p class="base"><b>O que diz a pesquisa:</b> {BASE[i]}</p></li>' for i, t, h in PASSOS)
    refs = "".join(f'<li id="ref-{n}">{x}</li>' for n, x in enumerate(REFS, 1))
    lugares = "".join(
        f"<h3>{esc(l)}</h3><ul>" + "".join(f"<li>{x}</li>" for x in itens) + "</ul>" for l, itens in LUGARES)
    erros = "".join(f"<li>{x}</li>" for x in ERROS)
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>" for q, r in FAQ)
    return f"""<nav class="trilha" aria-label="Você está em"><a href="../../">Início</a> › <a href="../">Guias</a> › Como separar o lixo</nav>
<article class="guia">
<h1>{esc(H1)}</h1>
<p class="resposta">{esc(INTRO)}</p>
<nav class="sumario" aria-label="Neste guia"><a href="#passos">Passo a passo</a><a href="#lugares">Por lugar</a><a href="#erros">Erros comuns</a><a href="#duvidas">Dúvidas</a><a href="#referencias">Referências</a></nav>
<h2 id="passos">Passo a passo</h2>
<ol class="passos-3r passos-separar">{passos}</ol>
<h2 id="lugares">Em cada lugar</h2>
{lugares}
<h2 id="erros">Erros comuns</h2>
<ul>{erros}</ul>
{OFERTA}
<h2 id="duvidas">Perguntas frequentes</h2>
<section class="faq">{faq}</section>
<h2 id="referencias">Referências</h2>
<ol class="referencias">{refs}</ol>
</article>"""


def jsonld():
    return [
        {"@context": "https://schema.org", "@type": "Article", "headline": H1, "author": {"@type": "Organization", "name": "Projeto Desvia"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in FAQ]},
    ]
