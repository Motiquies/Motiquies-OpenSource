"""Recreate selected RC3 seed values. No access to an installed instance."""
import json

C2ME = 'overrides/config/c2me.toml'


def legacy_c2me(contents):
    # Only three numeric annotations depend on the profile used for that release.
    # Actual settings and the comment text come from the caller's old upstream ZIP.
    lines = contents.splitlines(keepends=True)
    for index, old, new in [(24, 19, 10), (151, 97, 61), (192, 57, 30)]:
        marker = f'# (Default: {old})'.encode()
        if len(lines) <= index or not lines[index].lstrip().startswith(marker):
            raise ValueError('unexpected legacy C2ME default annotation')
        lines[index] = lines[index].replace(marker, f'# (Default: {new})'.encode(), 1)
    return b''.join(lines)


def painting_values(**values):
    head = "# Don't change this! Version used to track needed updates."
    return '\n'.join([head, 'version = 0'] + [f'{k} = {json.dumps(v)}' for k, v in values.items()])


def settings():
    imblocker = dict(
        basicSettings=dict(screenWhitelist=[], enableScreenRecovering=False, recoveredScreens=[],
                           englishStateImpl='CONVERSION_STATUS', primaryEnglishState='CJK'),
        advanceSettings=dict(enableCharSimulation=False),
        windowsCompatibilitySettings=dict(enableConversionStatusApi=True, enableCursorPositionTracking=True,
                                          enableCompositionFontTweaks=True, enableIngameIME=False),
        linuxCompatibilitySettings=dict(enableKeyboardPatch=True, ibusOnArgName='libpinyin',
                                        ibusOffArgName='xkb:us::eng', fcitx5OnArgName='-o',
                                        fcitx5OffArgName='-c', fcitx5OnStateName='2'))
    chat = dict(cachePath='ChatImageCache', MaxFileSize=10240, limitWidth=125, limitHeight=125,
                paddingLeft=1, paddingRight=1, paddingTop=1, paddingBottom=1, gifSpeed=3,
                nsfw=False, cqCode=True, checkImageUri=True, dragImage=True, dragUseCicode=True,
                pasteImageUseCicode=True, experimentalTextComponentCompatibility=True, timeout=60)
    paint_client = painting_values(showOtherPlayersPaintings=True, showNSFWPaintings=True,
                                   nsfwBlurAmount=0.25, thumbnailSize=128, lodResolutionMinimum=32,
                                   halfResolutionThreshold=4.0, quarterResolutionThreshold=8.0,
                                   eighthResolutionThreshold=16.0, thumbResolutionThreshold=32.0)
    paint_common = painting_values(testIfSpaceEmpty=False, paintingsHaveCollision=False,
                                   showOtherPlayersPaintings=True, automaticImageResizing=False,
                                   enableBundledPaintings=True, uploadPermissionLevel=0,
                                   maxUserImageWidth=4096, maxUserImageHeight=4096, maxUserImages=1000,
                                   minPaintingResolution=8, maxPaintingResolution=256,
                                   maxPacketsPerSecond=20, packetSize=65536, packetSplitInterval=250)
    bindings = {prefix + 'sword_inspect_' + mode: 'key.keyboard.' + key
                for prefix, mode, key in [('punchy_', 'rework', 'g'), ('punchy_', 'old', 'j'),
                                          ('', 'old', 'j'), ('', 'rework', 'g')]}
    return {
        'chatimageconfig.json': json.dumps(chat, indent=2),
        'imblocker.json': json.dumps(imblocker, indent=2),
        'immersive_paintings/client_config.toml': paint_client,
        'immersive_paintings/common_config.toml': paint_common,
        'punchy/triggerable-keybindings.json': json.dumps(bindings, indent=2),
        'ModernUI/bootstrap.properties': ('#Modern UI bootstrap file\r\n#Fri Aug 21 15:07:31 CST 2026\r\n'
                                          'modernui_mc_disableEnhancedTextField=true\r\n'),
        'voicechat/category-volumes.properties': '# Simple Voice Chat category volume config\r\n\r\n',
        'libjf_web_v1.json5': ('{\n    serverIp: "http://127.0.0.1",\n    port: 35535,\n    portOverride: -1,'
                               '\n    maxConnections: 20,\n    enableFileHost: false\n}'),
    }
