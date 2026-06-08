# World Airlines Collection - Project Summary

## Final Direction

- Card format: horizontal airline trading card, Pokemon TCG rotated ratio `88:63`.
- Final card is built in layers:
  1. Background artwork: aircraft, airport, airport sign, and text-safe sky.
  2. Deterministic front-card composition: scale the background artwork down into a rounded inner opening, then place it inside a shared outer border so the border never covers the artwork edges.
  3. UI overlay: airline logo, airline/country text, flag, alliance logo, illustrator/series footer.
  4. Card back: shared `WORLD AIRLINES COLLECTION` back design.
- Background images should not include UI panels, top-right alliance badge, top-left identity text, or bottom footer text.
- If a card has no matching background image in `/Users/guoyu/Documents/Airplane/assets/card-front-backgrounds/`, generate the background first from its prompt file before attempting border or UI composition.
- Background artwork must be generated with `imagegen` from the card's prompt file. Do not create the background artwork with local SVG drawing, procedural placeholder art, PIL/vector reconstruction, or the deterministic compositing script.
- Aircraft livery text on the fuselage and tail artwork is part of the background art and should remain visible.
- Aircraft scale: make the aircraft large and dominant, filling the horizontal composition as much as possible while keeping the nose, wing tips, tail, engines, and landing gear fully inside the border-safe area. The aircraft should read as a close, powerful foreground subject rather than a full-scene wide shot: aim for the wingspan to occupy about 92-96% of the inner artwork opening, the main fuselage height to occupy about 32-38% of the artwork height, and the nose to sit close to the right-side safe boundary without cropping.
- Aircraft direction is mandatory: every standard card aircraft must travel left-to-right across the card, with the nose on the right side of the composition and the tail on the left side. Do not mirror the aircraft, do not make it travel right-to-left, and do not use a rear-facing or side-only pose that makes the direction ambiguous.
- Aircraft model is chosen for visual accuracy but not written on the card.
- Do not rely on the image model for final border consistency. The final border must be composited locally at the same pixel dimensions for all cards; only the airline palette changes.

## Card Text Naming Rules

- `name`: English-facing airline name shown as the main card title.
- `local_name`: the airline's official local brand wording: how people in the airline's home market would normally refer to the airline, using the local script when the official brand has one. Use official brand style over a literal translation or legal company name unless the local public brand is the legal name.
- `country_name`: English country or home territory name.
- `country_local_name`: the domestic official written form of the country or home territory name, in the country's own official language/script. For countries with multiple domestic official names, choose the form most appropriate to the airline's home market and card space, and keep the choice consistent across duplicate cards.

## Current Final Assets

- 192 final background images:
  - `/Users/guoyu/Documents/Airplane/assets/card-front-backgrounds/`
- 192 front background prompts:
  - `/Users/guoyu/Documents/Airplane/assets/card-front-background-prompts/`
- 192 final front cards:
  - `/Users/guoyu/Documents/Airplane/assets/card-front-final/`
- Final card back:
  - `/Users/guoyu/Documents/Airplane/assets/card-backs/world-airlines-collection-back-v2.png`
- Final front template notes:
  - `/Users/guoyu/Documents/Airplane/assets/card-front-background-prompts/final-front-template-v1.prompt.md`
- Final card back prompt:
  - `/Users/guoyu/Documents/Airplane/assets/card-backs/world-airlines-collection-back-v2.prompt.md`

## Background Prompt Template

Use this template for any new airline background:

```text
Use case: stylized-concept
Asset type: clean background artwork for a horizontal premium aviation trading card, exact Pokemon TCG landscape ratio 88:63
Primary request: Create background art for a {AIRLINE} trading card. Background only; final UI overlays later. The airplane must keep {AIRLINE} livery, readable fuselage wordmark, and recognizable tail artwork.
Aircraft choice: use a {AIRCRAFT} as an advanced or visually representative aircraft for {AIRLINE}, but do not write the model anywhere.
Aircraft scale: make the aircraft large and dominant, filling the horizontal composition as much as possible while staying fully inside the border-safe area. The aircraft should read as a close, powerful foreground subject rather than a full-scene wide shot. The wingspan should occupy about 92-96% of the inner artwork opening, and the main fuselage height should occupy about 32-38% of the artwork height. Place the nose close to the right-side safe boundary without cropping, keep the tail and both wing tips close to their safe boundaries without touching the border, and avoid leaving excess empty sky or ground around the aircraft. Avoid a small distant airplane.
Dynamic direction and visual impact: make the aircraft feel powerful and cinematic, entering the scene in a dramatic descending landing pass. Use a dynamic shallow front three-quarter perspective: the nose is closer to the viewer and points slightly toward the viewer while still traveling left-to-right across the card, with a subtle banking angle that reveals the upper surfaces of both wings. The plane should feel like it is sweeping diagonally through the composition, not cruising flat. Keep the fuselage wordmark readable enough, avoid an extreme head-on or rear-on angle, and do not hide the tail.
Critical aircraft direction requirement: the aircraft MUST face and travel left-to-right. The nose must be on the right half of the aircraft/composition, pointing toward the right side of the card; the tail must trail on the left half. Do not mirror the livery or tail logo, do not make the plane face right-to-left, and do not use a rear-facing angle, side-only silhouette, or ambiguous pose where the direction is unclear.
Critical aircraft geometry requirement: BOTH wings must be clearly visible and complete. Show the near wing and the far wing as two distinct full wings, each with visible wing root, leading edge, trailing edge, and wing tip. Neither wing may be hidden by perspective, cropped by the canvas, swallowed by the fuselage, obscured by clouds, merged into the tail, or reduced to a tiny partial sliver. The far wing must still read as a real complete wing behind the fuselage. Do not generate a one-wing aircraft.
Composition: horizontal full-art collectible card artwork, exact 88:63 ratio. No top-left identity text, no top-right shield or badge zone, no footer text, no stats strip, no UI text except the physical airport sign.
Upper-left text-safe sky: reserve the upper-left quarter as a clean darkened daytime sky area for later white typography. Use smooth deep blue-to-slate sky and subtle clouds only; no bright sun, no glare, no busy terminal details, and no aircraft parts crossing this zone.
Border-safe layout: final border will be composited locally after generation, so keep all important aircraft, both complete wings, both wing tips, nose, tail, landing gear, engines, skyline, terminal, runway lights, and airport sign inside the final 1484 x 1060 canvas edge. Do not generate a decorative frame, badge, stats panel, or thick border. A subtle neutral edge vignette is acceptable, but no final chrome border should be invented by the image model.
Main art: {AIRLINE} {AIRCRAFT} in current livery descending for landing over {AIRPORT_FULL}, landing gear down, in a clear landing descent posture. The aircraft should fly left-to-right in a controlled but dramatic shallow front three-quarter landing view, with the nose closer to the viewer, slightly upward and to the right, readable airline wordmark on the fuselage, two complete wings, detailed engines, visible landing gear, and the full tail fin completely exposed with recognizable tail artwork. Keep the tail fin clear of the border and clear of any awkward fuselage or wing angle; it must not be cropped, hidden, swallowed by perspective, or visually merged into the body. The tail fin should rise cleanly above and behind the wings; the wing root should sit forward of the tail, and no wing edge should cross, slice, or cover the tail emblem. Add cinematic daytime sky, airport terminal, runway lights, and city or regional atmosphere.
Foreground airport sign layout: compress the physical stone or metal airport sign into the lower-right foreground, not centered and not left. The airport sign must use one horizontal reading order: the large three-letter airport code sits on the left side of the sign, and the smaller full airport name sits to its right on the same sign, reading exactly: {AIRPORT_CODE}  {AIRPORT_NAME}. Keep the airport code and airport name on the same physical sign face, not stacked above/below each other and not split onto separate signs. The sign should sit tight along the bottom-right edge with natural perspective, runway curb, small ground lights, and landscaping, leaving the lower-left foreground open for later collector footer text.
Background geography layout: place the city skyline, landmark silhouettes, or regional city atmosphere on the left side or left-center background. Place the airport terminal, control tower, runway gates, and physical airport sign on the right side. The airport sign must not cover or overlap the city skyline.
Avoid: generated final border, thick border, bulky frame, full airline-color border, overly wide chrome border, changed border proportions between airlines, bright or busy upper-left sky, clouds or buildings behind the future white title, centered airport sign, left-side airport sign, airport text along the entire bottom, airport code on the right of the sign, airport code above the airport name, split airport-code sign and airport-name sign, flat side-on cruising pose, static level aircraft, missing wing, one-wing aircraft, missing far wing, missing near wing, partial wing only, cropped wing tip, wing hidden by fuselage, wing hidden by perspective, wing hidden by clouds, extreme head-on view, extreme rear view, unreadable airline livery, cropped tail, hidden tail, partially covered tail, wing covering the tail artwork, wing edge crossing the tail emblem, tail swallowed by fuselage perspective, tail cut off by border, tail touching or merging into fuselage, awkward aircraft angle that hides the tail, level cruising aircraft, aircraft flying upward away from the airport, top-left identity words, country words, alliance words, footer words, grey shield, blank badge panel, Pokemon branding, game rules, aircraft model text, extra captions, fake badges, stats panels, flat simple border.
```

