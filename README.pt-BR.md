# Pix Mesh — rede mesh híbrida de contingência para pagamentos

*English: [README.md](README.md)*

**O que acontece com um país que paga pelo celular quando a rede cai?**
Este projeto estuda um modo degradado planejado para pagamentos
instantâneos: envelopes de pagamento assinados, carregados de salto em
salto por uma malha de terminais POS, smartphones voluntários e gateways
LoRa até alcançarem conectividade — e, em isolamento total, microvalores
offline pré-financiados, com risco limitado e liquidação diferida.

> **Estado honesto:** isto é um estudo aberto de conceito — um desenho
> postulado, não uma implementação. Sem código, sem dinheiro real, sem
> hardware, sem vínculo ou endosso do Banco Central
> do Brasil (BCB) ou de qualquer órgão público. "Pix" é o sistema de
> pagamentos instantâneos criado e operado pelo BCB; o nome é usado aqui
> apenas de forma descritiva, para identificar o sistema cuja
> continuidade se estuda. Nenhum logotipo oficial é usado.

## Por quê

O Pix virou infraestrutura essencial do Brasil. Números publicados pelo
BCB em novembro de 2026: **154 milhões de usuários pessoas físicas
(cerca de 89% da população adulta)**, 14 milhões de empresas ativas, mais
de 1 bilhão de chaves cadastradas e, em 2025, **quase 80 bilhões de
transações movimentando mais de R$ 35 trilhões**. No segundo semestre de
2025, o Pix respondeu por **54,7% de todas as transações de pagamento**
do país, enquanto o dinheiro em espécie recuou para cerca de **12% do
valor das compras presenciais** — a menor participação da América
Latina. A mediana do Pix de pessoa para empresa em 2025 foi de **R$ 25**.

Esse sucesso concentra risco. Indisponibilidades parciais foram
confirmadas pelo BCB em novembro e dezembro de 2026, ataques a empresas
e instituições ligadas ao ecossistema Pix foram noticiados em 2025–2026.
Enquanto
isso, o substituto offline não está em produção: o Pix offline por
aproximação anunciado pelo BCB (novembro de 2026) não tem data, norma
nem limites públicos, e só dispensa a conexão de quem paga; o piloto de
varejo do Drex foi desligado em novembro de 2025 e redirecionado para
infraestrutura institucional.

Fontes: BCB, "Pix celebra 6 anos…" (16/11/2026) e Relatório de Gestão
do Pix / Estatísticas de Pagamentos de Varejo (2025–2026),
https://www.bcb.gov.br; Global Payments Report 2026 (participação do
dinheiro em espécie); relatórios setoriais de ameaças financeiras
2025–2026 (ataques com IA, DDoS, ransomware); notícias públicas sobre
as indisponibilidades parciais de 2026. Uma nota técnica desenvolvendo
esta proposta foi enviada ao BCB e à ABIN em dezembro de 2026; este
repositório é a declaração pública do conceito — sem código.

## Os três modos

- **Modo A — transporte mesh.** Risco de contraparte zero só se a
  mercadoria for liberada na confirmação da liquidação; liberar na
  aceitação é risco precificado do comerciante, rotulado no terminal
  (SPEC §11). A ordem de
  pagamento, assinada pelo dispositivo do pagador e criptografada de
  ponta a ponta, salta POS→POS, POS→smartphone, smartphone→smartphone
  ou via LoRa até um gateway com conectividade, e liquida normalmente.
  Quem retransmite é cego: não lê, não altera, não aprova. Se o
  envelope nunca chegar à liquidação a tempo, nada é debitado — mas a
  ausência local de confirmação significa estado **desconhecido, não
  não liquidado** (SPEC §3.7): a liquidação pode ter ocorrido e o ACK
  se perdido, e a reconciliação pelo id do envelope, com liquidação
  no máximo uma vez, resolve.
- **Modo B — microvalor offline pré-financiado (isolamento total).** O
  pagamento só é aceito contra valor carregado com internet em elemento
  seguro e decrementado atomicamente — dinheiro vivo digital, nunca
  promessa contra saldo de conta. Valores de estudo (SPEC §10, §15.4):
  R$ 50 por transação, bolsa com teto de R$ 200 e meta padrão de recarga
  automática de R$ 100, limite offline cumulativo que só zera online,
  limites de comerciante por categoria, liquidação diferida e registro
  de auditoria encadeado por hash.
- **Modo C — prioridade para essenciais.** Em desastre ou ataque
  prolongado, só categorias essenciais e mensagens curtas de
  coordenação circulam, com tetos menores e fila de prioridade rígida.

Desenho completo, formato do envelope, regras de retransmissão, conta
de capacidade do LoRa e modelo de ameaças: [SPEC.md](SPEC.md) (em
inglês).

