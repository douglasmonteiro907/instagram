# Padrão de edição viral do Douglas (@eusoudouglasmonteiro)

Combinado com o Douglas em 22/12/2026. Público: **médicos**. Edição de ritmo viral, mas com acabamento sofisticado: nada infantil, nada de cor chapada, nada de efeito sonoro cartunesco.

## Pastas do Drive

| Pasta | ID | Uso |
|---|---|---|
| Conteúdos sem edição | `1_DgaQcQCRISmgklunW8LLoDz6FH8jzrP` | brutos novos. Checada de hora em hora. Link aberto (leitura) para baixar arquivos grandes. |
| Takes | `11g5aS4mupAlFK1w3edQgXUuP15yCpoWg` | b-roll para intercalar. Catálogo em `takes/catalogo.tsv`. Link aberto. |
| Prova Social | `1PAGrryTr4jjHkGnTOdP14z_a0ARlmZZR` | prints de resultado. **Privada**: baixar só pela conexão do Drive (arquivos pequenos). Catálogo em `provas/catalogo.tsv`. |

Arquivos novos nas pastas de Takes e Prova Social: olhar a imagem/frames, descrever e acrescentar no catálogo antes de usar.

## Regras de edição (obrigatórias)

1. **Formato**: 1080x1920, 30 fps, até ~60 s. Sem silêncios: cortar pausas acima de 0,3 s, erros, repetições e frases recomeçadas (fica a melhor versão).
2. **Ritmo**: um corte a cada **1,5 a 2 s**. Num vídeo de uma câmera só, cada corte muda o enquadramento (aberto, médio, fechado) e alterna zoom in lento e zoom out lento dentro do plano. Punch-in rápido (zoom de ~16% em 0,28 s) nas palavras de impacto (`enfase`).
3. **Transições**: nas emendas entre trechos, zoom-blur curto com brilho dourado sutil. Nos demais cortes, corte seco.
4. **Gancho falado**: os primeiros 3 a 5 s são a frase mais forte do vídeo, **mesmo que esteja no meio ou no fim da gravação** (fora da ordem cronológica). Depois volta para o começo natural da fala. Não repetir o trecho do gancho mais adiante.
5. **Gancho escrito + título fixo**: título no topo, **fixo nos primeiros 4 s**, em Playfair Display Bold, branco com a palavra-chave em dourado, rótulo pequeno em cima (ex.: "MARKETING MÉDICO"). Ele complementa o gancho falado, não repete a fala.
6. **Legenda**: todo vídeo legendado. Blocos de 1 a 3 palavras, Montserrat ExtraBold em caixa alta, branco com palavra-chave em dourado, entrada com pop suave, sempre abaixo do rosto (~71% da altura). Corrigir os erros da transcrição (nomes, termos médicos, números).
7. **Cor e imagem**: tratamento em todo vídeo: contraste leve, sombras um pouco frias, altas luzes quentes, curva em S suave, nitidez leve, vinheta e grão fino. Voz limpa (filtro de ruído, compressor), -14 LUFS.
8. **Takes (b-roll)**: usar quando a fala descreve uma cena que o take mostra (paciente sendo atendido, consultório, equipe gravando, telas de resultado). Take por 2 a 4 s, tela cheia, com zoom lento. Nunca colocar take só para preencher.
9. **Prova social**: só quando a fala cita um resultado. O número do print tem que bater com o que ele fala (ou ser coerente: "mais de 300 mil" com print de 320.000). Aparece como cartão com cantos arredondados e borda dourada fina sobre o fundo desfocado, por 2 a 4 s.
   - **Nome sempre rabiscado** (rabisco laranja opaco, deixando só "Dr."/"Dra.").
   - **Foto sempre coberta por emoji** (😎 🤓 😍 😁).
   - Também esconder nomes de terceiros (secretárias, gestores), telefones, cidades, nome de grupo e links. Recortar títulos/legendas que já vieram embutidos no print.
   - Ferramenta: `ferramentas/censurar.py`. Conferir o resultado olhando a imagem ampliada antes de usar.
