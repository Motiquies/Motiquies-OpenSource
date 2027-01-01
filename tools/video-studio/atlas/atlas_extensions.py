"""Episode-specific treatments, including alternate cuts of shared source clips."""
from functools import lru_cache
from importlib import import_module

PACKS={k:mod for mod, keys in (
    ('safety_steps', ('11','11A','11B')),
    ('pc_guide', ('01','02','02B','03','04')),
    ('mobile_guide', ('06','07','08','09','12B')),
    ('rescue_guide', ('12','12A','12C')),
    ('feedback_guide', ('13','13A')),
    ('return_guide', ('10','10A','10B','10C')),
) for k in keys}
@lru_cache(None)
def _installed(name):
    mod=import_module(name)
    mod.install()
    return mod

def activate_hooks(key):
    mod=PACKS.get(key)
    if mod:return _installed(mod)

def render_extension(player,b,c,fr):
    episode=getattr(player.i,'episode','')
    mod=activate_hooks(episode)
    if import_module('concept_live').draw(player,b,c,fr):return True
    explainers={'11':'safety_steps','11A':'safety_steps','11B':'safety_steps','06':'mobile_steps','07':'mobile_steps','08':'mobile_steps','12B':'mobile_steps','02':'pc_story','02B':'pc_story','03':'pc_story','04':'pc_story','01':'pc_explain','09':'mobile_explain','10':'return_explain','10A':'return_steps','10B':'return_steps','10C':'return_steps'}
    if episode in explainers and import_module(explainers[episode]).draw(player,b,c,fr):
        return True
    return bool(mod is not None and mod.draw(player,b,c,fr))
