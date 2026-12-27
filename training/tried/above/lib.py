"""1.3.0's steps with the fix's ideas switched on or off: picks(players, sig, heights, drop, extra)."""
import sys, numpy as np
sys.path.insert(0, "/tmp/claude-0/s/910613016544/scratchpad/ml130/src")
import melodyline.finder as F, melodyline.carrier as C
from melodyline.notes import Notes
from melodyline.path import best_line
from melodyline.duets import duet_chance
COVERED = 0.9
def doubling(players):
    """The players all of whose notes (COVERED or more) other players play at the same time and pitch, the busiest first."""
    out = set(); order = sorted([p for p, q in enumerate(players) if q], key=lambda p: -len(players[p]))
    for p in order:
        rest = {(round(n[0] * 8), n[2]) for k, q in enumerate(players) if k != p and k not in out for n in q}
        if len([k for k, q in enumerate(players) if q and k not in out]) <= 2: break
        if np.mean([(round(n[0] * 8), n[2]) in rest for n in players[p]]) >= COVERED: out.add(p)
    return out
def chances(players, sig, shift):
    P = [[(s, d, p + shift, v) for s, d, p, v in q] for q in players]; notes = Notes.of(P, sig); first, second = F._trees()
    clues = F.note_clues(notes); clean = np.nan_to_num(clues, nan=F.MISSING); initial = first.chance(clean); context = F.chances_around(notes, initial)
    return notes, clues, clean, initial, context, second.chance(context)
def carried(notes, chance, clues, extra):
    """carrier.carried, with ``extra`` (log odds a note, or None) added where the player of each bar is picked."""
    if notes.players < C.PLAYERS: return chance
    chance = np.clip(chance, 1e-3, 1 - 1e-3); evidence = np.log(chance / (1 - chance)); bar = notes.bar_of(notes.bar)
    leaders = C._carriers(C._by_bar(evidence if extra is None else evidence + extra, bar, notes.player, notes.players)); carrier = leaders[bar]
    plays = np.zeros((bar.max() + 1, notes.players), bool); plays[bar, notes.player] = True
    evidence = evidence + np.where(notes.player == carrier, C.LIFT, -C.LIFT * plays[bar, carrier]); result = 1 / (1 + np.exp(-evidence))
    if notes.players >= C.MIN_PLAYERS and C.needs_orchestra(notes, chance) and not C.vocal_lead(notes, leaders[np.unique(bar)]): return C.blend(notes, clues, result)
    return result
def picks(players, sig, heights=(0,), drop=False, extra=None, cache=None):
    """The melody as (player, index). ``cache``: a dict kept between calls on the same piece."""
    cache = {} if cache is None else cache
    if drop and len([q for q in players if q]) >= 3:
        out = cache.setdefault("out", doubling(players)); players = [[] if p in out else q for p, q in enumerate(players)]
    key = ("c", drop and bool(cache.get("out")))
    def at(s):
        if (key, s) not in cache: cache[key, s] = chances(players, sig, s)
        return cache[key, s]
    notes, clues, clean, initial, context, chance = at(0)
    if notes.alone.all(): return notes.source
    if notes.players >= 3 and len(heights) > 1:
        lo, hi = notes.pitch.min(), notes.pitch.max(); use = [s for s in heights if lo + s >= 21 and hi + s <= 108]
        lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4))); chance = 1 / (1 + np.exp(-np.mean([lg(at(s)[5]) for s in use], 0)))
    if notes.players == 2: chance = duet_chance(notes, clean, initial, context, chance)
    else: chance = carried(notes, chance, clues, None if extra is None else extra(notes))
    return [notes.source[i] for i in sorted({*best_line(notes, chance), *np.flatnonzero(notes.alone).tolist()})]
