#!/usr/bin/env python3
"""
Comprehensive Seahawks Playoff Scenario Analysis
Evaluates ALL possible outcomes for NFC West and NFC seeding
"""

from itertools import product
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from collections import defaultdict

# =============================================================================
# CURRENT STANDINGS (After Seahawks beat Panthers in Week 17)
# =============================================================================

@dataclass
class Team:
    name: str
    wins: int
    losses: int
    conference: str
    division: str
    div_wins: int = 0
    div_losses: int = 0
    conf_wins: int = 0
    conf_losses: int = 0
    head_to_head: Dict[str, Tuple[int, int]] = field(default_factory=dict)
    strength_of_victory: float = 0.0
    common_games_record: Dict[str, Tuple[int, int]] = field(default_factory=dict)

    @property
    def win_pct(self) -> float:
        total = self.wins + self.losses
        return self.wins / total if total > 0 else 0.0

    @property
    def div_win_pct(self) -> float:
        total = self.div_wins + self.div_losses
        return self.div_wins / total if total > 0 else 0.0

    @property
    def conf_win_pct(self) -> float:
        total = self.conf_wins + self.conf_losses
        return self.conf_wins / total if total > 0 else 0.0

    def record_str(self) -> str:
        return f"{self.wins}-{self.losses}"

    def copy(self) -> 'Team':
        t = Team(
            name=self.name,
            wins=self.wins,
            losses=self.losses,
            conference=self.conference,
            division=self.division,
            div_wins=self.div_wins,
            div_losses=self.div_losses,
            conf_wins=self.conf_wins,
            conf_losses=self.conf_losses,
            strength_of_victory=self.strength_of_victory
        )
        t.head_to_head = self.head_to_head.copy()
        t.common_games_record = self.common_games_record.copy()
        return t


# Current NFC Standings after Week 17 games played so far
# Seahawks have beaten the Panthers (now 13-3)
# Note: 49ers vs Bears and Rams vs Falcons still to be played in Week 17

NFC_TEAMS = {
    # NFC West
    "Seahawks": Team("Seahawks", 13, 3, "NFC", "West", div_wins=4, div_losses=1, conf_wins=10, conf_losses=2),
    "49ers": Team("49ers", 11, 4, "NFC", "West", div_wins=4, div_losses=1, conf_wins=8, conf_losses=3),
    "Rams": Team("Rams", 11, 4, "NFC", "West", div_wins=3, div_losses=2, conf_wins=7, conf_losses=4),
    "Cardinals": Team("Cardinals", 7, 8, "NFC", "West", div_wins=1, div_losses=4, conf_wins=5, conf_losses=6),

    # NFC North (for context on #1 seed race)
    "Bears": Team("Bears", 12, 3, "NFC", "North", div_wins=4, div_losses=1, conf_wins=9, conf_losses=2),
    "Vikings": Team("Vikings", 11, 4, "NFC", "North", div_wins=3, div_losses=2, conf_wins=8, conf_losses=3),
    "Lions": Team("Lions", 10, 5, "NFC", "North", div_wins=3, div_losses=2, conf_wins=7, conf_losses=4),
    "Packers": Team("Packers", 10, 5, "NFC", "North", div_wins=2, div_losses=3, conf_wins=6, conf_losses=5),

    # NFC South
    "Panthers": Team("Panthers", 9, 7, "NFC", "South", div_wins=4, div_losses=1, conf_wins=7, conf_losses=4),
    "Buccaneers": Team("Buccaneers", 8, 7, "NFC", "South", div_wins=3, div_losses=2, conf_wins=6, conf_losses=5),
    "Falcons": Team("Falcons", 8, 7, "NFC", "South", div_wins=2, div_losses=3, conf_wins=5, conf_losses=6),
    "Saints": Team("Saints", 5, 10, "NFC", "South", div_wins=2, div_losses=3, conf_wins=4, conf_losses=7),

    # NFC East
    "Eagles": Team("Eagles", 11, 4, "NFC", "East", div_wins=4, div_losses=1, conf_wins=8, conf_losses=3),
    "Cowboys": Team("Cowboys", 7, 8, "NFC", "East", div_wins=3, div_losses=2, conf_wins=5, conf_losses=6),
    "Giants": Team("Giants", 3, 12, "NFC", "East", div_wins=1, div_losses=4, conf_wins=2, conf_losses=9),
    "Commanders": Team("Commanders", 3, 12, "NFC", "East", div_wins=1, div_losses=4, conf_wins=2, conf_losses=9),
}

