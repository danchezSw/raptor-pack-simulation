# I Simulated 100 People vs a Pack of Raptors — the simulation

The Python code behind the video. Every result about who gets away comes from these files.
It is the same game of tag as the T. rex video (same crowd, same random seeds), with smaller, faster, more agile hunters that can come in packs.

## Run it
Needs Python 3.10+ and NumPy (`pip install numpy`).

```
python run_parallel.py   # all scenarios on 8 processes (~20 minutes), writes raptor_results.json + replay_*.json
python raptor_sim.py     # the same experiments one after another (slower, identical numbers)
```
`raptor_results.json` is the exact output used in the video.

## The model in one paragraph
A flat, open plain. The raptors are Deinonychus-sized (70–100 kg, ~3 m long). Nobody has measured Deinonychus, so we test top speeds of 8, 11 and 14 m/s (29, 40 and 50 km/h), bracketing the 10.8 m/s a computer model gave Velociraptor (Sellers & Manning 2007). They reach top speed with a 1 s time constant, turn up to 120°/s, sense everyone within 300 m and chase the nearest person; a tag is a touch within 1.5 m, then a 3 s pause. A "mob" lets each raptor chase its own nearest person; a "team" never lets two raptors chase the same one. A hundred adults start 25–200 m away with their own top speed, reaction time and stamina; "you" are 60 m away (24 km/h for 8 s, then a ~11 km/h jog). Getting away = more than 300 m from every raptor, behind a shut door, or lasting 5 minutes. With the door left open, a raptor can follow you inside. Each scenario runs 400 times.

Published facts, every assumption and the honest limits are listed in `SOURCES_AND_ASSUMPTIONS.md`.

## Limits
A game of tag on an idealised plain, not a prediction. Real speeds, stamina and hunting behaviour of raptors are unknown; whether they hunted in packs is debated, so both a "mob" and a "team" are tested. The doorknob point is an inference from forearm anatomy (Senter 2006), not an observation.
