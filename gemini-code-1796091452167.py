import json
import math
import os
import sys
from typing import Any

import pandas as pd
import requests

API_URL = "https://topdeck.gg/api/v2/tournaments"
DEFAULT_API_KEY = "a8861b39-6f0c-4d43-8c31-7170bf875b78"


def wilson_interval(wins: int, total: int, z: float = 1.959964) -> tuple[float, float]:
    """Return (lower, upper) 95% Wilson score interval in [0.0, 1.0]."""
    if total <= 0:
        return (0.0, 0.0)
    p = wins / total
    z2 = z * z
    denom = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * total)) / total)) / denom
    return (max(0.0, round(center - margin, 4)), min(1.0, round(center + margin, 4)))


def deck_to_text(deck_obj: Any) -> str:
    """Normalize decklist strings or structured deck objects into searchable lowercase text."""
    if deck_obj is None:
        return ""
    if isinstance(deck_obj, str):
        return deck_obj.lower()
    if isinstance(deck_obj, dict):
        parts: list[str] = []
        for key in ("name", "archetype", "title", "format"):
            if isinstance(deck_obj.get(key), str):
                parts.append(deck_obj[key])
        for section in ("mainboard", "sideboard", "main", "cards", "decklist"):
            val = deck_obj.get(section)
            if isinstance(val, list):
                for item in val:
                    if isinstance(item, str):
                        parts.append(item)
                    elif isinstance(item, dict):
                        card_name = item.get("name") or item.get("card") or ""
                        qty = item.get("count") or item.get("quantity") or 1
                        parts.append(f"{qty} {card_name}")
            elif isinstance(val, dict):
                for card_name, qty in val.items():
                    parts.append(f"{qty} {card_name}")
        if not parts:
            parts.append(json.dumps(deck_obj))
        return "\n".join(parts).lower()
    return str(deck_obj).lower()


def classify_deck(deck_obj: Any) -> str:
    """
    Map a player's decklist / deck object to a Standard archetype label.
    Customize these signature card / archetype rules for the active Standard metagame.
    """
    text = deck_to_text(deck_obj).strip()
    if not text or text in ("none", "null", "{}", "[]"):
        return "Unknown"

    # Example Standard archetype heuristics—update as sets rotate
    rules: list[tuple[str, list[str]]] = [
        ("Mono-Red Aggro", ["monastery swiftspear", "heartfire hero", "manifold mouse", "monstrous rage"]),
        ("Azorius Control", ["temporary lockdown", "get lost", "three steps ahead", "sunfall"]),
        ("Golgari Midrange", ["glissa sunslayer", "mosswood dreadknight", "liliana of the veil", "withering torment"]),
        ("Domain Ramp", ["attraxa, grand unifier", "herd migration", "zur, eternal schemer", "up the beanstalk"]),
        ("Gruul Prowess", ["emberheart challenger", "screaming nemesis", "questing druid"]),
        ("Esper Pixie / Bounce", ["nurturing pixie", "hopeless nightmare", "stormchaser's talent"]),
    ]

    for archetype, keywords in rules:
        if any(kw in text for kw in keywords):
            return archetype

    return "Rogue / Other"


def extract_tournaments(raw_json: Any) -> list[dict[str, Any]]:
    """Handle either a top-level list of tournaments or a wrapped dict response."""
    if isinstance(raw_json, list):
        return [t for t in raw_json if isinstance(t, dict)]
    if isinstance(raw_json, dict):
        for key in ("data", "tournaments", "results", "items"):
            if isinstance(raw_json.get(key), list):
                return [t for t in raw_json[key] if isinstance(t, dict)]
    return []


