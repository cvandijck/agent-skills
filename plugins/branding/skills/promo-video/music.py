"""The background music: a track of the project, or an original piece composed here."""

import random
import struct
import subprocess
from dataclasses import dataclass
from pathlib import Path

# Free to use under the MIT license.
SOUND_FONT_PATH = Path('/usr/share/sounds/sf2/FluidR3_GM.sf2')
BPM = 84
TICKS = 480
BAR = 4 * TICKS
# Dmaj9, Bm9, Gmaj9, A6sus: bass note, then the notes the piano picks from
CHORDS = [
    (38, [62, 66, 69, 73, 76]),
    (35, [62, 66, 69, 73, 74]),
    (31, [62, 66, 67, 71, 74]),
    (33, [62, 64, 69, 71, 76]),
]
BRIDGE = [
    (40, [59, 62, 67, 71, 74]),
    (42, [61, 64, 69, 73, 76]),
    (43, [62, 66, 67, 71, 74]),
    (45, [62, 64, 69, 71, 76]),
]
MELODY = [  # Per bar of the four chords: (beat, length, note)
    [(0, 1.5, 81), (1.5, 0.5, 78), (2, 2, 76)],
    [(0, 1.5, 78), (2, 1, 74), (3, 1, 73)],
    [(0, 2, 74), (2.5, 0.5, 76), (3, 1, 78)],
    [(0, 3, 76)],
]


@dataclass(frozen=True)
class Instrument:
    program: int
    volume: int
    pan: int
    reverb: int


# The MIDI channel of each
PIANO, PAD, BASS, LEAD, DRUMS = 0, 1, 2, 3, 9
INSTRUMENTS = {
    PIANO: Instrument(program=4, volume=92, pan=58, reverb=60),  # Electric piano
    PAD: Instrument(program=89, volume=62, pan=64, reverb=90),
    BASS: Instrument(program=33, volume=84, pan=64, reverb=20),
    LEAD: Instrument(program=0, volume=80, pan=72, reverb=80),  # Grand piano
    DRUMS: Instrument(program=0, volume=62, pan=64, reverb=30),
}
KICK, SIDE_STICK, HI_HAT = 36, 37, 42


