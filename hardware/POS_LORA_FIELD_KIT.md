# Pix-Mesh Offline POS-to-POS Field-Test Kit (ESP32-S3 + LoRa AU915 Brazil)

While physical radios are absent in cloud CI, `pix_mesh/envelope.py` and `pix_mesh/lora_sim.py` already validate offline HMAC-SHA256 signed envelopes, anti-replay/double-spend ledgers, and Brazilian ANATEL AU915 (`915–928 MHz`) physical-channel budgets (`6 passed`).

## Turnkey Hardware Pilot Kit (~R\$ 220 Total)
- **2x Heltec WiFi LoRa 32 V3 (915 MHz / SX1262)** — one acting as **Payer POS**, one as **Merchant POS**
- **Radio profile (ANATEL Res. 680 / AU915):** `916.8 MHz`, `BW 125 kHz`, `SF10`, `TX <= 14 dBm` (max payload 222 bytes; compact Pix-Mesh envelopes fit inside a single LoRa frame without fragmentation)

## Bench & Field Validation Procedure
1. Run the software AU915 simulator first to verify zero-error baseline:
   ```bash
   python3 -m pytest tests/test_envelope.py tests/test_lora_sim.py -v
   ```
2. Connect each Heltec V3 via USB-C running the AU915 serial-to-LoRa bridge (compatible with `resilientmesh-protocol/hardware/heltec_v3_au915`).
3. Serialize a signed `OfflineEnvelope` from `pix_mesh.envelope` as compact JSON/CBOR (`<= 220 bytes`), transmit over LoRa from Payer POS to Merchant POS, verify HMAC + TTL + nonce uniqueness on the Merchant ledger, and confirm duplicate replay rejection offline.
4. When internet returns, flush settled envelopes in batch to the clearing backend.
