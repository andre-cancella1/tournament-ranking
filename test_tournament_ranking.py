import pytest

from tournament_ranking import (
    calculate_player_score,
    generate_leaderboard,
    is_valid_match,
    parse_non_negative_int,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("18", 18),
        ("0", 0),
        ("-5", None),
        ("invalid", None),
        (True, None),
        (None, None),
    ],
)
def test_parse_non_negative_int(value, expected):
    assert parse_non_negative_int(value) == expected


@pytest.mark.parametrize(
    ("updates", "min_kills", "expected"),
    [
        ({}, 1, True),
        ({"completed": False}, 1, False),
        ({"class": "tank"}, 1, False),
        ({"kills": -3}, 1, False),
        ({"kills": None}, 1, False),
        ({"deaths": -1}, 1, False),
        ({"kills": 5}, 5, True),
        ({"kills": 4}, 5, False),
    ],
)
def test_is_valid_match(updates, min_kills, expected):
    player = {
        "id": "P01",
        "nick": "Player1",
        "class": "assault",
        "kills": 10,
        "deaths": 2,
        "completed": True,
    }

    assert is_valid_match({**player, **updates}, min_kills=min_kills) is expected


@pytest.mark.parametrize(
    ("kills", "deaths", "player_class", "expected_xp", "expected_kd"),
    [
        (10, 2, "assault", 1128, 5),
        (3, 0, "unknown", 300, 3),
        (0, 10, "medic", 0, 0),
        (None, None, "sniper", 0, 0),
    ],
)
def test_calculate_player_score(kills, deaths, player_class, expected_xp, expected_kd):
    player = {
        "id": "P01",
        "nick": "  Player1 ",
        "class": player_class,
        "kills": kills,
        "deaths": deaths,
        "completed": True,
    }
    original_player = player.copy()

    score = calculate_player_score(player)

    assert score == {
        **original_player,
        "nick": "player1",
        "final_xp": expected_xp,
        "kd": expected_kd,
    }
    assert player == original_player


def test_calculate_player_score_uses_custom_multiplier():
    player = {"class": "assault", "kills": 10, "deaths": 2}

    score = calculate_player_score(player, multiplier={"assault": 2})

    assert score["final_xp"] == 1880


def test_generate_leaderboard():
    match_logs = [
        {"id": "P02", "nick": "Player2", "class": "sniper", "kills": 5, "deaths": 1, "completed": True},
        {"id": "P01", "nick": "Player1", "class": "assault", "kills": 10, "deaths": 2, "completed": True},
        {"id": "P03", "nick": "Player3", "class": "tank", "kills": 8, "deaths": 3, "completed": True},
        {"id": "P04", "nick": "Player4", "class": "medic", "kills": -3, "deaths": 0, "completed": True},
        {"id": "P05", "nick": "Player5", "class": "sniper", "kills": None, "deaths": 1, "completed": True},
        {"id": "P06", "nick": "Player6", "class": "assault", "kills": 2, "deaths": 1, "completed": False},
    ]

    leaderboard = generate_leaderboard(match_logs)
    assert [(player["id"], player["final_xp"]) for player in leaderboard] == [
        ("P01", 1128),
        ("P02", 611),
    ]