"""The manual: manual.html and the PDF. usage: manual.py SHOTS_DIR FONTS_DIR OUT_DIR   (SHOTS_DIR: boomrox_host docs/manual/shots.txt DIR; FONTS_DIR: app/web/emu/fonts;
needs google-chrome). The version comes from app/app.h; the cover is the LIVE screen itself."""
import base64, pathlib, re, subprocess, sys
shots, fonts, out = map(pathlib.Path, sys.argv[1:4]); ROOT = pathlib.Path(__file__).resolve().parents[2]
VER = re.search(r'APP_VERSION "(.*?)"', (ROOT / "app/app.h").read_text())[1]
b64 = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
img = lambda n, cls="": f'<img class="scr {cls}" src="data:image/png;base64,{b64(shots / n)}">'
B = lambda *n: " + ".join(f'<b class="k">{x}</b>' for x in n)
def bomb(size, cls=""):              # the sign: a bomb, its fuse lit
    return (f'<svg class="{cls}" viewBox="0 0 100 100" width="{size}" height="{size}"><path d="M40 28a34 34 0 1 0 .1 0zM30 44a9 9 0 1 1-.1 0z" fill-rule="evenodd"/><path d="M52 32l9-12 14 10-9 12z"/>'
            '<path d="M70 22c6-10 14-10 20-3" fill="none" stroke="#ff9142" stroke-width="5" stroke-linecap="round"/><path d="M92 2v8M99 18h-6M80 5l4 5" fill="none" stroke="#ffcf6e" stroke-width="4" stroke-linecap="round"/></svg>')
def rows(*r, cls=""): return f'<table class="{cls}">' + "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in r) + "</table>"
def knobs(*r): return '<div class="kn">' + "".join(f"<div><i>{n}</i>" + "".join(f"<span>{x}</span>" for x in k) + "</div>" for n, k in r) + "</div>"
AFTER = [0, 1, 2, 4, 5, 7, 8, 9, 11, 12, 14]
def keys(white, black, wc="", under=()):   # labels; a label that starts with * is lit
    f = lambda t: (' class="on"' if t[:1] == "*" else "", t.lstrip("*"))
    h = '<div class="keys">'
    for i in range(11):
        c, t = f(black[i] if i < len(black) else ""); h += f'<div{c or ""} style="left:{(AFTER[i] + 1) * 6.25 - 2.3}%"><em>{t}</em><u>{i + 1}</u></div>'
    h += "</div><div class='wk'>"
    for i in range(16):
        c, t = f(white[i] if i < len(white) else ""); h += f'<div{c}><em>{t}</em><u>{i + 1}</u></div>'
    h += "</div>"
    if under: h += '<div class="un">' + "".join(f"<span>{u}</span>" for u in under) + "</div>"
    return h
SC = "F G A Bb C *D E F G A Bb C *D E F G".split()
pages = []
def page(title, sub, body): pages.append((title, sub, body))
two = lambda a, b, cls="": f'<div class="two {cls}"><div>{a}</div><div>{b}</div></div>'
box = lambda t, b: f'<div class="box"><h4>{t}</h4>{b}</div>'


PIANO = "F G A B C D E F G A B C D E F G".split(); PBLK = "F# G# A# C# D# F# G# A# C# D# F#".split()
page("What it is", "A machine for boombap and lofi", f"""
<p class="lead">BOOMROX turns the M-VAVE FM-1 into a groovebox for boombap and lofi that you play live.</p>
<p>Four engines play together, each with its own page, its own sequence and four versions of it. Under them, the crackle and the rain; over them, the machine it all seems to have been recorded on.</p>
{rows(("PADS", "Clouds, warm tape and choirs, alone or with a string, a piano or an electric piano on top. 20 sounds, recorded and synthesised."),
("DRUMS", "Eight kits of eight tracks, and five ways to treat them: clean, knock, tape, sampler, room. Rims instead of snares, and a little late."),
("BASS", "Eight sounds, from a clean sub to a real double bass. 8 ready lines and 4 of yours. Play a line and it loops."),
("LOOPS", "Two pianos, two guitars, electric piano, vibraphone, sax and flute, with no drums, chopped on the keys: each chop with its start, length, release and pitch."),
("LAYERS", "Vinyl, tape, rain and the street, playing by themselves under the rest."),
("LOFI", "The whole mix through a record, a cassette, an old sampler or something worn out."),
("SAMPLES", "22 real recordings: a lighter, smoke, a siren, a sword, scratches, wheels. Each keeps the note you give it."), cls="big")}
<p class="chips"><span>16 effects, each on the tracks you choose</span><span>Sidechain</span><span>Build-ups</span><span>Mutes on the bar</span><span>7 scales in any key</span><span>6 projects</span><span>MIDI clock in and out</span></p>
{box("Where it has been tried", "This version is 0.4.3 with its final number. 0.4.3, on a real FM-1: installed from the official V15 and from MemCard, and left again for them. GLO, twice, shows how yours is doing.")}""")

KN = lambda n: f'<div class="knb"><i></i>{n}</div>'
BT = lambda n: f'<b class="k">{n}</b>'
PANEL = f'''<div class="pan"><div class="pl">{KN("MASTER")}{KN("SELECT")}{KN("PRESETS")}{KN("ALGORITHM")}{BT("OCT −")}{BT("OCT +")}</div>{img("live")}<div class="pr"><div>{KN("KNOB 1")}{KN("KNOB 2")}{KN("KNOB 3")}{KN("KNOB 4")}</div><div>{"".join(map(BT, ["FX", "SEL", "ENV", "LFO", "EDIT", "GLO"]))}</div><div>{"".join(map(BT, ["HOME", "SAVE", "ARP", "SEQ", "PLAY", "REC"]))}</div></div></div>'''
page("The panel", "Everything you can touch", f"""{PANEL}
{keys([""] * 16, [""] * 11)}
<p class="small">White keys are numbered 1–16 and black keys 1–11, from the left.</p>
{two(rows((B("HOME"), "Next page: LIVE, DRUMS, LOOPS, PADS, BASS"), (B("SEL"), "The second set of knobs, and the second job of other buttons"), (B("PLAY") + " " + B("REC"), "Start and stop. Record"), (B("SEQ"), "Versions, scale and key"), (B("FX") + " " + B("EDIT"), "Effects. Mixer and equalizer"), (B("ENV"), "The four layers. Twice: LOFI"), (B("LFO"), "Shape and movement of an engine")),
rows((B("ARP"), "The samples"), (B("SAVE"), "Projects"), (B("GLO"), "The legend: what each control does"), ("SELECT", "Length, or which engine"), ("PRESETS", "Pattern, loop, sound or line"), ("ALGORITHM", "Swing, snap, colour or bass sound"), ("KNOBS 1–4", "The four figures at the bottom")))}
<h3>Three habits worth having</h3>
{rows((B("GLO"), "Lost? Touch any control and the screen explains it, without changing the sound. GLO twice leaves"), (B("SEL"), "Tap it alone and the second set of knobs stays on until you tap it again"), (B("SEL", "HOME"), "Straight back to LIVE, from anywhere"))}
<p class="small">The screen always gives way to the sound: when the processor is busy, the pictures slow down first.</p>""")

