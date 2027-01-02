# BOOMROX

A groovebox for playing boombap and lofi live on the M-VAVE FM-1. Violet, orange and cream; the lettering is Fredoka and Bangers (OFL 1.1).
Version 1.0.0 is 0.4.3, which has been tried on a real FM-1, with its final number. CPU PEAK and DROPOUTS are on GLO, twice.

It is ROXTECH 1.6.1 with the same architecture and handling: what was SYNTH is **PADS**, LOOPS are melodic loops to chop, and every sound is new.

## What is not ROXTECH's

- **PADS** (`app/synth.h`): 20 sounds, recorded tones (`samples/tones`) and struck FM, pads first and then keys. Two-part ones play something softly on top of the chord by themselves.
- **DRUMS** (`app/drums.h`): eight kits of rims, shakers and soft kicks, whole (black 10), each with its swing and how late its rim comes. They come from `samples/drums/kits.json`.
- **BASS**: UPRIGHT is a recorded double bass; MOOG, 808, DUSTY and ORGAN are new.
- **LAYERS**: VINYL, TAPE, RAIN and STREET.
- **LOFI** (`app/lofi.h`, ENV twice): the whole mix through a machine: WOW, CRUSH, TAPE, DULL, SQUASH, PUMP (the sidechain, `glue_side()`), AGE, NOISE; five to start from. At 0 it costs nothing.
  Its curves have no corner and its compressor hears little of the bass, so that it is warm and not harsh; the mix leaves room under the last limiter.
- **LOOPS** (`app/breaks.h`): eight loops with no drums, each kept at its own rate (`BREAKS[].rate`) and with its key, so that `brk_auto()` takes it to the song's. The chops begin on its notes (`CUTS` in `app/tools/samples.py`, from `sketch/gen_cuts.py`). A chop sounds while its key
  is down, or for its LENGTH, and then fades (RELEASE). Chops and loop are read by `brk_head()`, at their own pitch and in the song's time:
  when the two have drifted some 15 ms apart it jumps to the likest place near the right one, in a crossfade of 10 ms.
- **The samples** (ARP): two banks of eleven (OCT - and +), real recordings, each at its own rate, read with a curve through four points. A song may bring three, in the samples' loop.
- **Twelve songs** (`app/songs.h`, written by `sketch/gen_songs.py`), in seven scales.
- **The look** (`app/look.h`, `app/scenes.h`): four skaters on a bench at sunset; a bomb for a sign.
- Its own save marks and package identity: it neither reads nor recognises what ROXTECH or ROXDRUM saved.

## What it keeps

Everything else: LIVE, build-ups, the looper, SEQ's four versions, sixteen effects, GLUE, mixer, EQ, envelope and LFO (one page now, on LFO), six projects, MIDI clock, the legend on GLO. The manual,
`docs/BOOMROX-manual.pdf`, has every page and control.

- **Sound first**: the sound is worked out in the interrupt and the picture in what is left. A strip of the screen is drawn only when something on it has changed. A guard measures every
  audio block: when one takes nearly all its time, or 85 % on average, the notes on top get fewer, then the dearest effects fade out. GLO, last page: CPU, DROPOUTS, GUARD, HITS.
- The program area goes up to 0xDC000 (`app_end`): 880,572 B. The saves begin there.
- What the FM-1's build refuses and the simulator does not: a constant that reads as a register's address (0x10000..), `memmove`, `strcmp` and anything else outside
  memcpy / memset / memcmp, and 64-bit division or float conversion.

## Building

`app/` on fm1-base at commit `a62027d` (`base/`, beside it). Simulator: `base/.venv/bin/python base/tools/build.py app --host`, then `app/build/host/boomrox_host SCRIPT OUTDIR`; the tests
are `app/tests/*.txt`. Browser: `--web` (Emscripten), copied to `prebuilt/emu`. Firmware: `--release VERSION`, or GitHub's workflow.
The sounds: `sketch/gen_drums.py`, `gen_tones.py`, `gen_real.py`, `gen_sounds.py`. The manual: `docs/manual/manual.py`. The lettering and the signs: `sketch/gen_letters.py`.

## Credits and licence

BOOMROX is made from ROXTECH 1.6.1 and ROXDRUM 1.9.9, which is a modified MemCard 1.0.2, by alb:bis (https://github.com/alb-bis/MemCard), changed in December 2026; it is not an official MemCard
release. It is built on fm1-base (Charles Vestal and others) and felucca-bsp (Leo Kuroshita, Hügelton Instruments). How LOOPS is played follows CHOPPAH, by Laurens Profittlich. The recordings,
the lettering and the ideas: `samples/CREDITS.md`. GPL-3.0-only, see LICENSE. Not affiliated with M-VAVE.
