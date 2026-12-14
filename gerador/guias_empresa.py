"""Conteúdo para empresas (geradores de resíduo).

1. EXTRA: seções a mais, título e descrição para os guias de resíduos de empresa
   (/guias/residuos-perigosos/, /guias/residuos-de-saude/, /guias/residuos-classe-ii/).
2. PAGINAS: páginas próprias em /empresas/<slug>/ (PGRS, MTR e CDF).

Feito em 07/12/2026 a partir das buscas que já trazem empresas ao site (Search Console):
"resíduos perigosos", "coleta de resíduos de serviço de saúde", "transporte de resíduos classe 1",
"PGRS em Maringá", "certificado de destinação final". Texto em HTML confiável (escrito aqui, não vem da planilha).
"""

# links internos usados nos textos (raiz = ../../)
_EMP = '<a href="../../empresas/">checklist para empresas</a>'
_PGRS = '<a href="../../empresas/pgrs/">PGRS</a>'
_MTR = '<a href="../../empresas/mtr-e-cdf/">MTR e CDF</a>'

EXTRA = {
    "residuos-perigosos": {
        "titulo": "Resíduos perigosos (Classe I): coleta, transporte e destinação | Desvia",
        "descricao": "O que é resíduo Classe I, exemplos, como contratar coleta e transporte licenciados, MTR e CDF, e empresas com licença em Londrina, Maringá e região.",
        "secoes": [
            ("exemplos", "Exemplos de resíduos perigosos na empresa", f"""
<ul>
<li>Óleo lubrificante usado, filtros de óleo e estopas, panos e luvas sujos de óleo ou solvente.</li>
<li>Tintas, solventes, thinner, vernizes, colas e as embalagens que tiveram esses produtos.</li>
<li>Lâmpadas fluorescentes, baterias, pilhas e eletrônicos descartados em quantidade.</li>
<li>Borras e lodos de tratamento de superfície, de cabine de pintura e de separador de água e óleo.</li>
<li>Produtos químicos vencidos, reagentes de laboratório e embalagens de agrotóxico.</li>
</ul>
<p>Um resíduo é perigoso quando é inflamável, corrosivo, reativo, tóxico ou patogênico (pode transmitir doença). Quem define a classe é a norma ABNT NBR 10004, revisada em 2024. Na dúvida, a classificação é feita com laudo de laboratório e responsável técnico.</p>"""),
            ("transporte", "Transporte de resíduos Classe I: o que exigir", """
<p>Resíduo perigoso só pode sair da empresa com quem tem licença ambiental para <b>transportar resíduo Classe I</b>. No Paraná, essa licença é dada pelo Instituto Água e Terra (IAT). Antes de contratar, confira:</p>
<ul>
<li><b>Licença do transportador</b> válida e que cite resíduo Classe I. Licença só para Classe II não serve.</li>
<li><b>Licença do destino</b> (aterro Classe I, coprocessamento, incineração, rerrefino): o transportador precisa dizer para onde leva.</li>
<li><b>Transporte de produto perigoso:</b> veículo sinalizado e motorista com curso para transporte de produtos perigosos (MOPP), conforme a regulamentação da Agência Nacional de Transportes Terrestres (ANTT).</li>
<li><b>MTR emitido antes da saída</b> e o <b>CDF</b> depois da destinação. Veja <a href="../../empresas/mtr-e-cdf/">como funcionam o MTR e o CDF</a>.</li>
</ul>
<p>Nesta página, a lista "Onde levar" mostra, em cada cidade, as empresas da base com a situação da licença consultada no IAT e no Cadastro Técnico Federal do Ibama.</p>"""),
            ("responsabilidade", "Contratei uma empresa. A responsabilidade passou para ela?", f"""
<p>Não. Quem gera o resíduo continua responsável até a destinação final correta, mesmo depois de contratar a coleta (Lei 12.305/2010, art. 27). Se o transportador jogar o resíduo em local errado, a empresa geradora pode responder junto. Por isso vale guardar a licença de quem você contratou, o MTR de cada envio e o CDF.</p>
<p>Para organizar tudo isso, a empresa precisa de um {_PGRS} (Plano de Gerenciamento de Resíduos Sólidos). Veja também o {_EMP}.</p>"""),
        ],
        "faq_extra": [
            ("Quanto tempo posso armazenar resíduo perigoso na empresa?",
             "Depende da licença ambiental da empresa e do tipo de resíduo. O armazenamento precisa ser em local coberto, com piso impermeável, contenção de vazamento e identificação. Consulte a sua licença ou um responsável técnico."),
            ("Pequena empresa que gera pouco resíduo perigoso também precisa de PGRS?",
             "Sim. A Lei 12.305/2010 (art. 20) obriga quem gera resíduo perigoso a ter PGRS, independentemente da quantidade."),
        ],
    },
    "residuos-de-saude": {
        "titulo": "Resíduos de serviços de saúde: coleta, transporte e PGRSS | Desvia",
        "descricao": "Como separar os grupos A, B, C, D e E, contratar coleta e transporte licenciados, fazer o PGRSS e guardar MTR e CDF. Empresas com licença em Londrina, Maringá e região.",
        "secoes": [
            ("quem", "Quem gera resíduo de serviço de saúde", """
<p>Hospitais, clínicas médicas e odontológicas, consultórios, laboratórios, farmácias que aplicam injeção, clínicas veterinárias, estúdios de tatuagem e piercing, clínicas de estética, serviços de home care e funerárias. Todos precisam seguir a RDC ANVISA 222/2018, mesmo os pequenos.</p>"""),
            ("grupos", "Os 5 grupos e o destino de cada um", """
<div class="tabela-rolar"><table class="tabela"><thead><tr><th>Grupo</th><th>O que é</th><th>Exemplos</th><th>Destino</th></tr></thead><tbody>
<tr><td>A</td><td>Infectante (biológico)</td><td>Gaze e algodão com sangue, bolsas de sangue, peças anatômicas, culturas de laboratório</td><td>Tratamento (autoclave ou incineração) por empresa licenciada</td></tr>
<tr><td>B</td><td>Químico</td><td>Medicamentos vencidos, reagentes, revelador e fixador de raio X, mercúrio de amálgama</td><td>Empresa licenciada para resíduo químico (Classe I)</td></tr>
<tr><td>C</td><td>Radioativo</td><td>Rejeitos de medicina nuclear e radioterapia</td><td>Regras da Comissão Nacional de Energia Nuclear (CNEN)</td></tr>
<tr><td>D</td><td>Comum</td><td>Papel de escritório, restos de comida, embalagens limpas</td><td>Coleta comum ou reciclagem</td></tr>
<tr><td>E</td><td>Perfurocortante</td><td>Agulhas, lâminas, ampolas de vidro, brocas</td><td>Caixa coletora rígida para perfurocortantes e empresa licenciada</td></tr>
</tbody></table></div>
<p>Misturar resíduo comum (D) com infectante (A) faz todo o volume virar infectante e aumenta o custo da coleta. Separar bem na origem é o jeito mais simples de pagar menos.</p>"""),
            ("contratar", "Como contratar a coleta e o transporte", """
<ul>
<li>A empresa precisa ter licença ambiental para coletar e transportar resíduo de serviço de saúde, e dizer para qual unidade de tratamento leva.</li>
<li>Peça o contrato com a frequência de coleta e os grupos atendidos (A, B e E costumam ter preços diferentes).</li>
<li>Cada coleta sai com o MTR. Depois do tratamento, a empresa entrega o CDF. Veja <a href="../../empresas/mtr-e-cdf/">como funcionam o MTR e o CDF</a>.</li>
<li>Em várias cidades, a prefeitura só recolhe o resíduo de saúde das unidades públicas. Clínica e consultório particular contratam a própria coleta.</li>
</ul>"""),
            ("pgrss", "PGRSS: o plano que a Vigilância Sanitária pede", """
<p>O Plano de Gerenciamento de Resíduos de Serviços de Saúde (PGRSS) descreve, para o seu estabelecimento, como cada grupo é separado, armazenado, coletado e destinado, quem é o responsável e como a equipe é treinada. A Vigilância Sanitária costuma pedir o PGRSS para liberar ou renovar a licença sanitária. Ele precisa ficar disponível no local e ser atualizado quando a atividade muda.</p>"""),
        ],
        "faq_extra": [
            ("Clínica veterinária e estúdio de tatuagem também precisam de PGRSS?",
             "Sim. A RDC ANVISA 222/2018 vale para todo serviço que gera esse tipo de resíduo, inclusive veterinária, tatuagem, piercing e estética."),
            ("A prefeitura recolhe o lixo infectante da minha clínica?",
             "Em geral, não: a coleta pública de resíduo de saúde atende as unidades públicas. O serviço particular contrata empresa licenciada. Confira a regra na página da sua cidade."),
        ],
    },
    "residuos-classe-ii": {
        "titulo": "Resíduos não perigosos (Classe II): coleta, transporte e destinação | Desvia",
        "descricao": "O que é resíduo Classe II, quando a coleta da prefeitura não leva, como contratar transporte licenciado, MTR e CDF, e empresas com licença em Londrina, Maringá e região.",
        "secoes": [
            ("exemplos", "Exemplos de resíduos Classe II", """
<ul>
<li>Sobras de produção: aparas de plástico, papel, tecido, madeira, borracha e metal.</li>
<li>Embalagens que não tiveram produto perigoso: papelão, filme plástico, pallets, bags.</li>
<li>Restos de refeitório, varrição e lodo de tratamento de efluente que não tenha característica perigosa.</li>
<li>Areia de fundição e escórias, quando o laudo mostra que não são perigosas.</li>
</ul>
<p>A norma ABNT NBR 10004 divide a Classe II em não inertes (IIA) e inertes (IIB). Para saber em qual classe está um resíduo de processo, é preciso laudo de laboratório.</p>"""),
            ("prefeitura", "Quando a coleta da prefeitura não leva", """
<p>A coleta pública atende o pequeno gerador, dentro de um limite de volume por dia ou por semana definido em lei municipal (em Londrina, 600 litros por semana; em Maringá, 100 litros ou 50 kg por dia). Acima disso, a empresa é <b>grande gerador</b>: contrata a própria coleta e, em várias cidades, precisa apresentar o PGRS. Os limites de cada cidade estão na <a href="../../empresas/pgrs/#cidades">página do PGRS</a>.</p>"""),
            ("transporte", "Transporte de resíduos Classe II: o que exigir", """
<ul>
<li>Licença ambiental válida para <b>transportar resíduo Classe II</b>. No Paraná, emitida pelo IAT.</li>
<li>O destino informado: aterro licenciado, reciclagem, compostagem ou coprocessamento.</li>
<li>MTR a cada envio e CDF depois da destinação. Veja <a href="../../empresas/mtr-e-cdf/">como funcionam o MTR e o CDF</a>.</li>
<li>Para recicláveis vendidos a sucateiros e aparistas, peça nota fiscal e, se possível, o CDF ou declaração de destinação.</li>
</ul>"""),
        ],
        "faq_extra": [
            ("Vender aparas e sucata também precisa de MTR?",
             "Resíduo que sai da empresa para reciclagem continua sendo resíduo e, em regra, precisa de MTR. Confirme no SINIR o enquadramento do seu caso."),
        ],
    },
}