page("Your first beat", "Five minutes, seven steps", f"""
<ol><li><b>Start.</b> Switch on. You are on LIVE. Press {B("PLAY")}: a song is ready, Spray Can. For another, stop and press {B("SEL", "SAVE")}.</li>
<li><b>Drums.</b> Press {B("HOME")}. Black key 10 changes the whole kit, and {B("SEL")} + black 9 what it goes through. Turn PRESETS for a pattern, or change this one: black key 1 is the kick, and the white keys are its 16 steps.</li>
<li><b>Loops.</b> {B("HOME")} again. PRESETS changes the loop. The white keys play pieces of it, for as long as you hold them; what they do after is RELEASE.</li>
<li><b>Pads.</b> {B("HOME")}. PRESETS changes the sound. {B("REC")}, play a few chords, one key each, {B("REC")} again: they loop. Or {B("SEL", "PLAY")}, and it makes something up.</li>
<li><b>Bass.</b> {B("HOME")}. The keys are a piano. {B("REC")}, play a line, {B("REC")}: it loops. PRESETS walks the ready ones.</li>
<li><b>Dust.</b> {B("ENV")} twice, and white keys 1–5: clean, vinyl, cassette, sampler, worn.</li>
<li><b>Keep it.</b> Stop, then tap {B("SAVE")}.</li></ol>
<div class="four">{img("drums")}{img("loops")}{img("pads")}{img("bass")}</div>
{two(box("Out of ideas?", f"{B('SEL', 'PLAY')} on DRUMS, PADS or BASS makes up something new. {B('SEL', 'ARP')} brings back what you had."), box("Play it", "White keys 1–4 on LIVE mute the engines, 13–16 the layers. SEL and white key 15: a full build-up."))}""")

page("LIVE", "The page for performing", f"""
{two(img("live"), rows(("White 1–4", "Mute an engine"), ("White 5–12", "Mute a drum"), (B("SEL") + " + mute", "It waits for the next bar"), ("White 13–16", "Mute a layer, or bring one in"), (B("SEL") + " + white 13–15", "Build-ups. Again: called off"), (B("SEL") + " + white 16", "Held, it cuts the mix. Let go: it drops"), ("Black 1–11", "The samples: the eleven you left on ARP")), "scr2")}
{keys(["LOOPS", "PADS", "BASS", "DRUMS", "KICK", "RIM", "GHOST", "SHAKER", "HAT", "TOM", "SHAKE 2", "RIDE", "*VINYL", "*TAPE", "*RAIN", "*STREET"], ["SAMPLE"] * 11)}
<p>Four friends on a bench with the box between them, and each moves with an engine. On a build-up the fuse of the bomb burns.</p>
<h3>Build-ups</h3><p>SELECT sets how long: 1, 2, 4 or 8 bars. They start on the next bar and end with everything back in. On keys 13–16 SEL is the build-ups, so the layers do not wait for the bar; on the mixer, SEL and white 6 mutes all four on the bar.</p>
<h3>Knobs</h3>{knobs(("KNOBS", ["Filter", "Space", "Echo", "BPM"]), ("WITH SEL", ["Loops level", "Pads level", "Bass level", "Drums level"]))}
<p class="small">The filter is off in the middle: left takes the highs away, right the lows. Closing it slowly and opening it on the one is half of this music.</p>""")

page("DRUMS", "Eight kits, and no hurry", f"""
{two(img("drums"), rows(("White 1–16", "The steps of the sound in hand. A tap puts one or takes it away"), ("Hold a step", "Knob 1 accent, knob 4 roll (x2 to x4)"), (B("SEL") + " + step", "Accent"), (B("SEL") + " + sound", "Mute that sound"), ("Black 10", "The next kit, whole (or SEL + PRESETS). With SEL: only this sound"), (B("SEL") + " + black 9", "What they go through: the next one")), "scr2")}
{keys([""] * 16, ["KICK", "RIM", "GHOST", "SHAKER", "HAT", "TOM", "SHAKE 2", "RIDE", "*COPY", "*KIT", "*FILL"])}
{two(rows(("CLOUD", "Round kick, rim, shaker"), ("DRY", "Close, no room"), ("LAZY", "The latest rim of all"), ("DEEP", "Low kick, a lot of air")), rows(("DUST", "A soft snare under the rim"), ("BOSSA", "Rims in threes"), ("CLAPS", "A clap behind the rim"), ("FAT", "A thick rim, a heavy kick")), "names")}
<p><b>What they go through.</b> CLEAN: as recorded. KNOCK: the blow in front, and what is quiet brought up. TAPE: soft, dark, together. SAMPLER: few bits and a hot input. ROOM: a small wooden room, pressed.</p>
<p class="small">Any kit goes through any of them, and they change while it plays. Each song brings its own. Changing kit changes the swing too, and the rim comes a hair late, more in some than in others. Black 9 copies this bar to the other; black 11, held, plays a fill. SHAKE 2 is the shaker on its way back.</p>
{rows(("PRESETS", "Pattern. In a song, 1–4 are its own: Main, Laid back, Offbeat, Stroll. Then Walking, Two step, Rolling, Half time"), ("ALGORITHM", "Swing. With SEL: what they go through"), ("SELECT", "Length of the track, 1–32: each its own"), (B("OCT −") + " " + B("OCT +"), "Bar 1 or 2"), (B("SEL", "PLAY"), f"A new pattern, made up. {B('SEL', 'ARP')} brings the old one back"))}
{knobs(("THIS SOUND", ["Level", "Tune", "Decay", "Filter"]), ("SEL: ALL", ["Level", "Filter", "Reverb", "BPM"]))}""")

