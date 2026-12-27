# A part on or above the melody: how 1.3.0 does (a check, nothing changed)

42 real scores for four to twelve players of 30 well-known tunes, from PDMX, none in any
training or test list; the melody keyed by program from a single-line score of the tune
(`PROTOCOL.md`, written first). Each piece is put in a group from its key alone. 1.3.0 was
scored once, unchanged (F1 percent, the two exams' rule).

| Where the melody sits | Pieces | 1.3.0 | Highest note | Under 50% |
|---|---:|---:|---:|---:|
| On top, alone | 4 | 98.7 | 95.8 | 0 |
| Mixed | 14 | 94.6 | 86.0 | 0 |
| Doubled by another player | 10 | 84.9 | 77.0 | 1 |
| A part above it (top in under 70% of its notes) | 14 | 64.6 | 58.8 | 5 |

- With a part above the melody 1.3.0 is little better than the highest note. In the worst
  pieces it follows the upper part: a saxophone over a tenor tune, the soprano where the
  tenor has the tune, a trumpet over the organ.
- Doubling alone costs little: the one piece under 50% ("Hard Times", 10 parts) has a key
  that looks wrong (the highest note scores 3 where the key says the melody is on top);
  without it the group averages 94.0.
- The set is small, the control group is four pieces, and the keys were made by program:
  only the worst pieces' keys were looked at. `pieces.csv` has every piece.
- The measure was changed after the first scoring (`PROTOCOL.md`, last paragraph): the first
  one gave nothing for following a doubling. By the first measure the groups scored 98.7,
  94.4, 74.7 and 44.5.
