import json
import os
import re
import sys

import pytest


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYTHON_PACKAGES = os.path.join(ROOT, "game", "python-packages")
if PYTHON_PACKAGES not in sys.path:
    sys.path.insert(0, PYTHON_PACKAGES)

import mtts_package
import mtts_provider_manager


class ResponseStub(object):
    def __init__(self, status_code=200, payload=None, content=b"", reason="OK"):
        self.status_code = status_code
        self.payload = payload
        self.content = content
        self.reason = reason
        self.text = ""

    def json(self):
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


@pytest.fixture
def instance(tmp_path):
    result = mtts_package.MTTS(
        url="https://example.test/tts/",
        token="secret-token",
        cache_path=str(tmp_path),
    )
    result._MTTS__accessable = True
    return result


def test_verify_token_uses_bearer_auth_and_normalizes_protocol_status(monkeypatch, instance):
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return ResponseStub(
            401,
            {"success": False, "exception": "maica_login_token_invalid: bad password"},
            reason="Unauthorized",
        )

    monkeypatch.setattr(mtts_package.requests, "get", fake_get)

    result = instance._verify_token()

    assert result == {
        "success": False,
        "status": "maica_login_token_invalid",
        "exception": "bad password",
        "code": 401,
    }
    assert instance.status == instance.MttsStatus.TOKEN_INVALID
    assert calls[0][1]["headers"] == {"Authorization": "Bearer secret-token"}
    assert "access_token" not in calls[0][1].get("params", {})


def test_token_generation_uses_post_json(monkeypatch, instance):
    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return ResponseStub(200, {"success": True, "exception": None, "content": "new-token"})

    monkeypatch.setattr(mtts_package.requests, "post", fake_post)

    instance._gen_token("alice", "password")

    assert instance.token == "new-token"
    assert not instance.has_error()
    assert calls == [
        (
            "https://example.test/tts/register",
            {
                "json": {"content": {"username": "alice", "password": "password"}},
                "timeout": instance.HTTP_TIMEOUT,
            },
        )
    ]


def test_mtts_status_codes_align_with_chat_shared_statuses(instance):
    status = instance.MttsStatus

    assert status.SERVER_REJECTED == 13408
    assert status.SERVER_ERROR == 13409
    assert status.TOKEN_GENERATION_FAILED == 13410
    assert status.CONNECT_PROBLEM == 13411
    assert status.RESPONSE_INVALID == 13412
    assert status.SERVER_MAINTAIN == 13413
    assert status.FAILED_GET_NODE == 13415
    assert status.GENERATION_FAILED == 13418
    assert status.from_protocol_status("client_availability_failed") == status.CONNECT_PROBLEM


@pytest.mark.parametrize(
    "protocol_status,fallback,expected_status",
    [
        ("client_provider_unavailable", "FAILED_GET_NODE", "FAILED_GET_NODE"),
        ("client_network_error", None, "CONNECT_PROBLEM"),
        ("client_response_invalid", None, "RESPONSE_INVALID"),
        ("client_server_unavailable", None, "SERVER_MAINTAIN"),
    ],
)
def test_token_operations_preserve_availability_failures(
    instance,
    protocol_status,
    fallback,
    expected_status,
):
    instance._MTTS__accessable = False
    fallback_status = getattr(instance.MttsStatus, fallback) if fallback else None
    instance.set_error(protocol_status, "original availability failure", fallback=fallback_status)

    generation_result = instance._gen_token("alice", "password")

    assert generation_result is None
    assert instance.status == getattr(instance.MttsStatus, expected_status)
    assert instance.error_protocol_status == protocol_status
    assert instance.error_message == "original availability failure"

    verification_result = instance._verify_token()

    assert verification_result["status"] == protocol_status
    assert verification_result["exception"] == "original availability failure"
    assert instance.status == getattr(instance.MttsStatus, expected_status)


