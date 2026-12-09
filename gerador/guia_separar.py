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
    "Usar mensagem de medo sem dizer o que fazer. Quem sente que não pode resolver prefere ignorar.",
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
     "Testadas em programas de reciclagem, elas costumam dar mais resultado que campanhas só de informação."),
]


def corpo():
    passos = "".join(f'<li id="{i}"><h3>{esc(t)}</h3>{h}</li>' for i, t, h in PASSOS)
    lugares = "".join(
        f"<h3>{esc(l)}</h3><ul>" + "".join(f"<li>{x}</li>" for x in itens) + "</ul>" for l, itens in LUGARES)
    erros = "".join(f"<li>{esc(x)}</li>" for x in ERROS)
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(r)}</p></details>" for q, r in FAQ)
    return f"""<nav class="trilha" aria-label="Você está em"><a href="../../">Início</a> › <a href="../">Guias</a> › Como separar o lixo</nav>
<article class="guia">
<h1>{esc(H1)}</h1>
<p class="resposta">{esc(INTRO)}</p>
<nav class="sumario" aria-label="Neste guia"><a href="#passos">Passo a passo</a><a href="#lugares">Por lugar</a><a href="#erros">Erros comuns</a><a href="#duvidas">Dúvidas</a></nav>
<h2 id="passos">Passo a passo</h2>
<ol class="passos-3r passos-separar">{passos}</ol>
<h2 id="lugares">Em cada lugar</h2>
{lugares}
<h2 id="erros">Erros comuns</h2>
<ul>{erros}</ul>
<div class="cta-inline"><p><b>Quer treinar a equipe da sua empresa ou escola?</b> A Mawé, que mantém o Desvia, faz treinamentos práticos de separação de resíduos.</p><a href="https://wa.me/5543920024725?text=Ol%C3%A1!%20Vi%20o%20guia%20de%20separa%C3%A7%C3%A3o%20do%20Desvia%20e%20quero%20saber%20sobre%20treinamento." target="_blank" rel="noopener" data-goatcounter-click="mawe-guia-separar">Falar no WhatsApp</a></div>
<h2 id="duvidas">Perguntas frequentes</h2>
<section class="faq">{faq}</section>
<p class="fonte">Base: Doug McKenzie-Mohr, <i>Fostering Sustainable Behavior</i> (3ª ed.); OCDE (2017), <i>Enfrentando problemas ambientais com insights comportamentais</i>.</p>
</article>"""


def jsonld():
    return [
        {"@context": "https://schema.org", "@type": "Article", "headline": H1, "author": {"@type": "Organization", "name": "Projeto Desvia"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in FAQ]},
    ]