page("LOOPS", "Records to chop", f"""
{two(img("loops"), "<p>Eight loops with no drums in them, cut in sixteen where a note begins: play the pieces you want and leave the rest. Some have fewer notes of their own (guitar 14, flute 13, soul 11, vibes and sax 9): their last keys are the first ones again, an octave down. They go to the key and the tempo of the song by themselves: faster or slower, they stay in tune.</p>" + rows(("White keys", "A chop each. It sounds while the key is down, and when you let go it fades as its RELEASE says"), ("White, held", "Knobs 1–4 and ALGORITHM change that chop only. With SEL too, all sixteen"), ("Black, held", "A roll or an effect, while you hold it")), "scr2")}
{keys([""] * 5 + ["*"] + [""] * 10, ["ROLL 1/8", "ROLL 1/16", "ROLL 1/32", "REVERSE", "GLITCH", "HALF", "TAPE", "GATE", "RANDOM", "DUB", "*ERASE"])}
{knobs(("KEY HELD", ["Start", "Length", "Release", "Pitch"]), ("KNOBS", ["Level", "Filter", "Chaos", "Pitch"]), ("WITH SEL", ["Drive", "Reverb", "Delay", "Chorus"]))}
{rows(("START", "Where in its piece it begins"), ("LENGTH", "KEY: as long as you hold it. Or a fixed length, from a tick to a whole bar, however you press"), ("RELEASE", "How long it takes to fade: from nothing to six seconds"), ("PITCH", "Of one chop, or of the whole loop with no key held: an octave each way. OCT − and OCT + move the loop a whole octave. The tempo does not move"), ("PRESETS", "The loop: PIANO, GUITAR, BOSSA, VIBES, SAX"), ("ALGORITHM", "Snap: chops wait for 1/16, 1/8 or nothing. With a key held, its mode: CHOP, LOOP, PING-PONG, REVERSE, ONE SHOT"), ("SELECT", "Length of the take: 1, 2 or 4 bars. With SEL: the chops alone, or the loop going on under them"))}
<p class="small">SEL tapped with a key held puts it back as it was. One chop cuts the one before, even if its key is still down. Black 11, held, erases the take as it passes. Chaos rearranges the loop, when it is under the chops.</p>""")

page("PADS", "The cloud everything floats on", f"""
{two(img("pads"), "<p>The keys are a piano, and each one is a whole chord on its note. PRESETS goes through 20 sounds: pads first, then keys.</p>" + rows(("All the keys", "They play, and REC keeps them. Lit: the ones in the scale"), (B("SEL") + " + black 1–8", "What is built on the note: the colour"), (B("SEL") + " + 9, NOTES", "Every finger is a note, up to five at once"), (B("SEL") + " + 10, HOLD", "The key stays down when you let go"), (B("SEL") + " + 11, CLEAR", "Empties the loop. Again: it comes back")), "scr2")}
{keys(PIANO, PBLK)}
<p class="small">With SEL held, the black keys: 9TH, 7TH, 6TH, ADD9, TRIAD, SUS2, OPEN, NOTE, NOTES, HOLD, CLEAR.</p>
<h3>Make a loop</h3>
<ol><li><b>Play it.</b> {B("REC")}, play some chords, {B("REC")}: it loops, in 1, 2, 4, 8 or 16 bars. The first key starts the loop, and the song if it is stopped.</li>
<li><b>Or let it do it.</b> {B("SEL", "PLAY")} makes two bars up in your scale. Again: another. {B("SEL", "ARP")}: the one before.</li>
<li><b>Then loosen it.</b> LOOSE makes the notes of a chord differ, like hands do. VARY changes things as the loop comes round; at 0 it repeats exactly.</li></ol>
{knobs(("KNOBS", ["Level", "Loose", "Vary", "Dirt"]), ("WITH SEL", ["Decay", "Bite", "Reverb", "Delay"]))}
{rows(("SELECT", "Loop twice as long, or half. With SEL: key"), ("ALGORITHM", "More colours. With SEL: as you play them, on 1/16, 1/8, 1/4 or LONG"), (B("SEL") + " + PRESETS", "Scale"), (B("SEL", "EDIT"), "The loop as steps: hold one and turn knobs 1–4"))}""")

page("PADS: the 20 sounds", "In the order PRESETS goes through them", """
<p>Any loop can go through all of them: the chords stay, the light changes. A name with a + is a pad with something on top, played softly by itself.</p>
""" + two(rows(("CLOUD", "Wide and soft: start here"), ("CLOUD+STRUM", "With a plucked string"), ("CLOUD+EP", "With an electric piano"), ("FULL CLOUD", "The fullest, a string and all"), ("WAVY PAD", "It swims"), ("WAVY+VIBES", "With a vibraphone"), ("WARM TAPE", "Strings on an old tape"), ("TAPE+PIANO", "With a felt piano"), ("TAPE+STRUM", "With a plucked string"), ("CHOIR", "Voices, far away"), ("CHOIR+EP", "With an electric piano")),
rows(("SUNSET", "Slow and golden"), ("HAZE", "Low, blurred"), ("LOW CLOUD", "Dark, under the rest"), ("BREATH", "Mostly air"), ("WURLITZER", "A real one, struck"), ("DUSTY EP", "The same, from a bad cassette"), ("FELT PIANO", "Close and quiet"), ("VIBES", "Vibraphone, long"), ("STRUM", "The string alone")), "names") + f"""
<h3>Which colour</h3>
{rows(("9TH, 7TH", "The sound of this music. Two of them and you have a song"), ("6TH, ADD9", "Sweeter, for the last chord"), ("SUS2, OPEN", "Neither happy nor sad"), ("TRIAD, NOTE", "Plain. For melodies, NOTE over a loop of 9THs"))}
<h3>Three to try</h3>
{rows(("Sunday", "FULL CLOUD, C major, keys C, E, D and F with 9TH, one a bar"), ("Night bus", "CHOIR, harmonic minor, LOFI on CASSETTE, RAIN at 40"), ("Corner", "TAPE+PIANO, phrygian dominant, two chords and no more"))}
<p class="small">{B('LFO')} has wobble, tremolo, rate and sweep, in time. With {B('SEL')}: attack, release, tone and pump.</p>""")

page("BASS", "Play lines and keep them", f"""
{two(img("bass"), f"<p>The keys are a piano, a note each. Lit: the ones in the scale.</p><h3>Make a line</h3><ol><li>Press {B('REC')}. It waits for you.</li><li>Play. The first note starts the loop, and the song if it is stopped.</li><li>Press {B('REC')} again: it repeats, in 1, 2, 4, 8 or 16 bars.</li></ol>", "scr2")}
{keys(PIANO, PBLK)}
<p><b>With SEL held</b>, black 1–4 choose the sound: SUB, UPRIGHT, MOOG, 808; the same key again, its second one. Black 5–8, held: accent, slide, octave down, octave up. Black 9: your line stays in the key, or moves with the chords of PADS. 10: hold. 11: clear; again, it comes back. Press a key while another is down and it slides.</p>
{two(rows(("SUB", "A round sine. CUTOFF gives it body"), ("SQUARE", "Black 1 again. Hollow"), ("UPRIGHT", "A double bass, recorded"), ("REESE", "Black 2 again. Saws that beat")), rows(("MOOG", "Warm, with a filter that closes"), ("DUSTY", "Black 3 again. Off a record"), ("808", "Long, with a knock"), ("ORGAN", "Black 4 again. Soft drawbars")), "names")}
<p>{B("SEL", "PLAY")} makes up a line; {B("SEL", "ARP")} brings back the one before. {B("SEL", "EDIT")} shows it as steps: hold one and turn knobs 1–4 (note, length, accent and slide, octave).</p>
{rows(("PRESETS", "Kicks (where a slow kick falls), Deep, Kicks+, Walk, Bounce, Offbeat, Push, One note, and My Line 1–4"), ("ALGORITHM", "Sound. With SEL: notes on 1/16, 1/8, 1/4, or LONG"), ("SELECT", "Loop twice as long, or half. With SEL: key"))}
{knobs(("KNOBS", ["Level", "Cutoff", "Resonance", "Dirt"]), ("WITH SEL", ["Envelope", "Decay", "Drive", "Reverb"]))}""")