10. **Imagem de contexto** (print de notícia, imagem forte): só quando reforça o assunto e com fonte real. Nunca inventar notícia ou manchete.
11. **Contexto sempre**: antes de colocar qualquer take, prova ou imagem, olhar o arquivo e confirmar que conversa com a frase daquele momento.
12. **CFM**: sem promessa de resultado para paciente, sem antes/depois sensacionalista.

## Fluxo de cada vídeo

1. Baixar o bruto: `ferramentas/baixar.sh <id> bruto.mp4`.
2. Transcrever: `python3 ferramentas/transcrever.py bruto.mp4 palavras.json`.
3. Ler a transcrição inteira e decidir: tema, gancho falado (trecho mais forte), título de 4 s, onde entram takes e provas, palavras de ênfase.
4. Montar `mapa.json` (ver `exemplo-mapa.json`), usando `ferramentas/planejar.py` para os segmentos sem silêncio e as legendas automáticas, e depois corrigir o texto das legendas à mão.
5. Prévia rápida: `python3 ferramentas/renderizar.py mapa.json previa.mp4 --previa`. Conferir uma folha de quadros (título, legenda fora do rosto, provas sem nome/foto visível, takes com contexto, final sem corte).
6. Render final: `python3 ferramentas/renderizar.py mapa.json reel.mp4`.
7. Escrever a legenda do post (`legenda.txt`) no padrão de copy da conta. CTA final pede MARCAR ou ENVIAR para um colega médico ("Marca aquele médico que…", "Manda para o colega que…"), nunca "comenta PALAVRA" (Douglas quer comentários, compartilhamentos e seguidores; "comenta SCRIPT" não gerou comentários, "marca ele" gerou 113 interações e 18 compartilhamentos).
8. Duração: usar a fala com contexto completo (tipicamente 30–45 s), sem cortar a ponto de a ideia ficar sem sentido. O vídeo precisa fechar a ideia: terminar numa frase conclusiva (pode repetir o gancho como fechamento, com legenda via "out").
8. Salvar em `videos/<slug>/` (reel.mp4, legenda.txt, mapa.json), registrar em `estado.json` e `fila.tsv` (status `pronto`, hora da entrega) e mandar o MP4 na conversa do Douglas.

## Público e tom (Douglas, 22/12)
- Atrair MÉDICOS, não gestores de tráfego. Nada técnico de tráfego (CPM, gerenciador, criativo, retenção de anúncio). Falar da realidade do médico: consulta, paciente, agenda, secretária, faturamento, clínica.

## Publicação
- Dias sem post (pedido do Douglas em 22/12): 24/12, 25/12, 31/12 e 01/01. O publicar_viral.py pula esses dias e o vídeo da vez sai no próximo dia liberado.

- **Um vídeo por dia, às 19h50 (Brasília)**, no feed como Reel normal (não é Reel de teste). Horário escolhido pelos seguidores online da conta (pico entre 19h e 21h) e pelo melhor bloco de alcance (19h–24h).
- O vídeo vai para o Douglas **pelo menos 3 horas antes**. Se ele vetar, marcar `vetado` em `fila.tsv`. Sem veto, publica no horário: `python3 ferramentas/publicar_viral.py`.

## Brutos antigos (backlog)

Os brutos que já estavam na pasta em 22/12 estão em `estado.json` como `pendente`: editar um por checagem, do mais antigo para o mais novo, depois de qualquer vídeo novo. Muitos são roteiros de anúncio: no orgânico, tirar o "clica no link"/"preenche as informações" e terminar com o CTA de marcar/enviar para um colega, sem prometer aula que não existe no post. Se o bruto for duplicado (mesmo conteúdo de outro já editado), marcar `duplicado` e pular.

## Aprovações de 22/12 (tarde)
- Aprovado: contagem-regressiva-da-vida (vídeo pessoal, pai e filho, reflexão).
- Reprovados: dinheiro-quem-nao-agendou, dobrar-faturamento-sem-trabalhar, paciente-nao-fecha-tratamento (roteiros "Prazer, meu nome é Douglas..." com processo de venda/WhatsApp/oferta e CTA "me segue").