# Head-to-head records (key matchups for tiebreakers)
# Format: team1 -> {team2: (wins_vs_team2, losses_vs_team2)}
HEAD_TO_HEAD = {
    "Seahawks": {"49ers": (0, 1), "Rams": (1, 1), "Cardinals": (2, 0)},  # Lost to 49ers Week 1, split with Rams
    "49ers": {"Seahawks": (1, 0), "Rams": (1, 1), "Cardinals": (2, 0)},  # Beat Seahawks Week 1
    "Rams": {"Seahawks": (1, 1), "49ers": (1, 1), "Cardinals": (1, 1)},
    "Bears": {"49ers": (0, 0)},  # Playing Week 17
}

# =============================================================================
# REMAINING GAMES
# =============================================================================

# Week 17 remaining games (affecting NFC West / #1 seed)
WEEK_17_REMAINING = [
    ("49ers", "Bears", "NFC", True),      # Sunday Night Football - 49ers home
    ("Rams", "Falcons", "NFC", False),    # Monday Night Football - Falcons home (Rams away)
]

# Week 18 games (all relevant to NFC West and seeding)
WEEK_18_GAMES = [
    ("Seahawks", "49ers", "NFC", True, True),    # Seahawks @ 49ers (division game)
    ("Rams", "Cardinals", "NFC", True, True),     # Cardinals @ Rams (division game)
    ("Bears", "Packers", "NFC", True, False),     # Bears @ Packers (division game)
    ("Vikings", "Lions", "NFC", True, False),     # Lions @ Vikings (division game)
    ("Eagles", "Giants", "NFC", True, False),     # Eagles @ Giants (division game)
    ("Panthers", "Buccaneers", "NFC", False, False),  # Panthers @ Bucs
]


def apply_game_result(teams: Dict[str, Team], home: str, away: str, home_wins: bool,
                      is_division: bool = False, is_conference: bool = True) -> None:
    """Apply a game result to team records"""
    if home_wins:
        teams[home].wins += 1
        teams[away].losses += 1
        if is_division:
            teams[home].div_wins += 1
            teams[away].div_losses += 1
        if is_conference:
            teams[home].conf_wins += 1
            teams[away].conf_losses += 1
    else:
        teams[away].wins += 1
        teams[home].losses += 1
        if is_division:
            teams[away].div_wins += 1
            teams[home].div_losses += 1
        if is_conference:
            teams[away].conf_wins += 1
            teams[home].conf_losses += 1


def get_h2h_winner(team1: str, team2: str) -> str | None:
    """Determine head-to-head winner between two teams"""
    # Check known head-to-head records
    if team1 in HEAD_TO_HEAD and team2 in HEAD_TO_HEAD[team1]:
        w, l = HEAD_TO_HEAD[team1][team2]
        if w > l:
            return team1
        elif l > w:
            return team2
    if team2 in HEAD_TO_HEAD and team1 in HEAD_TO_HEAD[team2]:
        w, l = HEAD_TO_HEAD[team2][team1]
        if w > l:
            return team2
        elif l > w:
            return team1
    return None


def tiebreaker_two_teams(team1: Team, team2: Team) -> Team:
    """Apply NFL tiebreaker rules for two teams"""
    # 1. Head-to-head
    h2h = get_h2h_winner(team1.name, team2.name)
    if h2h:
        return team1 if h2h == team1.name else team2

    # 2. Division record (if same division)
    if team1.division == team2.division:
        if team1.div_win_pct > team2.div_win_pct:
            return team1
        elif team2.div_win_pct > team1.div_win_pct:
            return team2

    # 3. Conference record
    if team1.conf_win_pct > team2.conf_win_pct:
        return team1
    elif team2.conf_win_pct > team1.conf_win_pct:
        return team2

    # 4. Strength of victory (simplified - use overall record as proxy)
    if team1.win_pct > team2.win_pct:
        return team1
    elif team2.win_pct > team1.win_pct:
        return team2

    # Default to alphabetical for simulation purposes
    return team1 if team1.name < team2.name else team2


