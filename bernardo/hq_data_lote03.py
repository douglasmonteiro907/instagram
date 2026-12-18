# HQs do lote 03 (2026-12-17): pacientes, cenários e paletas diferentes dos lotes 01 e 02.
# Pesquisa: /mnt/project-files/bernardo/pesquisa/temas_em_alta_2026-12.md
# Ilustrações: design Canva "Ilustrações originais HQ lote 03", cópia em bernardo/ilustracoes/lote_03 no GitHub.
# Uso: HQ_DATA=hq_data_lote03 python3 render_hq.py <pasta_artes> <pasta_saida>
HQS = [
 dict(slot="HQ13", id="HQ13_joelho_trilha_ferias", tema="JOELHO", titulo="Trilha nas férias e dor na descida",
  paleta=dict(fundo="#E8F1E4", quadro="#2F6B3A", tarja="#1F4A28", palavra="#FFD23F"),
  capa="NA SUBIDA DA TRILHA, TUDO BEM... MAS NA DESCIDA PARECIA QUE O JOELHO IA TRAVAR.",
  dialogo=[("É SÓ FALTA DE PREPARO, NÉ?", "DESCER CARREGA O JOELHO MUITO MAIS DO QUE SUBIR. DOR QUE APARECE SEMPRE NA DESCIDA MERECE ATENÇÃO."),
           ("MAS NO DIA A DIA EU NEM SINTO!", "TERRENO IRREGULAR MOSTRA O QUE O DIA A DIA ESCONDE. PODE SER CARTILAGEM, MENISCO OU INÍCIO DE ARTROSE."),
           ("VOU TER QUE PARAR DE VIAJAR?", "NA MAIORIA DAS VEZES, NÃO. FORTALECIMENTO, BASTÃO NA DESCIDA E, SE PRECISAR, INFILTRAÇÃO. A AVALIAÇÃO DEFINE.")],
  cta="SEU JOELHO DÓI NA DESCIDA DA TRILHA?",
  legenda="""Na subida vai tudo bem, mas na descida o joelho reclama? 🥾

Descer uma trilha carrega o joelho muito mais do que subir, e o terreno irregular mostra o que o dia a dia esconde. Dor que aparece sempre na descida pode indicar desgaste da cartilagem, lesão no menisco ou início de artrose. Em muitos casos, dá para tratar e continuar viajando.

👉 Comente "JOELHO" e entenda como eu posso te ajudar."""),
 dict(slot="HQ14", id="HQ14_coluna_mala_viagem", tema="COLUNA", titulo="Fisgada ao levantar a mala",
  paleta=dict(fundo="#E6F0FA", quadro="#1565C0", tarja="#0D3C78", palavra="#FFD23F"),
  capa="FUI COLOCAR A MALA NO BAGAGEIRO DO AVIÃO E SENTI UMA FISGADA NA LOMBAR. PASSEI A VIAGEM TODA TORTO.",
  dialogo=[("O JEITO É FICAR DE CAMA ATÉ PASSAR, NÉ?", "REPOUSO ABSOLUTO COSTUMA ATRAPALHAR. NA MAIORIA DAS CRISES, MOVIMENTO LEVE E DENTRO DO LIMITE AJUDA MAIS."),
           ("MAS E SE FOR HÉRNIA?", "PODE SER SÓ UMA DISTENSÃO, PODE SER O DISCO. DOR QUE DESCE PRA PERNA OU NÃO MELHORA EM POUCOS DIAS PRECISA DE AVALIAÇÃO."),
           ("E COMO EU EVITO NA VOLTA?", "MALA COM RODAS, DOBRAR OS JOELHOS E PEDIR AJUDA COM O PESO. E, SE A DOR VOLTAR, A GENTE INVESTIGA E TRATA.")],
  cta="SUA LOMBAR JÁ TRAVOU NA VIAGEM?",
  legenda="""A lombar travou bem na hora de levantar a mala? ✈️

Viagem de férias junta horas sentado e peso levantado de mau jeito. Na maioria das crises, ficar de cama atrapalha mais do que ajuda. Mas dor que desce para a perna ou que não melhora em poucos dias merece avaliação.

👉 Comente "COLUNA" e entenda como eu posso te ajudar."""),
 dict(slot="HQ15", id="HQ15_joelho_diarista_ajoelhada", tema="JOELHO", titulo="Trabalho ajoelhada e o joelho incha",
  paleta=dict(fundo="#FFF3E0", quadro="#E65100", tarja="#8A2E00", palavra="#FFD23F"),
  capa="PASSO O DIA AJOELHADA LIMPANDO CHÃO. AGORA A FRENTE DO JOELHO INCHOU E DÓI SÓ DE ENCOSTAR.",
  dialogo=[("É SÓ UMA BATIDA, LOGO DESINCHA...", "AJOELHAR TODO DIA PODE INFLAMAR A BURSA, UMA BOLSINHA NA FRENTE DO JOELHO. NÃO É SÓ BATIDA."),
           ("E EU VOU PRECISAR FURAR?", "EM MUITOS CASOS, NÃO. REPOUSO DO APOIO, GELO E REMÉDIO CERTO JÁ AJUDAM. ÀS VEZES, ASPIRAÇÃO GUIADA."),
           ("MAS EU NÃO POSSO PARAR DE TRABALHAR!", "DÁ PRA ADAPTAR: JOELHEIRA ACOLCHOADA, PAUSAS E ALTERNAR POSIÇÕES. SE ESQUENTAR OU AVERMELHAR, VENHA LOGO.")],
  cta="SEU JOELHO INCHA DE TANTO AJOELHAR?",
  legenda="""Seu trabalho é de joelhos no chão e agora a frente do joelho incha? 🧽

Quem trabalha ajoelhado, como diaristas, pedreiros, jardineiros e azulejistas, pode inflamar a bursa, uma bolsinha que protege a frente do joelho. Em muitos casos o tratamento é simples, e ajustes no trabalho ajudam a não voltar. Inchaço quente e vermelho precisa de avaliação rápida.

👉 Comente "JOELHO" e entenda como eu posso te ajudar."""),
 dict(slot="HQ16", id="HQ16_coluna_surfe_lombar", tema="COLUNA", titulo="Surfista com dor na lombar",
  paleta=dict(fundo="#E0F4F8", quadro="#00838F", tarja="#004D57", palavra="#FFD23F"),
  capa="SURFO DESDE MOLEQUE. AGORA, DEPOIS DE CADA SESSÃO, A LOMBAR DÓI E FICA DURA ATÉ O DIA SEGUINTE.",
  dialogo=[("EU SOU NOVO E FORTE, DOUTOR!", "SER JOVEM NÃO PROTEGE. HORAS REMANDO COM A COLUNA ARQUEADA SOBRECARREGAM A LOMBAR."),
           ("SÓ DÓI QUANDO EU ARQUEIO AS COSTAS.", "DOR AO ARQUEAR PODE VIR DAS ARTICULAÇÕES DA COLUNA OU, EM JOVENS, DE UMA LESÃO POR ESTRESSE NA VÉRTEBRA."),
           ("VOU TER QUE LARGAR O MAR?", "NA MAIORIA DAS VEZES, NÃO. DIAGNÓSTICO, FORTALECIMENTO DO ABDÔMEN E AJUSTE NO TREINO VÊM PRIMEIRO.")],
  cta="SUA LOMBAR DÓI DEPOIS DO SURFE?",
  legenda="""A lombar dói depois de cada sessão de surfe? 🏄

Remar deitado na prancha deixa a coluna arqueada por horas. Dor que piora ao arquear as costas pode vir das articulações da coluna e, em jovens, de uma lesão por estresse na vértebra. Na maioria das vezes, dá para tratar sem largar o mar.

👉 Comente "COLUNA" e entenda como eu posso te ajudar."""),
 dict(slot="HQ17", id="HQ17_joelho_skate_tendinite", tema="JOELHO", titulo="Skatista com dor abaixo da patela",
  paleta=dict(fundo="#F3E8FD", quadro="#7B1FA2", tarja="#3E0A57", palavra="#FFD23F"),
  capa="ANDO DE SKATE TODO DIA. AGORA, CADA SALTO DÓI LOGO ABAIXO DA PATELA. NO COMEÇO EU IGNOREI...",
  dialogo=[("É SÓ ESQUENTAR QUE PASSA!", "DOR QUE MELHORA AQUECIDO E VOLTA DEPOIS DO TREINO PODE SER TENDINITE PATELAR, O JOELHO DE SALTADOR."),
           ("TENDINITE? COM 19 ANOS?", "É MUITO COMUM EM JOVENS QUE SALTAM MUITO. IGNORAR É O QUE FAZ ELA DURAR MESES."),
           ("E COMO TRATA?", "AJUSTE NA CARGA E EXERCÍCIOS PARA O TENDÃO. EM ALGUNS CASOS, ONDAS DE CHOQUE AJUDAM. CADA CASO É UM CASO.")],
  cta="SEU JOELHO DÓI A CADA SALTO?",
  legenda="""Dói logo abaixo da patela a cada salto? 🛹

Skate, vôlei, basquete e treinos com salto sobrecarregam o tendão patelar. Dor que melhora quando o corpo esquenta e volta depois do treino pode ser tendinite patelar, o "joelho de saltador". Ignorar costuma fazer a dor durar meses, e tratar cedo ajuda a continuar no esporte.

👉 Comente "JOELHO" e entenda como eu posso te ajudar."""),
 dict(slot="HQ18", id="HQ18_coluna_estenose_caminhar", tema="COLUNA", titulo="Preciso sentar para continuar andando",
  paleta=dict(fundo="#FCE9E2", quadro="#B23C2E", tarja="#5A1A12", palavra="#FFD23F"),
  capa="ANDO DOIS QUARTEIRÕES E AS PERNAS PESAM E FORMIGAM. PRECISO SENTAR NUM BANCO PRA CONSEGUIR CONTINUAR.",
  dialogo=[("DEVE SER MÁ CIRCULAÇÃO, NÉ?", "PODE SER. MAS SE MELHORA AO SENTAR OU AO SE INCLINAR PRA FRENTE, PODE VIR DA COLUNA."),
           ("DA COLUNA? MAS MINHAS COSTAS NEM DOEM!", "NO ESTREITAMENTO DO CANAL, OS NERVOS FICAM APERTADOS E O SINTOMA APARECE NAS PERNAS."),
           ("NA MINHA IDADE, ISSO TEM JEITO?", "TEM CAMINHO, SIM. FISIOTERAPIA, REMÉDIO CERTO, BLOQUEIOS E, EM CASOS SELECIONADOS, CIRURGIA MINIMAMENTE INVASIVA.")],
  cta="SUAS PERNAS PEDEM PRA SENTAR NA CAMINHADA?",
  legenda="""Você precisa parar e sentar para conseguir continuar andando? 🚶‍♀️

Pernas pesadas, formigando e cansadas depois de poucos quarteirões, que melhoram ao sentar ou ao se inclinar para a frente, podem indicar estreitamento do canal da coluna, mesmo sem dor nas costas. Existem tratamentos sem cirurgia e, em casos selecionados, técnicas minimamente invasivas.

👉 Comente "COLUNA" e entenda como eu posso te ajudar."""),
]
