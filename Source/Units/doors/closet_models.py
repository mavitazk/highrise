"""Closet doors from the owner's photos IMG_8700 (office: four folding panels, the inner two wider) and IMG_8670 (hall: two whole hinged doors). Flush with the casing, hairline gaps with a dark seal in them.
blender -b --factory-startup -P closet_models.py   Reads closets.json. centimetres.
Folding half: panel A turns around its front corner at the jamb. Panel B hangs on A's back edge (PivotB in BP_Bifold sits there) and folds back twice as far. So the panels fold back to back and nothing turns into the frame."""
import os
_o=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');exec(open(_o+'/door_models.py',encoding='utf-8').read().split("\nfor n,q in PL['leaves']")[0].replace("__file__=_f;","__file__=_o+'/door_models.py';"))
CL=json.load(open(_o+'/closets.json'));FT=3.5;KN=.2;D_='S_U02_Door'
def fold(n,q):
    a,c,top,h=q['a'],q['b'],q['top'],q['h'];Y=lambda y:-h*y
    def part(k,x0,x1,dy):                                   # depth d from the front face; dy: depth of this part's own turning point
        s=R('SM_B_Fold2_%s_%s'%(n,k));b=lambda p,r,y0,y1,z0,z1,m,bv=.1:s.b(p,r,Y(y0-dy),Y(y1-dy),z0,z1,m,bv);b(x0,x1,0,FT,.8,top,D_,.1);return s,b
    s,b=part('A',0,a,0);b(a-.05,a+KN-.02,1.1,2.6,.8,top,BK,0);s.finish()                                            # seal in the seam between the panels
    s,b=part('B',KN/2,KN/2+c,FT);e=KN/2+c;b(e-.05,e+q['mid']-.01,1.1,2.6,.8,top,BK,0);x=e-4.6                       # seal halfway the middle gap
    A=lambda x0,x1,o0,o1,z0,z1,m=ST,bv=.12:b(x0,x1,-o1,-o0,z0,z1,m,bv)
    A(x-2.6,x+2.6,-.02,.8,LEV-2.6,LEV+2.6);A(x-1,x+1,.6,5.2,LEV-1,LEV+1,bv=.3);A(x-12.6,x+1,3.9,5.2,LEV-1,LEV+1,bv=.4);s.finish()
    s=R('SM_B_FoldSeal_'+n);b=lambda p,r,y0,y1,z0,z1,m,bv=0:s.b(p,r,Y(y0),Y(y1),z0,z1,m,bv);w=a+KN+c+q['mid']        # stays put: side, top, and the small pins of the track
    b(-GAP-.02,1.1,FT+.15,FT+.9,0,top+GAP,BK);b(-GAP-.02,w,1.1,FT,top+.05,top+GAP+.02,BK)
    if q['single']:b(w-1.1,w+.02,FT+.15,FT+.9,0,top+GAP,BK)
    for x in(.9,2*a-1.2):b(x,x+1.6,.5,2.4,top+.03,top+GAP-.02,ST)
    s.finish()
for n,q in CL['folds'].items():fold(n,q)
for n,q in CL['leaves'].items():leaf(n,q)
for n,q in CL['frames'].items():stop(n,q)
print('BUILT closets',len(CL['folds']),len(CL['leaves']),len(CL['frames']))
