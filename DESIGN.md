---
name: Prediksi Gerak Bitcoin
description: A forecast log drawn as a tear-off wall calendar
colors:
  wall-blue: "#8fc9e8"
  board-green: "#0b7a3e"
  calendar-red: "#d3171e"
  ink: "#141414"
  paper: "#ffffff"
  range-blue: "#7cc3e6"
  line: "#b9c4cb"
typography:
  display:
    fontFamily: "Alfa Slab One, Rockwell, serif"
    fontSize: "clamp(2.1rem, 3.7vw, 3.2rem)"
    fontWeight: 400
    lineHeight: 1.08
  body:
    fontFamily: "Public Sans, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.55
rounded:
  board: "6px"
components:
  button-primary:
    backgroundColor: "{colors.board-green}"
    textColor: "{colors.paper}"
    padding: "13px 22px"
  button-primary-hover:
    backgroundColor: "{colors.ink}"
---

# Design

## Overview
An Indonesian tear-off wall calendar: a green board on a sky-blue wall, white sheets, red and black slab numerals. One sheet per forecast day.

## Colors
- In the month grid and coverage bars: red is a miss (`meleset`), white or green is a hit, solid green is today waiting for its result. Every state also has a word.
- The large sheet numeral is always red; that is calendar printing, not a state.
- Range is light blue; the actual result is a dark dot with a white ring.
- Sections alternate wall blue and paper white. The footer is board green.

## Typography
Alfa Slab One for headings, dates and headline figures only. Public Sans for everything else, with tabular numerals. Both are self-hosted in `site/fonts/`.

## Elevation
Only the green board casts a shadow. Tables and panels are flat with 2px ink borders and square corners.

## Components
- **Sheet:** shows the selected day. Choosing another day tears it off (700ms, skipped under reduced motion).
- **Day cell:** date, actual value, range bar with dot, state word.
- **Switch:** two radio buttons for the forecast target.
- **Coverage bar:** below, inside, above.

## Do's and Don'ts
- Do label live and backtest results separately.
- Do keep misses as prominent as hits.
- Don't suggest price direction or use up/down arrows.