## Deterministic Border Overlay Rule

Use a local compositing script for the final front-card border instead of generating the border inside each background image.

Base canvas:
- Final card size: `1484 x 1060 px`.
- Aspect ratio: `88:63`.
- Corner radius: `64 px`.
- Outer safe margin: `0 px`; border fills to canvas edge.

Shared border geometry:
- Background artwork is scaled down, not cropped, to fit a `1400 x 1000 px` rounded inner opening.
- Inner artwork opening position: `x=42`, `y=30`, `width=1400`, `height=1000`, corner radius `40 px`.
- The border sits outside the scaled artwork. It must not cover, mask, or obscure the original background edge content.
- Border shape: rounded outer card with radius `64 px`, using a subtle airline-palette rim.
- Border linework is minimal: outer dark stroke, thin silver stroke, one faint airline-tinted stroke, and one dark inner retaining stroke.
- Do not add decorative inner lines, pinstripes over the artwork, gold corner accents, corner plates, badges, or chrome frame blocks.

Airline-specific accents:
- The outer rim may use the airline palette as a subtle base tint.
- Multiple airline colors may influence the rim texture, but they should stay understated and should not become separate decorative color bars unless explicitly requested.
- No airline may change canvas size, artwork opening size, corner radii, stroke positions, or border thickness.

## 192 Background Prompt Data

