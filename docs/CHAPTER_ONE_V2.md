# Chapter One v2: Rook takes the counter starter

Implements Story Bible v2 in the opening. Applied by `scripts/apply_chapter1_v2.py` after `apply_chapter1.py`.

| Player picks | Value of `VAR_STARTER_MON` | Rook takes | Trainer |
| --- | --- | --- | --- |
| Verdrake (Grass) | 0 | Embergryph (Fire) | `TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH` |
| Aqualye (Water) | 1 | Verdrake (Grass) | `TRAINER_FALLEN_ASHE_ROOK_VERDRAKE` |
| Embergryph (Fire) | 2 | Aqualye (Water) | `TRAINER_FALLEN_ASHE_ROOK_AQUALYE` |

- Rook's stolen starter is level 5 with three moves and the Basic Trainer AI flags.
- New story variable `VAR_FALLEN_ASHE_ECLIPSE` (Dawn 0 to Dusk 100) starts at 50 when Mom dies.
- The original `TRAINER_FALLEN_ASHE_ROOK` slot is kept but no longer used by the opening.
- Poochyena stays beside Rook and does not fight (story rule).

Status: compiled locally against the pinned upstream commit. Not yet played in an emulator.