page("LAYERS", "What there is under the music", f"""
{two(img("layers"), f"<p>Press {B('ENV')}. Four things play by themselves, and stop when the song stops. White keys 1–4, or SELECT, choose one; the knobs are its own. At LEVEL 0 it is not there.</p>" + rows(("White 1–4", "Choose a layer"), ("White 13–16", "Mute it, or bring it in"), (B("SEL") + " + white 1–4", "Its sound as it was at first")), "scr2")}
{rows(("VINYL", "Dust, the hiss of the groove, and the low turn of the plate"), ("TAPE", "Hiss and the hum of the motor. Its WOW is felt by PADS too"), ("RAIN", "On the street and, drop by drop, on something that rings"), ("STREET", "The cars of an avenue far away, that come and go"))}
<h3>Knobs</h3>{knobs(("VINYL", ["Level", "Tone", "Dust", "Turn"]), ("TAPE", ["Level", "Tone", "Hum", "Wow"]), ("RAIN", ["Level", "Tone", "Drops", "Size"]), ("STREET", ["Level", "Tone", "Width", "Traffic"]), ("ALL, WITH SEL", ["Reverb", "Echo", "Pan", "Pump"]))}
<p>PUMP ducks the layer with the kick. A little on VINYL and the dust breathes with the beat.</p>
{rows(("An ending", "Mute the four engines on LIVE, one a bar. The rain stays"), ("Not a cliché", "VINYL under 30. You should miss it when it goes, not hear it when it comes"))}
<p class="small">On LIVE they are white keys 13–16; on the mixer, one channel for the four. {B('FX')} from here opens the effects on them, and on the EQ they are a track more: always the four together. If the guard has to help, they are among the first to go.</p>""")

page("LOFI", "The machine it was recorded on", f"""
{two(img("lofi"), f"<p>Press {B('ENV')} twice. Everything goes through it: drums, voices, reverb and all. White keys 1–5 choose a machine; the eight knobs change it, and it is saved with the project.</p>" + rows(("White 1, CLEAN", "None. The mix as it is"), ("White 2, VINYL", "A record: pressed, a little bent"), ("White 3, CASSETTE", "Warmer, duller, it wobbles"), ("White 4, SAMPLER", "Few bits, tight"), ("White 5, WORN", "All of it, too much")), "scr2")}
{knobs(("KNOBS", ["Wow", "Crush", "Tape", "Dull"]), ("WITH SEL", ["Squash", "Pump", "Age", "Noise"]))}
{rows(("WOW", "The pitch bends, slowly, and trembles. 30 is a feeling; 70 is a broken deck"), ("CRUSH", "Fewer bits and a lower rate, as in a sampler of 1988"), ("TAPE", "Loud things get round. 0 is clean"), ("DULL", "The highs go"), ("SQUASH", "A compressor on everything: what is behind comes up between two hits"), ("PUMP", "The sidechain: pads, layers and bass give way at each kick and come back in time. The most important knob here"), ("AGE", "The tape fades here and there"), ("NOISE", "The level of the VINYL layer, at hand"))}
<h3>Three to try</h3>
{rows(("Clean but alive", "CLEAN, then PUMP 50 and WOW 20"), ("The sampler", "SAMPLER, and LOOPS an octave up with CRUSH 60"), ("The end of the tape", "Turn AGE and WOW up over eight bars, then Tape stop on FX"))}
<p class="small">All the knobs at 0 cost nothing and change nothing. On MIXER, GLUE is another compressor, lighter, that also works with CLEAN.</p>""")

page("Playing and recording", "Fingers, steps and takes", f"""
<h3>What the white keys do</h3>
{rows(("LOOPS, PADS, BASS", "They play. There is nothing to program"), ("DRUMS", f"They are the 16 steps. {B('SEL', 'EDIT')} makes them play"))}
<h3>Play and stop</h3>
<p>{B("PLAY")} starts at the first bar of your loops. Again, and everything stops in a few milliseconds; only the echo and the reverb ring on.</p>
<h3>Record</h3>
{rows((B("REC"), "Counts one bar, then records. On PADS and BASS there is no count: it waits for your first note"), (B("REC") + " again", "Stops recording; the music goes on"), (B("SEL", "REC"), "Clears the engine. Again: it comes back"), (B("SEL", "ARP") + " on LIVE", "Undoes the take. Again: empties the samples' loop"))}
<p>REC keeps what you play on the engine on screen, with its length, over what is there. The samples go to a loop of their own of 2, 4, 8 or 16 bars ({B("SEL", "REC")} on LIVE sets it).</p>
{two(box("In time, but not too much", "What you play a little early goes where it belongs and does not sound twice. The lateness is in the kits and in SWING."), box("The guard", "If the processor gets too busy, PADS' extra notes get fewer for a moment, and then the heaviest effects fade out, so that the sound does not break up. GLO, twice, shows how busy it is."))}""")

