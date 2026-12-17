label test_match_rule:
    python:
        matcher = store.mtts.matcher
        test_cases = [
            (u"Hello " + player, "other_label", ["local"]),
            (u"Hello", "maica_talking.asking", ["local"]),
            (u"Test", "test_match_rule", []),
            (u"...", "other_label", []),
            (u"~Song~", "other_label", []),
        ]
        test_results = [renpy.substitute(_("MTTS cache rules"))]
        for sample, sample_label, expected in test_cases:
            rule = matcher.match_cache_rule(sample, sample_label, store=store)
            passed = rule.get("action") == expected
            test_results.append("{}  {}  {}".format(
                renpy.substitute(_("Passed{#mtts_rule}") if passed else _("Failed{#mtts_rule}")),
                sample_label, rule.get("name", "Default")
            ))
        final_msg = "\n".join(test_results)

    m "[final_msg]"

    return