## Limites honestos

- **LoRa é ponte estreita**, não rede de cidade: o orçamento honesto do
  envelope é 288 bytes (SPEC §10), em longo alcance são segundos de ar
  por envelope, e mesmo áreas agregadas de gateways drenam um
  subconjunto priorizado — nunca uma capital, em nenhuma fração de
  essenciais (SPEC §18.1).
- **Se o núcleo de liquidação cair, a mesh não liquida.** Ela enfileira
  com integridade enquanto o Modo B sustenta microvalores.
- **Só conceito:** nenhuma propagação de rádio, terminal comercial ou
  comportamento de sistema operacional móvel é medido aqui. Gasto duplo
  entre lojistas por aparelho clonado seria limitado pelos tetos e
  detectado na liquidação, não eliminado offline.
- **A parte difícil é regulação:** alocação de risco, comunicação ao
  consumidor, certificação de terminais e regras de espectro são
  decisões de política pública do regulador, não deste conceito.

## Adaptável a qualquer país

Nada neste conceito é específico do Brasil, exceto os números. Qualquer
país cujos pagamentos dependam de um único sistema instantâneo e de
conectividade pode adaptar o desenho à sua realidade: seu próprio
núcleo de liquidação, moeda, tetos, faixas de rádio e regras de
espectro, parque de terminais, idiomas e regulador. Os três modos —
transporte mesh até a liquidação normal, microvalor offline
pré-financiado e prioridade para essenciais — são um padrão, não um
produto. Pegue o conceito, renomeie, ajuste os limites à sua transação
mediana e encaixe nas suas instituições. Essa adaptação é bem-vinda e
não precisa de permissão.

Isso não é um padrão hipotético. A dependência de um único trilho
instantâneo já é a norma em outros lugares: o UPI da Índia processou
cerca de 241,6 bilhões de pagamentos no ano fiscal 2025-26, o PromptPay
da Tailândia e o Faster Payments do Reino Unido carregam o volume de
varejo nacional, e as transferências instantâneas chegaram a cerca de
25% das transferências de crédito de varejo da área do euro no fim de
2025. As reservas offline também estão sendo construídas país a país,
cada uma ajustada à realidade local: a Suécia habilitou, desde julho de
2026, pagamento offline com cartão de chip para bens essenciais durante
interrupções de até sete dias e legislou a aceitação de dinheiro vivo
em caixas com atendente de mercados e farmácias; o Sand Dollar das
Bahamas permite gastar um valor pré-definido enquanto a conectividade
da ilha está fora, reconciliando depois; Gana pilotou pagamentos
offline de valor armazenado em cartões e terminais; e o euro digital
planejado inclui modalidade offline, semelhante ao dinheiro vivo. A
lição comum é que resiliência se desenha localmente, em torno do
trilho, da moeda, da geografia e das instituições de cada país — que é
exatamente a adaptação que este conceito convida a fazer.

A questão central é **resiliência em guerra híbrida**. A necessidade é
maior onde a guerra é iminente ou já está em curso e as comunicações
sob os pagamentos podem ser atacadas sistematicamente, não apenas
falhar — ciberataque, sabotagem, corte de cabos, interferência em
navegação e ataques à energia, abaixo da guerra aberta ou junto dela,
para fazer a vida diária parar de funcionar. A Ucrânia é a prova: ataques de negação de serviço a
bancos precederam e acompanharam a invasão de 2022, campanhas de
mísseis atingiram depois o sistema elétrico sobre o qual a rede de
pagamentos roda, e a continuidade teve de ser engenheirada sob fogo —
sistemas de reserva em nuvem, sistema eletrônico de pagamentos 24/7 e
uma rede nacional de agências adaptadas com energia alternativa,
enlaces por satélite, dinheiro vivo seguro e capacidade de transação
offline, para as pessoas continuarem pagando durante os apagões. O
debate de resiliência financeira de Taiwan faz o mesmo ponto antes do
fato: uma moeda digital com pagamento duplamente offline é discutida
justamente para os pagamentos sobreviverem a ciberataque e guerra
financeira. No norte da Europa, danos repetidos a cabos submarinos de
energia e telecomunicações no Báltico desde 2023-2024, interferência
em navegação por satélite e casos de sabotagem levaram Finlândia,
Suécia e vizinhos a tratar a continuidade de pagamentos como
preparação civil, não conveniência bancária. Para esses países, a
adaptação não é polimento opcional: transporte mesh que não depende de
um único enlace, valor offline pré-financiado com perda limitada e
prioridade para essenciais são um modo degradado planejado em tempo de
paz, porque em guerra não há tempo de inventá-lo.