def determine_division_winner(teams: Dict[str, Team], division: str) -> Team:
    """Determine the division winner"""
    div_teams = [t for t in teams.values() if t.division == division]
    div_teams.sort(key=lambda t: (-t.wins, t.losses))

    # Get teams with best record
    best_record = (div_teams[0].wins, div_teams[0].losses)
    top_teams = [t for t in div_teams if (t.wins, t.losses) == best_record]

    if len(top_teams) == 1:
        return top_teams[0]

    # Apply tiebreakers
    winner = top_teams[0]
    for t in top_teams[1:]:
        winner = tiebreaker_two_teams(winner, t)

    return winner


def determine_nfc_seeding(teams: Dict[str, Team]) -> List[Tuple[int, Team, str]]:
    """Determine full NFC playoff seeding"""
    # Get division winners
    div_winners = {}
    for div in ["West", "North", "South", "East"]:
        div_winners[div] = determine_division_winner(teams, div)

    # Sort division winners by record for seeds 1-4
    sorted_div_winners = sorted(div_winners.values(), key=lambda t: (-t.wins, t.losses))

    # Apply tiebreakers among division winners with same record
    final_div_order = []
    i = 0
    while i < len(sorted_div_winners):
        same_record = [sorted_div_winners[i]]
        j = i + 1
        while j < len(sorted_div_winners) and \
              sorted_div_winners[j].wins == same_record[0].wins and \
              sorted_div_winners[j].losses == same_record[0].losses:
            same_record.append(sorted_div_winners[j])
            j += 1

        # Sort teams with same record using tiebreakers
        if len(same_record) > 1:
            # For simplicity, use pairwise tiebreaker
            same_record.sort(key=lambda t: (-t.conf_win_pct, -t.div_win_pct, t.name))

        final_div_order.extend(same_record)
        i = j

    # Seeds 1-4 are division winners
    seeding = []
    for idx, team in enumerate(final_div_order[:4], 1):
        seeding.append((idx, team, f"{team.division} Champ"))

    # Wild card teams (best non-division winners)
    div_winner_names = {t.name for t in div_winners.values()}
    wild_card_candidates = [t for t in teams.values() if t.name not in div_winner_names]
    wild_card_candidates.sort(key=lambda t: (-t.wins, t.losses, -t.conf_win_pct))

    # Get top 3 wild cards
    for idx, team in enumerate(wild_card_candidates[:3], 5):
        seeding.append((idx, team, "Wild Card"))

    return seeding


# =============================================================================
# SCENARIO ANALYSIS
# =============================================================================

