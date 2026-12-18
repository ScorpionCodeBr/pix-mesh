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
> hardware, sem vínculo ou endosso do Banco Central do Brasil (BCB) ou
> de qualquer órgão público. "Pix" é o sistema de pagamentos
> instantâneos criado e operado pelo BCB; o nome é usado aqui apenas de
> forma descritiva, para identificar o sistema cuja continuidade se
> estuda. Nenhum logotipo oficial é usado. Nada aqui declara estado da arte.

## Por quê

O Pix virou infraestrutura essencial do Brasil. Em **outubro de 2026**
eram **154 milhões de usuários pessoas físicas (cerca de 89% da
população adulta)**, 14 milhões de empresas ativas e mais de 1 bilhão de
chaves cadastradas (nota do BCB de 16/11/2026, via reprodução secundária:
https://www.ipe.jor.br/noticia/18613/economia/pix-celebra-6-anos-como-motor-de-inclusao-e-eficiencia-financeira-em-todo-o-brasil.html).
Em 2025 foram quase 80 bilhões de transações, movimentando mais de
R$ 35 trilhões, e a mediana do Pix de pessoa para empresa foi de
**R$ 25** (média de cerca de R$ 115; 76% até R$ 60) — relatório de gestão
do Pix do BCB:
https://www.bcb.gov.br/content/estabilidadefinanceira/pix/relatorio_de_gestao_pix/relatorio_gestao_pix_2026.pdf .
No segundo semestre de 2025, o Pix foi **54,7% das transações de
pagamento de varejo acompanhadas pelo BCB** (o dinheiro em espécie não
está nesse denominador; fonte secundária:
https://www.celcoin.com.br/news/pix-segue-como-principal-instrumento-de-pagamento/),
enquanto uma estimativa comercial modelada coloca o dinheiro em espécie
em cerca de **12% do valor das compras presenciais em 2025, a menor
participação entre os mercados latino-americanos cobertos**
(https://www.bnamericas.com/en/features/latin-americas-digital-payments-ecosystem-us335bn-in-opportunity-by-2030).

Esse sucesso concentra risco, e o substituto offline não está em
produção: o Pix por aproximação sem internet anunciado pelo BCB
(novembro de 2026) não tem data, regra nem limites públicos; as
reportagens descrevem uma direção de pagador offline, não um desenho
publicado. A plataforma do Drex baseada em blockchain foi descontinuada
em novembro de 2025 e o trabalho foi redirecionado para infraestrutura
institucional e de garantia de crédito (reportagem secundária:
https://destaquedigital.com/pix-e-drex/). Versões anteriores citavam
episódios de indisponibilidade parcial e ataques sem URLs datadas; a
v0.7 não repete afirmações que não consegue fundamentar.

Uma nota técnica desenvolvendo esta proposta foi enviada ao BCB e à
Agência Brasileira de Inteligência (ABIN) em dezembro de 2026, como
declaração do autor. Nenhuma resposta é insinuada, aguardada ou
necessária para este conceito (SPEC §26). Este repositório é a
declaração pública do conceito.

## Os três modos

- **Modo A — transporte em malha.** Risco de contraparte zero apenas se
  a mercadoria for liberada na confirmação da liquidação; liberar na
  aceitação é risco precificado do comerciante, rotulado no terminal
  (SPEC §11). O pagador assina a instrução, o terminal que aceita a
  verifica em claro no caixa, sela para a instituição do pagador e
  assina por fora — um **envelope de 334 bytes**. Ele salta POS→POS,
  POS→smartphone, smartphone→smartphone ou via LoRa até um gateway com
  conectividade, roteado por gradiente assinado e orçamento de cópias,
  nunca por inundação (§19.11), e então liquida normalmente. Relés não
  leem valor, pagador nem recebedor, não alteram e não aprovam; veem um
  identificador estável de terminal e onde e quando o pagamento entrou
  na malha (§19.7). Sem confirmação local, o estado é **desconhecido,
  não "não liquidado"** (§3.7); a idempotência da liquidação é por
  credencial e contador, de modo que desconhecido nunca vira débito
  em dobro.
- **Modo B — microvalor offline pré-financiado (isolamento total).** O
  pagamento só é aceito contra valor carregado enquanto havia internet e
  gasto sob regra imposta por hardware — um applet em cartão/SIM que
  decrementa atomicamente (claim de 139 bytes) ou chaves de hardware de
  uso único onde o celular as comprova (241 bytes; SPEC §20 — o cofre de
  chaves comum do celular assina, não roda uma bolsa). Nunca uma promessa
  contra saldo em conta. Valores de estudo (§10, §15.4): R$ 50 por
  transação, bolsa limitada a R$ 200 com alvo padrão de recarga
  automática de R$ 100, limite offline acumulado que só zera online,
  liquidação diferida com ordem de perda escrita (§11), registro de
  auditoria encadeado por hash.
- **Modo C — essenciais, especificado (§27).** Em desastre ou ataque
  prolongado, racionam-se transporte e garantia para pontos de venda
  essenciais certificados — um único bit de elegibilidade, sem código de
  categoria, sem registro do que foi comprado — mais mensagens curtas e
  codificadas de coordenação e diretivas assinadas. Não são limites
  menores por transação: bytes não dependem do valor, e cortar a cesta
  pela metade não corta pela metade uma bolsa clonada.

Desenho completo: [SPEC.md](SPEC.md).

## Limites honestos

- **Os cartões simples vencem a maioria dos cenários** (SPEC §22), e são
  dois. A autorização diferida dinamarquesa — o terminal guarda, o
  emissor decide depois, todos os cartões já emitidos e carteiras móveis
  baseadas em cartão funcionam, sem teto acumulado no chip — deve ser
  ligada primeiro onde os terminais permitirem, com dinheiro em espécie
  e pontos reforçados; os limites locais do chip (Suécia, Estônia)
  convergem pela reemissão natural. A malha é a camada incremental para
  conectividade salpicada, precificada como seguro, e num ano normal
  provavelmente não se paga em valor de varejo resgatado.
- **LoRa é uma ponte estreita**, não uma rede de cidade: envelope de 334
  bytes e confirmação de 145 bytes, SF11/SF12 inutilizáveis a 125 kHz sob
  o limite brasileiro de 400 ms por salto, SF10 fora do transporte do
  Modo A. Capacidade líquida por área de 8 canais a 5% de ocupação útil
  (hipótese, não medido): **cerca de 1.268 idas e voltas por hora em SF7
  e 266 em SF9** — uma área SF9 não fecha um bairro com margem, uma
  cidade de 500 mil precisa de 11 áreas SF7, e uma capital não fecha.
  Oito canais só se defendem como sistema híbrido, não como salto de
  frequência puro; a certificação decide a densidade espectral de
  potência (§5, §19.6).
- **Latência é por topologia, não por esperança.** Um backbone fixo
  alimentado responde dentro do tempo do caixa; celulares em segundo
  plano a 10–15 saltos muitas vezes não. O backbone fixo é, portanto,
  requisito onde o Modo A é reivindicado, e a §15 o precifica **com o
  denominador**: pontos comprados cobrem distritos nomeados, nós apenas
  habilitados por firmware não são reivindicados até serem contados.
- **Se o núcleo de liquidação cair, a malha não liquida.** Ela enfileira
  com integridade enquanto o Modo B carrega microvalores. Uma bolsa fica
  vazia na terceira semana de um episódio longo; além de limites e
  armazenamento, a resposta é dinheiro em espécie, pontos reforçados,
  racionamento e restauração.
- **Só conceito:** nenhuma propagação de rádio, ocupação, terminal
  comercial ou comportamento de sistema operacional móvel é medido aqui.
  Gasto duplo entre comerciantes por aparelho clonado é limitado e
  detectado, não eliminado offline. O resíduo sistêmico não tem dono até
  a legislação atribuí-lo (§11.1).
- **A regulação é a parte difícil:** alocação de risco, comunicação ao
  consumidor, certificação de terminais e regras de espectro são
  decisões de política, não deste conceito. Nada disso é trava do
  conceito em si (§26).

## Adaptável a qualquer país

Nada neste conceito é específico do Brasil, exceto os números. Qualquer
país cujos pagamentos dependam de um único sistema instantâneo e de
conectividade pode adaptar o desenho à própria realidade: seu núcleo de
liquidação, moeda, limites, faixas de rádio e regras de espectro, frota
de terminais, idiomas e regulador. Os três modos são um padrão, não um
produto. Pegue o conceito, renomeie, redimensione os limites para a sua
transação mediana e ajuste às suas instituições. Essa adaptação é
bem-vinda e não precisa de permissão.

A dependência de um único trilho instantâneo já é a norma em outros
lugares: o UPI da Índia processou cerca de 241,6 bilhões de pagamentos
no ano fiscal de 2025-26 (abril a março; números do Ministério das
Finanças via fonte secundária: https://journalisttoday.com/stories/upi-fy2026-scale),
o PromptPay da Tailândia e o Faster Payments do Reino Unido carregam o
volume nacional de varejo (sem número aqui), e os pagamentos
instantâneos foram 25% em quantidade e 8% em valor das transferências de
crédito processadas pelos sistemas de varejo da área do euro no segundo
semestre de 2025 (BCE, fonte primária:
http://www.ecb.europa.eu/press/stats/paysec/html/ecb.pis2025h2~23986fb4a6.en.html).
Alternativas offline estão sendo construídas país a país: a Suécia
habilitou pagamento offline local com cartão de chip para bens
essenciais, cartão físico mais PIN, em interrupções de até sete dias a
partir de 1º de julho de 2026 (Riksbank, fonte primária:
https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/offline-card-payments--the-options-are-now-expanding)
e legislou a aceitação de dinheiro em espécie em caixas com atendente de
mercados e farmácias, com limites e exceções (detalhe secundário); **a
Dinamarca escolheu autorização diferida para a sua contingência, de modo
que cartões já emitidos e carteiras móveis funcionam, com risco do
comerciante e sem teto acumulado no chip** (SPEC §13); o Sand Dollar das
Bahamas documenta um valor offline predefinido, sem uso em campo
evidenciado nas fontes encontradas; Gana pilotou cartões offline, sem
lançamento encontrado; o euro digital planeja piloto no segundo semestre
de 2027 e ainda não é lei (BCE, 02/12/2026:
http://www.ecb.europa.eu/pub/pdf/other/ecb.mepletter261209_Lalucq~43152009db.en.pdf).
O marco offline da Índia permite UPI Lite de ₹1.000 por transação e
₹5.000 no total (Banco da Reserva da Índia, fonte primária:
https://m.rbi.org.in/scripts/RTGS_Notification.aspx?Id=12215).

A questão central é **resiliência em guerra híbrida**. A necessidade é
mais aguda onde a guerra é iminente ou já está em curso e as comunicações
sob os pagamentos podem ser atacadas sistematicamente — ataque cibernético,
sabotagem, corte de cabos, interferência de navegação e golpes na energia,
mirando fazer a vida diária parar. A Ucrânia projetou continuidade sob
fogo: comunicações de reserva e uma rede nacional de agências com energia
alternativa e mais dinheiro em espécie, para as pessoas continuarem
pagando durante apagões (enlaces de reserva e dinheiro em espécie são a
máquina documentada; a "capacidade de transação offline" de versões
anteriores não se estabeleceu e foi retirada). Em Taiwan, dinheiro dual-offline contra guerra financeira é
debate, não programa: seu banco central, em abril de 2026, não viu
necessidade urgente de uma CBDC de varejo e achou o pagamento offline
testado, mas ainda não maduro (SPEC §14, §24). No norte da Europa, danos a
cabos levaram a continuidade de pagamentos à preparação civil — países
nórdicos e Estônia planejaram um sistema de cartão offline depois dos
danos a cabos, e o Eesti Pank exige alternativas se os cabos forem
danificados (SPEC §24). Para esses países, um
modo degradado precisa ser planejado em tempo de paz, porque em guerra
não há tempo de inventá-lo.

Fontes: relatório de gestão do Pix e nota de 16/11/2026 do BCB (corte de
usuários de outubro de 2026, reprodução secundária); estatísticas de
pagamentos de varejo do BCB do segundo semestre de 2025 (transações de
varejo acompanhadas, dinheiro em espécie fora); um relatório comercial
global de pagamentos de 2026 (participação modelada do dinheiro em
espécie, só mercados cobertos); estatísticas de pagamentos do BCE do
segundo semestre de 2025; números do UPI do Ministério das Finanças da
Índia de 2025-26; marco offline do Banco da Reserva da Índia; material de
contingência de Riksbank, Danmarks Nationalbank, Norges Bank e Eesti Pank
de 2025–2026. Tabela completa, datas e células "não publicado": SPEC
§13/§24.

## Onde a v0.7 está, com honestidade (SPEC v0.7, 17/12/2026)

A v0.5 corrigiu a v0.4 com mais dureza do que a v0.4 corrigiu a v0.3, e as
capacidades caíram cerca de um terço. Depois, uma verificação adversarial
independente da v0.5 reproduziu a aritmética e quebrou o texto — uma
repetição estrangulada pela própria deduplicação, tipos de objeto que não
existiam, `flags` definido três vezes e um backbone fixo precificado sem
denominador de cobertura. A v0.6 corrigiu isso no lugar; depois o mesmo
método independente foi rodado sobre a v0.6, reproduziu a aritmética e
quebrou mais três coisas — a fila de diretivas reivindicável por
coordenação assinada ou por um sinal de gradiente, um bit de perfil que
significava o assinante numa seção e o titular em outra, e uma causa de
transição do Modo C prometida sem campo para guardá-la — com, atrás disso,
uma duplicata respondida sem autenticação e uma repetição que podia voltar
deterministicamente ao mesmo nó que engoliu o original. A v0.7 é essa
lista fechada aplicada, e nada mais: nenhum total de bytes, capacidade,
teto ou preço mudou (a SPEC §25 lista as quebras). Ela não se certifica:
esse método de verificação ainda não foi rodado sobre a v0.7 por ninguém
independente da edição dela.

- **Os dois cartões rivais, precificados (§13, §22).** A autorização local
  do chip fica em cerca de R$ 0,90 por habitante/ano (hipótese, central);
  a autorização diferida, em cerca de **R$ 0,81 (hipótese, central)**,
  mais barata de construir e com teto muito pior, porque nada soma o
  gasto acumulado; o Pix Mesh, em cerca de R$ 1,39 por habitante/ano
  pelos componentes nacionais mais um backbone fixo de **distritos
  nomeados** (20.000 pontos comprados para preencher lacunas, cerca de
  714–1.250 km² comprados na densidade da SPEC — não cobertura nacional),
  e **R$ 4,21 no total, contando o dinheiro parado nas bolsas
  pré-financiadas (hipótese, central)**. Cobertura comprada de backbone de
  10.000 km², em vez disso, ficaria em cerca de R$ 2,30, ou R$ 5,12 com o
  dinheiro parado (hipótese, um piso; a SPEC §15.2 precifica o quilômetro
  quadrado). A malha incremental nos distritos nomeados (cerca de R$ 121
  milhões/ano, hipótese central) precisa da ordem de 100–630 dias-cidade
  resgatados por ano, nos distritos que foram comprados, para igualar o
  custo só em valor de varejo; é seguro. **Ordem recomendada: primeiro, autorização
  diferida onde os terminais permitirem, mais dinheiro em espécie e
  pontos reforçados, com limites locais do chip convergindo pela
  reemissão natural; segundo, inclusão pré-paga; terceiro, a malha só
  onde a medição fechar.**
- **Protocolo corrigido campo a campo (§19):** envelope de 334 bytes (o
  terminal verifica a instrução assinada pelo pagador em claro e depois
  sela), confirmação roteável de 145 bytes, identificador estável de
  terminal com vazamento declarado, fragmentação com manifesto,
  verificação na instituição com janela de contador, contadores que nunca
  zeram, tempo atestado pelo terminal para um cartão sem relógio,
  vinculabilidade corrigida e roteamento por gradiente assinado, estado
  reverso e orçamento de cópias não assinado, com os limites honestos
  nomeados — sem inundação. A v0.6 acrescenta um espaço de tipos para todo
  objeto, uma só definição de `flags`, uma repetição que a deduplicação não
  pode estrangular, o registro de auditoria de 126 bytes e o ato de
  espectro como alterado em 2025. A v0.7 deriva a fila primeiro do tipo do
  objeto, codifica a causa da transição do Modo C nos bytes que o registro
  de auditoria já tinha e só responde a uma duplicata depois de recomputar
  o identificador e abrir o selo.
- **Liquidação, Modo C e os objetos ao redor (§11, §27–§29):**
  contabilidade de bifurcações que nunca toma de volta dinheiro de
  comerciante de boa-fé, liberação atrasada só para padrões de risco
  definidos, ordem de perda terminando num resíduo sistêmico atribuído à
  legislação, encerramento que não mata uma área isolada, pacote de
  política e fotografia de revogação campo a campo, aparelhos roubados,
  coação, atestação e a porta de saída.
- **O diferencial, com o método (§13.1).** Buscando em fontes em inglês e
  português de bancos centrais, operadores, academia e projetos abertos
  em 17/12/2026, com famílias de consulta e regras de inclusão
  declaradas, não encontramos sistema em produção ou pilotado por
  regulador que retransmita ordens opacas de pagamento de varejo por
  terminais e celulares de terceiros até a liquidação ao vivo num trilho
  instantâneo nacional, como modo degradado planejado. O mecanismo existe
  em relés abertos de criptoativos, demonstrações simuladas de trilho
  instantâneo, uma publicação defensiva de malha de POS e protótipos de
  hackathon, todos nomeados na SPEC. Isso é um resultado negativo de busca
  com método, não uma reivindicação de novidade absoluta, e expira no dia
  em que uma busca melhor ou um piloto real aparecer.
- **Cobertura e medição são limites pós-conceito, nunca travas (§26).** A
  cobertura real brasileira de plataformas e frota não é pública e nenhum
  percentual é reivindicado; a medição está especificada para não poder
  ser maquiada, e o conceito planeja pela leitura pessimista de qualquer
  forma. A ocupação S não é medida, a densidade espectral de potência é
  fato de certificação, o manifesto de fragmentos não é autenticado e não
  existe revisão criptográfica independente.

Nada aqui foi medido em campo, e este repositório não afirma o contrário.
Desenho completo: [SPEC.md](SPEC.md).

## Projetos irmãos

ResilientMesh (transporte em malha de emergência), Farol (posicionamento
terrestre resiliente e tempo confiável sem GNSS), CronoHash (registros de
auditoria assinados e ancorados por hash). O Pix Mesh é separado e
específico de pagamentos: o ResilientMesh transporta, o Farol ancora o
tempo, o CronoHash prova o que foi aceito em isolamento.

## Contribua

Ideias, críticas e números melhores são bem-vindos — especialmente de
quem opera infraestrutura de pagamentos, redes de rádio ou elementos
seguros. Abra uma issue com o cenário que você acha que quebra o desenho;
a revisão adversarial é o ponto. Por ScorpionCodeBr. Licença MIT.
