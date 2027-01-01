"""Rebuild the viewer-facing cut using saved recordings, one process per lesson."""
import quiet
from pathlib import Path
import sys, subprocess,time
CHANGED = {
    "01":"3,6,13","01A":"all","02":"1,13,15,16","02B":"all","03":"4,5","04":"4,7",
    "06":"12,28,30","08":"2","09":"3","10":"5","10A":"all","10B":"all","10C":"all",
    "11":"all","11A":"all","12A":"8,13","12B":"1,2","13A":"4,7,8","13":""
}
def run(keys):
    failed=[]
    for key in keys:
        if key not in CHANGED: raise ValueError(key)
        args=[sys.executable,"-B","-X","utf8","-u","atlas_delivery.py",key,"--mode","full"]
        shots=CHANGED[key]
        if shots:args.extend(["--shots",shots])
        with subprocess.Popen(args,cwd=Path(__file__).resolve().parent,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as proc:
            for msg in proc.stdout:print(msg.decode("utf8","replace").rstrip(),flush=True)
            code=proc.wait()
        if code:
            print("ERROR",key,code,flush=True)
            failed.append(key)
    if failed:raise SystemExit("Not released "+str(failed))
    print("DELIVERY",",".join(keys),flush=True)
if __name__=="__main__":run(sys.argv[1:])
