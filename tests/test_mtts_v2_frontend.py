"""Exercise the Ren'Py settings and dialogue code without opening MAS."""
import json
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


GAME = Path(__file__).resolve().parents[1] / "game"
SUBMOD = GAME / "Submods" / "MAICA_MttsSubmod"
if str(GAME / "python-packages") not in sys.path:
    sys.path.insert(0, str(GAME / "python-packages"))
import mtts_package


def run_block(scope, start, end=None, filename="main.rpy"):
    path = SUBMOD / filename
    source = path.read_text(encoding="utf-8")
    offset = source.index(start)
    if start.startswith("init "):
        offset += len(start)
    body = source[offset:source.index(end, offset) if end else None]
    code = "\n" * source.count("\n", 0, offset) + textwrap.dedent(body)
    exec(compile(code, str(path), "exec"), scope)


@pytest.fixture
def scope(tmp_path):
    persistent = SimpleNamespace(mtts={"enabled": True, "volume": 0.4, "generate_timeout": 23})
    instance = mtts_package.MTTS(url="https://example.test/", token="test", cache_path=str(tmp_path))
    instance.provider_id = 1
    mtts = SimpleNamespace(
        mtts_package=mtts_package, mtts_instance=instance, maica_is_dev=True,
        _acc=None, _current_label="", is_mtts_frontend_outdated=lambda: False,
        matcher=mtts_package.RuleMatcher(SUBMOD / "cache_rules.json"),
    )
    store = SimpleNamespace(
        mtts=mtts, persistent=persistent, mtts_version="1.3.0",
        mas_submod_utils=SimpleNamespace(
            functionplugin=lambda *a, **kw: lambda func: func,
            current_label="normal", submod_log=Mock(),
        ),
        mtts_refresh_status_once=Mock(), mtts_set_enabled=Mock(),
        mtts_autoacs=Mock(), maicatts_syncWorkLoadScreenStatus=Mock(),
        mas_songs=SimpleNamespace(song_db={}), player="小-夏",
        m=object(), mas_getCurrentMoniExp=lambda: "eua", get_emote_mood=lambda exp: "微笑",
        MASAudioData=lambda data, name: (data, name),
    )
    namespace = dict(
        store=store, persistent=persistent, mtts=mtts, mtts_instance=instance,
        mtts_package=mtts_package, renpy=SimpleNamespace(windows=True),
    )
    run_block(namespace, "init -990 python:\n", "\n# CertifiFixer")
    store.mtts_defaultsettings = namespace["mtts_defaultsettings"]
    return namespace


@pytest.mark.parametrize("dev", [False, True])
@pytest.mark.parametrize(
    "enabled, active, old, current, expected",
    [(True, True, 1.5, None, 1.5), (True, False, 1.5, None, None),
     (False, True, 1.5, None, None), (True, True, "broken", None, None),
     (True, True, 0.1, None, None), (True, True, 1.5, 2.0, 2.0)],
)
def test_upgrade_only_migrates_an_active_valid_speed(scope, dev, enabled, active, old, current, expected):
    scope["mtts"].maica_is_dev = dev
    persistent = scope["persistent"]
    persistent._mtts_last_version = "1.2.22"
    persistent.mtts.update(use_custom_model_config=enabled, speed=current)
    persistent.mtts_advanced_setting = {"speed_factor": old, "seed": 7}
    persistent.mtts_advanced_setting_status = {"speed_factor": active}
    persistent.mtts_advance_params = {"speed_factor": 3.5}
    run_block(scope, "init 980 python:\n", filename="migration.rpy")
    scope["mtts_migration"]()
    assert persistent._mtts_last_version == "1.3.0"
    assert persistent.mtts["speed"] == expected
    assert persistent.mtts["enabled"] and persistent.mtts["volume"] == 0.4
    assert "use_custom_model_config" not in persistent.mtts
    assert persistent.mtts_advanced_setting is persistent.mtts_advanced_setting_status is None
    assert persistent.mtts_advance_params is None
    persistent.mtts["speed"] = 0.85
    scope["mtts_migration"]()
    assert persistent.mtts["speed"] == 0.85


