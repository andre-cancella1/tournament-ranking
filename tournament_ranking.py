from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from functools import reduce, partial, wraps

# Bônus de XP por classe validada
CLASS_MULTIPLIERS = {
    "assault": 1.2,
    "medic": 1.5,
    "sniper": 1.3,
}

match_logs = [
    {
        "id": "P01",
        "nick": "  xX_DrAgOn_Xx ",
        "class": "assault",
        "kills": 18,
        "deaths": 4,
        "completed": True,
    },
    {
        "id": "P02",
        "nick": "  ShadowNinja  ",
        "class": "sniper",
        "kills": 12,
        "deaths": 2,
        "completed": True,
    },
    {
        "id": "P03",
        "nick": "NoobMaster",
        "class": "medic",
        "kills": 5,
        "deaths": 10,
        "completed": False,
    },  # Deu rage quit (incompleta)
    {
        "id": "P04",
        "nick": "Hacker99",
        "class": "assault",
        "kills": -5,
        "deaths": 0,
        "completed": True,
    },  # Kills inválidos
    {
        "id": "P05",
        "nick": "  HealerPro  ",
        "class": "medic",
        "kills": 8,
        "deaths": 3,
        "completed": True,
    },
    {
        "id": "P06",
        "nick": "GhostPlayer",
        "class": "tank",
        "kills": 20,
        "deaths": 1,
        "completed": True,
    },  # Classe banida/inválida
    {
        "id": "P07",
        "nick": "BuggedUser",
        "class": "sniper",
        "kills": None,
        "deaths": 5,
        "completed": True,
    },  # Dado corrompido
]


def pipe(initial_value, *functions):
    return reduce(lambda accumulator, func: func(accumulator), functions, initial_value)


def audit(original_function):
    @wraps(
        original_function
    )  # Preserves __name__ and metadata from the original function
    def new_function(*args, **kwargs):
        print(f"--- Iniciando Operação: {original_function.__name__} ---")
        try:
            return original_function(*args, **kwargs)
        finally:
            # Ensures the operation is logged even if an exception occurs
            print(f"--- Finalizando operação: {original_function.__name__} ---")

    return new_function


def parse_non_negative_int(value):
    """Safely converts a value to a non-negative integer, or returns None if invalid."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        int_value = int(value)
        return int_value if int_value >= 0 else None
    except (ValueError, TypeError):
        return None


def is_valid_match(player, min_kills=1, allowed_classes=CLASS_MULTIPLIERS):
    if player.get("completed") is not True:
        return False
    if player.get("class") not in allowed_classes:
        return False
    deaths = parse_non_negative_int(player.get("deaths"))
    kills = parse_non_negative_int(player.get("kills"))
    return kills is not None and deaths is not None and kills >= min_kills


def calculate_player_score(
    player, base_xp_per_kill=100, death_penalty=30, multiplier=CLASS_MULTIPLIERS
):

    kills = parse_non_negative_int(player.get("kills")) or 0
    deaths = parse_non_negative_int(player.get("deaths")) or 0
    class_multiplier = multiplier.get(player.get("class"), 1)

    raw_xp = max(0, (kills * base_xp_per_kill) - (deaths * death_penalty))
    final_xp = round(raw_xp * class_multiplier)
    kd = kills / (deaths if deaths != 0 else 1)

    return {
        **player,
        "nick": str(player.get("nick", "")).strip().lower(),
        "final_xp": final_xp,
        "kd": kd,
    }


filter_eligible = partial(
    filter, partial(is_valid_match, min_kills=1, allowed_classes=CLASS_MULTIPLIERS)
)
compute_scores = partial(
    map,
    partial(calculate_player_score, base_xp_per_kill=100, death_penalty=30)
)
sort_leaderboard = partial(
    sorted, key=lambda player: player.get("final_xp", 0), reverse=True
)


@audit
def generate_leaderboard(match_logs):
    return pipe(match_logs, filter_eligible, compute_scores, sort_leaderboard)


def show_leaderboard(leaderboard):
    lines = "\n".join(
        f"{position}º | {player.get('id', 'N/A')} | {player.get('nick', 'Unknown')} | Class: {player.get('class', '')} | Kills: {player.get('kills', 0)} | Deaths: {player.get('deaths', 0)} | XP: {player.get('final_xp', 0)} | K/D: {player.get('kd', 0):.2f}"
        for position, player in enumerate(leaderboard, start=1)
    )
    return lines

if __name__ == "__main__":
    ranking = generate_leaderboard(match_logs)
    total_kills = sum(p.get("kills", 0) for p in ranking)

    print("\n LEADERBOARD DA PARTIDA ")
    print(show_leaderboard(ranking))
    print(f"\n Total de Abates (Jogadores Válidos): {total_kills} kills")