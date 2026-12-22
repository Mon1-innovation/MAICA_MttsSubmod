# Keep this file in the upgrade package so it replaces the old settings screen.
screen mtts_speed_setting():
    $ _tooltip = store._tooltip
    $ custom_speed = persistent.mtts["speed"] is not None
    $ speed_help = _("Speed factor of TTS model")

    hbox:
        spacing 20
        style_prefix "generic_fancy_check"
        textbutton _("Speech speed"):
            selected custom_speed
            action SetDict(persistent.mtts, "speed", None if custom_speed else store.mtts.mtts_instance.default_speed)
            hovered SetField(_tooltip, "value", speed_help)
            unhovered SetField(_tooltip, "value", _tooltip.default)
        textbutton _("{u}MTTS official documents{/u}"):
            style "maica_check_button"
            text_size 20
            action OpenURL("https://github.com/Mon1-innovation/MAICA_MTTS/blob/main/document/API%20Documents.md")

    if custom_speed:
        use mtts_prog_bar(_("Speech speed"), 400, speed_help, "speed", 0.25, 4.0, sdict="mtts")
