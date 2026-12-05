# w56-channel-planner

日本の屋外無線向けに、5GHz帯 W56（5470–5725MHz）の20MHz幅チャネル計画を支援する Python CLI ツールです。

A small Python CLI tool for planning 20 MHz channels in Japan's 5 GHz
W56 band (5470–5725 MHz), aimed at outdoor wireless links such as
show-control networks that need several interference-free channels at
once.

## Background: the W56 band in Japan

- W56 spans 5470–5725 MHz. On the 20 MHz raster there are 12 channels:
  100, 104, 108, …, 144 (centre frequencies 5490–5710 MHz).
- **Every W56 channel is subject to DFS** (Dynamic Frequency Selection).
  A link must move off a channel when weather radar or another priority
  system is detected, so a robust plan keeps fallback channels in mind.
- Channels whose centres are close together interfere in practice. This
  tool treats combinations as non-overlapping only when every pair of
  centres is at least 80 MHz apart (four raster steps), e.g.
  ch 100 / 116 / 132.

## Requirements

- Python 3.8+ (standard library only, no dependencies)

## Usage

List all W56 20 MHz channels:

```console
$ python3 w56_planner.py
W56 band: 5470-5725 MHz, 20 MHz channels, all DFS-required
  Ch    Center       Low      High  DFS
         (MHz)     (MHz)     (MHz)
 100      5490      5480      5500  yes
 104      5510      5500      5520  yes
 ...
 144      5710      5700      5720  yes
```

Enumerate non-overlapping combinations of 3 channels:

```console
$ python3 w56_planner.py --count 3
Non-overlapping combinations of 3 channels: 20 found
  ch100 (5490 MHz), ch116 (5570 MHz), ch132 (5650 MHz)
  ch100 (5490 MHz), ch116 (5570 MHz), ch136 (5670 MHz)
  ...
```

Exclude channels already in use nearby (e.g. by another system on site):

```console
$ python3 w56_planner.py --count 3 --exclude 100 116
```

See `python3 w56_planner.py --help` for all options.

## Tests

```console
$ python3 -m unittest -v
```

The test suite covers the channel table (count, numbers, centre
frequencies, band edges, DFS flags), the non-overlap rule, and the
`--exclude` behaviour.

## License

MIT License. See [LICENSE](LICENSE).
