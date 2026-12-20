# Política de Segurança / Security Policy

## Escopo e limites honestos (pt-BR)

O **pix-mesh** é uma **especificação técnica experimental** para fluxos de
pagamento offline via malha local (BLE/NFC/QR). Este repositório **não**
custodia fundos, **não** é uma instituição de pagamento, **não** possui
homologação do Banco Central do Brasil (BACEN) e **não** deve ser usado em
produção com dinheiro real.

Consulte [`SPEC.md`](SPEC.md) para os pressupostos criptográficos, riscos de
gasto duplo offline e limites do protocolo.

## Como reportar vulnerabilidades ou falhas na especificação

Não abra issues públicas para falhas críticas de segurança. Utilize o **GitHub
Private Vulnerability Reporting** (aba *Security* → *Report a vulnerability*
deste repositório), descrevendo a seção afetada do `SPEC.md`, cenário de
ataque e impacto esperado.

---

## Scope and honest limits (en)

**pix-mesh** is an **experimental technical specification** for offline
payment flows over local mesh transports (BLE/NFC/QR). This repository does
**not** custody funds, is **not** a payment institution, is **not** approved
by the Central Bank of Brazil (BACEN), and must **not** be used in production
with real money.

See [`SPEC.md`](SPEC.md) for cryptographic assumptions, offline double-spend
risks, and protocol limits.

## Reporting vulnerabilities or specification flaws

Do not open public issues for critical security flaws. Use **GitHub Private
Vulnerability Reporting** (*Security* tab → *Report a vulnerability* on this
repository), describing the affected section of `SPEC.md`, attack scenario,
and expected impact.
