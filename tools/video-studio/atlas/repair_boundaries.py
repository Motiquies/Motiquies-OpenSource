"""Locate cuts and visual state changes in previously recorded application windows."""
from repair_track import *
from itertools import groupby
foi={
 'repair-01-first':[(368,371.8,150,1157,346,132),(371.1,373.8,605,472,340,132)],
 'repair-02-apps':[
 (201,206,958,866,203,97),(205.8,209.45,1192,560,381,132),
 (208,217.8,1071,703,181,128),(214,218.25,1382,858,118,41),
 (216,224,1260,663,259,129),(222,233,1240,772,251,68),
 (232,256,899,799,180,94),(261,266.8,616,516,212,69),
 (264,283,948,559,225,96),(282,288,1192,560,381,132),
 (286,301,1142,664,198,114),(298,306,1207,655,316,120),
 (307,323,1166,555,303,167),(322,329,612,694,245,65),
 (326,333,948,739,209,97),(332,338,1190,560,375,132),
 (337,364,1450,657,184,83),(354,381,1380,838,283,39),
 (376,391,1514,806,149,92),(491,497,232,148,121,126),
 (497,510,277,158,200,132),(509,513.4,156,1156,269,100),(517,533,1082,453,230,200)],
 'repair-03-after':[(375,379.5,113,112,219,69),(378,385,982,436,538,294),(382.2,390,794,414,951,191)]}
def audit(n):
    cap=cv2.VideoCapture(str(TAKES/(n+'.mp4')))
    res=defaultdict(list);prior={}
    for a,b in RANGES[n]:
        cap.set(1,a*30)
        for i in range(a*30,b*30,2):
            ok,fr=cap.read();cap.grab()
            for j,(s,t,x,y,w,h) in enumerate(foi[n]):
                if s*30<=i<t*30:
                    d=fr[y:y+h,x:x+w]
                    if j in prior:
                        delta=cv2.norm(prior[j],d,cv2.NORM_L1)/d.size
                        if delta>1.75:res[j].append((i/30,delta))
                    prior[j]=d.copy()
    cap.release()
    for j,(a,b,x,y,w,h) in enumerate(foi[n]):
        print(a,' '.join('%g(%g)'%(round(r,2),round(u)) for r,u in sorted(sorted(res[j],key=lambda p:-p[1])[:10])),flush=True)
from collections import defaultdict
if __name__=='__main__':
    for name in foi:audit(name)
