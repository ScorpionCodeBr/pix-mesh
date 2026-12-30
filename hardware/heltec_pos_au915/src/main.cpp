// Pix-Mesh Offline POS-to-POS — Heltec WiFi LoRa 32 V3 (ESP32-S3 + SX1262)
// Brazil ANATEL AU915 (916.8 MHz, BW 125 kHz, SF10, <= 222 B MTU).
// Compilable in CI via PlatformIO and runnable in Wokwi ESP32-S3 emulation.

#include <Arduino.h>
#include <RadioLib.h>

static constexpr int PIN_LORA_NSS  = 8;
static constexpr int PIN_LORA_DIO1 = 14;
static constexpr int PIN_LORA_RST  = 12;
static constexpr int PIN_LORA_BUSY = 13;
static constexpr size_t PIX_LORA_MTU = 222;

SX1262 radio = new Module(PIN_LORA_NSS, PIN_LORA_DIO1, PIN_LORA_RST, PIN_LORA_BUSY);
static bool radio_ready = false;

void setup() {
  Serial.begin(115200);
  delay(400);
  int st = radio.begin(PIX_MESH_FREQ_MHZ, PIX_MESH_BW_KHZ, PIX_MESH_SF, 5, 0x34, PIX_MESH_TX_DBM);
  radio_ready = (st == RADIOLIB_ERR_NONE);
  Serial.printf("{\"event\":\"boot\",\"app\":\"pix-mesh-pos\",\"region\":\"AU915_BR\",\"freq_mhz\":%.1f,\"sf\":%d,\"radio_ok\":%s}\n",
                (double)PIX_MESH_FREQ_MHZ, PIX_MESH_SF, radio_ready ? "true" : "false");
}

void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    if (line.length() == 0) return;
    if (line.length() > PIX_LORA_MTU) {
      Serial.printf("{\"event\":\"tx_refused\",\"reason\":\"mtu_exceeded\",\"bytes\":%u}\n", (unsigned)line.length());
      return;
    }
    if (radio_ready) {
      int tx = radio.transmit(line);
      Serial.printf("{\"event\":\"tx\",\"bytes\":%u,\"code\":%d}\n", (unsigned)line.length(), tx);
    } else {
      // Serial loopback mode when running inside virtual CPU emulators (Wokwi/QEMU) without SPI radio
      Serial.printf("{\"event\":\"emulated_tx\",\"bytes\":%u,\"payload\":%s}\n", (unsigned)line.length(), line.c_str());
    }
  }
  if (radio_ready) {
    String rx;
    if (radio.receive(rx, 50) == RADIOLIB_ERR_NONE && rx.length() > 0) {
      Serial.printf("{\"event\":\"rx\",\"rssi\":%.1f,\"snr\":%.1f,\"payload\":\"%s\"}\n",
                    radio.getRSSI(), radio.getSNR(), rx.c_str());
    }
  }
}
