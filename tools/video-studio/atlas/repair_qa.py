"""Contact sheet for visual QA of filmed controls. No source or menu interaction."""
from repair_marks import MARKS
from repair_canvas import root,reference
from pathlib import Path
import cv2,numpy as np,os,sys
def contact(time=.51,out='targets',subset=None):
    cv2.setNumThreads(1)
    tiles=[]
    for name,marks in MARKS.items():
        v=cv2.VideoCapture(str(Path(os.environ['TAKES'])/(name+'.mp4')))
        for t,e,x,y,w,h,label in marks:
            if subset is not None and t not in subset:continue
            k=round(30*((1-time)*t+time*e))
            v.set(1,k);_,b=v.read()
            reference(b,name,k)
            a=max(0,x-24);l=max(0,y-17)
            im=b[l:y+h+21,a:x+w+28]
            cv2.rectangle(im,(x-a-2,y-l-2),(x-a+w+2,y-l+h+2),(1,128,255) if label.startswith('*') else (132,132,0),2)
            r=min(228/im.shape[1],94/im.shape[0],1.62)
            im=cv2.resize(im,None,fx=r,fy=r,interpolation=cv2.INTER_AREA if r<1 else cv2.INTER_CUBIC)
            z=np.full((100,238,3),42,'uint8')
            z[:im.shape[0],:im.shape[1]]=im
            cv2.putText(z,str(t),(3,98),0,.41,(233,254,220),1,cv2.LINE_AA)
            tiles.append(z)
        v.release()
    while len(tiles)%5:tiles.append(tiles[0]*0)
    a=np.vstack([np.hstack(tiles[i:i+5]) for i in range(0,len(tiles),5)])
    (root()/(out+'.jpg')).write_bytes(cv2.imencode('.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,95])[1].tobytes())
if __name__=='__main__':contact()