| ID | Airline | Aircraft | Airport Code | Airport Name | Palette |
|---|---|---|---|---|---|
| A01 | United Airlines | Boeing 787-10 Dreamliner | `ORD` | `CHICAGO O'HARE INTERNATIONAL AIRPORT` | United blue/silver/gold |
| A02 | Delta Air Lines | Airbus A350-900 | `ATL` | `HARTSFIELD-JACKSON ATLANTA INTERNATIONAL AIRPORT` | Delta navy/red/silver |
| A03 | American Airlines | Boeing 777-300ER | `DFW` | `DALLAS FORT WORTH INTERNATIONAL AIRPORT` | silver/red/blue |
| A04 | Southwest Airlines | Boeing 737 MAX 8 | `DAL` | `DALLAS LOVE FIELD` | blue/red/yellow/silver |
| A05 | Alaska Airlines | Boeing 737 MAX 9 | `SEA` | `SEATTLE-TACOMA INTERNATIONAL AIRPORT` | navy/teal/mint/silver |
| A06 | Hawaiian Airlines | Boeing 787-9 Dreamliner | `HNL` | `DANIEL K. INOUYE INTERNATIONAL AIRPORT` | purple/magenta/ocean blue/silver |
| A07 | Emirates | Airbus A380 | `DXB` | `DUBAI INTERNATIONAL AIRPORT` | red/green/black/gold/silver |
| A08 | Qatar Airways | Airbus A350-1000 | `DOH` | `HAMAD INTERNATIONAL AIRPORT` | burgundy/pearl/rose-gold/silver |
| A09 | Singapore Airlines | Airbus A350-900ULR | `SIN` | `SINGAPORE CHANGI AIRPORT` | navy/gold/cream/silver |
| A10 | All Nippon Airways | Boeing 787-9 Dreamliner | `HND` | `TOKYO HANEDA AIRPORT` | ANA blue/white/silver |
| A11 | British Airways | Airbus A350-1000 | `LHR` | `LONDON HEATHROW AIRPORT` | navy/red/white/silver |
| A12 | Lufthansa | Boeing 747-8 | `FRA` | `FRANKFURT AIRPORT` | navy/white/yellow/silver |
| B01 | Air France | Airbus A350-900 | `CDG` | `PARIS CHARLES DE GAULLE AIRPORT` | navy/red/white/silver |
| B02 | KLM Royal Dutch Airlines | Boeing 787-10 Dreamliner | `AMS` | `AMSTERDAM SCHIPHOL AIRPORT` | sky-blue/white/silver |
| B03 | Turkish Airlines | Boeing 787-9 Dreamliner | `IST` | `ISTANBUL AIRPORT` | red/white/silver |
| B04 | Air Canada | Boeing 787-9 Dreamliner | `YYZ` | `TORONTO PEARSON INTERNATIONAL AIRPORT` | black/red/white/silver |
| B05 | Cathay Pacific | Airbus A350-1000 | `HKG` | `HONG KONG INTERNATIONAL AIRPORT` | jade/teal/white/silver |
| B06 | EVA Air | Boeing 787-10 Dreamliner | `TPE` | `TAIWAN TAOYUAN INTERNATIONAL AIRPORT` | green/orange/white/silver |
| B07 | China Eastern Airlines | COMAC C919 | `PVG` | `SHANGHAI PUDONG INTERNATIONAL AIRPORT` | red/blue/white/silver |
| B08 | Japan Airlines | Airbus A350-1000 | `HND` | `TOKYO HANEDA AIRPORT` | red/white/black/silver |
| B09 | Korean Air | Boeing 787-10 Dreamliner | `ICN` | `SEOUL INCHEON INTERNATIONAL AIRPORT` | sky-blue/white/silver |
| B10 | Qantas | Boeing 787-9 Dreamliner | `SYD` | `SYDNEY KINGSFORD SMITH AIRPORT` | red/white/silver |
| B11 | Air New Zealand | Boeing 787-9 Dreamliner | `AKL` | `AUCKLAND AIRPORT` | black/white/silver |
| B12 | Etihad Airways | Airbus A350-1000 | `AUH` | `ZAYED INTERNATIONAL AIRPORT` | gold/cream/black/silver |
| C01 | Air China | Boeing 747-8 | `PEK` | `BEIJING CAPITAL INTERNATIONAL AIRPORT` | red/gold/white/silver |
| C02 | China Southern Airlines | Airbus A350-900 | `CAN` | `GUANGZHOU BAIYUN INTERNATIONAL AIRPORT` | blue/red/white/silver |
| C03 | Hainan Airlines | Boeing 787-9 Dreamliner | `HAK` | `HAIKOU MEILAN INTERNATIONAL AIRPORT` | red/gold/white/silver |
| C04 | China Airlines | Airbus A350-900 | `TPE` | `TAIWAN TAOYUAN INTERNATIONAL AIRPORT` | pink/blue/white/silver |
| C05 | Thai Airways | Boeing 777-300ER | `BKK` | `BANGKOK SUVARNABHUMI AIRPORT` | purple/gold/white/silver |
| C06 | Vietnam Airlines | Airbus A350-900 | `HAN` | `HANOI NOI BAI INTERNATIONAL AIRPORT` | teal/gold/white/silver |
| C07 | Malaysia Airlines | Airbus A350-900 | `KUL` | `KUALA LUMPUR INTERNATIONAL AIRPORT` | blue/red/white/silver |
| C08 | Garuda Indonesia | Boeing 777-300ER | `CGK` | `JAKARTA SOEKARNO-HATTA INTERNATIONAL AIRPORT` | blue/teal/white/silver |
| C09 | Royal Brunei Airlines | Boeing 787-8 Dreamliner | `BWN` | `BRUNEI INTERNATIONAL AIRPORT` | gold/white/blue/silver |
| C10 | Iberia | Airbus A350-900 | `MAD` | `MADRID BARAJAS AIRPORT` | red/yellow/white/silver |
| C11 | SWISS | Boeing 777-300ER | `ZRH` | `ZURICH AIRPORT` | red/white/silver |
| C12 | Finnair | Airbus A350-900 | `HEL` | `HELSINKI AIRPORT` | navy/white/silver |
| D01 | Virgin Atlantic | Airbus A350-1000 | `LHR` | `LONDON HEATHROW AIRPORT` | red/plum/white/silver |
| D02 | Aeromexico | Boeing 787-9 Dreamliner | `MEX` | `MEXICO CITY INTERNATIONAL AIRPORT` | navy/red/white/silver |
| D03 | LATAM Airlines | Boeing 787-9 Dreamliner | `SCL` | `ARTURO MERINO BENITEZ INTERNATIONAL AIRPORT` | blue/red/white/silver |
| D04 | SAS Scandinavian Airlines | Airbus A350-900 | `CPH` | `COPENHAGEN AIRPORT` | blue/white/silver |
| D05 | Saudia | Boeing 787-10 Dreamliner | `JED` | `KING ABDULAZIZ INTERNATIONAL AIRPORT` | green/blue/white/silver |
| D06 | Air India | Airbus A350-900 | `DEL` | `INDIRA GANDHI INTERNATIONAL AIRPORT` | red/gold/white/silver |
| D07 | LOT Polish Airlines | Boeing 787-9 Dreamliner | `WAW` | `WARSAW CHOPIN AIRPORT` | navy/red/white/silver |
| D08 | Austrian Airlines | Boeing 787-9 Dreamliner | `VIE` | `VIENNA INTERNATIONAL AIRPORT` | red/white/silver |
| D09 | Royal Jordanian | Boeing 787-8 Dreamliner | `AMM` | `QUEEN ALIA INTERNATIONAL AIRPORT` | royal purple/gold/cream/silver |
| D10 | Oman Air | Boeing 787-9 Dreamliner | `MCT` | `MUSCAT INTERNATIONAL AIRPORT` | teal/red/gold/white/silver |
| D11 | XiamenAir | Boeing 787-9 Dreamliner | `XMN` | `XIAMEN GAOQI INTERNATIONAL AIRPORT` | blue/sky-blue/white/silver |
| D12 | Philippine Airlines | Airbus A350-900 | `MNL` | `NINOY AQUINO INTERNATIONAL AIRPORT` | blue/red/yellow/white/silver |
| E01 | IndiGo | Airbus A321neo | `DEL` | `INDIRA GANDHI INTERNATIONAL AIRPORT` | blue/sky-blue/white/silver |
| E02 | Ryanair | Boeing 737 MAX 8-200 | `DUB` | `DUBLIN AIRPORT` | navy/yellow/white/silver |
| E03 | easyJet | Airbus A321neo | `LGW` | `LONDON GATWICK AIRPORT` | orange/white/black/silver |
| E04 | STARLUX Airlines | Airbus A350-900 | `TPE` | `TAIWAN TAOYUAN INTERNATIONAL AIRPORT` | bronze/black/cream/silver |
| E05 | Avianca | Boeing 787-8 Dreamliner | `BOG` | `EL DORADO INTERNATIONAL AIRPORT` | red/white/silver |
| E06 | Copa Airlines | Boeing 737 MAX 9 | `PTY` | `TOCUMEN INTERNATIONAL AIRPORT` | blue/white/silver |
| E07 | TAP Air Portugal | Airbus A330-900neo | `LIS` | `LISBON AIRPORT` | red/green/white/silver |
| E08 | AirAsia | Airbus A321neo | `KUL` | `KUALA LUMPUR INTERNATIONAL AIRPORT` | red/white/black/silver |
| E09 | JetBlue | Airbus A321neo | `JFK` | `JOHN F. KENNEDY INTERNATIONAL AIRPORT` | blue/sky-blue/white/silver |
| E10 | Azul Brazilian Airlines | Airbus A330-900neo | `VCP` | `VIRACOPOS INTERNATIONAL AIRPORT` | blue/sky-blue/yellow/green/silver |
| E11 | Egyptair | Boeing 787-9 Dreamliner | `CAI` | `CAIRO INTERNATIONAL AIRPORT` | blue/white/gold/silver |
| E12 | Asiana Airlines | Airbus A350-900 | `ICN` | `SEOUL INCHEON INTERNATIONAL AIRPORT` | purple/red/gold/white/silver |
| F01 | Frontier Airlines | Airbus A321neo | `DEN` | `DENVER INTERNATIONAL AIRPORT` | green/white/silver |
| F02 | Virgin Australia | Boeing 737 MAX 8 | `MEL` | `MELBOURNE AIRPORT` | red/white/silver |
| F03 | Shenzhen Airlines | Airbus A330-300 | `SZX` | `SHENZHEN BAO'AN INTERNATIONAL AIRPORT` | red/gold/white/silver |
| F04 | Sichuan Airlines | Airbus A350-900 | `TFU` | `CHENGDU TIANFU INTERNATIONAL AIRPORT` | red/blue/gold/white/silver |
| F05 | Juneyao Airlines | Boeing 787-9 Dreamliner | `PVG` | `SHANGHAI PUDONG INTERNATIONAL AIRPORT` | red/gold/white/silver |
| F06 | Spring Airlines | Airbus A320neo | `PVG` | `SHANGHAI PUDONG INTERNATIONAL AIRPORT` | green/yellow/white/silver |
| F07 | Hong Kong Airlines | Airbus A330-300 | `HKG` | `HONG KONG INTERNATIONAL AIRPORT` | red/gold/white/silver |
| F08 | Jetstar | Boeing 787-8 Dreamliner | `MEL` | `MELBOURNE AIRPORT` | orange/black/white/silver |
| F09 | Scoot | Boeing 787-9 Dreamliner | `SIN` | `SINGAPORE CHANGI AIRPORT` | yellow/black/white/silver |
| F10 | WestJet | Boeing 787-9 Dreamliner | `YYC` | `CALGARY INTERNATIONAL AIRPORT` | teal/blue/green/white/silver |
| F11 | TUI Airways | Boeing 787-9 Dreamliner | `MAN` | `MANCHESTER AIRPORT` | blue/red/white/silver |
| F12 | Spirit Airlines | Airbus A320neo | `FLL` | `FORT LAUDERDALE-HOLLYWOOD INTERNATIONAL AIRPORT` | yellow/black/silver |
| G01 | ITA Airways | Airbus A330-900neo | `FCO` | `ROME FIUMICINO AIRPORT` | blue/gold/white/silver |
| G02 | Aer Lingus | Airbus A321XLR | `DUB` | `DUBLIN AIRPORT` | green/white/silver |
| G03 | Norwegian | Boeing 737 MAX 8 | `OSL` | `OSLO GARDERMOEN AIRPORT` | red/white/charcoal/silver |
| G04 | Wizz Air | Airbus A321neo | `BUD` | `BUDAPEST FERENC LISZT INTERNATIONAL AIRPORT` | magenta/cyan/white/silver |
| G05 | Croatia Airlines | Airbus A220-300 | `ZAG` | `ZAGREB FRANJO TUDMAN AIRPORT` | blue/red/white/silver |
| G06 | Aegean Airlines | Airbus A321neo | `ATH` | `ATHENS INTERNATIONAL AIRPORT` | blue/white/silver |
| G07 | Aeroflot | Airbus A350-900 | `SVO` | `MOSCOW SHEREMETYEVO INTERNATIONAL AIRPORT` | blue/red/silver/white |
| G08 | Air Astana | Airbus A321LR | `ALA` | `ALMATY INTERNATIONAL AIRPORT` | sky-blue/gold/white/silver |
| G09 | Uzbekistan Airways | Boeing 787-8 Dreamliner | `TAS` | `TASHKENT INTERNATIONAL AIRPORT` | blue/green/white/silver |
| G10 | Azerbaijan Airlines | Boeing 787-8 Dreamliner | `GYD` | `HEYDAR ALIYEV INTERNATIONAL AIRPORT` | blue/red/white/silver |
| G11 | Gulf Air | Boeing 787-9 Dreamliner | `BAH` | `BAHRAIN INTERNATIONAL AIRPORT` | gold/white/silver |
| G12 | EL AL | Boeing 787-9 Dreamliner | `TLV` | `BEN GURION AIRPORT` | blue/white/silver |
| H01 | Air Tahiti Nui | Boeing 787-9 Dreamliner | `PPT` | `FA'A'A INTERNATIONAL AIRPORT` | ocean-blue/turquoise/white/silver |
| H02 | Fiji Airways | Airbus A350-900 | `NAN` | `NADI INTERNATIONAL AIRPORT` | brown/black/white/turquoise/silver |
| H03 | Air Mauritius | Airbus A350-900 | `MRU` | `SIR SEEWOOSAGUR RAMGOOLAM INTERNATIONAL AIRPORT` | red/blue/white/silver |
| H04 | Air Seychelles | Airbus A320neo | `SEZ` | `SEYCHELLES INTERNATIONAL AIRPORT` | blue/green/white/silver |
| H05 | Caribbean Airlines | Boeing 737 MAX 8 | `POS` | `PIARCO INTERNATIONAL AIRPORT` | teal/red/white/silver |
| H06 | Bahamasair | Boeing 737-700 | `NAS` | `LYNDEN PINDLING INTERNATIONAL AIRPORT` | turquoise/yellow/white/silver |
| H07 | Cayman Airways | Boeing 737 MAX 8 | `GCM` | `OWEN ROBERTS INTERNATIONAL AIRPORT` | red/blue/white/silver |
| H08 | Maldivian | Airbus A320 | `MLE` | `VELANA INTERNATIONAL AIRPORT` | blue/turquoise/white/silver |
| H09 | SriLankan Airlines | Airbus A330-300 | `CMB` | `BANDARANAIKE INTERNATIONAL AIRPORT` | blue/green/orange/white/silver |
| H10 | Air Malta | Airbus A320neo | `MLA` | `MALTA INTERNATIONAL AIRPORT` | red/white/blue/silver |
| H11 | Cyprus Airways | Airbus A220-300 | `LCA` | `LARNACA INTERNATIONAL AIRPORT` | green/white/silver |
| H12 | Corsair | Airbus A330-900neo | `ORY` | `PARIS ORLY AIRPORT` | blue/white/silver |
| I01 | Pakistan International Airlines | Boeing 777-300ER | `ISB` | `ISLAMABAD INTERNATIONAL AIRPORT` | green/white/gold/silver |
| I02 | Biman Bangladesh Airlines | Boeing 787-9 Dreamliner | `DAC` | `HAZRAT SHAHJALAL INTERNATIONAL AIRPORT` | green/red/white/silver |
| I03 | MIAT Mongolian Airlines | Boeing 787-9 Dreamliner | `UBN` | `CHINGGIS KHAAN INTERNATIONAL AIRPORT` | blue/red/white/silver |
| I04 | Buddha Air | ATR 72-500 | `KTM` | `TRIBHUVAN INTERNATIONAL AIRPORT` | red/yellow/white/silver |
| I05 | Drukair | Airbus A320neo | `PBH` | `PARO INTERNATIONAL AIRPORT` | orange/yellow/white/silver |
| I06 | Air Cambodia | Airbus A320 | `KTI` | `TECHO INTERNATIONAL AIRPORT` | purple/gold/white/silver |
| I07 | Lao Airlines | Airbus A320 | `VTE` | `WATTAY INTERNATIONAL AIRPORT` | blue/gold/white/silver |
| I08 | Myanmar Airways International | Airbus A320 | `RGN` | `YANGON INTERNATIONAL AIRPORT` | blue/red/white/silver |
| I09 | Avia Traffic Company | Boeing 737-400 | `FRU` | `MANAS INTERNATIONAL AIRPORT` | red/blue/white/silver |
| I10 | Somon Air | Boeing 737-800 | `DYU` | `DUSHANBE INTERNATIONAL AIRPORT` | blue/green/gold/white/silver |
| I11 | Turkmenistan Airlines | Boeing 777-200LR | `ASB` | `ASHGABAT INTERNATIONAL AIRPORT` | green/white/gold/silver |
| I12 | Air Koryo | Tupolev Tu-204 | `FNJ` | `PYONGYANG SUNAN INTERNATIONAL AIRPORT` | red/blue/white/silver |
| J01 | Mahan Air | Airbus A340-600 | `IKA` | `TEHRAN IMAM KHOMEINI INTERNATIONAL AIRPORT` | blue/white/silver |
| J02 | Iraqi Airways | Boeing 787-8 Dreamliner | `BGW` | `BAGHDAD INTERNATIONAL AIRPORT` | green/white/gold/silver |
| J03 | Kuwait Airways | Airbus A330-800neo | `KWI` | `KUWAIT INTERNATIONAL AIRPORT` | blue/white/silver |
| J04 | Middle East Airlines | Airbus A321neo | `BEY` | `BEIRUT-RAFIC HARIRI INTERNATIONAL AIRPORT` | cedar-green/red/white/silver |
| J05 | FlyOne Armenia | Airbus A320 | `EVN` | `ZVARTNOTS INTERNATIONAL AIRPORT` | purple/orange/white/silver |
| J06 | Georgian Airways | Boeing 737-800 | `TBS` | `TBILISI INTERNATIONAL AIRPORT` | red/white/silver |
| J07 | Kam Air | Airbus A340-300 | `KBL` | `KABUL INTERNATIONAL AIRPORT` | orange/blue/white/silver |
| J08 | Yemenia | Airbus A320 | `ADE` | `ADEN INTERNATIONAL AIRPORT` | red/blue/white/silver |
| J09 | Syrian Air | Airbus A320 | `DAM` | `DAMASCUS INTERNATIONAL AIRPORT` | green/blue/white/silver |
| J10 | Pegasus Airlines | Airbus A321neo | `SAW` | `ISTANBUL SABIHA GOKCEN INTERNATIONAL AIRPORT` | yellow/red/white/silver |
| J11 | Arkia | Airbus A321LR | `TLV` | `BEN GURION AIRPORT` | orange/blue/white/silver |
| J12 | flynas | Airbus A320neo | `RUH` | `KING KHALID INTERNATIONAL AIRPORT` | blue/green/white/silver |
| K01 | Brussels Airlines | Airbus A330-300 | `BRU` | `BRUSSELS AIRPORT` | red/blue/white/silver |
| K02 | Luxair | Boeing 737 MAX 8 | `LUX` | `LUXEMBOURG AIRPORT` | blue/red/white/silver |
| K03 | TAROM | Boeing 737-800 | `OTP` | `BUCHAREST HENRI COANDA INTERNATIONAL AIRPORT` | blue/white/silver |
| K04 | Bulgaria Air | Airbus A220-300 | `SOF` | `SOFIA AIRPORT` | red/green/white/silver |
| K05 | Air Serbia | Airbus A330-200 | `BEG` | `BELGRADE NIKOLA TESLA AIRPORT` | blue/red/white/silver |
| K06 | Air Albania | Boeing 737-800 | `TIA` | `TIRANA INTERNATIONAL AIRPORT` | red/black/white/silver |
| K07 | Smartwings | Boeing 737 MAX 8 | `PRG` | `PRAGUE VACLAV HAVEL AIRPORT` | orange/blue/white/silver |
| K08 | Icelandair | Boeing 737 MAX 8 | `KEF` | `KEFLAVIK INTERNATIONAL AIRPORT` | navy/yellow/white/silver |
| K09 | airBaltic | Airbus A220-300 | `RIX` | `RIGA INTERNATIONAL AIRPORT` | lime-green/white/silver |
| K10 | Belavia | Boeing 737 MAX 8 | `MSQ` | `MINSK NATIONAL AIRPORT` | blue/green/white/silver |
| K11 | HiSky | Airbus A321LR | `RMO` | `CHISINAU INTERNATIONAL AIRPORT` | purple/yellow/white/silver |
| K12 | SkyUp Airlines | Boeing 737-800 | `KBP` | `BORYSPIL INTERNATIONAL AIRPORT` | orange/blue/white/silver |
| L01 | Aerolíneas Argentinas | Airbus A330-200 | `EZE` | `EZEIZA INTERNATIONAL AIRPORT` | sky-blue/white/silver |
| L02 | Boliviana de Aviación | Boeing 737-800 | `VVI` | `VIRU VIRU INTERNATIONAL AIRPORT` | blue/red/yellow/white/silver |
| L03 | JetSMART Peru | Airbus A320neo | `LIM` | `JORGE CHAVEZ INTERNATIONAL AIRPORT` | indigo/orange/white/silver |
| L04 | Surinam Airways | Boeing 737-800 | `PBM` | `JOHAN ADOLF PENGEL INTERNATIONAL AIRPORT` | green/red/white/silver |
| L05 | Conviasa | Airbus A340-600 | `CCS` | `SIMON BOLIVAR INTERNATIONAL AIRPORT` | yellow/blue/red/white/silver |
| L06 | Arajet | Boeing 737 MAX 8 | `SDQ` | `LAS AMERICAS INTERNATIONAL AIRPORT` | green/blue/white/silver |
| L07 | interCaribbean Airways | Embraer ERJ145 | `PLS` | `PROVIDENCIALES INTERNATIONAL AIRPORT` | turquoise/orange/white/silver |
| L08 | Liat Air | Embraer ERJ145 | `ANU` | `V.C. BIRD INTERNATIONAL AIRPORT` | blue/green/yellow/white/silver |
| L09 | SKY Airline Chile | Airbus A320neo | `SCL` | `ARTURO MERINO BENITEZ INTERNATIONAL AIRPORT` | magenta/purple/white/silver |
| L10 | Porter Airlines | Embraer E195-E2 | `YTZ` | `BILLY BISHOP TORONTO CITY AIRPORT` | navy/white/gold/silver |
| L11 | Breeze Airways | Airbus A220-300 | `CHS` | `CHARLESTON INTERNATIONAL AIRPORT` | blue/teal/white/silver |
| L12 | Volaris | Airbus A320neo | `GDL` | `GUADALAJARA INTERNATIONAL AIRPORT` | purple/pink/white/silver |
| M01 | Ethiopian Airlines | Airbus A350-900 | `ADD` | `ADDIS ABABA BOLE INTERNATIONAL AIRPORT` | green/yellow/red/white/silver |
| M02 | Kenya Airways | Boeing 787-8 Dreamliner | `NBO` | `JOMO KENYATTA INTERNATIONAL AIRPORT` | red/black/white/silver |
| M03 | South African Airways | Airbus A330-300 | `JNB` | `O.R. TAMBO INTERNATIONAL AIRPORT` | blue/red/green/yellow/white/silver |
| M04 | Royal Air Maroc | Boeing 787-9 Dreamliner | `CMN` | `CASABLANCA MOHAMMED V INTERNATIONAL AIRPORT` | red/green/white/silver |
| M05 | Air Algérie | Airbus A330-200 | `ALG` | `ALGIERS HOUARI BOUMEDIENE AIRPORT` | red/green/white/silver |
| M06 | Tunisair | Airbus A320neo | `TUN` | `TUNIS-CARTHAGE INTERNATIONAL AIRPORT` | red/white/silver |
| M07 | Air Tanzania | Boeing 787-8 Dreamliner | `DAR` | `JULIUS NYERERE INTERNATIONAL AIRPORT` | blue/green/yellow/white/silver |
| M08 | Air Peace | Boeing 777-300 | `LOS` | `MURTALA MUHAMMED INTERNATIONAL AIRPORT` | teal/white/silver |
| M09 | Africa World Airlines | Embraer ERJ145 | `ACC` | `KOTOKA INTERNATIONAL AIRPORT` | red/blue/white/silver |
| M10 | Air Senegal | Airbus A330-900neo | `DSS` | `BLAISE DIAGNE INTERNATIONAL AIRPORT` | green/yellow/red/white/silver |
| M11 | RwandAir | Airbus A330-300 | `KGL` | `KIGALI INTERNATIONAL AIRPORT` | blue/yellow/white/silver |
| M12 | TAAG Angola Airlines | Boeing 777-300ER | `LAD` | `QUATRO DE FEVEREIRO INTERNATIONAL AIRPORT` | red/black/white/silver |
| N01 | Uganda Airlines | Airbus A330-800neo | `EBB` | `ENTEBBE INTERNATIONAL AIRPORT` | red/yellow/black/white/silver |
| N02 | Camair-Co | Boeing 737-700 | `DLA` | `DOUALA INTERNATIONAL AIRPORT` | green/red/yellow/white/silver |
| N03 | Air Côte d'Ivoire | Airbus A320neo | `ABJ` | `FELIX-HOUPHOUET-BOIGNY INTERNATIONAL AIRPORT` | orange/green/white/silver |
| N04 | FlyNamibia | Embraer ERJ145 | `WDH` | `HOSEA KUTAKO INTERNATIONAL AIRPORT` | blue/red/yellow/white/silver |
| N05 | Air Zimbabwe | Embraer ERJ145 | `HRE` | `ROBERT GABRIEL MUGABE INTERNATIONAL AIRPORT` | green/yellow/red/white/silver |
| N06 | LAM Mozambique Airlines | Boeing 737-700 | `MPM` | `MAPUTO INTERNATIONAL AIRPORT` | red/green/black/white/silver |
| N07 | Air Botswana | Embraer E170 | `GBE` | `SIR SERETSE KHAMA INTERNATIONAL AIRPORT` | blue/white/silver |
| N08 | Madagascar Airlines | Embraer E190 | `TNR` | `IVATO INTERNATIONAL AIRPORT` | red/green/white/silver |
| N09 | Cabo Verde Airlines | Boeing 737 MAX 8 | `SID` | `AMILCAR CABRAL INTERNATIONAL AIRPORT` | blue/yellow/red/white/silver |
| N10 | Mauritania Airlines | Embraer E175 | `NKC` | `NOUAKCHOTT-OUMTOUNSY INTERNATIONAL AIRPORT` | green/gold/white/silver |
| N11 | ASKY Airlines | Boeing 737-800 | `LFW` | `LOME-TOKOIN INTERNATIONAL AIRPORT` | blue/gold/white/silver |
| N12 | Ceiba Intercontinental | Boeing 737-800 | `SSG` | `MALABO INTERNATIONAL AIRPORT` | green/red/white/silver |
| S01 | ANA Star Wars R2-D2 Jet | Boeing 787-9 Dreamliner | `HND` | `TOKYO HANEDA AIRPORT` | ANA blue/white/silver |
| S02 | EVA Air Hello Kitty Jet | Boeing 777-300ER | `TPE` | `TAIWAN TAOYUAN INTERNATIONAL AIRPORT` | pastel pink/green/white/silver |
| S03 | WestJet Winter Magic Plane | Boeing 737-800 | `YYC` | `CALGARY INTERNATIONAL AIRPORT` | ice blue/white/silver |
| S04 | Alaska Airlines Star Wars Galaxy's Edge | Boeing 737-800 | `SEA` | `SEATTLE-TACOMA INTERNATIONAL AIRPORT` | black/blue/white/silver |
| S05 | Brussels Airlines Tintin Rackham | Airbus A320 | `BRU` | `BRUSSELS AIRPORT` | red/white/black/silver |
| S06 | Air New Zealand Hobbit Jet | Boeing 777-300ER | `AKL` | `AUCKLAND AIRPORT` | black/gold/white/silver |
| S07 | JetBlue Nintendo Cloudtop Cruiser | Airbus A320 | `JFK` | `JOHN F. KENNEDY INTERNATIONAL AIRPORT` | blue/sky-blue/white/silver |
| S08 | China Airlines Pikachu Jet CI | Airbus A321neo | `TPE` | `TAIWAN TAOYUAN INTERNATIONAL AIRPORT` | yellow/blue/white/silver |
| S09 | Scoot Yellow Entertainment Jet | Boeing 787-9 Dreamliner | `SIN` | `SINGAPORE CHANGI AIRPORT` | yellow/blue/white/silver |
| S10 | JAL Disney Resort Jet | Boeing 767-300ER | `HND` | `TOKYO HANEDA AIRPORT` | red/yellow/blue/white/silver |
| S11 | Finnair Marimekko | Airbus A350-900 | `HEL` | `HELSINKI AIRPORT` | navy/black/white/silver |
| S12 | Qantas Indigenous Art | Boeing 787-9 Dreamliner | `SYD` | `SYDNEY KINGSFORD SMITH AIRPORT` | ochre/red/black/white/silver |
| T01 | Brussels Airlines Tomorrowland Amare | Airbus A320 | `BRU` | `BRUSSELS AIRPORT` | purple/orange/teal/silver |
| T02 | Brussels Airlines Smurfs Aerosmurf | Airbus A320 | `BRU` | `BRUSSELS AIRPORT` | blue/white/silver |
| T03 | Etihad Manchester City | Boeing 787-9 Dreamliner | `AUH` | `ZAYED INTERNATIONAL AIRPORT` | sky-blue/navy/white/silver |
| T04 | Qatar Airways Paris Saint-Germain | Boeing 777-300ER | `DOH` | `HAMAD INTERNATIONAL AIRPORT` | burgundy/navy/red/white/silver |
| T05 | Emirates Expo 2020 Dubai | Airbus A380 | `DXB` | `DUBAI INTERNATIONAL AIRPORT` | red/green/blue/yellow/silver |
| T06 | ANA C-3PO Jet | Boeing 777-200ER | `HND` | `TOKYO HANEDA AIRPORT` | gold/blue/white/silver |
| T07 | EVA Air Bad Badtz-Maru Jet | Boeing 777-300ER | `TPE` | `TAIWAN TAOYUAN INTERNATIONAL AIRPORT` | black/sky-blue/pink/white/silver |
| T08 | T'way Yellow Entertainment Jet | Boeing 737-800 | `ICN` | `SEOUL INCHEON INTERNATIONAL AIRPORT` | yellow/red/white/silver |
| T09 | Skymark Mascot Jet | Boeing 737-800 | `HND` | `TOKYO HANEDA AIRPORT` | yellow/blue/white/silver |
| T10 | AIRDO Rokon Jet | Boeing 767-300 | `CTS` | `NEW CHITOSE AIRPORT` | blue/white/silver |
| T11 | Alaska Airlines Disneyland Resort | Boeing 737-900ER | `SEA` | `SEATTLE-TACOMA INTERNATIONAL AIRPORT` | navy/yellow/red/white/silver |
| T12 | China Eastern Shanghai Disney Resort | Airbus A330-300 | `PVG` | `SHANGHAI PUDONG INTERNATIONAL AIRPORT` | red/blue/yellow/white/silver |