def test_unknown_token_generation_unavailability_is_connection_problem(tmp_path):
    instance = mtts_package.MTTS(
        url="https://example.test/tts/",
        token="",
        cache_path=str(tmp_path),
    )

    instance._gen_token("alice", "password")
    verification_result = instance._verify_token()

    assert instance.status == instance.MttsStatus.CONNECT_PROBLEM
    assert verification_result["status"] == "client_availability_failed"
    assert verification_result["exception"] == "MTTS server availability is unknown"


def test_generation_json_failure_sets_stable_failure_status(monkeypatch, instance):
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return ResponseStub(
            403,
            {"success": False, "exception": "maica_input_query_censored: query rejected"},
            reason="Forbidden",
        )

    monkeypatch.setattr(mtts_package.requests, "get", fake_get)

    with pytest.raises(mtts_package.MTTSRequestError) as exc_info:
        instance.generate("hello", label_name="contract")

    assert exc_info.value.result["status"] == "maica_input_query_censored"
    assert exc_info.value.result["exception"] == "query rejected"
    assert instance.status == instance.MttsStatus.GENERATION_FAILED
    assert instance.get_status_description() == "Speech generation failed"
    assert calls[0][1]["headers"] == {"Authorization": "Bearer secret-token"}
    assert "access_token" not in calls[0][1]["params"]


def test_generation_audio_success_clears_previous_failure(monkeypatch, instance):
    instance.set_error("client_network_error", "offline")

    def fake_get(url, **kwargs):
        return ResponseStub(200, payload=None, content=b"audio-data")

    monkeypatch.setattr(mtts_package.requests, "get", fake_get)

    result = instance.generate("hello", label_name="contract")

    assert result.data == b"audio-data"
    assert not instance.has_error()


@pytest.fixture
def audio_requests(monkeypatch):
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return ResponseStub(content=b"mp3-%d" % len(calls))

    monkeypatch.setattr(mtts_package.requests, "get", fake_get)
    return calls


def test_v2_generate_whitelists_parameters_and_keeps_bearer_out_of_query(instance, audio_requests):
    instance.generate(
        "你好", emotion="开心", target_lang="zh", remote_cache=False,
        kwargs={
            "text": "other", "target_lang": "en", "emotion": "other",
            "speed": 1.25, "speed_factor": 2, "temperature": 0.5, "top_k": 12,
            "seed": 3, "persistence": True, "persistent": True, "no_cache": True,
            "lossless": True, "access_token": "ignored",
        },
    )
    (url, request), = audio_requests
    assert url == "https://example.test/tts/generate"
    assert request["headers"] == {"Authorization": "Bearer secret-token"}
    assert set(request["params"]) == {"content"}
    assert json.loads(request["params"]["content"]) == {
        "text": "你好", "target_lang": "zh", "emotion": "开心",
        "speed": 1.25, "persistent": False, "no_cache": False, "lossless": False,
    }


@pytest.mark.parametrize(
    "value, expected",
    [(0.25, 0.25), ("4", 4.0), (1.237, 1.24), (0.249, None), (4.01, None),
     (None, None), (True, None), ("bad", None), (float("nan"), None), (float("inf"), None)],
)
def test_v2_speed_falls_back_to_provider_by_omitting_field(instance, audio_requests, value, expected):
    instance.generate("hello", speed=value, kwargs={"speed_factor": 2.5})
    payload = json.loads(audio_requests[0][1]["params"]["content"])
    if expected is None:
        assert "speed" not in payload
    else:
        assert payload["speed"] == expected
    assert "speed_factor" not in payload
    assert payload["persistent"] is True


def test_v2_cache_reuses_only_the_same_provider_voice_settings(instance, tmp_path, audio_requests):
    # An existing v1 cache file must neither be played nor removed during an upgrade.
    old_file = tmp_path / "none_5d41402a"
    old_file.write_bytes(b"v1")
    instance.default_settings = {"speed": 1.25}
    first = instance.generate("hello")
    assert first.data == b"mp3-1"
    assert re.fullmatch(r"v2_[0-9a-f]{64}\.mp3", first.name)
    assert (tmp_path / first.name).read_bytes() == first.data
    instance.set_error("client_network_error", "stale")
    hit = instance.generate("hello", speed=1.25)
    assert (hit.name, hit.data) == (first.name, first.data)
    assert not instance.has_error()
    assert len(audio_requests) == 1
    variants = [
        instance.generate("hello", speed=1.0),
        instance.generate("hello", target_lang="en"),
        instance.generate("hello", label_name="other"),
        instance.generate("hello!"),
    ]
    instance.baseurl = "https://elsewhere.test/"
    variants.append(instance.generate("hello"))
    assert len({item.name for item in [first] + variants}) == len(audio_requests) == 6
    assert old_file.read_bytes() == b"v1"


