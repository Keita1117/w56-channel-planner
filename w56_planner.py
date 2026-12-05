#!/usr/bin/env python3
"""w56-channel-planner: channel planning helper for Japan's 5 GHz W56 band.

Lists the 20 MHz channels available in the W56 band (5470-5725 MHz) and
enumerates non-overlapping channel combinations for outdoor wireless links,
e.g. show-control networks that need several interference-free channels.

All W56 channels are subject to DFS (Dynamic Frequency Selection): a link
must vacate a channel when weather radar or other priority systems are
detected. Plan for fallback channels accordingly.

Standard library only. Python 3.8+.
"""

from __future__ import annotations

import argparse
import itertools
from dataclasses import dataclass

BAND_LOW_MHZ = 5470
BAND_HIGH_MHZ = 5725
CHANNEL_WIDTH_MHZ = 20
FIRST_CHANNEL_NUMBER = 100
FIRST_CENTER_MHZ = 5490
# Non-overlapping picks such as 100/116/132 keep channel centres at least
# 80 MHz apart (guard space against adjacent-channel interference). On the
# 20 MHz raster that is 4 channel steps, i.e. 16 channel numbers.
MIN_SEPARATION_CHANNEL_NUMBERS = 16


@dataclass(frozen=True)
class Channel:
    number: int
    center_mhz: int
    dfs_required: bool = True

    @property
    def low_mhz(self) -> int:
        return self.center_mhz - CHANNEL_WIDTH_MHZ // 2

    @property
    def high_mhz(self) -> int:
        return self.center_mhz + CHANNEL_WIDTH_MHZ // 2


def center_frequency_mhz(channel_number: int) -> int:
    """Centre frequency of a W56 20 MHz channel.

    The W56 raster starts at ch 100 / 5490 MHz and steps 20 MHz
    (4 channel numbers) per channel, so centre = 5490 + 5 * (number - 100).
    """
    return FIRST_CENTER_MHZ + 5 * (channel_number - FIRST_CHANNEL_NUMBER)


def w56_channels() -> list[Channel]:
    """All 20 MHz channels whose occupied bandwidth fits in 5470-5725 MHz."""
    channels = []
    number = FIRST_CHANNEL_NUMBER
    while True:
        center = center_frequency_mhz(number)
        if center + CHANNEL_WIDTH_MHZ // 2 > BAND_HIGH_MHZ:
            break
        if center - CHANNEL_WIDTH_MHZ // 2 >= BAND_LOW_MHZ:
            channels.append(Channel(number=number, center_mhz=center))
        number += 4  # 20 MHz raster: channel numbers step by 4
    return channels


def is_non_overlapping(combo: tuple[Channel, ...]) -> bool:
    """True if every pair is separated by >= 80 MHz (16 channel numbers)."""
    for a, b in itertools.combinations(combo, 2):
        if abs(a.number - b.number) < MIN_SEPARATION_CHANNEL_NUMBERS:
            return False
    return True


def find_combinations(
    count: int,
    exclude: set[int] | None = None,
    channels: list[Channel] | None = None,
) -> list[tuple[Channel, ...]]:
    """Enumerate non-overlapping combinations of `count` W56 channels.

    `exclude` holds channel numbers already in use nearby that must be
    avoided.
    """
    pool = channels if channels is not None else w56_channels()
    if exclude:
        pool = [c for c in pool if c.number not in exclude]
    return [
        combo
        for combo in itertools.combinations(pool, count)
        if is_non_overlapping(combo)
    ]


def format_channel_table(channels: list[Channel]) -> str:
    lines = [
        f"{'Ch':>4}  {'Center':>8}  {'Low':>8}  {'High':>8}  DFS",
        f"{'':>4}  {'(MHz)':>8}  {'(MHz)':>8}  {'(MHz)':>8}",
    ]
    for c in channels:
        lines.append(
            f"{c.number:>4}  {c.center_mhz:>8}  {c.low_mhz:>8}  "
            f"{c.high_mhz:>8}  {'yes' if c.dfs_required else 'no'}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Plan 20 MHz channels in Japan's W56 band (5470-5725 MHz). "
            "Lists channels and enumerates non-overlapping combinations."
        )
    )
    parser.add_argument(
        "--count",
        type=int,
        default=None,
        metavar="N",
        help="enumerate non-overlapping combinations of N channels",
    )
    parser.add_argument(
        "--exclude",
        type=int,
        nargs="*",
        default=None,
        metavar="CH",
        help="channel numbers already in use nearby, to exclude",
    )
    args = parser.parse_args(argv)

    channels = w56_channels()
    print(f"W56 band: {BAND_LOW_MHZ}-{BAND_HIGH_MHZ} MHz, "
          f"{CHANNEL_WIDTH_MHZ} MHz channels, all DFS-required")
    print(format_channel_table(channels))

    if args.count is not None:
        exclude = set(args.exclude or [])
        combos = find_combinations(args.count, exclude=exclude)
        print(f"\nNon-overlapping combinations of {args.count} channels"
              + (f" (excluding {sorted(exclude)})" if exclude else "")
              + f": {len(combos)} found")
        for combo in combos:
            print("  " + ", ".join(
                f"ch{c.number} ({c.center_mhz} MHz)" for c in combo
            ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
