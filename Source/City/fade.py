"""fade.py shot dark-shot out first frames : in the temporary movie folder, lets lamps that come on in one frame fade on instead. dark-shot is the same piece filmed with -Lights=dark; from picture `first`, over `frames` pictures, it dissolves into the lit one."""
import cv2,glob,sys,os,shutil
from concurrent.futures import ThreadPoolExecutor as T
M=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/movie/';A,D,O=(M+q+'/' for q in sys.argv[1:4]);a,n=int(sys.argv[4]),int(sys.argv[5]);os.makedirs(O,exist_ok=True)
def go(f):
    b=os.path.basename(f);i=int(b[:4])
    if not a-6<=i<a+n:shutil.copyfile(f,O+b);return
    t=(i-a+1)/(n+1) if i>=a else (a-i)/7      # the six pictures before it ease into the dark version, which lacks a few lamps that were already on
    t=t*t*(3-2*t);cv2.imwrite(O+b,cv2.addWeighted(cv2.imread(f),t,cv2.imread(D+b),1-t,0),[cv2.IMWRITE_PNG_COMPRESSION,1])
F=sorted(glob.glob(A+'*.png'));list(T(8).map(go,F));print(len(F),'pictures')
