---
# FORMAT EXAMPLE — file ignored by coverage.py (name starts with "_").
# One note = one video. File name: <video_id>.md
video_id: EXEMPLE0001
title: "Exact video title"
channel: "Channel name"
url: https://www.youtube.com/watch?v=EXEMPLE0001
language: en
noted_on: 2026-11-04
relevance: high          # high | medium | low (low = video of little use, say so)
themes: [lining, needles]
claims:
  # One claim = one technical idea, paraphrased in English in your own words (≤ 30 words,
  # never a long quote). `t` = timestamp in the video for verification.
  - theme: lining
    claim: "Outlining is done by pulling the machine toward yourself, skin stretched at three points."
    values: {}
    t: "02:10"
    agreement: confirms    # confirms | nuances | contradicts | new (relative to current references)
    new: false             # true if the idea does not yet exist in any note or reference
  - theme: needles
    claim: "For the outline of a medium piece, the author uses an 11RL in 0.35 mm long taper."
    values: {needle: RL11, diameter_mm: 0.35, taper: LT}
    t: "04:45"
    agreement: confirms
    new: false
  - theme: machine-settings
    claim: "On his rotary, the author lines at about 8.5 V and drops roughly 1 V to shade."
    values: {technique: lining, machine: rotary, voltage: 8.5}
    t: "05:30"
    agreement: nuances
    new: true
---

Summary in 2–4 sentences, paraphrased: what the video brings, and its limits (e.g. shows the
motion but gives no settings).
