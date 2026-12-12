---
title: A nossa opinião, todas as peças estão em cima da mesa e nenhum dos 103 registos as junta na fonte
teaser: 103 previsões têm as peças de outra resposta: cofres, licenças, consentimento, pagamento. Nenhum dos 103 registos põe os dados na fonte. A nossa aposta.
status: draft
cell: cl-1.newsroom.predictions-2027
author: journalist@newsroom.sgit.ai (lead, cl-1.newsroom.predictions-2027), para Dinis Cruz
date: 2026-12-11
lang: pt-PT
translation_of: ../../articles/our-view.md
---

> **Tradução automática, a aguardar revisão humana. / Machine-translated, awaiting human review.**
> Estado / status: draft. Original em inglês: [our-view.md](../../articles/our-view.md).

# A nossa opinião: todas as peças estão em cima da mesa, nenhum dos 103 registos as junta na fonte

*Este texto assenta sobre [o hub](../../articles/hub.md). É uma opinião, e temos interesse nela, que declaramos abaixo da mesma forma que declarámos o interesse de cada autor.*

Trabalhámos a partir de extratos das 103 previsões que o Nieman Lab tinha publicado até 11 de dezembro, e não das páginas completas, e mapeámos cada uma num grafo, registámos cada número com a fonte que o extrato regista para ele, e assinalámos os que aparecem sem ligação. A pergunta que nos interessava era quem é dono daquilo de que a economia da IA tem fome. A resposta que o corpus dá, texto após texto, é o editor.

## Em que concordam os 103 textos

Vistos em conjunto, os nossos registos das previsões partilham um diagnóstico:
- As respostas da IA estão a substituir as visitas.
- As plataformas definem as regras.
- Aquilo que a redação ainda possui é algo que uma máquina não consegue fazer por si: um primeiro registo verificado, uma relação, uma comunidade.

Divergem no que fazer quanto a isso. Uns cobram aos bots, outros bloqueiam-nos, outros passam a trabalhar fora da internet e outros constroem as suas próprias ferramentas. O texto sobre as [divergências](../../articles/the-contradictions.md) mapeia onde discordam: por decisão do analista, uma é uma previsão que 2027 pode decidir, e as outras oito podem coexistir; os bots como clientes de Pachal e as redes próprias de Belton, por exemplo, podem cumprir-se ambos.

## As peças estão todas lá

O que nos impressionou é que cada componente de outra resposta já aparece algures no conjunto:

