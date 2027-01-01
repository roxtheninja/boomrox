# Installing BOOMROX

BOOMROX 0.3 has been tried in the simulator, which runs the same code, and not yet on a real FM-1. You install it at your own risk, without warranty.

You need the FM-1, a USB data cable, and Chrome or Edge on a computer. What the FM-1 holds now may be lost: back it up first with its own tool.

1. Leave the FM-1 on, with the music stopped, connected straight to the computer. Close other MIDI programs.
2. Open the install page, https://roxtheninja.github.io/boomrox/install/ , and allow MIDI when the browser asks.
3. Think about ticking "Also install m-bootloader": it gives a recovery menu (hold PLAY while switching on) even if a firmware does not start. It replaces M-VAVE's bootloader.
4. The windows of the street light up as it is written, and a skater goes along the rail. Do not unplug it until it says DONE. If it stops halfway, plug it in again and press Install: it carries on.

Without the page: `python3 base/tools/fm1_install.py boomrox-0.3.1.fwsc`, from fm1-base.

## First check

1. Play Golden Hour for a minute; change version on SEQ (black keys 1-4). Then SEL + SAVE, with the music stopped, for the other songs.
2. ENV twice, LOFI: white keys 1 to 5, then all its knobs to the top, with SEL too. It must get dirty, and not break up.
3. With that on, FX: REVERB, DELAY and PUMP on every track, and a build-up on LIVE (SEL + white key 15).
4. GLO twice. DROPOUTS must stay at 0, and CPU PEAK well under 100. Write them down, with GUARD.
5. DRUMS, playing: SEL + black 9 goes through the five effects. LOOPS: a few chops, held and let go, with RELEASE high, at 70 and at 100 BPM. Then ARP, all 22. Nothing must click or break up.
6. Save, switch off and on, and see that your project comes back.

"Back to the stock firmware", on the same page, puts M-VAVE's own firmware back.