## UI Overlay Plan

All UI elements should be composited locally after background generation and border composition. Current final front-card script:
- `/Users/guoyu/Documents/Airplane/scripts/composite_final_front_cards.py`
- Final output: `/Users/guoyu/Documents/Airplane/assets/card-front-final/`

General UI style:
- UI should feel naturally printed into the sky/artwork, not placed inside heavy panels.
- Do not use a background panel behind the top-left airline identity.
- Do not use text shadows for the top-left identity or lower-left footer.
- Fixed UI text, logos, flags, badges, and footer copy must be composited locally, never generated by the image model.

Top-left identity:
- Placement anchors are relative to the final `1484 x 1060 px` card after border composition.
- Airline icon source: use SVGs from `/Users/guoyu/Documents/Airplane/assets/ui/airline-svg/`, converted locally to PNG through ImageMagick.
- Airline SVG mapping source: `/Users/guoyu/Documents/Airplane/assets/ui/airline-svg/README.md`.
- Airline source PNGs: Airhex tail logos from `https://airhex.com/images/airline-logos/tail/{airline-slug}.png`, stored in `/Users/guoyu/Documents/Airplane/assets/ui/airline-icons/` as `*-tail-logo.png`.
- Do not use Airhex `tail-left` assets for UI logos; those are tailfin images, not tail logos.
- Airline SVG redraw rule: generate tangram-style vector marks from the Airhex tail-logo PNGs, not pixel-grid samples. Preserve each airline's tail silhouette and dominant color rhythm, but rebuild the mark as small non-uniform quarter-split triangular or quadrilateral pieces clipped to the source silhouette. Vary piece sizes and angles so the mark does not look like an even grid. Remove Airhex watermark noise and tiny bitmap fragments. The result should feel like intentional geometric SVG artwork: more abstract than a traced logo, still specific enough to read as the airline identity at the `102 x 102 px` UI size.
- Airline icon display box: `102 x 102 px`, placed at approximately `x=84`, `y=68` (`ART_X + 42`, `ART_Y + 38`).
- Airline name content: `{airline English name}`.
- Local-language line content: `/ {airline name in the airline's home-country language}`.
- Country line content: `{country English name} / {country name in the country's own language}`.
- Special livery/collaboration cards still use the operating airline identity in the top-left UI, not the collaboration theme name.
- Airline name font: `Optima.ttc`, size `48 px`, white at about 93% opacity.
- Local-language line font: `/System/Library/Fonts/Supplemental/Arial Unicode.ttf`, size `28 px`, white at about 89% opacity.
- Country line font: render `{country English name}` in the same font family as the airline English name, `Optima.ttc`, size `22 px`, white at about 89% opacity. Render the slash and `{country name in the country's own language}` in `/System/Library/Fonts/Supplemental/Arial Unicode.ttf`, size `22 px`, white at about 89% opacity.
- Text start x: approximately `200 px` (`ART_X + 158`).
- Title y: approximately `72 px`; subtitle y: approximately `126 px`.
- Flag source: `/Users/guoyu/Documents/Airplane/assets/ui/country-svg/`, SVG converted locally to PNG.
- Flag mapping source: `/Users/guoyu/Documents/Airplane/assets/ui/country-svg/README.md`.
- Flag display size: `34 x 24 px`.
- Country row layout: draw the flag and country text as one horizontal row, with a `12 px` gap.
- Country row x starts at the title text x (`ART_X + 158`), and the flag plus country text are vertically center-aligned to the same row center.

