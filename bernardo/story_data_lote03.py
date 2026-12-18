# Conteúdo dos 6 carrosséis storytelling do lote 03 (2026-12-17)
# Pesquisa: /mnt/project-files/bernardo/pesquisa/temas_em_alta_2026-12.md
# Uso: STORY_DATA=story_data_lote03 python3 render_story.py <pasta_saida> [id_do_post]
REV = {
 "RM": dict(ini="R.M.", date="23/09/2026", local="C.O.T. - Centro Ortopédico e Traumatológico", text="Bem atendido desde a primeira consulta. Parabéns a toda equipe do Dr. Bernardo. Todos atenciosos. Dr. Bernardo é um excelente profissional!"),
 "DMCS": dict(ini="D.M.C.S.", date="19/08/2026", local="C.O.T. - Centro Ortopédico e Traumatológico", text="Dr. Bernardo explica tudo nos detalhes, de maneira clara e não técnica. Escuta o paciente e endereça suas dúvidas. Impecável! Recomendo a todos."),
 "GCS": dict(ini="G.C.S.", date="30/09/2026", local="C.O.T. - Centro Ortopédico e Traumatológico", text="Excelente atendimento e estrutura perfeita. Médico e equipe estão de parabéns!"),
 "CFSF": dict(ini="C.F.S.F.", date="22/09/2026", local="CIDOR · Consulta especialista em dor", text="O atendimento foi conforme o esperado de uma consulta médica, fui bem atendido, foram feitos os exames clínicos e fui encaminhado para exames de imagem que identifiquem com detalhes qual será o melhor procedimento para o meu caso. Agradeço pelo ótimo atendimento."),
 "AC": dict(ini="A.C.", date="12/08/2026", local="C.O.T. · Infiltração do joelho", text="Médico maravilhoso, paciente e muito educado. Ótimo profissional"),
 "VG": dict(ini="V.G.", date="02/09/2026", local="C.O.T. - Centro Ortopédico e Traumatológico", text="Dr Bernardo Mercante, muito atencioso, explicou tudo sobre o meu problema; escoliose e indicou tratamento adequado. Consulta que deixa o paciente tranquilo e confiante nas respostas bem exemplificadas sobre a escoliose na terceira idade. Indico 100%."),
}
POSTS = [
 dict(id="ST13_joelho_dor_lateral_treino", tema="JOELHO", photo="bernardo_28_jaleco_mesa_modelos.jpg", pos="64% 30%",
  slides=[
   dict(t="cover", pre="Aumentou o treino no ano novo e agora ", hi="dói a lateral do joelho?", sub="Isso pode ser um alerta."),
   dict(t="card", pre="Dor na parte de fora do joelho que aparece depois de alguns quilômetros ou de muitas séries", hi="é o joelho avisando que a carga subiu rápido demais."),
   dict(t="card", pre="Ela pode indicar", hi="sobrecarga da banda iliotibial, tendinite ou irritação do menisco lateral."),
   dict(t="card", pre="A boa notícia é que, com exame físico e ultrassom no consultório,", hi="dá para achar a causa e ajustar o treino sem parar tudo.", post="Em muitos casos, sem cirurgia."),
   dict(t="review", r="RM"),
   dict(t="cta", q="Seu joelho dói na lateral depois do treino?", hi='Comente "JOELHO"', post=" e veja como eu posso te ajudar."),
  ],
  caption="""Meta de ano novo cumprida, mas a lateral do joelho começou a doer?

Subir a carga rápido demais é uma das causas mais comuns de dor no joelho em janeiro. Dor na parte de fora do joelho pode indicar sobrecarga da banda iliotibial, tendinite ou irritação do menisco. Descobrir a causa cedo ajuda a seguir treinando com segurança.

👉 Comente "JOELHO" e veja como eu posso te ajudar."""),
 dict(id="ST14_coluna_5_erros_ferias", tema="COLUNA", photo="bernardo_52_terno_fundo_neutro.jpg", pos="40% 25%",
  slides=[
   dict(t="cover", pre="5 erros que ", hi="castigam a sua coluna", post=" nas férias"),
   dict(t="item", title="Horas de estrada sem pausa:", body="Ficar sentado muito tempo sem levantar deixa a lombar rígida e dolorida."),
   dict(t="item", title="Levantar a mala de qualquer jeito:", body="Dobrar a coluna em vez das pernas e girar o tronco com peso é a receita da fisgada."),
   dict(t="item", title="Dormir em qualquer lugar:", body="Rede, sofá e colchão mole demais por vários dias seguidos cobram da coluna."),
   dict(t="item", title="Ir do sofá para o esporte:", body="Passar o ano parado e encarar futevôlei, trilha ou treino pesado sem preparo."),
   dict(t="item", title="Empurrar a dor com remédio:", body="Tomar analgésico por conta própria e deixar a dor \"para depois das férias\"."),
   dict(t="review", r="DMCS"),
   dict(t="cta", q="Você comete algum desses erros?", hi='Comente "COLUNA"', post=" e eu te mostro como cuidar da sua coluna."),
  ],
  caption="""Férias não precisam terminar com a coluna travada.

Horas de estrada, mala pesada, colchão ruim e esporte sem preparo são os vilões mais comuns da coluna nesta época. Pequenos cuidados ajudam muito, e dor que não melhora em poucos dias merece avaliação.

Qual desses erros você já cometeu?

👉 Comente "COLUNA" e eu te mostro como cuidar da sua coluna."""),
 dict(id="ST15_joelho_historia_jorge", tema="JOELHO", photo="bernardo_24_jaleco_mesa_sorrindo.jpg", pos="40% 25%",
  slides=[
   dict(t="cover", pre="Jorge achava que o joelho rangendo era só \"falta de óleo\"... ", hi="até que desistiu da viagem com a família."),
   dict(t="card", hi="Conviveu com o barulho e a dor por dois anos.", post="Pomada, joelheira e \"isso é da idade\"..."),
   dict(t="card", pre="Até que", hi="levantar da cadeira virou um esforço", post="e ele preferiu ficar em casa a passear."),
   dict(t="card", pre="Com exame físico, ultrassom no consultório e radiografia,", hi="identificamos artrose no joelho."),
   dict(t="card", pre="Montamos um plano com fortalecimento, controle do peso e infiltração guiada por ultrassom,", hi="e ele voltou a caminhar com muito menos dor.", foot="Caso ilustrativo. Os resultados variam de pessoa para pessoa."),
   dict(t="card", pre="Hoje ele sabe:", hi="joelho que range e dói não é falta de óleo. É sinal para avaliar."),
   dict(t="review", r="GCS"),
   dict(t="cta", q="Seu joelho também range e dói?", hi='Comente "JOELHO"', post=" que eu posso te ajudar."),
  ],
  caption="""Joelho que range e dói não é "falta de óleo".

Rangido acompanhado de dor, rigidez ao levantar da cadeira e vontade de evitar passeios podem indicar artrose. Artrose tem tratamento, e em muitos casos o plano começa sem cirurgia, com fortalecimento, controle do peso e infiltração quando indicada.

👉 Comente "JOELHO" que eu posso te ajudar.

*Caso ilustrativo. Os resultados variam de pessoa para pessoa."""),
 dict(id="ST16_coluna_radiofrequencia_5_duvidas", tema="COLUNA", photo="bernardo_36_jaleco_ultrassom.jpg", pos="22% 25%",
  slides=[
   dict(t="cover", pre="Radiofrequência na coluna: ", hi="5 dúvidas que todo mundo tem"),
   dict(t="item", title="O que é?", body="Um procedimento que usa uma agulha fina e calor controlado para \"desligar\" pequenos nervos que levam a dor."),
   dict(t="item", title="Para quem serve?", body="Para casos selecionados de dor crônica, como a que vem das pequenas articulações da lombar, quando outros tratamentos não bastaram."),
   dict(t="item", title="É cirurgia?", body="Não. É feita com anestesia local, guiada por imagem, e o paciente costuma ir para casa no mesmo dia."),
   dict(t="item", title="O alívio é para sempre?", body="Não necessariamente. O efeito pode durar meses, varia de pessoa para pessoa e pode ser repetido se indicado."),
   dict(t="item", title="Todo mundo pode fazer?", body="Não. Antes, um bloqueio de teste ajuda a confirmar de onde vem a dor. A indicação é sempre individual."),
   dict(t="review", r="CFSF"),
   dict(t="cta", q="Ficou com alguma dúvida sobre a sua dor?", hi='Comente "COLUNA"', post=" e eu te explico as opções para o seu caso."),
  ],
  caption="""Você já ouviu falar em radiofrequência para dor na coluna?

É um procedimento minimamente invasivo, feito com anestesia local e guiado por imagem, que pode ser indicado em casos selecionados de dor crônica na coluna. Não é cirurgia e não serve para todo mundo: a indicação vem de uma avaliação cuidadosa e, muitas vezes, de um bloqueio de teste.

👉 Comente "COLUNA" e eu te explico as opções para o seu caso."""),
 dict(id="ST17_joelho_acido_hialuronico", tema="JOELHO", photo="bernardo_61_terno_mesa_modelos.jpg", pos="66% 30%",
  slides=[
   dict(t="cover", pre="Ácido hialurônico no joelho: ", hi="para que serve?", sub="Não é só coisa de estética."),
   dict(t="card", pre="Ele é parecido com uma substância que já existe dentro do joelho", hi="e ajuda a lubrificar a articulação."),
   dict(t="card", pre="Pode ser indicado em alguns casos de", hi="artrose no joelho, para aliviar a dor e melhorar o movimento."),
   dict(t="card", pre="Não é para todo mundo e não substitui o fortalecimento.", hi="A indicação depende da avaliação e do estágio da artrose."),
   dict(t="review", r="AC"),
   dict(t="cta", q="Quer saber se ele serve para o seu joelho?", hi='Comente "JOELHO"', post=" e veja como eu posso te ajudar."),
  ],
  caption="""Ácido hialurônico não é só coisa de estética.

No joelho, ele pode ser indicado em alguns casos de artrose para ajudar a lubrificar a articulação, aliviar a dor e melhorar o movimento. Ele não serve para todo mundo e funciona melhor como parte de um plano com fortalecimento. A indicação é sempre individual.

👉 Comente "JOELHO" e veja como eu posso te ajudar."""),
 dict(id="ST18_coluna_historia_roberto", tema="COLUNA", photo="bernardo_41_jaleco_recepcao_cidor.jpg", pos="20% 30%",
  slides=[
   dict(t="cover", pre="Roberto adiou a consulta por 2 anos achando que precisaria operar... ", hi="até que a dor passou a acordá-lo de madrugada."),
   dict(t="card", hi="Tinha mais medo da cirurgia do que da dor.", post="Então ia empurrando com analgésico e \"depois eu vejo\"..."),
   dict(t="card", pre="Até que", hi="a dor descia para a perna", post="e ele já não conseguia ficar sentado no trabalho."),
   dict(t="card", pre="Com exame físico e ressonância,", hi="identificamos uma hérnia de disco lombar."),
   dict(t="card", pre="No caso dele, tratamos sem cirurgia, com fisioterapia e bloqueio guiado por imagem,", hi="e ele voltou à rotina com muito menos dor.", foot="Caso ilustrativo. Os resultados variam de pessoa para pessoa."),
   dict(t="card", pre="Hoje ele sabe:", hi="consultar não é sinônimo de operar. É o primeiro passo para escolher o caminho certo."),
   dict(t="review", r="VG"),
   dict(t="cta", q="Você também adia a consulta por medo de cirurgia?", hi='Comente "COLUNA"', post=" que eu posso te ajudar."),
  ],
  caption="""Ir ao médico não é sinônimo de sair com cirurgia marcada.

Muita gente adia a consulta por medo de operar e acaba convivendo anos com a dor. A maioria das hérnias de disco é tratada sem cirurgia, e a avaliação é o que mostra o caminho certo para cada caso.

👉 Comente "COLUNA" que eu posso te ajudar.

*Caso ilustrativo. Os resultados variam de pessoa para pessoa."""),
]