# Páginas próprias em /empresas/<slug>/
PAGINAS = {
    "pgrs-cambe": {
        "titulo": "PGRS em Cambé: quem precisa, taxa e como entregar na SAMA | Desvia",
        "descricao": "Em Cambé, quem gera mais de 200 litros de resíduo por dia ou 1.000 por semana entrega o PGRS à SAMA pelo PGRS Digital, com taxa de análise e responsável técnico. Veja o que é preciso.",
        "h1": "PGRS em Cambé: quem precisa e como entregar",
        "intro": "Em Cambé, a empresa que passa do limite do pequeno gerador entrega o Plano de Gerenciamento de Resíduos Sólidos (PGRS) à Secretaria de Agricultura e Meio Ambiente (SAMA), pelo PGRS Digital, criado pelo Decreto Municipal nº 545/2026.",
        "secoes": [
            ("quem", "Quem precisa entregar", """
<ul>
<li><b>Grande gerador:</b> quem gera mais de <b>200 litros de resíduo por dia ou 1.000 litros por semana</b>. Abaixo disso, a coleta da prefeitura atende.</li>
<li><b>Quem gera resíduo perigoso</b> (Classe I), em qualquer volume, continua responsável pelo destino dele e precisa de PGRS pela lei federal (Lei 12.305/2010, art. 20).</li>
<li><b>Obra</b> com mais de 1 metro cúbico de entulho: contrata caçamba ou empresa licenciada e precisa do Plano de Gerenciamento de Resíduos da Construção Civil (PGRCC).</li>
<li><b>Clínica, consultório e farmácia particular:</b> a prefeitura só recolhe o resíduo de saúde das unidades públicas, então o serviço particular precisa de PGRSS e de empresa licenciada.</li>
</ul>"""),
            ("exigencias", "O que a SAMA exige", """
<ul>
<li><b>Entrega:</b> pelo PGRS Digital, no site da Prefeitura de Cambé.</li>
<li><b>Taxa de análise:</b> R$ 319 (valor de dezembro de 2026; confirme na SAMA antes de pagar).</li>
<li><b>Responsável técnico:</b> profissional habilitado, com responsabilidade técnica anotada, para <b>elaborar e implantar</b> o plano.</li>
<li><b>MTR:</b> cada envio de resíduo sai com o Manifesto de Transporte de Resíduos, emitido no SINIR.</li>
</ul>
<p>Implantar quer dizer que o plano precisa funcionar na prática: separação, armazenamento, empresas licenciadas para transporte e destino, MTR de cada carga e o Certificado de Destinação Final (CDF) guardado. Veja <a href="../mtr-e-cdf/">como funcionam o MTR e o CDF</a>.</p>"""),
            ("empresas", "Onde achar transportadores e destinadores em Cambé", """
<p>O Desvia lista as empresas de coleta e destino que atendem Cambé, com a situação da licença ambiental conferida no Instituto Água e Terra (IAT): <a href="../../residuos/cambe/servicos/coleta-de-residuos-para-empresas/">coleta de resíduos para empresas em Cambé</a>. No PGRS, use só empresas com licença válida para o tipo de resíduo.</p>
<p>Dúvidas sobre a entrega: Secretaria de Agricultura e Meio Ambiente de Cambé, (43) 3174-2895.</p>"""),
        ],
        "faq": [
            ("Pequena empresa de Cambé precisa entregar PGRS?", "Se gerar até 200 litros por dia e até 1.000 litros por semana, e nenhum resíduo perigoso, a coleta da prefeitura atende e o PGRS Digital não é exigido. Acima disso, sim."),
            ("Posso fazer o PGRS sozinho?", "Não. A SAMA exige responsável técnico habilitado para elaborar e implantar o plano."),
            ("A taxa de R$ 319 é por ano?", "O valor informado é o da análise do plano em dezembro de 2026. Confirme na SAMA a periodicidade e o valor atual antes de pagar."),
        ],
    },
    "pgrs": {
        "titulo": "PGRS em Londrina, Maringá e região: quem precisa e como fazer | Desvia",
        "descricao": "Quem precisa de Plano de Gerenciamento de Resíduos Sólidos, o que ele tem, o limite de grande gerador de cada cidade e onde achar transportadores e destinadores licenciados.",
        "h1": "PGRS: quem precisa e como fazer",
        "intro": "O Plano de Gerenciamento de Resíduos Sólidos (PGRS) é o documento que mostra quais resíduos a empresa gera, quanto, como separa, guarda, transporta e para onde manda cada um. Muitas prefeituras pedem o PGRS para dar alvará, e o órgão ambiental pede na licença.",
        "secoes": [
            ("quem", "Quem precisa de PGRS", """
<p>Pela Política Nacional de Resíduos Sólidos (Lei 12.305/2010, art. 20), precisam de PGRS:</p>
<ul>
<li>indústrias;</li>
<li>serviços de saúde (o plano se chama PGRSS);</li>
<li>empresas de construção civil (o plano se chama PGRCC);</li>
<li>empresas que geram resíduo perigoso, em qualquer quantidade;</li>
<li>comércio e serviços que geram resíduo acima do limite do pequeno gerador da cidade (grande gerador);</li>
<li>atividades agrossilvopastoris, de mineração e de saneamento, e terminais de transporte, quando o órgão competente exigir.</li>
</ul>"""),
            ("conteudo", "O que o PGRS precisa ter", """
<ul>
<li>Descrição da atividade e diagnóstico dos resíduos: tipo, classe, quantidade e origem.</li>
<li>Como cada resíduo é separado, acondicionado e armazenado na empresa.</li>
<li>Quem transporta e para onde vai cada resíduo, com as licenças.</li>
<li>Metas para reduzir a geração e aumentar a reciclagem.</li>
<li>Ações em caso de acidente ou vazamento, e treinamento da equipe.</li>
<li>Responsável técnico habilitado (com Anotação ou Registro de Responsabilidade Técnica) e prazo de revisão.</li>
</ul>
<p>Em Cambé, o PGRS do grande gerador é entregue à prefeitura pelo PGRS Digital: veja <a href="../pgrs-cambe/">PGRS em Cambé</a>.</p>
<p>O PGRS não é um documento de gaveta: o MTR de cada envio e o CDF de cada destinação são a prova de que o plano está sendo cumprido. Veja <a href="../mtr-e-cdf/">MTR e CDF</a>.</p>"""),
        ],
        "cidades": True,
        "faq": [
            ("Quem pode fazer o PGRS?", "Um profissional habilitado, com registro no conselho de classe (CREA, CRQ, CRBio e outros) e responsabilidade técnica anotada."),
            ("De quanto em quanto tempo o PGRS precisa ser atualizado?", "Quando a atividade, os resíduos ou os fornecedores mudam, e no prazo que o órgão ambiental ou a prefeitura definir, em geral junto com a renovação da licença ou do alvará."),
            ("Pequena empresa precisa de PGRS?", "Se gera resíduo perigoso ou passa do limite do pequeno gerador da cidade, sim. Abaixo disso e sem resíduo perigoso, em geral não, mas a prefeitura pode pedir para alguns ramos."),
        ],
    },
    "mtr-e-cdf": {
        "titulo": "MTR e CDF: como emitir o manifesto e o Certificado de Destinação Final | Desvia",
        "descricao": "O que são o Manifesto de Transporte de Resíduos (MTR) e o Certificado de Destinação Final (CDF), quem emite cada um, como conferir e quanto tempo guardar.",
        "h1": "MTR e CDF: como funcionam",
        "intro": "O Manifesto de Transporte de Resíduos (MTR) acompanha cada carga de resíduo que sai da empresa. O Certificado de Destinação Final (CDF) prova que o resíduo chegou a um destino licenciado. Juntos, são a prova de que a empresa fez a parte dela.",
        "secoes": [
            ("mtr", "MTR: o documento de cada carga", """
<ul>
<li><b>Quem emite:</b> o gerador, no sistema MTR do SINIR (mtr.sinir.gov.br), antes de o resíduo sair. É obrigatório em todo o país desde 2021 (Portaria MMA 280/2020).</li>
<li><b>O que informa:</b> o resíduo, a quantidade, o transportador e o destinador. Os três precisam estar cadastrados no sistema.</li>
<li><b>No caminho:</b> o MTR vai com a carga. Ao receber, o destinador confirma o recebimento no sistema, com a quantidade que chegou.</li>
<li><b>Quando:</b> antes de o resíduo sair da empresa. Vale também para resíduo reciclável e para quem contrata outra empresa para transportar: o gerador continua responsável.</li>
</ul>"""),
            ("parana", "No Paraná: o que o IAT pede", """
<ul>
<li><b>Sistema do IAT (SGA-MR):</b> o uso obrigatório está suspenso por tempo indeterminado (Portaria IAT 37/2023, art. 1º). O MTR é feito no SINIR.</li>
<li><b>Na renovação da licença:</b> entregue os MTRs do SINIR do período da licença anterior, junto com o Relatório de Recebimento de Resíduos (Portaria IAT 37/2023, art. 3º, § 2º).</li>
<li><b>Nova autorização para destinar um resíduo já autorizado antes:</b> anexe os MTRs anteriores (art. 4º).</li>
</ul>"""),
            ("cdf", "CDF: a prova da destinação", """
<ul>
<li><b>Quem emite:</b> o destinador (aterro, unidade de tratamento, reciclador), no SINIR, depois de tratar ou dispor o resíduo.</li>
<li><b>O que confere:</b> se os MTRs do CDF são os seus, se as quantidades batem e se a destinação é a combinada.</li>
<li><b>Quanto tempo guardar:</b> enquanto durar a licença e o PGRS, e pelo menos até a próxima renovação. O CDF é pedido em fiscalização e em renovação de licença.</li>
</ul>
<p>Sem CDF, a empresa não consegue provar que o resíduo teve destino correto, e continua responsável por ele (Lei 12.305/2010, art. 27).</p>"""),
            ("erros", "Erros comuns", """
<ul>
<li>Deixar o transportador emitir o MTR no lugar do gerador sem conferir os dados.</li>
<li>MTR com quantidade diferente da pesada no destino, sem correção.</li>
<li>Contratar transportador sem licença para a classe do resíduo (Classe I e Classe II são licenças diferentes).</li>
<li>Não cobrar o CDF: o MTR sozinho não prova a destinação.</li>
</ul>"""),
            ("multas", "O que acontece se não fizer", """
<p>A falta de MTR pode levar a multa, embargo da atividade e perda da licença. O Decreto Federal 6.514/2008 não cita o MTR pelo nome, mas pune quem deixa de dar destinação adequada ao resíduo quando a lei ou uma norma exige (art. 62, VI), com multa de R$ 5 mil a R$ 50 milhões (art. 61). Descumprir uma condição da licença sobre o MTR também é infração (art. 66, parágrafo único, II).</p>
<p>Explicação completa, com o passo a passo no sistema: <a href="https://projetomawe.com.br/blog/mtr-ambiental-o-que-e/" data-goatcounter-click="mawe-guia-mtr-post">MTR ambiental: o que é e quem precisa emitir</a> (Projeto Mawé).</p>"""),
        ],
        "faq": [
            ("Preciso de MTR para resíduo que vai para reciclagem?", "Sim. Resíduo que sai da empresa, mesmo vendido para reciclagem, precisa de MTR."),
            ("Microempresa precisa de MTR?", "Sim, quando o tipo de resíduo é controlado pelo órgão ambiental, mesmo em pequena quantidade."),
            ("O MTR substitui o PGRS?", "Não. O MTR registra cada carga. O PGRS é o plano de como a empresa gerencia todos os seus resíduos."),
            ("Quem paga pelo MTR?", "O sistema do SINIR é gratuito. O custo é o do transporte e da destinação."),
            ("O que é a DMR?", "A Declaração de Movimentação de Resíduos é feita no SINIR e resume os MTRs do período. Fica pendente se a empresa não declarar."),
        ],
    },
}
