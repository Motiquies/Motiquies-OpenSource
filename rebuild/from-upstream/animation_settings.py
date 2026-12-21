"""Produce the historical client preferences. No animation assets or player files."""
import json


def bindings():
    """Return the merged animation selection assigning each item kind to the Punchy pack."""
    definitions = {
        'SPEAR': 'attack mining hand_in spear_charge',
        'FULL_BLOCK': 'attack mining_v2',
        'SHOVEL': 'mining_v2 attack useitem',
        'MACE': 'mining_v2 attack',
        'SWORD': 'attack mining_v2 inspect triggerable',
        'CROSSBOW': 'use_crossbow use_crossbow_shot',
        'BOW': 'use_bow',
        'SHIELD': 'use_shield attack',
        'FISHING_ROD': 'fishingrod attack',
        'AXE': 'mining_v2 attack useitem',
        'HOE': 'mining_v2 attack useitem',
        'FLINT': 'useitem',
        'PICKAXE': 'mining_v2 attack inspect',
        'EMPTY_HAND': 'mining_v2 attack',
    }
    return dict(selected_animations=[
        dict(kind='item', definition=key, animations=dict.fromkeys(names.split(), 'pack:punchy:punchy'))
        for key, names in definitions.items()])


def transforms(item):
    """Return first-person right/left transforms for a held item or arm."""
    def pose(sign):
        """Build one side's transform; item poses add rotation and pivot offsets while arms stay neutral."""
        mirror = sign if item else 1
        return dict(scale=1.0, offX=mirror * 0.0, offY=0.0, offZ=0.0,
                    rotX=12.256821 if item else 0.0, rotY=sign * (2.8015594 if item else 0.0),
                    rotZ=sign * 0.0, pivotX=mirror * 0.0, pivotY=0.03891051 if item else 0.0,
                    pivotZ=0.019455194 if item else 0.0)
    return dict(right=pose(1), left=pose(-1))


def settings():
    """Return historical Punchy config profiles and animation selections keyed by pack path."""
    base = dict(renderArmorArmsFP=True, interactiveStuffCompat=False, bettercombatCompat=True,
                swordBlockingCompat=True, animationSpeed=5.5, enableMod=True, enableTuning=True)
    for k in ('ResourcePackModelParts ArmPhysics NativeItemPhysics BoatMinecartRaftModels PistonModels '
              'ChestModels EnchantingTableModels BoatFirstPersonAnimations EnhancedFireArmEffects').split():
        base['disable' + k] = False
    base.update(enableCrawlAnimation=True, enableClimbAnimation=True, enableSwimAnimation=True,
                enableElytraFlightAnimation=True, disableNewKeyframeMoves=True, enableCustomWalk=True,
                enableSprintArmSwing=True, enableFallArmAnimation=True, sprintArmSwingIntensity=1.0,
                sprintArmSwingSpeed=0.0, enableFreezeShake=True, enableFreezeArmOverlay=True, enableMud=True,
                enableSweat=True, enableBurn=True, enableParticles=True, enableModelPartsGlow=True,
                enableBlurGlowAtDark=False, firstPersonModelHideEnabled=True, firstPersonModelHidePitch=60.0,
                itemBlacklist=[], blacklistApplyDualHanded={}, animationPackSelections={},
                animationPackTypeSelections={}, mixSpecificForceOverride={})
    # Only the active profile uses sorted keys and a trailing newline in the original files.
    active = dict(base, firstPersonModelHidePitch=64.0, itemBlacklist=['tacz:*'],
                  blacklistApplyDualHanded={'tacz:*': True},
                  animationPackSelections={'kind:axe': 'pack:punchy:punchy', 'kind:sword': 'pack:file/Polaris1.5.zip'})
    item = dict(kind='SWORD', armKind='SWORD', disable_sprint_lateral_tilt=True,
                transforms=transforms(True), armTransforms=transforms(False))
    custom = dict(itemSpecific={'minecraft:diamond_sword': item})
    tuning = dict(item={}, armMesh={}, chestProxy={}, fluidProxy={}, enchantParticleProxy={},
                  paddleProxy={}, fishingLineProxy={}, **custom)
    named = {'config_profiles/config_profile': base, 'merged_animation_selection': bindings(),
             'profiles/diamond_sword_main_specific': custom, 'punchy_config': active, 'punchy_tuning': tuning}
    return {'overrides/config/punchy/' + k + '.json':
            (json.dumps(v, indent=2, sort_keys=v is active) + ('\n' if v is active else '')).encode()
            for k, v in named.items()}