Top-right alliance:
- Alliance source: `/Users/guoyu/Documents/Airplane/assets/ui/alliance-svg/`, SVG converted locally to PNG.
- Alliance mapping source: `/Users/guoyu/Documents/Airplane/assets/ui/alliance-svg/README.md`.
- Preserve the alliance badge's own designed background; do not strip it to a transparent white symbol unless explicitly requested.
- Alliance display size: `100 x 100 px`.
- Alliance badge is placed close to the top-right inside the artwork opening at approximately `x=1330`, `y=44` (`ART_X + ART_W - 116`, `ART_Y + 14`).
- Apply only a small soft drop shadow to separate the badge from the sky.

Lower-left footer:
- Footer text is intentionally small, similar to Pokemon TCG illustrator/collector text scale.
- Font: Arial for both footer lines.
- Footer color: muted gray, approximately `rgba(198, 204, 212, 0.87)`.
- Footer position: approximately `x=70`, first line y around `980`.
- First line text: `Illus. Yu Guo with Codex.`
- Second line uses a small rectangular set badge plus the card number/date.
- Set badge: `30 x 18 px` rounded rectangle, dark translucent fill, muted-gray outline.
- Badge letter uses Arial Bold, size `13 px`, fitted tightly inside the rectangle.
- Badge letter and series text use the same muted gray as the footer text.
- Series text format: `01/12  @2026.05` for A01 through `12/12  @2026.05` within each set; the set letter appears only inside the badge.