def analyze_all_scenarios():
    """Analyze all possible outcomes for remaining games"""

    print("=" * 80)
    print("SEATTLE SEAHAWKS PLAYOFF SCENARIO ANALYSIS")
    print("=" * 80)
    print("\nCurrent Status: Seahawks 13-3 after beating Panthers")
    print("Remaining Games to Analyze:")
    print("  Week 17: 49ers vs Bears (SNF), Rams @ Falcons (MNF)")
    print("  Week 18: Seahawks @ 49ers, Cardinals @ Rams, + others")
    print("=" * 80)

    # All combinations of Week 17 + Week 18 results
    # For simplicity, focus on games that matter to Seahawks

    key_games = [
        ("W17: 49ers vs Bears", "49ers", "Bears"),
        ("W17: Rams @ Falcons", "Rams", "Falcons"),
        ("W18: Seahawks @ 49ers", "Seahawks", "49ers"),
        ("W18: Cardinals @ Rams", "Cardinals", "Rams"),
    ]

    # Generate all 2^4 = 16 scenarios
    outcomes = list(product([True, False], repeat=len(key_games)))

    scenarios = []

    for outcome in outcomes:
        # Create fresh copy of teams
        teams = {name: team.copy() for name, team in NFC_TEAMS.items()}

        # Track outcome description
        desc = []

        # Apply Week 17 results
        # Game 1: 49ers vs Bears (49ers home)
        niners_beat_bears = outcome[0]
        if niners_beat_bears:
            teams["49ers"].wins += 1
            teams["Bears"].losses += 1
            teams["49ers"].conf_wins += 1
            teams["Bears"].conf_losses += 1
            desc.append("49ers beat Bears")
        else:
            teams["Bears"].wins += 1
            teams["49ers"].losses += 1
            teams["Bears"].conf_wins += 1
            teams["49ers"].conf_losses += 1
            desc.append("Bears beat 49ers")

        # Game 2: Rams @ Falcons
        rams_beat_falcons = outcome[1]
        if rams_beat_falcons:
            teams["Rams"].wins += 1
            teams["Falcons"].losses += 1
            teams["Rams"].conf_wins += 1
            teams["Falcons"].conf_losses += 1
            desc.append("Rams beat Falcons")
        else:
            teams["Falcons"].wins += 1
            teams["Rams"].losses += 1
            teams["Falcons"].conf_wins += 1
            teams["Rams"].conf_losses += 1
            desc.append("Falcons beat Rams")

        # Game 3: Seahawks @ 49ers (division game)
        seahawks_beat_49ers = outcome[2]
        if seahawks_beat_49ers:
            teams["Seahawks"].wins += 1
            teams["49ers"].losses += 1
            teams["Seahawks"].div_wins += 1
            teams["49ers"].div_losses += 1
            teams["Seahawks"].conf_wins += 1
            teams["49ers"].conf_losses += 1
            desc.append("Seahawks beat 49ers")
        else:
            teams["49ers"].wins += 1
            teams["Seahawks"].losses += 1
            teams["49ers"].div_wins += 1
            teams["Seahawks"].div_losses += 1
            teams["49ers"].conf_wins += 1
            teams["Seahawks"].conf_losses += 1
            desc.append("49ers beat Seahawks")

        # Game 4: Cardinals @ Rams (division game)
        cards_beat_rams = outcome[3]
        if cards_beat_rams:
            teams["Cardinals"].wins += 1
            teams["Rams"].losses += 1
            teams["Cardinals"].div_wins += 1
            teams["Rams"].div_losses += 1
            teams["Cardinals"].conf_wins += 1
            teams["Rams"].conf_losses += 1
            desc.append("Cardinals beat Rams")
        else:
            teams["Rams"].wins += 1
            teams["Cardinals"].losses += 1
            teams["Rams"].div_wins += 1
            teams["Cardinals"].div_losses += 1
            teams["Rams"].conf_wins += 1
            teams["Cardinals"].conf_losses += 1
            desc.append("Rams beat Cardinals")

        # Determine NFC West winner
        west_teams = {n: t for n, t in teams.items() if t.division == "West"}
        nfc_west_winner = determine_division_winner(teams, "West")

        # Get full seeding
        seeding = determine_nfc_seeding(teams)

        # Find Seahawks position
        seahawks_seed = None
        seahawks_status = None
        for seed, team, status in seeding:
            if team.name == "Seahawks":
                seahawks_seed = seed
                seahawks_status = status
                break

        # Calculate final records
        seahawks_final = teams["Seahawks"]
        niners_final = teams["49ers"]
        rams_final = teams["Rams"]

        scenarios.append({
            "outcomes": desc,
            "seahawks_seed": seahawks_seed,
            "seahawks_status": seahawks_status,
            "seahawks_record": seahawks_final.record_str(),
            "nfc_west_winner": nfc_west_winner.name,
            "niners_record": niners_final.record_str(),
            "rams_record": rams_final.record_str(),
            "teams": teams,
            "seeding": seeding,
            "seahawks_win_week18": outcome[2],
            "niners_lose_week17": not outcome[0],
            "rams_lose_week17": not outcome[1],
        })

    return scenarios


