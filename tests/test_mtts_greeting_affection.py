import ast
from pathlib import Path
import textwrap
from types import SimpleNamespace

import pytest


SUBMOD = Path(__file__).resolve().parents[1] / "game" / "Submods" / "MAICA_MttsSubmod"
AFF = SimpleNamespace(
    BROKEN=1, DISTRESSED=2, UPSET=3, NORMAL=4, HAPPY=5,
    AFFECTIONATE=6, ENAMORED=7, LOVE=8,
)
AFFECTION_CASES = [
    (AFF.BROKEN, False),
    (AFF.DISTRESSED, False),
    (AFF.UPSET, False),
    (AFF.NORMAL, True),
    (AFF.HAPPY, True),
    (AFF.AFFECTIONATE, True),
    (AFF.ENAMORED, True),
    (AFF.LOVE, True),
]


class EventStub(SimpleNamespace):
    def checkAffection(self, affection):
        # MAS checks the inclusive affection-state range, separately from the
        # greeting conditional. These constants follow MAS's state ordering.
        low, high = self.aff_range
        return (low is None or low <= affection) and (high is None or affection <= high)


def greeting_namespace(affection, existing=False):
    greetings = {}
    if existing:
        greetings["mtts_greeting"] = EventStub(
            aff_range=(AFF.AFFECTIONATE, None), rules={},
        )
    seen = {"mtts_prepend_1", "mas_reaction_gift_mttsheadset"}
    messages = []
    namespace = {
        "mas_aff": AFF,
        "persistent": SimpleNamespace(
            greeting_database={}, event_list=[], _mas_filereacts_historic={},
        ),
        "evhand": SimpleNamespace(greeting_database=greetings, event_database={}),
        "Event": lambda database, **kwargs: EventStub(**kwargs),
        "addEvent": lambda event, **kwargs: greetings.setdefault(event.eventlabel, event),
        "MASGreetingRule": SimpleNamespace(create_rule=lambda **kwargs: {"greeting": kwargs}),
        "MASPriorityRule": SimpleNamespace(create_rule=lambda priority: {"priority": priority}),
        "_": lambda text: text,
        "renpy": SimpleNamespace(seen_label=seen.__contains__),
        "mtts_greeting_type_allows_override": lambda: True,
        "mas_isSpecialDay": lambda: False,
        "mas_isplayer_bday": lambda: False,
        "mas_isMoniNormal": lambda higher=False: (
            affection >= AFF.NORMAL if higher else affection == AFF.NORMAL
        ),
        "mtts_headset_gift_available": lambda: True,
        "mas_rmallEVL": lambda label: None,
        "mas_rebuildEventLists": lambda: None,
        "EV_ACT_QUEUE": "queue",
        "store": SimpleNamespace(
            mas_submod_utils=SimpleNamespace(submod_log=SimpleNamespace(debug=messages.append)),
        ),
    }
    return namespace, seen, messages


def register_greeting(namespace):
    source = (SUBMOD / "chat.rpy").read_text(encoding="utf-8")
    start = source.index("    mtts_greeting_conditional =")
    end = source.index("label mas_reaction_gift_mttsheadset:", start)
    exec(compile(textwrap.dedent(source[start:end]), str(SUBMOD / "chat.rpy"), "exec"), namespace)
    return namespace["evhand"].greeting_database["mtts_greeting"]


def run_rpy_function(filename, function_name, namespace):
    path = SUBMOD / filename
    source = path.read_text(encoding="utf-8").split("\n", 1)[1]
    tree = ast.parse(textwrap.dedent(source))
    function = next(
        node for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == function_name
    )
    function.decorator_list = []
    module = ast.Module(body=[function], type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    namespace[function_name]()


@pytest.mark.parametrize("affection, expected", AFFECTION_CASES)
@pytest.mark.parametrize("existing", [False, True], ids=["new-event", "legacy-event"])
def test_greeting_registration_unlocks_at_normal(affection, expected, existing):
    namespace, _, _ = greeting_namespace(affection, existing=existing)
    old_event = namespace["evhand"].greeting_database.get("mtts_greeting")
    event = register_greeting(namespace)

    if existing:
        assert event is old_event
    assert event.unlocked
    assert eval(event.conditional, namespace) is True
    assert event.checkAffection(affection) is expected


@pytest.mark.parametrize("affection, expected", AFFECTION_CASES)
@pytest.mark.parametrize("migration_name", ["m_1_2_16", "m_1_2_20"])
def test_migrations_do_not_restore_the_stricter_greeting_gate(affection, expected, migration_name):
    namespace, _, _ = greeting_namespace(affection, existing=True)
    event = register_greeting(namespace)
    run_rpy_function("migration.rpy", migration_name, namespace)

    assert event.unlocked
    assert eval(event.conditional, namespace) is True
    assert event.checkAffection(affection) is expected


@pytest.mark.parametrize("affection, expected", AFFECTION_CASES)
def test_greeting_diagnostics_match_the_normal_unlock_gate(affection, expected):
    namespace, _, messages = greeting_namespace(affection)
    run_rpy_function("unlock_progress.rpy", "mtts_logprogress", namespace)
    message = next(text for text in messages if text.startswith("mtts_greeting condition:"))

    assert "affection threshold={}".format(expected) in message
    assert "total condition={}".format(expected) in message


@pytest.mark.parametrize("blocked_by", [
    "missing_prepend", "missing_gift", "completed",
    "special_day", "player_birthday", "recovery_greeting",
])
def test_normal_affection_still_requires_the_other_greeting_conditions(blocked_by):
    namespace, seen, _ = greeting_namespace(AFF.NORMAL)
    if blocked_by == "missing_prepend":
        seen.remove("mtts_prepend_1")
    elif blocked_by == "missing_gift":
        seen.remove("mas_reaction_gift_mttsheadset")
    elif blocked_by == "completed":
        seen.add("mtts_greeting_end")
    elif blocked_by == "special_day":
        namespace["mas_isSpecialDay"] = lambda: True
    elif blocked_by == "player_birthday":
        namespace["mas_isplayer_bday"] = lambda: True
    else:
        namespace["mtts_greeting_type_allows_override"] = lambda: False
    event = register_greeting(namespace)

    assert event.checkAffection(AFF.NORMAL) is True
    assert eval(event.conditional, namespace) is False