## Padrão v2 (Douglas, 22/12 tarde): "edições fraquinhas, não prendem atenção"
Feedback: título com pouca visibilidade, vídeo pouco dinâmico, gancho falado e visual ruins.
- Renderizar com ferramentas/renderizar2.py (sons em sons/, ver sons/LEIA.md).
- Gancho falado: a frase mais forte/contrária do bruto, direta, sem "Prazer, meu nome é" e sem apresentação.
- Gancho visual: abre com zoom-blur + flash + impacto; título em caixas sólidas (Anton, caixa alta, grande), linha a linha.
- Cortes a cada 1,1–1,7 s alternando aberto/fechado, whip/zoom-blur com som, punch-in com tremida nas ênfases.
- Legenda palavra a palavra (Montserrat Black, contorno preto, palavra falada em dourado), abaixo da boca.
- Cartões de texto em tela cheia nos números/frases-chave ("cards" no mapa).
- Trilha baixa com sidechain + efeitos sonoros discretos.
- ESPERAR aprovação do Douglas do primeiro vídeo v2 antes de editar outros.

## Estilo B "Clínica clean" (Douglas escolheu em 23/12) — PADRÃO ATUAL
O v2 foi reprovado ("muito bruto, sem branding, falta sofisticação"). Entre 3 direções, ele escolheu a B.
- Renderizar com ferramentas/renderizar3.py (mesma identidade dos carrosséis).
- Caixas brancas arredondadas, texto preto em Plus Jakarta Sans (regular + extrabold nas palavras-chave), verde escuro (31,92,78) de destaque.
- Título: caixa branca grande no topo (84 px) com rótulo verde "PARA MÉDICOS"; palavras fortes em negrito.
- Legenda: caixa branca com frase curta; palavra falada em verde; palavras-chave em negrito ("negrito" no mapa).
- Cartões: caixa branca com número grande em verde e texto abaixo. Provas em moldura branca.
- Cor natural, cortes 1,3–1,9 s com zoom suave, push-in leve nas ênfases, zoom leve nas emendas. Sem flash, sem tremida.
- Trilha baixa (0,08) e só whoosh discreto no título, cartões e provas.
- APROVADO por Douglas em 27/12 ("Aprovado"). Todos os próximos vídeos saem neste estilo B.

## Ordem da fila (pedido do Douglas, 29/12)
Não publicar na ordem de edição. Vídeos com o mesmo cenário e a mesma roupa não podem sair em dias seguidos.
Ao adicionar um vídeo novo em fila.tsv, coloque-o numa posição em que o vizinho de cima e o de baixo tenham cenário/roupa diferentes (compare um quadro de cada reel).

## Motions (pedido do Douglas, 29/12)
Edição nova: mais da imagem do Douglas, com 2 ou 3 momentos de motion que desenham o que ele está dizendo (ferramentas/motions.py, chave "motions" no mapa). O painel claro entra com uma transição circular, o diagrama se desenha no ritmo da fala ("src" de cada item = quando ele fala aquilo), e o Douglas continua falando num círculo embaixo. Use cards só quando um motion não couber. Motions somados devem ocupar no máximo ~35% do vídeo.

## Imagens e vídeos de apoio (pedido do Douglas, 29/12)
Intercalar b-roll do Pexels (gratuito) no que ele está falando: chave "broll" no mapa ({"arquivo","src":[a,b],"inicio","cy"}), tela cheia, legenda continua. Buscar por título no índice do HF (jovianzm/Pexels-400k, arquivo pexels-320k.parquetr) e baixar com ferramentas/pexels_baixar.py <id>. Os arquivos px_<id>.mp4 não vão para o git. Evitar clipes com texto em outro idioma ou marcas.

## Gaguejadas (pedido do Douglas, 29/12)
Antes de renderizar, rode gagueira.verbatim(bruto, segmentos) e gagueira.cortar(): o whisper só mostra a gaguejada quando o trecho é transcrito sozinho. Confira o vídeo final transcrevendo de novo; se ainda aparecer repetição ("em tanto, em tanto"), transcreva só aquele pedaço e corte na mão.