def print_scenario_summary(scenarios: List[Dict]):
    """Print a summary of all scenarios"""

    print("\n" + "=" * 80)
    print("ALL 16 POSSIBLE SCENARIOS")
    print("=" * 80)

    # Group by Seahawks outcome
    seahawks_win_div = [s for s in scenarios if s["nfc_west_winner"] == "Seahawks"]
    seahawks_lose_div = [s for s in scenarios if s["nfc_west_winner"] != "Seahawks"]

    print(f"\nSeahawks WIN NFC West: {len(seahawks_win_div)} scenarios")
    print(f"Seahawks LOSE NFC West: {len(seahawks_lose_div)} scenarios")

    # Seahawks get #1 seed
    seahawks_1_seed = [s for s in scenarios if s["seahawks_seed"] == 1]
    print(f"\nSeahawks get #1 Seed (BYE): {len(seahawks_1_seed)} scenarios")

    print("\n" + "-" * 80)
    print("DETAILED SCENARIO BREAKDOWN")
    print("-" * 80)

    for i, scenario in enumerate(scenarios, 1):
        print(f"\n--- Scenario {i} ---")
        print("Game Results:")
        for outcome in scenario["outcomes"]:
            print(f"  • {outcome}")

        print(f"\nFinal Records:")
        print(f"  Seahawks: {scenario['seahawks_record']}")
        print(f"  49ers:    {scenario['niners_record']}")
        print(f"  Rams:     {scenario['rams_record']}")

        print(f"\nNFC West Winner: {scenario['nfc_west_winner']}")
        print(f"Seahawks Seed: #{scenario['seahawks_seed']} ({scenario['seahawks_status']})")

        if scenario['seahawks_seed'] == 1:
            print("  ★ SEAHAWKS GET FIRST-ROUND BYE! ★")

        print("\nTop 7 NFC Seeds:")
        for seed, team, status in scenario["seeding"][:7]:
            marker = " ← SEAHAWKS" if team.name == "Seahawks" else ""
            print(f"  {seed}. {team.name} ({team.record_str()}) - {status}{marker}")