page("SEQ", "Four versions of everything", f"""
{two(img("seq"), rows(("White keys", "Four an engine: version A, B, C, D. While playing, it comes in at the next bar"), ("Black 1–4", "That version of all the engines at once"), ("Black 5–8", "Copy the version in hand there"), ("Black 9", "Sequence on or off. LOOPS: with the loop under, or the chops alone"), ("Black 10", "The keys. PADS and BASS: a piano, or SCALE. BASS, LOOPS and DRUMS: steps"), ("Black 11", "Step and pitch back to normal")), "scr2")}
{keys("A B C D *A *B *C *D A B C D *A *B *C *D".split(), ["ALL A", "ALL B", "ALL C", "ALL D", "COPY A", "COPY B", "COPY C", "COPY D", "*ON/OFF", "*PLAY/ST", "*RESET"], under=("LOOPS", "PADS", "BASS", "DRUMS"))}
{knobs(("KNOBS", ["Length", "Grid", "Pitch", "BPM"]), ("WITH SEL", ["Swing", "On, off", "Scale", "Key"]))}
{rows(("SELECT", "Which engine"), ("PRESETS", "Scale: Minor, Phrygian, Dorian, Harmonic minor, Phrygian dominant, Major, Mixolydian"), ("ALGORITHM", "Key. On a piano, its notes are the lit keys; in SCALE, white key D is always the root"))}
<p><b>Keys in the SCALE.</b> The white ones play only its notes, with no wrong one, and the black ones do without SEL what they do with it on a piano.</p>
<h3>What a scale does</h3>
{two(rows(("MAJOR", "Sunny, a memory"), ("MIXOLYDIAN", "Soul, open windows"), ("DORIAN", "Jazz, cool"), ("MINOR", "The usual rain")), rows(("HARM. MINOR", "Drama, old films"), ("PHRYGIAN", "Dark, close walls"), ("PHRYG. DOM.", "The south, and the east")), "names")}""")

FXN = "Lowpass,Hipass,Sweep,Phaser,Drive,Crush,Reverb,Delay,Gate 8,Gate 16,Pump,Freeze,Roll 8,Roll 16,Reverse,Tape stop".split(",")
page("FX", "Sixteen effects, each on its tracks", f"""
{two(img("fx"), rows(("White keys", "One effect each. A tap: on or off. Held: only while you hold it"), ("Black 1–5", "The tracks it goes to: LOOPS, PADS, BASS, DRUMS, SAMPLES. Lit: it goes there"), ("Black 6", "LAYERS, the four together"), ("Black 7", "All the tracks, or none"), ("Black 11", "Every effect off")), "scr2")}
{keys([x.upper() for x in FXN], ["LOOPS", "PADS", "BASS", "DRUMS", "SAMPLES", "LAYERS", "*ALL", "", "", "", "*ALL OFF"])}
<p>Hold an effect and press the black keys to choose its tracks: it stays on when you let go. With nothing held, they change the last one you touched.</p>
<p>From an engine, FX opens on it: the white keys put effects on that engine, and the black keys add more tracks. A tap on a lit key puts it out on every track it had. From LIVE, each effect goes to the tracks you gave it. SELECT chooses the engine for the keys and the knobs, or ALL.</p>
{knobs(("KNOBS", ["Chorus", "Reverb", "Delay", "Drive"]), ("WITH SEL", ["Filter", "Level", "Low", "High"]))}
{box("For the end of eight bars", "Lowpass on everything held for a bar, then let go. Reverse on PADS for half a bar. Tape stop on all of it, and PLAY.")}""")

page("Samples", "Smoke, steel and scratches", f"""
{two(img("samples"), f"<p>{B('ARP')} opens them. On LIVE they are the black keys too.</p>" + rows(("Black 1–11", "Choose one and play it. Again: it stops"), (B("OCT −") + " " + B("OCT +"), "Eleven, and eleven more"), ("White keys", "Its note, in the scale. It keeps it: from then on it sounds like that here, on LIVE and in the next takes. D: as recorded"), (B("SEL") + " + black", "Back to how it was recorded"), (B("REC"), "Records them, with their notes, in the free loop"), (B("SEL", "ARP"), "Undoes that, and then empties the loop")), "scr2")}
{keys(SC, ["LIGHTER", "ZIPPO", "MATCH", "GRINDER", "PAPER", "INHALE", "BONG", "EXHALE", "COUGH", "CAN OPEN", "ICE"])}
{keys([], ["SIREN", "SWORD", "BLADE", "SCRATCH", "CHIRP", "REWIND", "NEEDLE", "TAPE", "SPRAY", "WHEELS", "OLLIE"]).split("</div><div class='wk'>")[0]}</div><p class="small">The second eleven: OCT +. The black keys on LIVE follow the eleven you left here.</p>
{knobs(("EACH ONE", ["Level", "Tune", "Length", "Filter"]), ("SEL: ALL", ["Reverb", "Delay", "Drive", "Chorus"]))}
<p>All of them are real recordings. In the first eleven somebody has a quiet evening. In the second there is a siren turned by hand, a sword drawn and a blade sharpened, two scratches, a tape and its button, a needle, a can of paint and a skateboard. Most of the songs bring two or three of them, in a loop of sixteen bars.</p>
<p class="small">The first set of knobs belongs to each sample; the second to all of them. Their level is on the mixer, SEL and knob 1.</p>""")

page("Shape and mix", "Envelope, LFO, mixer and equalizer", f"""
<div class="four">{img("lfo")}{img("env")}{img("mixer")}{img("eq")}</div><div class="four cap"><span>{B("LFO")}</span><span>{B("LFO")}, with SEL</span><span>{B("EDIT")}</span><span>{B("EDIT")} twice</span></div>
<h3>Envelope: LFO, with SEL</h3>{knobs(("LOOPS", ["Attack", "Decay", "Rate", "Pump"]), ("PADS", ["Attack", "Release", "Tone", "Pump"]), ("BASS", ["Cutoff", "Reso", "Envelope", "Decay"]), ("DRUMS", ["Attack", "Decay", "Tune", "Punch"]))}
<h3>LFO</h3>{knobs(("ALL OF THEM", ["Wobble", "Tremolo", "Rate", "Sweep"]))}
<p class="small">Wobble is the pitch, tremolo the level, sweep the filter; the rate is in time. SELECT changes the engine, and the white keys play it.</p>
<h3>Mixer</h3>{knobs(("KNOBS", ["Loops", "Pads", "Bass", "Drums"]), ("WITH SEL", ["Samples", "Main", "Glue", "Layers"]))}
<p>White keys 1–6 mute; 6 is the four layers at once. GLUE is a compressor on the whole mix, so that the parts move together. 40 is where it starts, 100 is a lot, 0 is off. The lamps beside MAIN show how much it holds back. The pumping is another knob: PUMP, on LOFI.</p>
<h3>Equalizer</h3><p>Low, mid, high and a filter for each track, or for all: SELECT chooses. 50 is flat.</p>""")

