# Sources

One line per external reference. Agents search it rather than reading it in full: `grep -i "<term>" knowledge/sources.md`.

**Line format** (one line, `|`-separated):

`id | published | title | URL | takeaway | dig: when to read it | terms: search words | strength | checked YYYY-MM-DD`

Strength is `measured`, `practitioner` or `opinion`; for a standard, `measured` means normative.

nist-sp811 | 2008 | NIST Special Publication 811, Guide for the Use of the International System of Units | https://www.nist.gov/pml/special-publication-811 | Defines the exact factors used here: 1 ft = 0.3048 m, 1 in = 0.0254 m, 1 lb = 0.45359237 kg; temperature conversions are formulas, not factors | dig: before adding or changing any factor | terms: factor, foot, inch, pound, ounce, yard, mile, kelvin | measured | checked 2026-11-20
bipm-si-brochure | 2019 | The International System of Units (SI), 9th edition | https://www.bipm.org/en/publications/si-brochure | Unit symbols are case-sensitive and printed upright; kelvin (K) is the SI base unit of temperature, 0 °C = 273.15 K | dig: before naming a unit or symbol | terms: symbol, kelvin, metre, kilogram | measured | checked 2026-11-20
rfc-2119 | 1997 | Key words for use in RFCs to Indicate Requirement Levels | https://www.rfc-editor.org/rfc/rfc2119 | MUST, MUST NOT, SHOULD and MAY have fixed meanings when written in capitals | dig: before writing normative text in docs/spec.md | terms: MUST, SHOULD, normative | measured | checked 2026-11-20
keepachangelog | 2023 | Keep a Changelog 1.1.0 | https://keepachangelog.com/en/1.1.0/ | Unreleased changes are collected at the top and moved under a version heading at release | dig: before a release | terms: changelog, unreleased, release | practitioner | checked 2026-11-20