def test_settings_save_discard_and_reset(scope):
    store = scope["store"]
    instance = scope["mtts_instance"]
    persistent = store.persistent
    persistent.mtts.update(_chat_installed=True, playername_replacement="Ann", speed=1.2)
    scope["sync_provider_id"] = lambda pid: setattr(instance, "provider_id", pid)
    run_block(scope, "init 10 python in mtts:\n", "init -100 python:")
    assert (instance.enabled, instance.volume, instance.generate_timeout) == (True, 0.4, 23)
    persistent.mtts.update(speed=1.234, volume=0.8, generate_timeout=45)
    scope["apply_settings"]()
    saved = persistent.mtts.copy()
    assert saved["speed"] == 1.23
    assert (instance.volume, instance.generate_timeout) == (0.8, 45)
    persistent.mtts.update(enabled=False, speed=None, playername_replacement="B", provider_id=2)
    instance.provider_id = 2
    scope["restore_settings"](saved)
    assert persistent.mtts == saved and instance.provider_manager.get_provider_id() == 1
    store.mtts_set_enabled.assert_called_once_with(True, previous_enabled=False)
    scope["reset_settings"]()
    assert persistent.mtts == dict(store.mtts_defaultsettings, _chat_installed=True)
    assert not instance.enabled and instance.generate_timeout == 15
    assert saved["speed"] == 1.23 and saved["playername_replacement"] == "Ann"


@pytest.mark.parametrize(
    "label, line, replace, chat_lang, speech, lang, allow_remote",
    [
        ("normal", "Hello!", False, None, "Hello!", "en", True),
        ("normal", "你好，小-夏", False, None, "你好，小. 夏", "zh", False),
        ("normal", "你好，小-夏", True, None, "你好，朋友", "zh", False),
        ("maica_talking.asking", "OK", False, "zh", "OK", "zh", False),
        ("maica_talking.asking", "OK", False, None, "OK", "en", False),
        ("normal", "~Song~", False, None, None, None, None),
        ("normal", "...", False, None, None, None, None),
    ],
)
def test_dialogue_uses_v2_rules_and_plays_the_cached_file(
    scope, tmp_path, monkeypatch, label, line, replace, chat_lang, speech, lang, allow_remote
):
    store = scope["store"]
    store.mas_submod_utils.current_label = label
    store.maica = SimpleNamespace(maica_instance=SimpleNamespace(target_lang=chat_lang))
    store.persistent.mtts.update(speed=1.5, replace_playername=replace, playername_replacement="朋友")
    instance = scope["mtts_instance"]
    instance._MTTS__accessable = True
    requests = []

    def generate(url, **kwargs):
        requests.append(json.loads(kwargs["params"]["content"]))
        return SimpleNamespace(status_code=200, content=b"mp3", json=lambda: None)

    def completed_task(func, **kwargs):
        task = mtts_package.MTTSAsyncTask(func, **kwargs)
        task.wait(2)
        assert task.is_finished and task.is_success, task.traceback
        return task

    monkeypatch.setattr(mtts_package.requests, "get", generate)
    store.mtts.MTTSAsyncTask = completed_task
    music = Mock()
    scope.update(
        config=SimpleNamespace(language="english"), PY2=False, player=store.player,
        mtts_has_maica_instance=lambda: bool(chat_lang), old_renpysay=Mock(), _=lambda s: s,
        renpy=SimpleNamespace(seen_label=lambda label: True, substitute=lambda s: s, music=music),
    )
    run_block(scope, "    class MttsSay(", "    def mtts_refresh_status_once()")
    say = scope["MttsSay"]()
    say(store.m, line)
    scope["old_renpysay"].assert_called_once_with(store.m, line, interact=True)
    if speech is None:
        assert not requests and not list(tmp_path.iterdir())
        music.play.assert_not_called()
        return
    assert requests == [{
        "text": speech, "target_lang": lang, "emotion": "微笑", "speed": 1.5,
        "persistent": allow_remote, "no_cache": False, "lossless": False,
    }]
    (cached,) = tmp_path.glob("v2_*.mp3")
    music.play.assert_called_once_with((cached.read_bytes(), cached.name), channel="voice")
    say(store.m, line)
    assert len(requests) == 1 and music.play.call_count == 2
    assert instance.local_cache and instance.remote_cache
