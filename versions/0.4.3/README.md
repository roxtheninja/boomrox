# BOOMROX 0.4.3

Tried on a real FM-1: installed from the official V15 and from MemCard, and left again for them.

FX:

- Corrected: with FX opened from an engine and an effect on several tracks, a tap on its key took it off that engine only (TAPE STOP on all the tracks, from BASS: only BASS was freed). Now a tap on a lit effect puts it out on every track it had, for all sixteen.
- Tracks given with the black keys stay with the effect while the page is open: off and on again, it goes to the same ones.

With 0.4.2, which has been played on an FM-1 (GUARD at 0, one dropout that was not heard):

More room on the FM-1. 0.4.1 has been played on one: about 75 % of the processor, 80 to 83 % with LOWPASS on every track, no dropouts, but GUARD had to step in.

- The same sound for less work: the reverb, the sends, LOWPASS and the idle tracks take 8 to 10 % fewer instructions in the simulator, and a take through most of the effects is the same to the bit as in 0.4.1. To be confirmed on the device.
- No sound, loop or song has been changed.

With 0.4.1:

For the FM-1 itself. On a real one, 0.4.0 took 51 % of the processor stopped and about 160 % playing, and the sound broke up.

- The whole sound engine now runs from the chip's fast memory instead of its flash. It is the likely cause of the overload, and it is to be confirmed on the device.
- A loop that is not heard, because only its chops play, is no longer worked out.
- No sound, loop or song has been changed.

With 0.4.0:

LOOPS, eight to chop:

- New: KEYS (electric piano, 16 chops of its own), FELT (felt piano, 16), FLUTE (13) and SOUL (electric guitar, 11), from CC0 recordings. Keys left over give the first chops an octave down.
- BOSSA is gone. KEYS takes its place: Spray Can, and any project saved with BOSSA, now has KEYS.
- The program may now be longer (up to 880,572 B); the saves stay where they were.

With 0.3.4:

LOOPS, each key its own chop:

- Corrected: a chop tapped while another key was still down gave the first one again. Now the last key is the one that sounds, and a tap lasts as long as it was held though it had to wait for the grid.
- The sixteen chops of each loop begin on its notes, not at equal parts: none is silence or the tail of the one before. Guitar has 14 different ones, vibes and sax 9; their last keys are the first ones an octave down.
- A take of chops recorded with an earlier version keeps its keys and its rhythm, but some chops begin elsewhere in the loop.

With 0.3.3:

Corrected: OCT - and OCT + on LOOPS moved the pads. Now they move the loop, an octave, and each engine only from its own page.

With 0.3.2:

Spray Can is the song it starts with, always, until a project is saved. Golden Hour takes its place among the others.

With 0.3.1:

Corrected: on DRUMS, SEL tapped (and not held) and black 9 copied the bar instead of changing the effect. Held or tapped, SEL now does the same there, and with the black keys of PADS and BASS.

What came with 0.3.0:

- **PADS and BASS** have a piano under the fingers: every key, white or black, is its own note, and REC keeps it. The ones in the scale are lit. What the black keys did is with SEL. To have the white ones in the scale, as before: SEQ, black 10.
- **DRUMS** go through CLEAN, KNOCK, TAPE, SAMPLER or ROOM, with any kit and while they play: SEL + black 9, or SEL + ALGORITHM. Each song brings its own. SEL + PRESETS changes the kit.
- **ARP**: a sample keeps the note it is given, here, on LIVE and in the project.
- **LOOPS**: the chops and the loop go at the tempo of the song, and their pitch stays.
- Projects saved with 0.2.0 open.

Tried in the simulator, which runs the same code. **Not yet on a real FM-1.**

- Install it from https://roxtheninja.github.io/boomrox/install/ (Chrome or Edge, the FM-1 on USB). Back up first what another firmware has saved: BOOMROX does not read it, and may write over it.
- The manual is beside this file.

What to check on the FM-1: `source/INSTALL.md`, "First check".