@pytest.mark.parametrize("policy", [{"local_cache": False}, {"no_cache": True}])
def test_disabled_cache_neither_reads_nor_overwrites_local_file(instance, audio_requests, policy):
    first = instance.generate("你好", remote_cache=False)
    fresh = instance.generate("你好", remote_cache=True, **policy)
    assert fresh.data != first.data
    assert instance.generate("你好").data == first.data
    assert len(audio_requests) == 2
    normal, bypass = (json.loads(request["params"]["content"]) for _, request in audio_requests)
    assert normal["persistent"] is False and normal["no_cache"] is False
    assert bypass["persistent"] is True and bypass["no_cache"] is policy.get("no_cache", False)


@pytest.mark.parametrize("player", ["夏", "A"])
def test_direct_player_name_override_prevents_remote_writes(instance, audio_requests, player):
    instance.generate("Hello " + player, player_name=player)
    assert json.loads(audio_requests[0][1]["params"]["content"])["persistent"] is False


@pytest.mark.parametrize(
    "response", [ResponseStub(200), ResponseStub(502, content=b"Error"),
                 ResponseStub(200, {"success": False, "exception": "rejected"})],
)
def test_failed_generation_leaves_no_audio_file(instance, tmp_path, monkeypatch, response):
    monkeypatch.setattr(mtts_package.requests, "get", lambda *a, **kw: response)
    with pytest.raises(mtts_package.MTTSRequestError):
        instance.generate("hello")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("mime", ["text/html; charset=utf-8", "application/json", "audio/wav"])
def test_non_mp3_response_is_not_cached_as_speech(instance, tmp_path, monkeypatch, mime):
    response = ResponseStub(content=b"invalid")
    response.headers = {"Content-Type": mime}
    monkeypatch.setattr(mtts_package.requests, "get", lambda *a, **kw: response)
    with pytest.raises(mtts_package.MTTSRequestError):
        instance.generate("hello")
    assert instance.status == instance.MttsStatus.RESPONSE_INVALID
    assert not list(tmp_path.iterdir())


def test_cache_size_updates_and_write_failure_does_not_prevent_playback(instance, audio_requests, monkeypatch):
    assert instance.cache.cache_size == 0
    instance.cache.save("test.mp3", b"a" * (512 * 1024))
    assert instance.cache.cache_size == 0.5

    def disk_full(name, data):
        raise IOError("disk full")

    monkeypatch.setattr(instance.cache, "save", disk_full)
    assert instance.generate("hello").data == b"mp3-1"
    assert not instance.has_error()


def test_v2_defaults_reject_legacy_provider_and_reset_on_switch(instance, monkeypatch):
    defaults = iter([
        {"speed_factor": 1.0, "top_k": 10},
        {"speed": 1.35, "lossless": True, "no_cache": True, "persistent": False,
         "target_lang": "en", "emotion": "neutral"},
        {}, {"speed": 99}, None,
    ])

    def fake_get(url, **kwargs):
        if url.endswith("/defaults"):
            assert "headers" not in kwargs
            content = next(defaults)
        elif url.endswith("/version"):
            content = {"fe_synbrace_version": "1.3.0"}
        else:
            assert url.endswith("/accessibility")
            content = "serving"
        return ResponseStub(payload={"success": True, "content": content})

    monkeypatch.setattr(mtts_package.requests, "get", fake_get)
    monkeypatch.setattr(instance.provider_manager, "get_provider", lambda: True)
    instance.provider_id = 9999
    assert not instance.accessable()
    assert instance.status == instance.MttsStatus.BACKEND_OUTDATED
    assert instance._verify_token()["status"] == "client_backend_outdated"
    assert instance.accessable() and not instance.has_error()
    assert instance.default_settings == {"speed": 1.35}
    for _ in range(3):
        instance.default_settings = {"speed": 1.35}
        assert instance.accessable()
        assert not instance.has_error()
        assert instance.default_settings == {}
        assert instance.default_speed == 1.0


