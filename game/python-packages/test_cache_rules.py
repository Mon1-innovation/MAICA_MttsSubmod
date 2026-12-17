#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os

import mtts_package


class RuleContext(object):
    player = u"小夏"

    class mtts(object):
        _current_label = "normal"

    class mas_songs(object):
        song_db = {}


def test_cache_rule_matcher():
    rules_path = os.path.join(
        os.path.dirname(__file__), "..", "Submods", "MAICA_MttsSubmod", "cache_rules.json"
    )
    matcher = mtts_package.RuleMatcher(rules_path)
    context = RuleContext()
    cases = [
        (u"你好，小夏", "normal", ["local"]),
        (u"短", "normal", ["local", "remote"]),
        (u"Hello", "maica_talking.asking", ["local"]),
        (u"Example", "test_match_rule", []),
        (u"...", "normal", []),
        (u"~Song~", "normal", []),
    ]
    for text, label, expected in cases:
        assert matcher.get_action(text, label, store=context) == expected, (text, label)

    context.player = 0
    assert matcher.get_action(u"Hello 0", "normal", store=context) == ["local"]
    context.player = ""
    assert matcher.get_action(u"Hello", "normal", store=context) == ["local", "remote"]

    assert matcher.apply_replace_rules(u"I love you <3") == u"I love you "
    assert matcher.apply_replace_rules(u"Multiple <3 <3 hearts") == u"Multiple   hearts"
    assert matcher.apply_replace_rules(u"No special chars here") == u"No special chars here"


if __name__ == "__main__":
    test_cache_rule_matcher()
    print("test_cache_rule_matcher passed")