page("Projects", "Six, on one button", f"""
{two(img("projects"), "<p>Each project keeps everything: sequences, sounds, effects, layers, LOFI, mix, tempo and scale.</p>" + rows(("Tap " + B("SAVE"), "Saves the open project"), ("Hold " + B("SAVE"), "Shows the six, and the keys below"), (B("SEL", "SAVE"), "A new project, in the first empty place, with a song in it. Again: the next one")), "scr2")}
{keys([f"*OPEN {i}" for i in range(1, 7)], [f"SAVE {i}" for i in range(1, 7)])}
<h3>Nothing by surprise</h3>
<ul><li>If you would lose changes, or write over another project, it asks you to press the key again.</li><li>Saving silences the sound for a moment, so while the music plays a tap waits for STOP: the button blinks until then. Opening waits too.</li><li>If the power goes in the middle of a save in projects 2–6, the copy before is still there.</li><li>The last project you used opens when you switch on.</li><li>What another firmware saved is not read, and may be written over: back it up first.</li></ul>
{box("For a set", "Changing project needs a stop. For songs that must run into each other, use the four versions A–D of one project.")}""")

SG = re.findall(r'\{"([^"]+)", (\d+), (\d+), (\d+), (\d+), (\d+), BS_(\w+),', (ROOT / "app/songs.h").read_text())
KT = [int(k) for k in re.findall(r'\}, 15, (\d+), \d+, \{', (ROOT / "app/songs.h").read_text())]; KN = [k["name"] for k in __import__("json").loads((ROOT / "samples/drums/kits.json").read_text())["kits"]]
PR = re.findall(r'^    \{"([A-Z +]+)", +[0-9.]+f,', (ROOT / "app/synth.h").read_text(), re.M)
NT = "D D# E F F# G G# A A# B C C#".split(); SCN = ["minor", "phrygian", "dorian", "harm. minor", "phryg. dom.", "major", "mixolydian"]
assert len(SG) == 12 and len(KT) == 12 and len(PR) == 20, (len(SG), len(KT), len(PR))
page("Twelve songs", "To start from, or to take apart", f"""
<p>The first time you switch on after installing, Spray Can is open, and it is every time until you save something. Change a song, save it, and it is yours. An empty place holds a song.</p>
{rows(("Hold " + B("SAVE") + " + white 1–6", "Opens that place: your project, or its song if it is empty"), ("Hold " + B("SAVE") + " + PRESETS", "Goes through the twelve songs, and an empty one"), ("Hold " + B("SAVE") + ", " + B("REC") + " twice", "The first six songs in the six places. It erases what they had"), (B("SEL", "SAVE"), "The next song"))}
<table class="songs"><tr><th></th><th>SONG</th><th>BPM</th><th>KEY</th><th>PADS</th><th>KIT</th><th>BASS</th></tr>""" + "".join(f"<tr><td>{i + 1}</td><td><b>{n.title()}</b></td><td>{b}</td><td>{NT[int(r)]} {SCN[int(s)]}</td><td>{PR[int(p)].title().replace('Ep', 'EP')}</td><td>{KN[KT[i]].title()}</td><td>{bs.title()}</td></tr>" for i, (n, b, r, s, l, p, bs) in enumerate(SG)) + f"""</table>
<h3>Four versions of each</h3><p>A the beat. B the same with a busier bass and a little more on top. C other chords. D the break: hardly any drums, and a melody. On SEQ, black keys 1–4 change all the engines at the next bar.</p>
{box("Your own work is safe", "A song opens in an empty place. If all six are in use, a tap of SAVE asks before it writes over one.")}""")

page("MIDI", "Clock and channels", f"""
{two(img("midi"), f"<p>{B('SEL', 'SEQ')} opens it.</p>" + rows(("CLOCK", "FOLLOW a clock that comes over USB or the MIDI jack, 60–200 BPM. SEND one over USB. Or OFF"), ("PLAY/STOP", "Obey, or send, start and stop"), ("OFFSET", "−20 to +20 ms, to line it up by ear"), ("NOTES", "Play the engines from outside")), "scr2")}
<ul><li>With the other machine already running, PLAY waits and comes in on its next bar.</li><li>If the clock is lost, the music goes on at the same tempo.</li><li>The FM-1 has no MIDI out jack: clock goes out over USB only.</li></ul>
<h3>Channels</h3><p>With SEL, a channel for each engine: 1–16, OFF, or THE REST. These are the first ones:</p>
{rows(("3 · LOOPS", "From C1 (36), one a chop"), ("the rest · PADS", "A note is a chord, in the colour chosen"), ("2 · BASS", "Any note"), ("10 · DRUMS", "35, 36 kick · 38, 40 rim · 39 ghost · 42, 44 shaker · 46 hat · 41–47 odd toms · 37, 56 shaker 2 · 49, 51 ride"))}""")

page("SEL, all in one place", "The second job of each control", rows((B("SEL") + " tapped", "Keeps the second set of knobs until the next tap, and what SEL does with the black keys of DRUMS (9), PADS and BASS"), (B("SEL", "HOME"), "Straight to LIVE"), (B("SEL", "SEQ"), "MIDI"), (B("SEL", "EDIT"), "White keys: steps or play. PADS: colours or notes · BASS, LOOPS: see the steps"), (B("SEL", "SAVE"), "New project with a song. Again: the next song"), (B("SEL", "REC"), "Clear the sequence. Again: it comes back. On LIVE: length of the samples' loop"), (B("SEL", "PLAY"), "DRUMS: a new pattern · PADS: a new sequence · BASS: a new line"), (B("SEL", "ARP"), "LIVE, samples: undo the take, then empty the loop · DRUMS: pattern before · PADS: sequence before · LOOPS: hold · BASS: line before"), (B("SEL") + " + mute", "LIVE (white 1–12), mixer: wait for the bar"), (B("SEL") + " + white 13–16", "LIVE: ROLL, SWEEP, FULL, CUT"), (B("SEL") + " + step", "DRUMS: accent"), (B("SEL") + " + PRESETS", "PADS, BASS: scale"), (B("SEL") + " + SELECT", "PADS, BASS: key · LOOPS: a fill"), (B("SEL") + " + ALGORITHM", "PADS, BASS: LONG, 1/16, 1/8, 1/4"), (B("SEL") + " + OCT − +", "With the keys on PLAY: PADS a semitone down or up")) +
f'<div class="four g2">{img("legend")}{img("system")}</div><div class="four cap g2"><span>{B("GLO")}: the legend</span><span>{B("GLO")} twice: the machine</span></div>')

