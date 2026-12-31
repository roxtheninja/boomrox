# Sample origins

Every sound here was made for BOOMROX by the scripts in `sketch/`, from recordings published under open licences or from nothing. No record, sample pack, video or other firmware's
sample is in it. All of them were cut, retuned, pressed and turned into 16-bit files at a low rate.

| Files | Made from | By | Licence |
| --- | --- | --- | --- |
| `drums/`, `loops/` (`gen_drums.py`) | Virtuosity Drums: kick, cross-stick on the snare and on the tom, snare (DUST), shaker, hats, ride | played by Austin McMahon, recorded at Virtuosity Musical Instruments, Boston; Versilian Studios | CC0 1.0 |
| `drums/`, `loops/`: the claps | Versilian Community Sample Library (VCSL) | Versilian Studios | CC0 1.0 |
| `tones/wurli_*` (`gen_tones.py`) | Greg Sullivan E-Pianos: Wurlitzer EP200 | **Greg Sullivan** (http://www.sullivang.net/), mapped by kinwie | **CC BY 3.0** (https://creativecommons.org/licenses/by/3.0/); changed: cut, retuned, filtered |
| `tones/cloud_*`, `warm_*`, `aah_*` | pads built by the script, from the sources of this table | BOOMROX | as their sources |
| `tones/piano_*`, `vibes_*`, `strum_*` | VCSL: Knight upright piano, vibraphone, Strumstick | Versilian Studios | CC0 1.0 |
| `tones/bass_*` | Meatbass, a double bass played with the fingers | Karoryfer Samples | CC0 1.0 |
| `fx/northwind`, `thesun`, `stronger`, `traveler`, `warmcloak` (`gen_voices.py`) | voice-zero: Alana Jordan and Alan Davis Drake reading "The North Wind and the Sun" for LibriVox | the readers; collected by owentyme (https://github.com/owentyme/voice-zero) | public domain, CC0 1.0 |
| `fx/aah`, `fx/stab` (`gen_chill.py`) | our own `tones/aah_*` and `tones/wurli_*` (Greg Sullivan, above) | BOOMROX | as their sources |
| the other `fx/` (`gen_sounds.py`, `gen_chill.py`) | sines and noise | BOOMROX | GPL-3.0-only |

## Ideas

- The reference for the sound is MT4, by Exsiderurgica (https://exsiderurgica.github.io/turing-groovebox-site/mt4/). No code or sound of it is used: it is not published with a
  licence that allows it.
- A sequence that drifts and can be held is the idea of the Turing Machine, by Music Thing Modular. No code of it is here.
- How LOOPS is played follows CHOPPAH, by Laurens Profittlich (https://github.com/profikid/fm1-break-choppah, MPL-2.0). None of its code or samples is here.
- The look owes ideas to AFFINE (InigoHernandez), JIANT FM (juanjiant-bit) and Mutable Dreams (Kid Bunka). None of their code or drawings is here.

## Lettering

`app/letters.h`, `app/loader/ldr_screen.c`, the emulator's page and the manual: Fredoka, Copyright 2016 The Fredoka Project Authors (https://github.com/hafontia/Fredoka-One), and Bangers,
Copyright 2010 The Bangers Project Authors (https://github.com/googlefonts/bangers), both SIL Open Font License 1.1 (https://openfontlicense.org), made a little narrower by
`sketch/narrow.py` and drawn by `sketch/gen_letters.py`.
