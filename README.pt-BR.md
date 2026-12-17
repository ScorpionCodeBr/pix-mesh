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
  Quem retransmite não lê valor, pagador nem recebedor, não altera e não aprova; mas vê onde e quando o pagamento entrou na malha (SPEC §19.7). Se o
  envelope nunca chegar à liquidação a tempo, nada é debitado — mas a
  ausência local de confirmação significa estado **desconhecido, não
  não liquidado** (SPEC §3.7): a liquidação pode ter ocorrido e o ACK
  se perdido, e a reconciliação pelo id do envelope, com liquidação
  no máximo uma vez, resolve.
- **Modo B — microvalor offline pré-financiado (isolamento total).** O
  pagamento só é aceito contra valor carregado com internet e gasto sob
  regra imposta pelo hardware — applet de cartão/SIM que decrementa
  atomicamente, ou chaves de uso único onde o celular as comprova
  (SPEC §20; o cofre comum do celular assina, não roda uma bolsa). Nunca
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

- **O cartão simples vence na maioria dos cenários** (SPEC §22): cartão
  de chip offline no crédito do emissor, dinheiro em espécie e pontos
  reforçados devem ser construídos primeiro. A mesh é a camada
  incremental para conectividade salpicada, precificada como seguro, e
  num ano normal provavelmente não se paga em valor de varejo resgatado.
- **LoRa é ponte estreita**, não rede de cidade: envelope de 276 bytes
  (orçamento de 288), SF11/SF12 inutilizáveis a 125 kHz sob o limite
  brasileiro de 400 ms por frequência, cerca de 1.900 idas e voltas por
  hora por área de gateway SF7 no piso — nunca uma capital
  (SPEC §5, §18.1, §19.6).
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

## Onde a v0.4 está, com honestidade (SPEC v0.4, dez. 2026)

A v0.3 dimensionou o problema, precificou (cerca de R$ 1,28 por
habitante/ano pelo sistema, **cerca de R$ 4,10 no total contando o float
pré-financiado**, hipótese central), nomeou quem paga e fez as contas de
interferência, energia e percolação — inclusive derrubando o próprio
conforto anterior de que 1% dos terminais POS bastaria. A v0.4 fecha os
itens que a v0.3 declarou abertos e se corrige de novo, com mais força:

- **A alternativa simples, quantificada (§22) — e ela vence na maior
  parte da tabela.** Cartão de chip offline no crédito do emissor (o
  padrão sueco/nórdico: cartão e senha, limites por transação e
  acumulado, 7 dias de armazenamento no terminal), custeado nos mesmos
  denominadores, sai por cerca de R$ 0,90 por habitante/ano no cenário
  central contra cerca de R$ 4,10 da mesh completa com float, carrega
  mais valor acumulado sem pré-carga, não depende de taxa de participação
  e vence em isolamento total, queda do núcleo, interferência e meio
  rural. Dinheiro em espécie vence na falta de energia. A mesh vence uma
  topologia de forma clara — comerciante sem rede, conectividade
  salpicada por perto, núcleo de pé — e, condicionalmente, quem só tem
  celular. A mesh incremental (cerca de R$ 98 milhões/ano no central)
  provavelmente não se paga num ano normal só com o varejo resgatado; é
  seguro que um país compra se espera ataque sistemático. **Ordem
  recomendada: cartões, espécie e pontos reforçados primeiro; cartão
  pré-pago de inclusão depois; mesh por último, só onde a medição fechar.**
- **Protocolo campo a campo (§19):** envelope do Modo A com 276 bytes,
  confirmação com 149, reivindicações do Modo B com 139/241, certificados,
  fatura, fragmentação com repetição seletiva e verificação do comerciante
  passo a passo. Correções que só apareceram ao escrever: quem retransmite
  não consegue verificar offline a assinatura da instituição do pagador,
  então quem assina por fora é o terminal que aceitou; a malha vê onde e
  quando o pagamento entrou, então "cego" ganhou qualificação; SF11/SF12 a
  125 kHz não são utilizáveis sob o limite brasileiro de 400 ms, e as
  capacidades do LoRa agora incluem fragmentação e confirmações.
- **Elemento seguro por plataforma (§20):** o cofre comum do celular
  guarda chave de assinatura, não roda bolsa. Modo B cheio exige applet de
  cartão/SIM/embutido; celular ganha fichas de uso único onde o hardware as
  comprova, ou não ganha bolsa. A cobertura real brasileira **não é
  pública** e nenhum percentual é afirmado — o censo que mediria está
  especificado, e essa fatia continua aberta.
- **Rural, acessibilidade, falso comerciante, fraude organizada e falso
  ponto de saída (§21):** abaixo da densidade de cidade pequena não existe
  mesh de celulares em nenhuma taxa de participação; o caminho cartão e
  senha precisa ser completo sem celular; fraude é limitada e atribuível,
  nunca zero.
- **Governança dos gateways (§23) e fontes auditáveis (§24),** inclusive a
  lista do que foi retirado na v0.4 — percentual de NFC sem fonte, limites
  de saldo citados como limites offline, ciclo de 1% importado de outra
  região, e mais.

Nada aqui foi medido em campo, o censo de plataformas não rodou, e este
repositório não afirma o contrário (§26). Desenho completo:
[SPEC.md](SPEC.md) (em inglês).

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