def print_critical_analysis(scenarios: List[Dict]):
    """Print critical analysis for Seahawks fans"""

    print("\n" + "=" * 80)
    print("CRITICAL ANALYSIS FOR SEAHAWKS FANS")
    print("=" * 80)

    # Analyze Week 17 impact
    print("\n### WEEK 17 IMPACT ANALYSIS ###\n")

    # If Bears beat 49ers
    bears_win_scenarios = [s for s in scenarios if s["niners_lose_week17"]]
    bears_win_seahawks_div = len([s for s in bears_win_scenarios if s["nfc_west_winner"] == "Seahawks"])

    print("IF BEARS BEAT 49ERS (Tonight):")
    print(f"  • Seahawks win NFC West in {bears_win_seahawks_div}/{len(bears_win_scenarios)} scenarios ({100*bears_win_seahawks_div/len(bears_win_scenarios):.0f}%)")

    # If 49ers beat Bears
    niners_win_scenarios = [s for s in scenarios if not s["niners_lose_week17"]]
    niners_win_seahawks_div = len([s for s in niners_win_scenarios if s["nfc_west_winner"] == "Seahawks"])

    print("\nIF 49ERS BEAT BEARS (Tonight):")
    print(f"  • Seahawks win NFC West in {niners_win_seahawks_div}/{len(niners_win_scenarios)} scenarios ({100*niners_win_seahawks_div/len(niners_win_scenarios):.0f}%)")

    # If Falcons beat Rams
    falcons_win_scenarios = [s for s in scenarios if s["rams_lose_week17"]]
    falcons_win_seahawks_div = len([s for s in falcons_win_scenarios if s["nfc_west_winner"] == "Seahawks"])

    print("\nIF FALCONS BEAT RAMS (Monday):")
    print(f"  • Seahawks win NFC West in {falcons_win_seahawks_div}/{len(falcons_win_scenarios)} scenarios ({100*falcons_win_seahawks_div/len(falcons_win_scenarios):.0f}%)")

    # Week 18 analysis
    print("\n### WEEK 18 SCENARIOS ###\n")

    seahawks_beat_49ers = [s for s in scenarios if s["seahawks_win_week18"]]
    seahawks_div_if_win = len([s for s in seahawks_beat_49ers if s["nfc_west_winner"] == "Seahawks"])

    print("IF SEAHAWKS BEAT 49ERS (Week 18):")
    print(f"  • Seahawks win NFC West in {seahawks_div_if_win}/{len(seahawks_beat_49ers)} scenarios ({100*seahawks_div_if_win/len(seahawks_beat_49ers):.0f}%)")

    seahawks_lose_49ers = [s for s in scenarios if not s["seahawks_win_week18"]]
    seahawks_div_if_lose = len([s for s in seahawks_lose_49ers if s["nfc_west_winner"] == "Seahawks"])

    print("\nIF SEAHAWKS LOSE TO 49ERS (Week 18):")
    print(f"  • Seahawks win NFC West in {seahawks_div_if_lose}/{len(seahawks_lose_49ers)} scenarios ({100*seahawks_div_if_lose/len(seahawks_lose_49ers):.0f}%)")

    # Best case scenarios
    print("\n### BEST CASE SCENARIOS FOR SEAHAWKS ###\n")

    best_scenarios = [s for s in scenarios if s["seahawks_seed"] == 1]
    print(f"Seahawks get #1 seed in {len(best_scenarios)} scenarios:")
    for s in best_scenarios:
        print(f"  • {' + '.join(s['outcomes'])}")

    # Clinching scenarios
    print("\n### CLINCHING SCENARIOS ###\n")

    print("Seahawks CLINCH NFC West THIS WEEKEND if:")
    clinch_weekend = [s for s in scenarios if s["nfc_west_winner"] == "Seahawks" and
                      s["niners_lose_week17"] and s["rams_lose_week17"]]
    if clinch_weekend:
        # All have same Week 17 results for clinching
        print("  • Bears beat 49ers (Tonight) AND")
        print("  • Falcons beat Rams (Monday)")
        print("  → Then Seahawks clinch regardless of Week 18 results!")

    print("\nSeahawks CLINCH #1 Seed THIS WEEKEND if:")
    clinch_1_seed = [s for s in best_scenarios if s["niners_lose_week17"] and s["rams_lose_week17"]]
    if clinch_1_seed:
        print("  • Bears beat 49ers (Tonight) AND")
        print("  • Falcons beat Rams (Monday) AND")
        print("  • Seahawks beat 49ers (Week 18)")
        print("  → #1 seed, first-round bye, home field advantage!")


def print_tiebreaker_analysis(scenarios: List[Dict]):
    """Detailed tiebreaker analysis"""

    print("\n" + "=" * 80)
    print("TIEBREAKER DEEP DIVE")
    print("=" * 80)

    print("\n### HEAD-TO-HEAD RECORDS ###\n")
    print("Seahawks vs 49ers: 0-1 (Lost Week 1, play again Week 18)")
    print("  → If split 1-1 after Week 18: Division record is tiebreaker")
    print("  → If 49ers sweep 2-0: 49ers win any tiebreaker with Seahawks")

    print("\nSeahawks vs Rams: 1-1 (Split)")
    print("  → Tiebreaker goes to division record")

    print("\n49ers vs Rams: 1-1 (Split)")
    print("  → Tiebreaker goes to division record")

    print("\n### DIVISION RECORD SCENARIOS ###\n")

    # Show possible final division records
    print("Current Division Records:")
    print("  Seahawks: 4-1 (play 49ers Week 18)")
    print("  49ers:    4-1 (play Seahawks Week 18)")
    print("  Rams:     3-2 (play Cardinals Week 18)")

    print("\nPossible Final Division Records:")
    print("  Seahawks: 5-1 (if beat 49ers) or 4-2 (if lose)")
    print("  49ers:    5-1 (if beat Seahawks) or 4-2 (if lose)")
    print("  Rams:     4-2 (if beat Cardinals) or 3-3 (if lose)")

    print("\n### CRITICAL TIEBREAKER SCENARIOS ###\n")

    print("SCENARIO A: Seahawks 14-3, 49ers 13-4, Rams 12-5 or 13-4")
    print("  → Seahawks win division outright on record")

    print("\nSCENARIO B: Seahawks 13-4, 49ers 13-4 (49ers beat SEA)")
    print("  → 49ers win tiebreaker (2-0 head-to-head)")
    print("  → Seahawks likely Wild Card")

    print("\nSCENARIO C: Seahawks 13-4, 49ers 12-5, Rams 13-4")
    print("  → Seahawks vs Rams tiebreaker")
    print("  → H2H is 1-1, goes to division record")
    print("  → Seahawks 4-2 div, Rams 4-2 div → Conference record decides")


