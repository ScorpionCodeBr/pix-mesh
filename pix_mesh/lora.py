"""LoRa bridge capacity math (SPEC.md section 5).

LoRa is the long, narrow bridge out of an isolated area -- not a city-wide
payment network. These numbers are arithmetic from stated assumptions,
labelled as such; they are not radio measurements.
"""

from __future__ import annotations

# Assumed compact binary envelope size (see SPEC.md). JSON in this repo is
# larger; production encoding must be binary to hit this budget.
ENVELOPE_BYTES = 256

# Indicative LoRa data rates by spreading factor (125 kHz bandwidth).
# Real throughput is lower after preamble, coding rate and collisions.
RATES_BPS = {
    "SF7 (short range)": 5_470,
    "SF9 (medium range)": 1_760,
    "SF12 (long range)": 293,
}


def airtime_seconds(envelope_bytes: int = ENVELOPE_BYTES,
                    rate_bps: float = 5_470) -> float:
    return envelope_bytes * 8 / rate_bps


def envelopes_per_hour(rate_bps: float, duty_cycle: float = 0.01,
                       envelope_bytes: int = ENVELOPE_BYTES) -> float:
    """Envelopes/hour one gateway channel can drain.

    duty_cycle is an ASSUMPTION for planning (default 1%): actual limits
    depend on Anatel rules for the 915-928 MHz band, dwell-time rules and
    channel plan. With several channels/gateways, multiply accordingly.
    """
    airtime = airtime_seconds(envelope_bytes, rate_bps)
    return 3600 * duty_cycle / airtime


def capacity_table(duty_cycle: float = 0.01) -> list[dict]:
    rows = []
    for name, rate in RATES_BPS.items():
        rows.append({
            "spreading_factor": name,
            "rate_bps": rate,
            "airtime_s": round(airtime_seconds(rate_bps=rate), 2),
            "envelopes_per_hour_1ch": round(envelopes_per_hour(rate, duty_cycle)),
            "envelopes_per_hour_8ch": round(
                envelopes_per_hour(rate, duty_cycle) * 8),
        })
    return rows