page("Installing", "And what to check afterwards", f"""
<p>You need the FM-1, a USB data cable, and Chrome or Edge on a computer. What the FM-1 holds now may be lost: back up first if your firmware can.</p>
<ol><li>Leave the FM-1 switched on, music stopped, and connect it straight to the computer.</li><li>Open the install page, or the installer of your firmware hub with the .fwsc file, press Install and allow MIDI.</li><li>The windows of the street light up as it is written, and a skater goes along the rail. Do not unplug it or switch it off until it says DONE. If the cable drops, the screen says USB LOST: plug it in again and it carries on.</li></ol>
<h3>First check, five minutes</h3>
<ul><li>Play Spray Can for a minute, and change version on SEQ (black 1–4).</li><li>ENV twice: white keys 1 to 5, then all the knobs of LOFI to the top, with SEL too. It must get dirty, and not break up.</li><li>With that on, Reverb, Delay and Pump on every track, and a build-up.</li><li>GLO twice: DROPOUTS must stay at 0, and CPU PEAK well under 100. Write them down, with GUARD.</li><li>Save, switch off and on, and see that your project comes back.</li></ul>
<h3>A safety net</h3><p>The installer offers m-bootloader. With it, holding PLAY while switching on opens a recovery menu, even if a firmware will not start. It is worth having. It replaces M-VAVE's bootloader. <b>Back to the stock firmware</b>, on the same page, puts M-VAVE's own firmware back.</p>
<h3>If something is wrong</h3>
{rows(("The FM-1 is not found", "Close other tabs and apps that use MIDI, and try another cable"), ("It stopped halfway", "Unplug, plug in again and press Install: it carries on"), ("The sound breaks up", "GLO twice: write down CPU PEAK, DROPOUTS and GUARD"), ("It crashed", "Do not switch it off: “Report a problem” on the page reads the crash record"))}
<p class="small">You install it at your own risk, without warranty.</p>""")

page("Facts", "In figures", rows(("Version", VER), ("Audio", "Computed at 22.05 kHz, played at 44.1 kHz, stereo"), ("Tempo", "60–200 BPM"), ("Pads", "20 sounds: recorded, synthesised, or one of each"), ("Bass", "8 sounds"), ("Drums", "8 tracks, 8 patterns, 8 kits"), ("Layers", "4, each with 8 knobs and a mute; effects and EQ for the four"), ("LOFI", "5 machines, 8 knobs"), ("Samples", "22, in two banks; three at once"), ("Sequences", "Drums: 32 steps. Loops: 4 bars. Pads: 32 chords, bass: 40 notes, up to 16 bars. 4 versions each"), ("Loops", "5, of two bars, 16 chops each"), ("MIDI in", "USB and TRS jack: notes, clock, start, stop, continue, song position"), ("MIDI out", "USB: clock, start, stop"), ("State", "Tried in the simulator; not yet on a real FM-1"), ("Not in it", "Sampling from the FM-1 itself, changing project without stopping, MIDI notes out, control changes")) + """
<h3>Credits</h3><div class="cred">
<p>BOOMROX is made from ROXTECH 1.6.1 and ROXDRUM 1.9.9, which come from a modified MemCard 1.0.2 by alb:bis, and is not an official MemCard release. It is built on fm1-base (Charles Vestal and others) and felucca-bsp (Leo Kuroshita, Hügelton Instruments). How LOOPS is played follows CHOPPAH, by Laurens Profittlich.</p>
<p>The recordings: Greg Sullivan E-Pianos, the Wurlitzer, by Greg Sullivan, CC BY 3.0, cut, retuned and filtered. In the public domain (CC0): Virtuosity Drums, played by Austin McMahon, and VCSL, both by Versilian Studios; Meatbass, by Karoryfer Samples; and, from Freesound, the samples and the loops, by Romeo_Kaleikau, RSSC, vibe_crc, jonesen, Evil_Ear_Recordings, kyles, Amekiano, chillaquil, ivanmilic, CoolBoy00, crowcountingman, creeeeak, nolimitkid, mikewest, visionear, SamsterBirdies, Vrymaa, simkiott, jameswrowles, Hajisounds, Breviceps, 220bluebulb, CapsLok, EKVelika, Dpath, FullMetalJedi, blikmusic, IENBA. Everything else was made for BOOMROX. Nothing is taken from a record or a video. The sequence that drifts and can be held is the idea of the Turing Machine, by Music Thing Modular. The look owes ideas to AFFINE, JIANT FM and Mutable Dreams.</p>
<p>Lettering: Fredoka and Bangers, SIL Open Font License. BOOMROX is free software under the GPL-3.0; its source is at github.com/roxtheninja/boomrox. M-VAVE and FM-1 are trademarks of their owners. BOOMROX is not affiliated with M-VAVE.</p></div>""")