def test_failed_defaults_never_carry_over_the_previous_speed(instance, monkeypatch):
    def fail(*args, **kwargs):
        raise IOError("offline")

    instance.default_settings = {"speed": 1.5}
    monkeypatch.setattr(mtts_package.requests, "get", fail)
    assert instance.get_defaults() == {}
    assert instance.default_speed == 1.0
    assert not instance.has_error()


def test_version_failure_result_is_normalized(monkeypatch, instance):
    def fake_get(url, **kwargs):
        return ResponseStub(
            503,
            {"success": False, "exception": "maica_unified_error: maintenance"},
        )

    monkeypatch.setattr(mtts_package.requests, "get", fake_get)

    assert instance.get_version() == {
        "success": False,
        "status": "maica_unified_error",
        "exception": "maintenance",
        "code": 503,
    }


def test_version_invalid_response_and_network_failure_are_normalized(
    monkeypatch, instance
):
    monkeypatch.setattr(
        mtts_package.requests,
        "get",
        lambda *args, **kwargs: ResponseStub(502, None),
    )

    assert instance.get_version() == {
        "success": False,
        "status": "client_response_invalid",
        "exception": "Version response was not valid JSON",
        "code": 502,
    }

    monkeypatch.setattr(
        mtts_package.requests,
        "get",
        lambda *args, **kwargs: (_ for _ in ()).throw(IOError("offline")),
    )

    assert instance.get_version() == {
        "success": False,
        "status": "client_network_error",
        "exception": "Version request failed",
        "code": None,
    }


def test_provider_failure_preserves_protocol_status(monkeypatch):
    manager = mtts_provider_manager.MTTSProviderManager(1)

    def fake_get(url, **kwargs):
        return ResponseStub(
            503,
            {"success": False, "exception": "maica_unified_error: maintenance"},
        )

    monkeypatch.setattr("requests.get", fake_get)

    assert manager.get_provider() is False
    assert manager.last_error == {
        "success": False,
        "status": "maica_unified_error",
        "exception": "maintenance",
        "code": 503,
    }


def test_local_provider_uses_the_documented_mtts_root():
    manager = mtts_provider_manager.MTTSProviderManager(9999)

    assert manager.get_tts_url() == "http://127.0.0.1:7000/"


def test_accessibility_refreshes_provider_url_and_clears_failure(monkeypatch, instance):
    class ProviderStub(object):
        last_error = None

        def get_provider(self):
            return True

        def get_provider_id(self):
            return 2

        def get_tts_url(self):
            return "https://new-provider.test/tts/"

    calls = []
    version_info = {
        "success": True,
        "content": {"fe_synbrace_version": "1.2.0"},
    }

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        if url.endswith("accessibility"):
            return ResponseStub(200, {"success": True, "exception": None, "content": "serving"})
        if url.endswith("version"):
            return ResponseStub(200, version_info)
        if url.endswith("defaults"):
            return ResponseStub(200, {"success": True, "exception": None, "content": {}})
        raise AssertionError("unexpected URL: {}".format(url))

    instance.provider_manager = ProviderStub()
    instance.set_error("client_network_error", "old failure")
    monkeypatch.setattr(mtts_package.requests, "get", fake_get)

    assert instance.accessable() is True
    assert instance.baseurl == "https://new-provider.test/tts/"
    assert instance.version_info is version_info
    assert not instance.has_error()
    assert [call[0] for call in calls] == [
        "https://new-provider.test/tts/accessibility",
        "https://new-provider.test/tts/version",
        "https://new-provider.test/tts/defaults",
    ]