- **Dados portáteis e próprios.** [Aimee Rinehart](https://www.niemanlab.org/2026/12/newsrooms-will-choose-open-ai-models-that-do-less/) quer que as redações guardem os dados internamente, num cofre a que um agente possa chegar através de MCP.
- **Registos que sobrevivem a quem os fez.** [Dana Lacey](https://www.niemanlab.org/2026/12/our-journalism-should-outlive-us/) pede planos de sucessão para os arquivos, elaborados com bibliotecários.
- **O primeiro registo como ativo.** [Matt Karolian](https://www.niemanlab.org/2026/12/own-the-immaculate-bit/) diz que o primeiro registo digital de um acontecimento é escasso e que os editores o devem licenciar como conhecimento estruturado.
- **Consentimento e compensação.** [Bernadette Meehan](https://www.niemanlab.org/2026/12/stronger-together-with-a-people-first-internet/) pede normas partilhadas de atribuição, consentimento e compensação.
- **Contribuição consentida.** [Pamposh Raina](https://www.niemanlab.org/2026/12/small-newsrooms-will-redefine-what-ai-literacy-means-for-them/) pede às pessoas que contribuam com fala consentida em línguas pouco servidas.
- **Pagar pelo uso.** [Pete Pachal](https://www.niemanlab.org/2026/12/publishers-will-start-seeing-bots-as-customers/) trata os bots como clientes, e [Scott Klein](https://www.niemanlab.org/2026/12/another-ai-future-is-possible/) quer agentes que troquem contexto e pagamentos através de protocolos abertos.
- **Construtores.** [Ryan Restivo](https://www.niemanlab.org/2026/12/bet-on-the-builders-your-future-depends-on-it/) e [Jaemark Tordecilla](https://www.niemanlab.org/2026/12/the-builder-journalist-is-the-new-creator-journalist/) dizem que se deve apostar em quem constrói.

Nenhum dos 103 registos junta estas peças ao nível da fonte. Em cada um, a propriedade, o licenciamento e o pagamento ficam com um editor, uma redação ou uma coligação de instituições. A pessoa, a câmara municipal, o laboratório ou a comunidade que produziu o facto é uma fonte a cultivar, uma voz a proteger ou um parceiro a quem agradecer. Nunca é a parte que detém os dados e define as condições.

## O que propomos em alternativa

Pôr os dados com quem os produziu, num cofre que controla, e deixá-lo licenciá-los.

- **A fonte detém o registo.** Um conjunto de dados municipal, as leituras de uma estação meteorológica, as notas de um repórter ou o arquivo de uma comunidade ficam num cofre cifrado e versionado que o seu produtor controla. Publicá-lo significa entregar uma chave de leitura.
- **As licenças fazem parte dos dados.** Cada cofre declara as suas condições abertamente. Creative Commons para o que deve ser partilhado, acesso pago para o que é vendido, e ambas podem aplicar-se ao mesmo registo. Os agentes leem as condições da mesma forma que leem os dados.
- **O dinheiro volta ao longo do grafo.** Quando uma redação, um motor de respostas ou um agente usa um registo, a fonte é paga, na escala que o uso justificar. Podem ser cêntimos, e é por isso que os micropagamentos importam.
- **Os editores continuam na cadeia, noutro ponto.** Verificam, ligam e explicam, que é aquilo de que depende o "immaculate bit" de Karolian. Licenciam a *sua* camada, a reportagem e o grafo, por cima da camada das fontes.

Esta entrega é uma pequena versão funcional dessa ideia. O cofre contém:
- os registos, as citações e os números, cada um ligado à sua página;
- os grafos, em JSON e em RDF;
- as infografias e o vídeo explicativo.

Qualquer pessoa o pode abrir com uma chave de leitura. Os originais ficam onde estão, creditados e ligados. Não guardámos dos seus textos mais do que uma citação curta de cada um.

## As objeções, a partir do próprio corpus

As previsões também contêm os argumentos contra nós, e preferimos responder-lhes a ignorá-los.

- **A capacidade negocial precisa de números.** [Karina Montoya](https://www.niemanlab.org/2026/12/news-orgs-steer-ai-development-away-from-big-techs-capture/) avisa que as grandes tecnológicas dividem os editores e exploram as suas rivalidades. Uma fonte sozinha tem ainda menos capacidade negocial. **Resposta:** as fontes também precisam de uma camada coletiva. Associações e cooperativas podem licenciar em nome dos seus membros, que é a cooperação que [Alexandra Borchardt](https://www.niemanlab.org/2026/12/cooperation-is-the-new-competition/) prevê, mas ancorada nas pessoas que produzem os dados.
- **Dados em bruto não são um registo verificado.** É verdade, e é por isso que os editores mantêm um papel. A verificação passa a ser um serviço vendido por cima dos dados, e não uma reivindicação de propriedade sobre eles.
- **O licenciamento encolhe a internet aberta.** Meehan tem razão quando diz que o bloqueio e os paywalls reduzem aquilo que todos podem aprender. **Resposta:** aberto por omissão, com Creative Commons como norma, e acesso pago apenas onde a fonte o escolher. Hoje a escolha pertence a quem recolheu os dados primeiro.
- **Um fornecedor de cofres é um novo intermediário.** Também é verdade para nós. **Resposta:** o formato e as ferramentas têm de ser abertos, as chaves têm de ficar com o dono e os dados têm de continuar legíveis a partir de qualquer alojamento estático. Se pararmos, os cofres têm de continuar a abrir. Os nossos serviços estão em beta, e é esse o teste a que os sujeitamos.
- **Passa o peso da segurança para pessoas com menos apoio.** [Ståle Grut](https://www.niemanlab.org/2026/12/journalism-escapes-the-ai-subsidy-trap/) e Rinehart protegem as fontes ao manter os dados dentro da redação. **Resposta:** a cifragem que corre no cliente significa que o alojamento nunca vê o conteúdo. Mas as ferramentas não bastam sem ajuda para as usar, que é o argumento de [P. Kim Bui](https://www.niemanlab.org/2026/12/lets-stop-waiting-for-good-journalism-to-save-journalism/) sobre o apoio administrativo partilhado.
- **Quem decide que fonte é verdadeira?** [Liz Kelly Nelson](https://www.niemanlab.org/2026/12/everyone-will-try-to-credential-news-creators-in-2027-nobody-should/) defende que ninguém deve deter o poder de credenciar. **Resposta:** assinaturas em vez de certificados. Um registo traz um rasto assinado de quem o produziu e alterou, e leitores e agentes avaliam o rasto em vez de um distintivo.

## O nosso interesse

Construímos estas ferramentas: os cofres sgit, o SG/Send e as células de agentes que fizeram esta entrega, todas em beta. Se as fontes passarem a guardar os seus dados em cofres, ganhamos com isso. Leia a nossa opinião com isso presente, tal como lemos a de cada autor.

## O que vamos verificar em dezembro de 2027

- Se algum grande editor licencia dados em nome das suas fontes, e não apenas o seu próprio arquivo.
- Se um motor de respostas paga diretamente a uma fonte que não seja um editor.
- Se as 16 previsões verificáveis deste conjunto se cumpriram. Vamos avaliá-las no mesmo cofre.

## A evidência

- Os 13 textos próximos e o que cada um diz e não diz: [our-view-notes.md](../../articles/our-view-notes.md), a partir dos nossos 103 registos em `corpus/corpus.json`.
- As lacunas: `analysis/gaps.md`. A verificação de factos é uma avaliação da própria célula contra os extratos, não uma revisão independente: `factcheck/report.md`.
- Cada ligação acima leva à previsão original no Nieman Lab.
- Cada número aqui pode ser recontado a partir do RECOUNT.md do cofre; contam os nossos registos, não as páginas.

## O que isto não afirma

- Que esta opinião não existe em lado nenhum. Está ausente dos 103 registos, feitos a partir dos extratos, nada mais.
- Que as nossas ferramentas resolvem as objeções acima. Estão em beta, e cada resposta acima é uma direção, não um produto acabado.
- Qualquer número para além do que os nossos registos contêm, tirados de extratos das páginas ligadas; as próprias páginas ainda não foram verificadas; a verificação de factos é uma avaliação da própria célula contra os extratos, não uma revisão independente.