CSS = """@page{size:148mm 210mm;margin:0}*{box-sizing:border-box}body{margin:0;background:#150a1f;color:#e9d3d0;font:400 7.9pt/1.24 Fredoka;-webkit-print-color-adjust:exact}
section{width:148mm;height:210mm;padding:30mm 12mm 0;position:relative;overflow:hidden;page-break-after:always;background:radial-gradient(90mm 60mm at 85% 0,#6a2350 0,#26102f 55%,transparent 80%),linear-gradient(#150a1f,#100718 70%,#2a1034)}
section>svg.bg{position:absolute;right:-7mm;top:-9mm;fill:#ff9142;opacity:.10;transform:rotate(9deg)}
header{position:absolute;left:12mm;top:12mm}header svg{fill:#fff3dc;position:absolute;left:0;top:1mm}h1{font:400 25pt/1 Bangers;color:#fff3dc;margin:0 0 1.5mm 11mm;text-transform:uppercase;letter-spacing:.5pt}h2{font:400 9pt/1 Fredoka;color:#ff9142;margin:0 0 0 11mm}
h3{font:700 8.6pt/1 Fredoka;color:#ff9142;text-transform:uppercase;margin:3mm 0 1.3mm}h4{font:700 9pt/1.1 Fredoka;color:#ffc27a;margin:0 0 1mm}
p{margin:0 0 2mm}.lead{font:600 12.5pt/1.25 Fredoka;color:#fff3dc}.small{font-size:7.4pt;color:#b08fa2;margin-top:1.6mm}
table{width:100%;border-collapse:collapse;margin:0 0 2mm}th{text-align:left;font-weight:600;color:#ffc27a;width:31%;vertical-align:top;padding:.65mm 2mm .65mm 0}td{vertical-align:top;padding:.65mm 0}tr{border-bottom:.2mm solid #5a2c5880}
.big th{font:700 10.5pt/1.2 Fredoka;width:24%;padding:2mm 0}.big td{padding:2mm 0}.two{display:flex;gap:5mm}.two>div{flex:1}.two th{width:38%}.scr2>div:first-child{flex:0 0 42mm}.names th{width:42%}
.tight th{width:36%}.tight td,.tight th{padding:.5mm 0}
.scr{width:42mm;height:42mm;image-rendering:pixelated;border:.4mm solid #c25a5c;border-radius:1.2mm;display:block}.four{display:flex;gap:3mm;margin:2mm 0 1mm}.four .scr{width:28.7mm;height:28.7mm}.four.g2 .scr{width:36mm;height:36mm}.cap span{width:28.7mm;text-align:center;font-size:7.4pt}.cap.g2 span{width:36mm}
b.k{font:600 6.6pt/1 Fredoka;color:#fff3dc;background:#8a3450;border-radius:.8mm;padding:.5mm 1.3mm;white-space:nowrap;display:inline-block}b{color:#fff3dc}
ol{list-style:none;counter-reset:n;margin:0 0 2mm;padding:0}ol li{counter-increment:n;position:relative;padding:0 0 1.2mm 7mm;min-height:5mm}ol li:before{content:counter(n);position:absolute;left:0;top:.2mm;width:4.6mm;height:4.6mm;border-radius:.8mm;background:#ff9142;color:#2a0c1c;font:700 8pt/4.6mm Fredoka;text-align:center}
ul{margin:0 0 2mm;padding:0 0 0 4mm}ul li{margin:0 0 1mm}ul li::marker{color:#ff9142}
.box{background:#33163f;border-left:.8mm solid #ff9142;border-radius:0 1mm 1mm 0;padding:2.6mm 3mm;margin:2.5mm 0}.chips span{display:inline-block;background:#5a2350;color:#ffe6c6;border-radius:.8mm;padding:.6mm 1.8mm;margin:0 1.2mm 1.2mm 0;font-size:7.6pt}
.keys{position:relative;height:16.5mm;margin-top:3mm}.keys>div{position:absolute;top:0;width:4.6%;height:15.5mm;border-radius:1mm;background:linear-gradient(#7a3a72,#4a2050);color:#fff3dc}.wk{display:flex;gap:.5mm;margin-bottom:3mm}.wk>div{flex:1;height:17mm;border-radius:1mm;background:linear-gradient(#ffb25e,#f2683c);position:relative;color:#2a0c1c}
.keys .on,.wk .on{background:linear-gradient(#fff3dc,#ffd9a0);color:#2a0c1c}.keys em,.wk em{position:absolute;left:0;right:0;bottom:4mm;height:12mm;writing-mode:vertical-rl;transform:rotate(180deg);font:700 5.6pt/1 Fredoka;margin:auto;text-align:left;white-space:nowrap;display:flex;align-items:center}.keys em{bottom:3.6mm;height:11.4mm}
.keys u,.wk u{position:absolute;bottom:.9mm;left:0;right:0;text-align:center;font:600 5pt/1 Fredoka;text-decoration:none;opacity:.8}.un{display:flex;margin:-2mm 0 2mm}.un span{flex:1;text-align:center;font:600 7pt Fredoka;color:#ffc27a}
.kn{margin:2mm 0 2.5mm}.kn>div{display:flex;gap:3mm;align-items:flex-end;margin-bottom:1.6mm}.kn i{width:18mm;font:700 6.6pt/1.6 Fredoka;color:#ff9142}.kn span{flex:1;font-weight:600;font-size:7.8pt;line-height:1.25;border-bottom:.45mm solid #c25a5c;color:#fff3dc}
.pan{display:flex;gap:3mm;align-items:center;margin-top:-4mm}.pan .scr{width:30mm;height:30mm}.pl{width:32mm;display:grid;grid-template-columns:1fr 1fr;gap:1mm;justify-items:center}.pr{flex:1}.pr>div{display:flex;justify-content:space-between;margin-bottom:2.4mm}.pr .k{width:9.8mm;font-size:5.8pt;text-align:center;padding:1.3mm 0}
.knb{font:600 5pt/1 Fredoka;color:#ffc27a;text-align:center}.knb i{display:block;width:8mm;height:8mm;border-radius:50%;margin:0 auto .8mm;border:.5mm solid #ff9142;background:linear-gradient(#ff9142,#ff9142) 50% 0/.6mm 3mm no-repeat #26102f}
.songs th{color:#ff9142;font:700 7pt Fredoka;width:auto}.songs td,.songs th{padding:.65mm 1mm .65mm 0;font-size:7.9pt}.cred{font-size:7.3pt;line-height:1.38;color:#d3b9c2}
footer{position:absolute;left:12mm;right:12mm;bottom:5mm;font:400 7.4pt Fredoka;color:#b08fa2;display:flex;justify-content:space-between}
.toc th{width:12%;color:#ff9142}.toc td b{display:inline-block;width:46mm}section.cover{padding:36mm 0 0;text-align:center;background:#150a1f}.cover img{position:absolute;left:0;top:78mm;width:148mm;height:48.1mm;image-rendering:pixelated}
.cover h1{position:relative;font:400 66pt/1 Bangers;letter-spacing:2pt;margin:0 0 3mm;color:#fff3dc;text-shadow:0 0 9mm #ff914280}.cover p{position:relative;font:400 11.5pt Fredoka;color:#ffd9a0;margin:0}.cover p.v{position:absolute;left:0;right:0;bottom:8mm;font-size:9pt;color:#b08fa2}"""
face = lambda n, f, w: f"@font-face{{font-family:{n};font-weight:{w};src:url(data:font/woff2;base64,{b64(fonts / f)})}}"
H = f'<!DOCTYPE html><meta charset="utf-8"><title>BOOMROX {VER} manual</title><style>{face("Fredoka", "fredoka.woff2", 400)}{face("Fredoka", "fredoka-bold.woff2", 600)}{face("Fredoka", "fredoka-bold.woff2", 700)}{face("Bangers", "bangers.woff2", 400)}{CSS}</style>'
from PIL import Image; import io
scene = Image.open(shots / "live").convert("RGB").crop((0, 26, 240, 104)); buf = io.BytesIO(); scene.resize((1920, 624), 0).save(buf, "PNG")
H += f'<section class="cover"><img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"><h1>BOOMROX</h1><p>Boombap and lofi groovebox for the M-VAVE FM-1</p><p class="v">Manual · version {VER}</p></section>'
H += f'<section>{bomb(190, "bg")}<header>{bomb(26)}<h1>Contents</h1><h2>Play first, read later</h2></header>' + '<table class="toc">' + "".join(f"<tr><th>{i + 3}</th><td><b>{t}</b> {s}</td></tr>" for i, (t, s, _) in enumerate(pages)) + f"</table><footer><span>BOOMROX {VER}</span><span>2</span></footer></section>"
for i, (t, s, b) in enumerate(pages): H += f'<section>{bomb(190, "bg")}<header>{bomb(26)}<h1>{t}</h1><h2>{s}</h2></header><main>{b}</main><footer><span>BOOMROX {VER}</span><span>{i + 3}</span></footer></section>'
out.mkdir(parents=True, exist_ok=True); h = out / "manual.html"; h.write_text(H)
subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={out / 'BOOMROX-manual.pdf'}", h.resolve().as_uri()], check=True, capture_output=True)
print(len(pages) + 2, "pages")
