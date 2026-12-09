"""Ordem de preferência para cada resíduo: reusar ou doar, consertar, reciclar e, por último,
destinação final segura (Lei 12.305/2010, art. 9º). Inspirado nas fichas de materiais do
StopWaste (RE:Source). Cada passo é um texto curto; None quando o passo não se aplica.
"p" é o filtro do mapa que leva aos pontos daquele passo (doar, vender, reciclar, descartar).
"""

HIERARQUIA = {
    "eletronicos": {
        "reusar": "Se ainda funciona, doe ou venda. Celular, notebook e eletrodoméstico em bom estado têm procura em brechós, bazares beneficentes e lojas de usados.",
        "consertar": "Tela, bateria, carregador e botão costumam ter conserto em assistência técnica, e o conserto sai mais barato que um aparelho novo. Peça orçamento antes de descartar.",
        "reciclar": "Sem conserto, leve o aparelho inteiro a um ponto de coleta de eletrônicos ou a uma recicladora licenciada. Lá os metais e as placas são recuperados.",
        "final": "Nunca coloque no lixo comum nem desmonte em casa: placas e baterias têm metais pesados.",
    },
    "pilhas-e-baterias": {
        "reusar": "Prefira pilhas recarregáveis: uma substitui centenas de pilhas comuns.",
        "consertar": None,
        "reciclar": "Pilhas e baterias usadas vão para os pontos de coleta de lojas, supermercados e bancos, que encaminham para reciclagem.",
        "final": "Não jogue no lixo comum. Guarde em pote plástico fechado até levar ao ponto.",
    },
    "lampadas": {
        "reusar": "Ao trocar por LED, você gasta menos energia e troca muito menos vezes.",
        "consertar": None,
        "reciclar": "Lâmpada fluorescente e LED vão inteiras para os pontos de coleta de lojas e supermercados, que separam o mercúrio, o vidro e os metais.",
        "final": "Não quebre nem jogue no lixo comum. Embale na caixa original ou em jornal até levar.",
    },
    "medicamentos": {
        "reusar": "Não doe nem repasse remédio por conta própria. Compre só a quantidade da receita para sobrar menos.",
        "consertar": None,
        "reciclar": None,
        "final": "Remédio vencido ou que sobrou vai para os pontos de coleta de farmácias e unidades de saúde, na embalagem. Agulhas e seringas vão em garrafa PET fechada. Nunca jogue na pia, no vaso ou no lixo comum.",
    },
    "oleo-de-cozinha": {
        "reusar": "Coe e reaproveite o óleo em mais uma ou duas frituras, enquanto ele não escurece nem solta fumaça.",
        "consertar": None,
        "reciclar": "Guarde o óleo frio em garrafa PET fechada e leve a um ponto de coleta, cooperativa ou projeto social. Ele vira sabão, biodiesel e ração.",
        "final": "Nunca jogue na pia nem no ralo: entope o encanamento e contamina rios.",
    },
    "oleo-lubrificante": {
        "reusar": None,
        "consertar": None,
        "reciclar": "Óleo de motor usado vai para rerrefino, que o transforma em óleo novo. Entregue em posto ou oficina, que repassa a coletor autorizado pela ANP.",
        "final": "Nunca jogue no chão, na pia ou no bueiro. Embalagem vazia volta para a loja (Programa Jogue Limpo).",
    },
    "pneus": {
        "reusar": "Pneu ainda com sulco pode ser vendido em loja de usados. Na troca, deixe o velho na própria borracharia ou revenda.",
        "consertar": "Furo e pequeno corte têm conserto na borracharia. Pneu de carga pode ser recauchutado.",
        "reciclar": "Pneu sem uso vai para os pontos de coleta e recicladoras: vira borracha granulada, piso e manta.",
        "final": "Nunca deixe no quintal (vira criadouro da dengue) nem queime.",
    },
    "moveis-e-volumosos": {
        "reusar": "Móvel e colchão em bom estado podem ser doados a entidades beneficentes, bazares e brechós, ou vendidos. Muitos buscam em casa.",
        "consertar": "Pé quebrado, porta solta, estofado rasgado e gaveta emperrada costumam ter conserto com marceneiro ou tapeceiro, por menos que um móvel novo.",
        "reciclar": "Sem conserto, separe o que dá: madeira, metal e espuma têm reciclagem em algumas cidades.",
        "final": "O que sobrar vai para o ecoponto ou a coleta de volumosos da prefeitura. Nunca deixe na calçada ou em terreno baldio.",
    },
    "texteis": {
        "reusar": "Roupa, sapato, cobertor e tecido em bom estado podem ser doados a entidades e bazares beneficentes, ou vendidos em brechó.",
        "consertar": "Barra, zíper, botão e costura solta têm conserto com costureira. Sapato tem conserto no sapateiro.",
        "reciclar": "Roupa rasgada ou manchada pode virar pano de limpeza, estopa ou enchimento. Algumas lojas e cooperativas recebem tecido para reciclagem.",
        "final": "O que não tem mais uso vai embalado na coleta comum.",
    },
    "entulho": {
        "reusar": "Tijolo, telha, porta, janela e piso em bom estado podem ser doados ou vendidos para outra obra.",
        "consertar": None,
        "reciclar": "Entulho limpo, sem lixo misturado, vira agregado reciclado nas usinas de reciclagem de construção.",
        "final": "Pouca quantidade vai para os pontos de entrega da prefeitura. Volume maior vai em caçamba de empresa licenciada. Nunca descarte em terreno baldio.",
    },
    "madeira": {
        "reusar": "Tábua, palete e porta em bom estado podem ser doados ou vendidos para marcenaria e artesanato.",
        "consertar": None,
        "reciclar": "Madeira limpa (sem tinta, verniz ou cola) vira biomassa, cavaco ou nova madeira processada. Compensado e MDF nem sempre são aceitos: pergunte antes.",
        "final": "Madeira pintada ou tratada vai para aterro licenciado ou empresa que receba esse tipo. Nunca queime.",
    },
    "poda-e-galhos": {
        "reusar": "Folhas e galhos picados servem de cobertura para canteiros e hortas.",
        "consertar": None,
        "reciclar": "Galhos e folhas viram composto ou adubo em pátios de compostagem.",
        "final": "Use a coleta de poda da prefeitura ou o ecoponto. Nunca queime nem deixe na calçada fora do dia marcado.",
    },
    "reciclaveis": {
        "reusar": "Pote de vidro, caixa e sacola podem ser usados de novo antes de ir para a reciclagem.",
        "consertar": None,
        "reciclar": "Separe papel, plástico, metal e vidro limpos e secos e entregue na coleta seletiva, na cooperativa ou num ponto de entrega.",
        "final": "O que está sujo de comida ou gordura vai para a coleta comum.",
    },
    "sucata-metalica": {
        "reusar": "Peças e ferramentas que ainda funcionam podem ser doadas ou vendidas.",
        "consertar": "Panela, ferramenta e bicicleta muitas vezes têm conserto simples.",
        "reciclar": "Metal tem valor: venda para o ferro-velho ou entregue na cooperativa. O metal reciclado volta para a indústria.",
        "final": "Peças com óleo ou produto químico precisam ser limpas antes ou ir para empresa licenciada.",
    },
    "organicos": {
        "reusar": "Planeje as compras e aproveite sobras em outras receitas para jogar menos comida fora.",
        "consertar": None,
        "reciclar": "Cascas, borra de café e restos de vegetais viram adubo na composteira doméstica ou em projetos de compostagem da cidade.",
        "final": "O que não for para a compostagem vai bem fechado na coleta comum.",
    },
    "tintas-e-solventes": {
        "reusar": "Sobra de tinta em boa condição pode ser doada para outra obra ou projeto social.",
        "consertar": None,
        "reciclar": "Lata vazia e seca vai para a reciclagem de metal. Deixe secar com a tampa aberta, longe de crianças.",
        "final": "Tinta líquida e solvente são resíduos perigosos: leve a um ponto de coleta ou empresa licenciada. Nunca jogue na pia ou no ralo.",
    },
    "limpa-fossa": {
        "reusar": None,
        "consertar": "Fossa que transborda ou cheira mal pode precisar de manutenção ou conserto. Peça avaliação de um profissional.",
        "reciclar": None,
        "final": "Esgoto de fossa só pode ser retirado por caminhão de empresa licenciada, que leva para estação de tratamento. Peça o comprovante de descarte.",
    },
    "embalagens-de-agrotoxico": {
        "reusar": "Nunca reutilize embalagem de agrotóxico, nem para água ou ração.",
        "consertar": None,
        "reciclar": "Faça a tríplice lavagem e devolva a embalagem na revenda indicada na nota fiscal ou na central de recebimento (inpEV), que encaminha para reciclagem.",
        "final": "Embalagem não lavável também volta para a central de recebimento. Nunca queime nem enterre.",
    },
    "residuos-de-saude": {
        "reusar": None,
        "consertar": None,
        "reciclar": None,
        "final": "Resíduo de saúde vai para coleta especial licenciada, conforme o grupo (A a E). Em casa, agulhas e seringas vão em garrafa PET fechada para a farmácia ou a unidade de saúde.",
    },
    "residuos-perigosos": {
        "reusar": "Antes de descartar, veja se o produto pode ser usado até o fim ou devolvido ao fornecedor.",
        "consertar": None,
        "reciclar": "Alguns resíduos perigosos têm reciclagem ou rerrefino (óleo, baterias, solventes). Pergunte à empresa licenciada.",
        "final": "O restante vai para empresa licenciada, com transporte licenciado, MTR e Certificado de Destinação Final (CDF).",
    },
    "residuos-classe-ii": {
        "reusar": "Sobras de produção, paletes e embalagens podem ser reaproveitados dentro da empresa ou vendidos.",
        "consertar": None,
        "reciclar": "Papelão, plástico, metal e madeira separados têm comprador: cooperativas e recicladoras.",
        "final": "O que não tem reciclagem vai para aterro licenciado, por transportador licenciado, com MTR.",
    },
}

PASSOS = [
    ("reusar", "Dá para reusar ou doar?", "doar", "Ver onde doar"),
    ("consertar", "Dá para consertar?", None, None),
    ("reciclar", "Dá para reciclar?", "reciclar", "Ver onde reciclar"),
    ("final", "Destinação final segura", "descartar", "Ver onde descartar"),
]
