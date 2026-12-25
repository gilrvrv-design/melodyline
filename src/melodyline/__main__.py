"""melodyline song.mid [melody.mid]: writes the melody of a MIDI file as a MIDI file."""

import argparse
from pathlib import Path

from melodyline.midi import melody_of_midi, midi_of_melody


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="melodyline", description="Finds the melody in a MIDI file."
    )
    parser.add_argument("song", type=Path, help="the MIDI file to look in")
    parser.add_argument(
        "melody", type=Path, nargs="?", help="where the melody goes (default: song.melody.mid)"
    )
    args = parser.parse_args()
    out = args.melody or args.song.with_suffix(".melody.mid")
    melody = melody_of_midi(args.song)
    midi_of_melody(args.song, melody).save(out)
    print(f"{len(melody)} melody notes written to {out}")


if __name__ == "__main__":
    main()