def test_accessibility_keeps_version_failure_separate_and_clears_stale_cache(
    monkeypatch, instance
):
    class ProviderStub(object):
        last_error = None

        def get_provider(self):
            return True

        def get_provider_id(self):
            return 2

        def get_tts_url(self):
            return "https://provider.test/tts/"

    version_failure = {
        "success": False,
        "status": "client_server_unavailable",
        "exception": "version unavailable",
    }

    def successful_access_get(url, **kwargs):
        if url.endswith("accessibility"):
            return ResponseStub(
                200,
                {"success": True, "exception": None, "content": "serving"},
            )
        if url.endswith("version"):
            return ResponseStub(200, version_failure)
        if url.endswith("defaults"):
            return ResponseStub(
                200,
                {"success": True, "exception": None, "content": {}},
            )
        raise AssertionError("unexpected URL: {}".format(url))

    instance.provider_manager = ProviderStub()
    monkeypatch.setattr(mtts_package.requests, "get", successful_access_get)

    assert instance.accessable() is True
    assert instance.version_info == {
        "success": False,
        "status": "client_server_unavailable",
        "exception": "version unavailable",
        "code": 200,
    }
    assert not instance.has_error()

    monkeypatch.setattr(
        mtts_package.requests,
        "get",
        lambda *args, **kwargs: ResponseStub(
            200,
            {"success": True, "content": "maintenance"},
        ),
    )

    assert instance.accessable() is False
    assert instance.version_info == {"success": False, "content": {}}
    assert instance.status == instance.MttsStatus.SERVER_MAINTAIN


def test_accessibility_only_uses_maintenance_for_explicit_non_serving(monkeypatch, instance):
    class ProviderStub(object):
        last_error = None

        def get_provider(self):
            return True

        def get_provider_id(self):
            return 2

        def get_tts_url(self):
            return "https://provider.test/tts/"

    responses = iter(
        [
            ResponseStub(200, {"success": True, "content": "maintenance"}),
            ResponseStub(
                503,
                {
                    "success": False,
                    "exception": "maica_unified_error: temporary gateway failure",
                },
            ),
        ]
    )
    instance.provider_manager = ProviderStub()
    monkeypatch.setattr(
        mtts_package.requests,
        "get",
        lambda *args, **kwargs: next(responses),
    )

    assert instance.accessable() is False
    assert instance.status == instance.MttsStatus.SERVER_MAINTAIN
    assert instance.error_protocol_status == "client_server_unavailable"

    assert instance.accessable() is False
    assert instance.status == instance.MttsStatus.CONNECT_PROBLEM
    assert instance.error_protocol_status == "client_availability_failed"
    assert instance.error_message == "temporary gateway failure"


def test_renpy_status_flow_keeps_failures_visible():
    main_path = os.path.join(ROOT, "game", "Submods", "MAICA_MttsSubmod", "main.rpy")
    status_path = os.path.join(ROOT, "game", "Submods", "MAICA_MttsSubmod", "status.rpy")
    with open(main_path, "r", encoding="utf-8") as source:
        main_text = source.read()
    with open(status_path, "r", encoding="utf-8") as source:
        status_text = source.read()
    package_path = os.path.join(ROOT, "game", "python-packages", "mtts_package.py")
    with open(package_path, "r", encoding="utf-8") as source:
        package_text = source.read()

    assert "store.mtts_status = mtts_failure_status_text()" in main_text
    assert "if not generation_timed_out and task.is_success and task.result.is_success():" in main_text
    assert "if instance.has_error() or not instance.is_accessable:" in main_text
    assert 'getattr(mtts_instance, "version_info", {})' in main_text
    assert "mtts_instance.get_version()" not in main_text
    assert "store.mtts.is_mtts_frontend_outdated()" in main_text
    assert 'store.persistent.mtts["_outdated"]' not in main_text
    assert "def mtts_failure_status_text():" in status_text
    assert 'response = requests.post(\n                self.get_api_url("register")' in package_text
    assert "def get_strategy(" not in package_text