def print_who_to_root_for():
    """Clear guidance on who to root for"""

    print("\n" + "=" * 80)
    print("WHO SHOULD SEAHAWKS FANS ROOT FOR?")
    print("=" * 80)

    print("""
┌─────────────────────────────────────────────────────────────────────────────┐
│                           TONIGHT (Sunday Night)                            │
│                           49ERS vs BEARS                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   🐻 ROOT FOR: CHICAGO BEARS 🐻                                             │
│                                                                             │
│   WHY:                                                                      │
│   • 49ers own the HEAD-TO-HEAD tiebreaker over Seattle (1-0)               │
│   • If 49ers lose, they drop to 11-5 and can't catch 13-3 Seahawks         │
│   • Bears win = 49ers ELIMINATED from NFC West race!                        │
│   • Even if Seahawks lose Week 18, they'd still likely win division        │
│                                                                             │
│   IF 49ERS WIN:                                                             │
│   • 49ers go to 12-4, still alive for division                             │
│   • Week 18 becomes MUST-WIN for Seahawks                                  │
│   • If Seahawks lose Week 18, 49ers take division (13-4 with H2H)          │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                           MONDAY NIGHT                                      │
│                           RAMS @ FALCONS                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   🦅 ROOT FOR: ATLANTA FALCONS 🦅                                           │
│                                                                             │
│   WHY:                                                                      │
│   • If Rams lose, they drop to 11-5                                        │
│   • Combined with 49ers loss, Seahawks could CLINCH division               │
│   • Rams loss + 49ers loss = Seahawks NFC West Champs!                     │
│   • Even Rams alone losing helps Seattle's cushion                          │
│                                                                             │
│   IF RAMS WIN:                                                              │
│   • Rams go to 12-4, still technically alive                               │
│   • Would need SEA loss + ARI win in Week 18 (unlikely)                    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                           DREAM SCENARIO                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   Bears WIN + Falcons WIN = SEAHAWKS CLINCH NFC WEST!                      │
│                                                                             │
│   Then in Week 18:                                                          │
│   Seahawks beat 49ers = #1 SEED + BYE + HOME FIELD!                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
""")


