
translate chinese strings:

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:34
    old "Connection and Safety"
    new "连接与安全"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:40
    old "Current provider: [provider_name]"
    new "服务提供节点: [provider_name]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:44
    old "Choose provider"
    new "设置服务器节点"

    # game/python-packages/mtts_package.py:635
    old "Server is not compatible with V2 protocol"
    new "服务器未支持V2协议"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:53
    old "Not logged in"
    new "未登录"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:55
    old "Current user: [user_disp]"
    new "当前用户: [user_disp]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:59
    old "To change account or logout, navigate to Submods menu.\n* To change account properties or password, navigate to registration site"
    new "如需更换或退出账号, 请在Submods界面退出登录.\n* 要修改账号信息或密码, 请前往注册网站"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:64
    old "Performance and Behavior"
    new "行为与表现"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:69
    old "Enable MTTS: [persistent.mtts.get('enabled')]"
    new "启用MTTS: [persistent.mtts.get('enabled')]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:72
    old "Enable to generate and play TTS audio."
    new "启用以生成和播放TTS."

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:78
    old "! MTTS not unlocked, enabling will not take effect"
    new "! MTTS未解锁, 启用不会生效"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:85
    old "Enable to generate and play TTS audio.\n! MTTS not unlocked, enabling will not take effect"
    new "启用以生成和播放TTS.\n! MTTS未解锁, 启用不会生效"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:88
    old "TTS audio volume"
    new "TTS的语音音量"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:89
    old "TTS volume"
    new "语音音量"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:93
    old "Skip current sentence if response time exceeds.\n* Do not set this too low"
    new "若超过指定时间仍未收到响应, 则跳过本句语音.\n* 请不要设置得太短"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:94
    old "Generation timeout (s)"
    new "等待限制(秒)"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:97
    old "Tools and Functions"
    new "工具与功能"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:101
    old "Display props when enabled: [persistent.mtts.get('acs_enabled')]"
    new "启用时显示道具: [persistent.mtts.get('acs_enabled')]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:103
    old "Enable or disable MTTS microphone when using TTS.\n* MTTS headset not included since it's normal acs"
    new "是否在MTTS启用时展示麦克风.\n* MTTS耳机属于普通饰品, 请以常规方式穿戴或取下"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:117
    old "Replace player name: [persistent.mtts.get('replace_playername')]"
    new "替换玩家名称: [persistent.mtts.get('replace_playername')]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:119
    old "Enable or disable player name replacement in speech generation.\n! Implemented through string replacing. Do not use if your in-game name commonly appears in unrelated context"
    new "是否在MTTS生成中替换玩家名称.\n! 直接通过字符串替换实现, 若你的游戏内名称容易在正常词句中出现, 则不要使用"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:126
    old "Replace to: [replacement]"
    new "替换为: [replacement]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:130
    old "Configure your spoken name.\n* Leave empty to not pronounce, but may lead to behaviour issue"
    new "配置你希望使用的配音名称.\n* 设为空以不读名称, 但这更容易引发表现问题"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:143
    old "Show status HUD: [persistent.mtts.get('ministathud')]"
    new "显示状态小窗: [persistent.mtts.get('ministathud')]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:145
    old "Enable or disable MTTS status widget"
    new "是否在游戏内显示MTTS状态小窗"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:149
    old "Compatible position left: [persistent.mtts.get('drift_statshud_l')]"
    new "左侧屏幕空间避让: [persistent.mtts.get('drift_statshud_l')]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:151
    old "Enable or disable offseting status HUD to avoid possible conflict with other submods.\n* MTTS status HUD occupies bottom left of screen space by default\n* MTTS status HUD will be closer to central Y on left side if enabled"
    new "是否向Y轴中心偏移小窗以避免子模组冲突.\n* 在默认情况下, MTTS状态小窗显示在屏幕左下\n* 如果启用, MTTS小窗会更靠近屏幕左侧中心"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:155
    old "Compatible position right: [persistent.mtts.get('drift_statshud_r')]"
    new "右侧屏幕空间避让: [persistent.mtts.get('drift_statshud_r')]"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:157
    old "Enable or disable offseting status HUD to avoid possible conflict with other submods.\n* MTTS status HUD occupies top right of screen space if console (like MAICA) displayed\n* MTTS status HUD will be closer to central Y on right side if enabled"
    new "是否向Y轴中心偏移小窗以避免子模组冲突.\n* 在控制台显示(如MAICA)的情况下, MTTS状态小窗显示在屏幕右上\n* 如果启用, MTTS小窗会更靠近屏幕右侧中心"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:168
    old "MTTS local cache to reduce resource consumption and latency.\n* Flush cache to apply new performance on model change\n* Changing language, speed or provider automatically selects the matching audio\n! Do {color=#FF0000}NOT{/color} flush unless you know what you're doing"
    new "MTTS本地缓存, 用以降低资源开销和响应延迟.\n* 若模型更换, 需要清除缓存以采用新的表现\n* 会根据语言, 语速和provider自动切换缓存源\n! 请{color=#FF0000}不要{/color}随意清除缓存, 这会产生大量额外开销"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:173
    old "Current cache size: [store.mtts.mtts_instance.cache.cache_size]MB"
    new "当前缓存占用：[store.mtts.mtts_instance.cache.cache_size]MB"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:180
    old "{color=#FF0000}Flush cache{/color}"
    new "{color=#FF0000}清除缓存{/color}"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:187
    old "Expand performance monitor"
    new "展开性能监控"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:187
    old "Retract performance monitor"
    new "收起性能监控"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:189
    old "Expand/retract server performance monitor"
    new "显示/收起服务器的性能状态指标"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:201
    old "Save settings"
    new "保存设置"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:213
    old "Reset defaults"
    new "重置设置"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:204
    old "MTTS: Settings saved"
    new "MTTS: 设置已保存"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:207
    old "Discard modifications"
    new "放弃修改"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:210
    old "MTTS: Settings discarded"
    new "MTTS: 已放弃设置修改"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:216
    old "MTTS: Settings reset"
    new "MTTS: 设置已重置"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:232
    old "Flush cache"
    new "清除缓存"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:234
    old "Do {color=#FF0000}NOT{/color} flush unless you know what you're doing, which could cause massive extra cost on both server and client side"
    new "请{color=#FF0000}不要{/color}随意清除缓存, 这可能对服务器和你的数据流量造成大量额外开销"

    # game/Submods/MAICA_MttsSubmod/screen_main_setting.rpy:237
    old "Please confirm you understand what this means, or instructed by a MAICA technician"
    new "请确认你明白自己在做什么, 或者已得到有资质的技术人员的指导"

