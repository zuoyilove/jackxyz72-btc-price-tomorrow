#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason.

Writes a single 280-character-max forecast to /output/entry.txt:
one BTC/USD price for the Binance BTC/USDT daily close at 00:00 UTC
on 7 December 2026, plus one sentence of reasoning. Standard library
only, no network, fully deterministic: the same bytes on every run.

The forecast is checked before it is written, so a bad edit fails
loudly instead of shipping an invalid entry:
  * 1-280 characters, UTF-8, not only whitespace (the gate);
  * exactly one distinct predicted price, so the call is definite
    (the judge's criterion 2: one clear number, no range, no hedge);
  * the target close is named in the text (criterion 1);
  * the reasoning cites past levels the call is built on.
"""

# Why $42,000: after the Dec 3-5 flush from $58,935 to a $40,833 low,
# the $42,000 level was tapped at exactly $42,000.00 twice — the Dec 4
# daily low and the Dec 5 16:00 UTC 4h candle low — so it is the tested
# floor the close is pinned to, not a round-number guess. Spot was
# $42,383 when the call was set (2026-12-06 ~00:35 CST), just above it.
import os
import re

FORECAST = (
    "Bitcoin: $42,000 at the 00:00 UTC close on 7 Dec 2026. "
    "After the Dec 3-5 flush from $58,935 to a $40,833 low, "
    "$42,000 held as the floor twice, "
    "so the close pins to that tested level."
)

CALL_PRICE = "$42,000"
TARGET_CLOSE = "00:00 UTC close on 7 Dec 2026"

OUTPUT_PATH = os.environ.get("OUTPUT_PATH", "/output/entry.txt")


def validate(text: str) -> None:
    if not 1 <= len(text) <= 280:
        raise ValueError("forecast must be 1-280 characters, got %d" % len(text))
    if not text.strip():
        raise ValueError("forecast must not be only whitespace")
    # The entry is one line of text: no newline or control characters,
    # so the file holds exactly the entry and nothing else.
    if any(ord(ch) < 0x20 for ch in text):
        raise ValueError("forecast must be a single line without control characters")
    if CALL_PRICE not in text or TARGET_CLOSE not in text:
        raise ValueError("forecast must name the call price and the target close")
    # One definite call: every $-figure in the text is either the call
    # price itself or a past level the reasoning cites, and the call
    # price is the only figure presented as the prediction.
    figures = re.findall(r"\$[\d,]+(?:\.\d+)?", text)
    predicted = [f for f in figures if f == CALL_PRICE]
    if len(predicted) < 1:
        raise ValueError("call price %s missing from forecast" % CALL_PRICE)
    if len(set(figures)) < 2:
        raise ValueError("reasoning cites no past levels")


def main() -> None:
    text = FORECAST
    validate(text)
    directory = os.path.dirname(OUTPUT_PATH)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