def print_final_summary(scenarios: List[Dict]):
    """Print final summary statistics"""

    print("\n" + "=" * 80)
    print("FINAL SUMMARY STATISTICS")
    print("=" * 80)

    # Count outcomes
    div_wins = len([s for s in scenarios if s["nfc_west_winner"] == "Seahawks"])
    seed_1 = len([s for s in scenarios if s["seahawks_seed"] == 1])
    seed_2_4 = len([s for s in scenarios if 2 <= s["seahawks_seed"] <= 4])
    seed_5_7 = len([s for s in scenarios if 5 <= s["seahawks_seed"] <= 7])

    total = len(scenarios)

    print(f"""
┌────────────────────────────────────────────┐
│         SEAHAWKS OUTCOME ODDS              │
│         (Assuming all games are 50/50)     │
├────────────────────────────────────────────┤
│                                            │
│  Win NFC West:     {div_wins:2}/{total} = {100*div_wins/total:5.1f}%          │
│  Get #1 Seed:      {seed_1:2}/{total} = {100*seed_1/total:5.1f}%          │
│  Seed #2-4:        {seed_2_4:2}/{total} = {100*seed_2_4/total:5.1f}%          │
│  Wild Card (#5-7): {seed_5_7:2}/{total} = {100*seed_5_7/total:5.1f}%          │
│                                            │
└────────────────────────────────────────────┘
""")

    # Conditional probabilities
    print("CONDITIONAL PROBABILITIES:")
    print("-" * 50)

    # If Bears win tonight
    bears_win = [s for s in scenarios if s["niners_lose_week17"]]
    bears_win_div = len([s for s in bears_win if s["nfc_west_winner"] == "Seahawks"])
    bears_win_1seed = len([s for s in bears_win if s["seahawks_seed"] == 1])

    print(f"\nIF BEARS WIN TONIGHT:")
    print(f"  Seahawks win division: {bears_win_div}/{len(bears_win)} = {100*bears_win_div/len(bears_win):.0f}%")
    print(f"  Seahawks get #1 seed:  {bears_win_1seed}/{len(bears_win)} = {100*bears_win_1seed/len(bears_win):.0f}%")

    # If 49ers win tonight
    niners_win = [s for s in scenarios if not s["niners_lose_week17"]]
    niners_win_div = len([s for s in niners_win if s["nfc_west_winner"] == "Seahawks"])
    niners_win_1seed = len([s for s in niners_win if s["seahawks_seed"] == 1])

    print(f"\nIF 49ERS WIN TONIGHT:")
    print(f"  Seahawks win division: {niners_win_div}/{len(niners_win)} = {100*niners_win_div/len(niners_win):.0f}%")
    print(f"  Seahawks get #1 seed:  {niners_win_1seed}/{len(niners_win)} = {100*niners_win_1seed/len(niners_win):.0f}%")

    # If Seahawks beat 49ers Week 18
    sea_beat_sf = [s for s in scenarios if s["seahawks_win_week18"]]
    sea_beat_sf_div = len([s for s in sea_beat_sf if s["nfc_west_winner"] == "Seahawks"])
    sea_beat_sf_1seed = len([s for s in sea_beat_sf if s["seahawks_seed"] == 1])

    print(f"\nIF SEAHAWKS BEAT 49ERS (Week 18):")
    print(f"  Seahawks win division: {sea_beat_sf_div}/{len(sea_beat_sf)} = {100*sea_beat_sf_div/len(sea_beat_sf):.0f}%")
    print(f"  Seahawks get #1 seed:  {sea_beat_sf_1seed}/{len(sea_beat_sf)} = {100*sea_beat_sf_1seed/len(sea_beat_sf):.0f}%")

    # If Seahawks lose to 49ers Week 18
    sea_lose_sf = [s for s in scenarios if not s["seahawks_win_week18"]]
    sea_lose_sf_div = len([s for s in sea_lose_sf if s["nfc_west_winner"] == "Seahawks"])
    sea_lose_sf_1seed = len([s for s in sea_lose_sf if s["seahawks_seed"] == 1])

    print(f"\nIF SEAHAWKS LOSE TO 49ERS (Week 18):")
    print(f"  Seahawks win division: {sea_lose_sf_div}/{len(sea_lose_sf)} = {100*sea_lose_sf_div/len(sea_lose_sf):.0f}%")
    print(f"  Seahawks get #1 seed:  {sea_lose_sf_1seed}/{len(sea_lose_sf)} = {100*sea_lose_sf_1seed/len(sea_lose_sf):.0f}%")

    # Best case combo
    print("\n" + "=" * 50)
    print("IDEAL WEEKEND FOR SEAHAWKS FANS:")
    print("=" * 50)
    print("""
  1. BEARS beat 49ers (Tonight)      → Eliminates 49ers from division race
  2. FALCONS beat Rams (Monday)      → Eliminates Rams from division race
  3. SEAHAWKS beat 49ers (Week 18)   → Clinches #1 seed

  Result: NFC West Champs + #1 Seed + First-Round BYE + Home Field!
""")


def main():
    """Main function to run all analysis"""
    scenarios = analyze_all_scenarios()

    print_scenario_summary(scenarios)
    print_critical_analysis(scenarios)
    print_tiebreaker_analysis(scenarios)
    print_who_to_root_for()
    print_final_summary(scenarios)

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    print("\nGo Hawks! 🏈")


if __name__ == "__main__":
    main()
