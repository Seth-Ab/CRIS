import copy

import pytest
import config
from config import load


def test_no_env_is_deep_copy():
    before = copy.deepcopy(config.DEFAULTS)
    out = load({})
    assert out == before
    out["db"]["pool"]["size"] = 99
    out["tags"].append("z")
    assert config.DEFAULTS == before


def test_overrides_and_coercion():
    out = load({"APP_DEBUG": " Yes ", "APP_PORT": "9000", "app_ratio": "0.25", "APP_NAME": " x ",
                "APP_DB__HOST": "db.local", "App_Db__Pool__Size": "20", "APP_TAGS": "b, c,,d ",
                "OTHER": "ignored", "PATH": "/bin"})
    assert out["debug"] is True and out["port"] == 9000 and out["ratio"] == 0.25 and out["name"] == " x "
    assert out["db"] == {"host": "db.local", "port": 5432, "pool": {"size": 20}}
    assert out["tags"] == ["b", "c", "d"]
    assert isinstance(out["port"], int) and not isinstance(out["port"], bool)


@pytest.mark.parametrize("raw,val", [("true", True), ("FALSE", False), ("1", True), ("0", False),
                                     ("on", True), ("Off", False), ("no", False)])
def test_bools(raw, val):
    assert load({"APP_DEBUG": raw})["debug"] is val


def test_empty_list():
    assert load({"APP_TAGS": ""})["tags"] == []


@pytest.mark.parametrize("env,exc", [
    ({"APP_NOPE": "1"}, KeyError), ({"APP_DB__NOPE": "1"}, KeyError), ({"APP_DB": "x"}, KeyError),
    ({"APP_PORT": "eighty"}, ValueError), ({"APP_DEBUG": "maybe"}, ValueError), ({"APP_RATIO": "x"}, ValueError),
    ({"APP_PORT__X": "1"}, KeyError),
])
def test_errors_name_the_variable(env, exc):
    with pytest.raises(exc) as e:
        load(env)
    assert list(env)[0] in str(e.value)


def test_custom_defaults_and_prefix():
    d = {"a": {"b": 1}}
    assert load({"X_A__B": "2"}, defaults=d, prefix="X_") == {"a": {"b": 2}}
    assert d == {"a": {"b": 1}}
