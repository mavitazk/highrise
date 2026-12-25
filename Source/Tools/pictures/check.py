"""check.py folder [base] : compares the pictures of check.sh with baseline/. 0 is the same; below 1.5 is normal."""
import sys,os
from PIL import Image,ImageChops,ImageStat
D=sys.argv[1];B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'baseline');bad=0;m=lambda i:sum(ImageStat.Stat(i).mean)/3
for n in('live','kitchen','bed','mirror','post'):
    a=Image.open(f'{D}/{n}.png').convert('RGB').resize((1280,659),1)
    if sys.argv[2:]==['base']:os.makedirs(B,exist_ok=True);a.save(f'{B}/{n}.png');continue
    b=Image.open(f'{B}/{n}.png').convert('RGB');s=(640,330);d=m(ImageChops.difference(a.resize(s),b.resize(s)));bad+=d>=1.5;print(f'{n:8} brightness {m(b):.1f} -> {m(a):.1f}, difference {d:.2f}',' LOOK' if d>=1.5 else '')
print('baseline renewed' if sys.argv[2:]==['base'] else 'RESULT '+('the same' if not bad else 'LOOK at %d pictures'%bad))
