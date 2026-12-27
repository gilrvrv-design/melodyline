# A part's chance in the carrier step (tried, not kept)

A part picker (`partsys.py`, received from the paper's reviewers: boosted trees over each
part's register, density, note lengths and jumps, a chance for each part in each bar) was
trained on the practice files (17,895 versions, `fit.py`). Its chance, as log odds times
one weight, was added to the evidence from which the carrier step picks a player per bar
(`try.py`). The rules were fixed first (`RULES.md`); the weight (1) was chosen on half of
the practice sets and the other half scored once.

| Set, three players or more (F1 percent) | Versions | 1.3.0 | With the part's chance |
|---|---:|---:|---:|
| Practice, checking half: songs with a singer | 195 | 94.7 | 95.0 |
| the same: pieces spread over players by program | 90 | 83.7 | 94.0 |
| the same: chorales | 21 | 100.0 | 100.0 |
| the same: other versions of known songs | 16 | 93.9 | 81.4 |
| The two exams, 3 or 4 players | 23 | 93.3 | 90.4 |
| The two exams, 5 players or more | 87 | 86.5 | 84.2 |

It fails its own rule (under a point on songs with a singer; a loss on other versions)
and loses 2.4 points on the exams' 110 versions (95% range −4.9 to −0.5; 4 better, 17 worse,
one from 100 to 2). The one large gain is on pieces made by program, which the picker
also learned from. The picker alone scores below 1.3.0 on songs with a singer here (90.3
against 95.3 on the practice Lakh songs): where the two differ, 1.3.0 is more often right.

The practice sets are not unseen: they were scored often while earlier models were chosen,
and the carrier step's numbers were set on them. `bench.py` first missed eleven versions
whose names `versions.csv` cuts short; `bench11.py` scores them and gives the 110.