def fetch_topdeck_tournaments(
    api_key: str,
    game: str = "Magic: The Gathering",
    fmt: str = "Standard",
    last_days: int = 90,
    participant_min: int = 16,
) -> list[dict[str, Any]]:
    """Query TopDeck.gg v2 tournaments endpoint with rounds and decklists."""
    payload = {
        "game": game,
        "format": fmt,
        "last": last_days,
        "participantMin": participant_min,
        "columns": [
            "name",
            "id",
            "decklist",
            "wins",
            "losses",
            "draws",
            "winsSwiss",
            "lossesSwiss",
            "winsBracket",
            "lossesBracket",
        ],
        "rounds": True,
        "tables": ["table", "players", "winner", "status"],
        "players": ["name", "id", "decklist"],
    }
    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json",
    }
    response = requests.post(API_URL, headers=headers, json=payload, timeout=45)
    response.raise_for_status()
    return extract_tournaments(response.json())


def build_datasets(tournaments: list[dict[str, Any]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build matchup_matrix.csv and archetype_summary.csv from tournament payloads."""
    # (player_arch, opponent_arch) -> [wins, losses, draws]
    pair_stats: dict[tuple[str, str], list[int]] = {}
    # archetype -> dict of aggregate metrics
    arch_stats: dict[str, dict[str, int]] = {}

    def ensure_arch(arch: str) -> dict[str, int]:
        if arch not in arch_stats:
            arch_stats[arch] = {
                "pilots": 0,
                "wins": 0,
                "losses": 0,
                "draws": 0,
                "matches": 0,
            }
        return arch_stats[arch]

    def add_pair_result(p_arch: str, o_arch: str, outcome: str) -> None:
        stats = pair_stats.setdefault((p_arch, o_arch), [0, 0, 0])
        if outcome == "W":
            stats[0] += 1
        elif outcome == "L":
            stats[1] += 1
        elif outcome == "D":
            stats[2] += 1

    for t in tournaments:
        player_to_arch: dict[str, str] = {}

        for entry in t.get("standings", []) or []:
            if not isinstance(entry, dict):
                continue
            pid = str(entry.get("id") or entry.get("name") or "").strip()
            deck = entry.get("decklist") or entry.get("deckObj") or entry.get("deck")
            arch = classify_deck(deck)
            if pid:
                player_to_arch[pid] = arch
            if entry.get("name") and str(entry.get("name")).strip() not in player_to_arch:
                player_to_arch[str(entry.get("name")).strip()] = arch
            ensure_arch(arch)["pilots"] += 1

        for rnd in t.get("rounds", []) or []:
            if not isinstance(rnd, dict):
                continue
            for tbl in rnd.get("tables", []) or []:
                if not isinstance(tbl, dict):
                    continue
                table_label = str(tbl.get("table", "")).lower()
                if "bye" in table_label:
                    continue

                players = tbl.get("players") or []
                if not isinstance(players, list) or len(players) != 2:
                    continue

                p1, p2 = players[0], players[1]
                if not isinstance(p1, dict) or not isinstance(p2, dict):
                    continue

                id1 = str(p1.get("id") or p1.get("name") or "").strip()
                id2 = str(p2.get("id") or p2.get("name") or "").strip()
                if not id1 or not id2:
                    continue

                arch1 = (
                    player_to_arch.get(id1)
                    or player_to_arch.get(str(p1.get("name", "")).strip())
                    or classify_deck(p1.get("decklist") or p1.get("deckObj"))
                )
                arch2 = (
                    player_to_arch.get(id2)
                    or player_to_arch.get(str(p2.get("name", "")).strip())
                    or classify_deck(p2.get("decklist") or p2.get("deckObj"))
                )

                s1 = ensure_arch(arch1)
                s2 = ensure_arch(arch2)

                winner_id = str(tbl.get("winner_id") or "").strip()
                winner_name = str(tbl.get("winner") or "").strip()
                status = str(tbl.get("status") or "").strip().lower()

                is_draw = (
                    status in ("draw", "drawn", "tie", "intentional draw")
                    or winner_id.lower() == "draw"
                    or winner_name.lower() == "draw"
                )

                p1_won = (
                    (winner_id and winner_id == str(p1.get("id") or "").strip())
                    or (winner_name and winner_name == str(p1.get("name") or "").strip())
                )
                p2_won = (
                    (winner_id and winner_id == str(p2.get("id") or "").strip())
                    or (winner_name and winner_name == str(p2.get("name") or "").strip())
                )

                if is_draw:
                    add_pair_result(arch1, arch2, "D")
                    add_pair_result(arch2, arch1, "D")
                    s1["draws"] += 1
                    s2["draws"] += 1
                    s1["matches"] += 1
                    s2["matches"] += 1
                elif p1_won and not p2_won:
                    add_pair_result(arch1, arch2, "W")
                    add_pair_result(arch2, arch1, "L")
                    s1["wins"] += 1
                    s2["losses"] += 1
                    s1["matches"] += 1
                    s2["matches"] += 1
                elif p2_won and not p1_won:
                    add_pair_result(arch2, arch1, "W")
                    add_pair_result(arch1, arch2, "L")
                    s2["wins"] += 1
                    s1["losses"] += 1
                    s1["matches"] += 1
                    s2["matches"] += 1

    matrix_rows = []
    for (p_arch, o_arch), (w, l, d) in sorted(pair_stats.items()):
        matches = w + l + d
        decided = w + l
        winrate = round(w / decided, 4) if decided > 0 else 0.0
        ci_low, ci_high = wilson_interval(w, decided) if decided > 0 else (0.0, 0.0)
        matrix_rows.append(
            {
                "player_archetype": p_arch,
                "opponent_archetype": o_arch,
                "wins": w,
                "losses": l,
                "draws": d,
                "matches": matches,
                "winrate": winrate,
                "ci_low": ci_low,
                "ci_high": ci_high,
            }
        )

    summary_rows = []
    for arch, st in sorted(arch_stats.items(), key=lambda item: item[1]["matches"], reverse=True):
        decided = st["wins"] + st["losses"]
        winrate = round(st["wins"] / decided, 4) if decided > 0 else 0.0
        ci_low, ci_high = wilson_interval(st["wins"], decided) if decided > 0 else (0.0, 0.0)
        summary_rows.append(
            {
                "archetype": arch,
                "pilots": st["pilots"],
                "wins": st["wins"],
                "losses": st["losses"],
                "draws": st["draws"],
                "matches": st["matches"],
                "winrate": winrate,
                "ci_low": ci_low,
                "ci_high": ci_high,
            }
        )

    return pd.DataFrame(matrix_rows), pd.DataFrame(summary_rows)


def main() -> None:
    api_key = os.environ.get("TOPDECK_API_KEY") or DEFAULT_API_KEY
    last_days = int(os.environ.get("TOPDECK_LAST_DAYS", "90"))
    participant_min = int(os.environ.get("TOPDECK_PARTICIPANT_MIN", "16"))

    print(f"Fetching Standard tournaments from the last {last_days} days (min {participant_min} players)...")
    try:
        tournaments = fetch_topdeck_tournaments(
            api_key=api_key,
            game="Magic: The Gathering",
            fmt="Standard",
            last_days=last_days,
            participant_min=participant_min,
        )
    except requests.HTTPError as exc:
        print(f"HTTP error from TopDeck.gg API: {exc}", file=sys.stderr)
        if exc.response is not None:
            print(exc.response.text[:500], file=sys.stderr)
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"Network error calling TopDeck.gg API: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Retrieved {len(tournaments)} tournaments.")
    with open("raw_tournaments.json", "w", encoding="utf-8") as f:
        json.dump(tournaments, f, indent=2)

    matrix_df, summary_df = build_datasets(tournaments)
    matrix_df.to_csv("matchup_matrix.csv", index=False)
    summary_df.to_csv("archetype_summary.csv", index=False)

    print(f"Wrote {len(matrix_df)} matchup pairs to matchup_matrix.csv")
    print(f"Wrote {len(summary_df)} archetypes to archetype_summary.csv")
    print("Saved raw response backup to raw_tournaments.json")


if __name__ == "__main__":
    main()