Current front-card build sequence:
1. Run `/Users/guoyu/Documents/Airplane/scripts/generate_front_background_prompts.py`.
2. For each card, check whether the expected background PNG already exists in `/Users/guoyu/Documents/Airplane/assets/card-front-backgrounds/`.
3. If a card has no background PNG, use `imagegen` with its generated prompt file in `/Users/guoyu/Documents/Airplane/assets/card-front-background-prompts/` to generate the pure background artwork first. The prompt file is the source of truth for the image generation request.
4. Save each selected background PNG to `/Users/guoyu/Documents/Airplane/assets/card-front-backgrounds/` using the filename listed in the prompt queue README.
5. Run `/Users/guoyu/Documents/Airplane/scripts/composite_final_front_cards.py`.
6. The compositing script scales each background into the shared rounded opening, applies the deterministic border and UI, and writes final front cards to `/Users/guoyu/Documents/Airplane/assets/card-front-final/`.
7. Do not generate contact sheets or intermediate bordered-only cards as part of the normal build.

## UI Asset Source Plan

Asset directories:
- `/Users/guoyu/Documents/Airplane/assets/ui/alliance-svg/`: stores one SVG per alliance category; `README.md` maps card IDs to alliance SVGs.
- `/Users/guoyu/Documents/Airplane/assets/ui/country-svg/`: stores one SVG per country or region flag; `README.md` maps card IDs to country SVGs.
- `/Users/guoyu/Documents/Airplane/assets/ui/airline-icons/`: stores downloaded Airhex tail logo PNGs, named `*-tail-logo.png`.
- `/Users/guoyu/Documents/Airplane/assets/ui/airline-svg/`: stores SVG UI logos generated from `airline-icons`; `README.md` maps card IDs to airline SVGs.

Generation workflow for a new card:
1. Look up the card ID in the `README.md` mapping files inside `alliance-svg`, `country-svg`, and `airline-svg`.
2. If an alliance or country SVG is missing, generate the shared SVG once and update the relevant README mapping.
3. If an airline SVG is missing, first download the Airhex tail logo from `https://airhex.com/images/airline-logos/tail/{airline-slug}.png` into `airline-icons`, then generate the corresponding SVG in `airline-svg` and update the README mapping.
4. If the Airhex tail logo download returns 404 or otherwise fails, generate a fallback SVG tail logo directly and update the README mapping.

Installed tool:
- ImageMagick is available at `/opt/miniconda3/bin/magick`.

## Current Cleanup State

Removed:
- old vertical card set
- old contact sheets
- old prompt iteration files
- old UI overlay experiments and sample scripts
- empty prompt/UI folders

Kept:
- 84 final background images
- final card back
- final landscape template in the generated front-background folder
- final card-back prompt in the generated card-back folder
- this project summary
