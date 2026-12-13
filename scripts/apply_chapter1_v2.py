#!/usr/bin/env python3
"""Fallen Ashe Chapter One v2: Rook steals the COUNTER starter, plus the Eclipse meter.

Applies AFTER scripts/apply_chapter1.py to pinned pokeemerald-expansion.

Story rule (Story Bible v2): after the player picks a starter, Rook takes
whichever of the two remaining balls beats it, then fights with it.

  Player picks (VAR_STARTER_MON)   Rook takes
  0  Verdrake   (Grass)            Embergryph (Fire)   TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH
  1  Aqualye    (Water)            Verdrake   (Grass)  TRAINER_FALLEN_ASHE_ROOK_VERDRAKE
  2  Embergryph (Fire)             Aqualye    (Water)  TRAINER_FALLEN_ASHE_ROOK_AQUALYE

The selector order (Grass, Water, Fire) is set by apply_fallen_ashe.py.
Also reserves VAR_FALLEN_ASHE_ECLIPSE (Dawn 0 .. Dusk 100, starts at 50).
"""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()


def replace_once(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf8")
    count = s.count(old)
    if count != 1:
        raise RuntimeError(f"{rel}: expected one anchor, found {count}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf8")


# --- Three trainer slots, one per stolen starter -------------------------------
replace_once("include/constants/opponents.h",
    "#define TRAINER_FALLEN_ASHE_ROOK               855",
    "#define TRAINER_FALLEN_ASHE_ROOK               855\n"
    "#define TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH    856 // Rook vs a Verdrake pick\n"
    "#define TRAINER_FALLEN_ASHE_ROOK_VERDRAKE      857 // Rook vs an Aqualye pick\n"
    "#define TRAINER_FALLEN_ASHE_ROOK_AQUALYE       858 // Rook vs an Embergryph pick")
replace_once("include/constants/opponents.h",
    "#define TRAINERS_COUNT_EMERALD     856",
    "#define TRAINERS_COUNT_EMERALD     859")

# Stolen starters keep the vanilla species slots (Torchic/Treecko/Mudkip) that
# apply_fallen_ashe.py renamed to Embergryph/Verdrake/Aqualye.
party = root / "src/data/trainers.party"
s = party.read_text(encoding="utf8")
if "=== TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH ===" in s:
    raise RuntimeError("Rook counter-starter parties already exist")

def rook(const, species, moves):
    body = "\n".join(f"- {m}" for m in moves)
    return (f"\n=== {const} ===\nName: ROOK\nClass: Team Magma\n"
            f"Pic: Magma Leader Maxie\nGender: Male\nMusic: Magma\n"
            f"AI: Basic Trainer\n\n{species}\nLevel: 5\n{body}\n")

party.write_text(s.rstrip() + "\n"
    + rook("TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH", "Torchic", ["Scratch", "Ember", "Quick Attack"])
    + rook("TRAINER_FALLEN_ASHE_ROOK_VERDRAKE", "Treecko", ["Pound", "Absorb", "Quick Attack"])
    + rook("TRAINER_FALLEN_ASHE_ROOK_AQUALYE", "Mudkip", ["Tackle", "Water Gun", "Growl"]),
    encoding="utf8")

# --- Eclipse meter variable -----------------------------------------------------
replace_once("include/constants/vars.h",
    "#define VAR_UNUSED_0x404E                                0x404E // Unused Var",
    "#define VAR_FALLEN_ASHE_ECLIPSE                          0x404E // Dawn 0 .. Dusk 100, starts at 50")

# --- Route 101 script: Rook takes the counter, then the matching battle ---------
scr = "data/maps/Route101/scripts.inc"
replace_once(scr,
    "    msgbox FallenAshe_Text_RookRevealsMark, MSGBOX_DEFAULT\n"
    "    msgbox FallenAshe_Text_MomsLastWords, MSGBOX_DEFAULT\n",
    "    msgbox FallenAshe_Text_RookRevealsMark, MSGBOX_DEFAULT\n"
    "    msgbox FallenAshe_Text_RookTakesCounter, MSGBOX_DEFAULT\n"
    "    call_if_eq VAR_STARTER_MON, 0, FallenAshe_EventScript_RookTakesEmbergryph\n"
    "    call_if_eq VAR_STARTER_MON, 1, FallenAshe_EventScript_RookTakesVerdrake\n"
    "    call_if_eq VAR_STARTER_MON, 2, FallenAshe_EventScript_RookTakesAqualye\n"
    "    msgbox FallenAshe_Text_MomsLastWords, MSGBOX_DEFAULT\n")

replace_once(scr,
    "    setflag FLAG_FALLEN_ASHE_MOM_GONE\n",
    "    setflag FLAG_FALLEN_ASHE_MOM_GONE\n"
    "    setvar VAR_FALLEN_ASHE_ECLIPSE, 50\n")

replace_once(scr,
    "    trainerbattle_single TRAINER_FALLEN_ASHE_ROOK, FallenAshe_Text_RookChallenge, FallenAshe_Text_RookLoses\n"
    "    msgbox FallenAshe_Text_RookHuntsYou, MSGBOX_DEFAULT\n",
    "    goto_if_eq VAR_STARTER_MON, 0, FallenAshe_EventScript_RookBattleEmbergryph\n"
    "    goto_if_eq VAR_STARTER_MON, 1, FallenAshe_EventScript_RookBattleVerdrake\n"
    "    goto FallenAshe_EventScript_RookBattleAqualye\n"
    "\n"
    "FallenAshe_EventScript_RookBattleEmbergryph:\n"
    "    trainerbattle_single TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH, FallenAshe_Text_RookChallenge, FallenAshe_Text_RookLoses\n"
    "    goto FallenAshe_EventScript_RookAfterBattle\n"
    "\n"
    "FallenAshe_EventScript_RookBattleVerdrake:\n"
    "    trainerbattle_single TRAINER_FALLEN_ASHE_ROOK_VERDRAKE, FallenAshe_Text_RookChallenge, FallenAshe_Text_RookLoses\n"
    "    goto FallenAshe_EventScript_RookAfterBattle\n"
    "\n"
    "FallenAshe_EventScript_RookBattleAqualye:\n"
    "    trainerbattle_single TRAINER_FALLEN_ASHE_ROOK_AQUALYE, FallenAshe_Text_RookChallenge, FallenAshe_Text_RookLoses\n"
    "    goto FallenAshe_EventScript_RookAfterBattle\n"
    "\n"
    "FallenAshe_EventScript_RookAfterBattle:\n"
    "    msgbox FallenAshe_Text_RookHuntsYou, MSGBOX_DEFAULT\n")

replace_once(scr,
    "FallenAshe_Text_BallsFall:\n",
    "FallenAshe_EventScript_RookTakesEmbergryph:\n"
    "    msgbox FallenAshe_Text_RookTookEmbergryph, MSGBOX_DEFAULT\n"
    "    return\n\n"
    "FallenAshe_EventScript_RookTakesVerdrake:\n"
    "    msgbox FallenAshe_Text_RookTookVerdrake, MSGBOX_DEFAULT\n"
    "    return\n\n"
    "FallenAshe_EventScript_RookTakesAqualye:\n"
    "    msgbox FallenAshe_Text_RookTookAqualye, MSGBOX_DEFAULT\n"
    "    return\n\n"
    "FallenAshe_Text_RookTakesCounter:\n"
    "    .string \"ROOK: Oh, she bred these.\\p\"\n"
    "    .string \"You chose. Fair's fair.\\p\"\n"
    "    .string \"I'll take the counter.$\"\n\n"
    "FallenAshe_Text_RookTookEmbergryph:\n"
    "    .string \"Rook lifts the EMBERGRYPH's\\n\"\n"
    "    .string \"POKé BALL out of the dirt.\\p\"\n"
    "    .string \"ROOK: I look after everything\\n\"\n"
    "    .string \"I'm given.$\"\n\n"
    "FallenAshe_Text_RookTookVerdrake:\n"
    "    .string \"Rook lifts the VERDRAKE's\\n\"\n"
    "    .string \"POKé BALL out of the dirt.\\p\"\n"
    "    .string \"ROOK: I look after everything\\n\"\n"
    "    .string \"I'm given.$\"\n\n"
    "FallenAshe_Text_RookTookAqualye:\n"
    "    .string \"Rook lifts the AQUALYE's\\n\"\n"
    "    .string \"POKé BALL out of the dirt.\\p\"\n"
    "    .string \"ROOK: I look after everything\\n\"\n"
    "    .string \"I'm given.$\"\n\n"
    "FallenAshe_Text_BallsFall:\n")

# --- Acceptance check: story order must hold ------------------------------------
text = (root / scr).read_text()
base = text.index("Route101_EventScript_BirchsBag::")
order = ["FallenAshe_Text_BallsFall", "special ChooseStarter",
         "FallenAshe_Text_RookRevealsMark", "FallenAshe_Text_RookTakesCounter",
         "FLAG_FALLEN_ASHE_MOM_GONE", "VAR_FALLEN_ASHE_ECLIPSE",
         "trainerbattle_single TRAINER_FALLEN_ASHE_ROOK_EMBERGRYPH",
         "FallenAshe_EventScript_RookAfterBattle:", "FallenAshe_Text_RookHuntsYou"]
pos = [text.index(k, base) for k in order]
assert pos == sorted(pos), pos
print("Fallen Ashe Chapter One v2 applied: Rook takes the counter starter; Eclipse meter reserved")
