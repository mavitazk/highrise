"""loop.py shot out-folder [frames] : in the temporary movie folder, copies a finished shot with its last frames dissolved into its first ones, so the clip loops without a cut"""
import cv2,glob,sys,os
from concurrent.futures import ThreadPoolExecutor as T
M=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/movie/';F=sorted(glob.glob(M+sys.argv[1]+'/*.png'));O=M+sys.argv[2];n=int(sys.argv[3]) if len(sys.argv)>3 else 20;os.makedirs(O,exist_ok=True);N=len(F)-n
def go(i):
    a=cv2.imread(F[i+n])
    if i>=N-n:t=(i-N+n+1)/(n+1);t=t*t*(3-2*t);a=cv2.addWeighted(a,1-t,cv2.imread(F[i-N+n]),t,0)
    cv2.imwrite(f'{O}/{i:04d}.png',a,[cv2.IMWRITE_PNG_COMPRESSION,1])
list(T(8).map(go,range(N)));print(N,'frames')