Fontes desta seção: números do Governo da Índia/NPCI para o UPI no ano
fiscal 2025-26; estatísticas do Faster Payments (Pay.UK) de 2025;
relatórios do Banco Central Europeu sobre pagamentos instantâneos no
segundo semestre de 2025; material do Sveriges Riksbank sobre
pagamentos e contingência offline com cartão, 2025-2026; material do
Banco Central das Bahamas sobre o Sand Dollar; relatórios do piloto
eCedi do Banco de Gana; material de preparação do euro digital do
Banco Central Europeu; relatórios do Banco Nacional da Ucrânia sobre
continuidade em guerra e Power Banking, 2022-2025; debate taiwanês de
resiliência financeira e CBDC duplamente offline, 2022-2026; relatórios
finlandeses e bálticos sobre ameaças híbridas e cabos submarinos,
2023-2026.

## Onde a v0.3 está, com honestidade (SPEC v0.3, dez/2026)

A especificação traz dimensionamento quantitativo (pico essencial de
~260/hora num bairro de 10 mil habitantes, ~129.000/hora numa capital
de 5 milhões), criptografia especificada com orçamento real de bytes
(288 bytes universal; 256 não fecha para todo perfil de hardware),
camadas de elemento seguro, protocolo de liquidação diferida com
invariantes e modelo de perda de fundo garantidor, decisões de
governança/ativação e comparação com o estado da arte mundial (cartões
offline suecos, euro digital offline, e-CNY duplamente offline, UPI
Lite X, Sand Dollar, Power Banking ucraniano). O diferencial —
transportar a ordem de pagamento por relés cegos até a liquidação viva
— é real na arquitetura e não provado na operação; ele paga só quando o
comerciante está offline, algum nó próximo está online e o núcleo está
de pé.

A v0.3 responde às duas objeções que a v0.2 deixou sem resposta até o
padrão que um conceito pode alcançar, com resíduos declarados (SPEC
§19, itens abertos conhecidos), e se corrige. **Quem paga, nomeado** (SPEC §15): o operador, da senhoriagem;
os participantes, por uma contribuição de resiliência proporcional ao
volume; um fundo garantidor pré-financiado e ajustado ao risco; o
Estado, pelos gateways e cartões de inclusão; nenhuma tarifa ao cidadão
e nenhuma sobretaxa ao comerciante — alternativas rejeitadas estão
registradas. Hipótese central: ~R$ 1,28 por habitante/ano pelo sistema
e **~R$ 4,10 no total quando o float entra na conta**, porque bolsas
pré-financiadas são dinheiro do cidadão parado, e isso domina; daí a
meta padrão de recarga automática de R$ 100 sob teto de R$ 200, com
consentimento, nunca crédito, valor ocioso devolvido. São hipóteses
rotuladas com âncoras públicas, não um orçamento. **Jammer** (§16):
orçamentos de enlace, geometria, último metro óptico/NFC, diversidade
de faixas e transporte físico — e nenhuma resposta de rádio sob
jamming militar denso, declarado; a aceitação offline sobrevive, a
vivacidade da malha não. **Energia e sistema operacional móvel** (§17):
escutar é o custo, ~2–8% de bateria por dia de crise com filtragem e
ciclo de trabalho, e a política de segundo plano, não a energia, é a
restrição que amarra. **Sensibilidade** (§18): a fração de essenciais
não é decisiva; participação × alcance é. Um conforto anterior — "1%
dos terminais POS basta" — é refutado pela percolação (grau médio ~0,4
contra ~4,5 necessários): o equilíbrio é cerca de 3–7% dos celulares
retransmitindo de fato a ~100 m, ou ~10–20% dos terminais, antes do
desconto por agrupamento. Um exercício de bairro pré-registrado, que
substituiria essas hipóteses por medições, está especificado. Nada aqui
foi medido em campo, e este repositório não afirma o contrário. Desenho
completo: [SPEC.md](SPEC.md) §9–18 (em inglês).

## Projetos irmãos

ResilientMesh (transporte mesh de emergência), Farol (posicionamento
terrestre resiliente e tempo confiável sem GNSS), CronoHash (registros
auditáveis assinados e ancorados por hash). O Pix Mesh é separado e
específico de pagamentos: o ResilientMesh transporta, o Farol ancora o
tempo, o CronoHash prova o que foi aceito no isolamento.

## Contribua

Ideias, críticas e números melhores são bem-vindos — especialmente de
quem opera infraestrutura de pagamentos, redes de rádio ou elementos
seguros. Abra uma issue com o cenário que você acha que quebra o
desenho; revisão adversarial é o objetivo. Por ScorpionCodeBr. Licença
MIT.
