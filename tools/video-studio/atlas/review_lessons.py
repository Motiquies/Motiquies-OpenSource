"""Dispatch of conceptual scenes. Capture-clock footage is kept in review_takes."""
from review_motion import *
def scene(pl,c,fr):
    i=pl.i
    j,a,d=where(i,fr)
    if i.motion=='compare':
        from review_tools import presenter
        return presenter(c,i,fr/60,j,a,d)
    if i.motion=='quiz':
        from repair_crossroads import quiz
        return quiz(pl,c,fr)
    raise KeyError(i.motion)