class Score:
    def __init__(self) -> None:
        self._random = random.Random(7)  # Always the same piece
        # Tick, order within the tick, and MIDI message
        self._events: list[tuple[int, int, bytes]] = []

    def set_instrument(self, channel: int, instrument: Instrument) -> None:
        self._events.append((0, -1, bytes([0xC0 | channel, instrument.program])))
        controls = {7: instrument.volume, 10: instrument.pan, 91: instrument.reverb}
        for control, setting in controls.items():
            self._events.append((0, -1, bytes([0xB0 | channel, control, setting])))

    def add_note(
        self,
        channel: int,
        bar: int,
        beat: float,
        length: float,
        pitch: int,
        velocity: int,
    ) -> None:
        """Add a note a little off in time and strength, as a player would."""
        looseness = 2 if channel == DRUMS else 6
        start = bar * BAR + round(beat * TICKS) + self._random.randint(-looseness, looseness)
        start = max(0, start)
        velocity = max(1, min(127, velocity + self._random.randint(-4, 4)))
        self._events.append((start, 1, bytes([0x90 | channel, pitch, velocity])))
        end = start + round(length * TICKS)
        self._events.append((end, 0, bytes([0x80 | channel, pitch, 0])))

    def to_midi(self) -> bytes:
        track = bytearray(b'\x00\xff\x51\x03' + struct.pack('>I', 60_000_000 // BPM)[1:])
        previous_tick = 0
        for tick, _, message in sorted(self._events, key=lambda event: event[:2]):
            track += _encode_length(tick - previous_tick) + message
            previous_tick = tick
        track += b'\x00\xff\x2f\x00'
        header = b'MThd' + struct.pack('>IHHH', 6, 0, 1, TICKS)
        return header + b'MTrk' + struct.pack('>I', len(track)) + bytes(track)


def _encode_length(length: int) -> bytes:
    """MIDI's variable-length number: seven bits per byte, the last one without the high bit."""
    encoded = [length & 127]
    while length := length >> 7:
        encoded.append(length & 127 | 128)
    return bytes(reversed(encoded))


def compose_music(num_bars: int) -> Score:
    """Four-bar sections: chords alone, then the bass, then the melody and a soft beat.

    Every fourth section is a bridge without melody. The last bar is one spread chord.
    """
    score = Score()
    for channel, instrument in INSTRUMENTS.items():
        score.set_instrument(channel=channel, instrument=instrument)

    for bar in range(num_bars - 1):
        section, step = divmod(bar, 4)
        is_last_section = bar == num_bars - 2
        is_bridge = section % 4 == 3 and not is_last_section
        bass, pitches = (BRIDGE if is_bridge else CHORDS)[0 if is_last_section else step]

        _add_chord(score=score, bar=bar, pitches=pitches, is_sparse=section == 0)
        if section >= 1:
            fifth = 7 if step % 2 else 0
            for beat, length, pitch, velocity in (
                *[(0, 1.4, bass, 78), (1.5, 0.45, bass, 62)],
                (2, 1.8, bass + fifth, 72),
            ):
                score.add_note(
                    channel=BASS, bar=bar, beat=beat, length=length, pitch=pitch, velocity=velocity
                )
        if section >= 2 and not is_last_section:
            for beat, length, pitch in [] if is_bridge else MELODY[step]:
                score.add_note(
                    channel=LEAD, bar=bar, beat=beat, length=length, pitch=pitch, velocity=60
                )
            _add_beat(score=score, bar=bar)

    bass, pitches = CHORDS[0]
    for pitch in pitches[:4]:
        score.add_note(channel=PAD, bar=num_bars - 1, beat=0, length=3.95, pitch=pitch, velocity=50)
    for i, pitch in enumerate([50, *pitches, 86]):
        score.add_note(
            channel=LEAD, bar=num_bars - 1, beat=i * 0.12, length=4, pitch=pitch, velocity=58
        )
    score.add_note(channel=BASS, bar=num_bars - 1, beat=0, length=4, pitch=bass, velocity=70)
    return score


def _add_chord(score: Score, bar: int, pitches: list[int], is_sparse: bool) -> None:
    """The pad holds the chord while the piano breaks it into eighths."""
    for pitch in pitches[:4]:
        score.add_note(
            channel=PAD,
            bar=bar,
            beat=0,
            length=3.95,
            pitch=pitch - 12 if pitch > 70 else pitch,
            velocity=50,
        )
    for i, index in enumerate([0, 2, 3, 1, 4, 3, 2, 1]):
        if not (is_sparse and i % 2):
            score.add_note(
                channel=PIANO,
                bar=bar,
                beat=i / 2,
                length=0.9,
                pitch=pitches[index],
                velocity=50 if i % 4 else 62,
            )


def _add_beat(score: Score, bar: int) -> None:
    for beat in range(4):
        pitch, velocity = (SIDE_STICK, 44) if beat % 2 else (KICK, 70)
        score.add_note(
            channel=DRUMS, bar=bar, beat=beat, length=0.2, pitch=pitch, velocity=velocity
        )
    for i in range(8):
        score.add_note(
            channel=DRUMS,
            bar=bar,
            beat=i / 2,
            length=0.1,
            pitch=HI_HAT,
            velocity=34 if i % 2 else 24,
        )


def render_music(seconds: float, path: Path, source_path: Path | None) -> None:
    """Fit a track to the video, or without one, the piece composed here."""
    warmth = ''
    if source_path is None:
        warmth = 'lowpass=f=9000,'  # The sound font is sharp
        source_path = path.with_suffix('.raw.wav')
        # The last chord starts about four seconds before the end, under the closing logo
        num_bars = max(2, round((seconds - 4) / (240 / BPM)) + 1)
        midi_path = path.with_suffix('.mid')
        midi_path.write_bytes(compose_music(num_bars).to_midi())
        subprocess.run(
            ['fluidsynth', '-ni', '-q', '-g', '0.6', '-r', '48000', '-F', source_path]
            + [SOUND_FONT_PATH, midi_path],
            check=True,
        )
    # Even, at a level for the background, and out with the picture
    filters = (
        f'highpass=f=35,{warmth}apad,atrim=0:{seconds},afade=t=in:d=1.2,'
        f'afade=t=out:st={seconds - 2.5}:d=2.5,loudnorm=I=-19:TP=-2:LRA=9'
    )
    subprocess.run(
        ['ffmpeg', '-loglevel', 'error', '-y', '-i', source_path, '-vn', '-af', filters]
        + ['-ar', '48000', path],
        check=True,
    )
