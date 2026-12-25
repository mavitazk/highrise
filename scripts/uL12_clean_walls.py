# Unit 12 clean walls v2 (Blender world metres)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN
WALLS=[
 ("N_corr","x",10.015,29.0,38.45,0.29,[]),
 ("Entry_W","y",29.06,8.40,10.015,0.12,[(9.792-d36,9.792,H_EXT,"Door0 entry 36x96")]),
 ("Alcove_S","x",8.40,29.0,30.46,T,[]),
 ("Unit_W","y",30.46,0.0,8.40,0.16,[]),
 ("Chase","box",(30.46,7.685,30.815,8.465)),
 ("Column","box",(33.94,0.0,34.68,0.80)),
 ("Win1","box",(31.83,0.0,32.56,0.03)),("Win2","box",(35.5,0.0,36.16,0.03)),
 ("Win3","box",(38.43,2.29,38.45,2.95)),("Win4","box",(38.43,5.89,38.45,6.62)),("Win5","box",(38.43,7.70,38.45,8.46)),
 ("Powder_W","y",30.815,7.685,8.75,T,[]),
 ("Powder_N","x",8.75,30.815,34.345,0.2,[(31.822,31.822+d36,H_INT,"Door1 powder 36")]),
 ("Powder_E","y",33.53,7.685,8.75,T,[]),
 ("HVAC_E","y",34.345,7.685,8.75,T,[(8.594-d30,8.594,H_INT,"Door2 HVAC 30")]),
 ("Bath_N","x",7.685,30.46,34.345,T,[]),
 ("Kitchen","y",33.53,3.545,7.685,T,[]),
 ("Shower_S","x",6.16,32.40,33.53,T,[]),
 ("WD_W","y",32.40,4.99,6.16,T,[(5.13,5.13+d36,H_INT,"W/D accordion 36")]),
 ("Bath_S","x",4.99,30.46,33.53,T,[(32.136-d36,32.136,H_INT,"Door3 bath 36")]),
 ("Den_S","x",3.545,30.46,34.345,T,[(32.13-d36,32.13,H_INT,"barn 36 (slides east)")]),
 ("Bed_E","y",34.26,0.40,3.545,0.18,[(3.348-d36,3.348,H_INT,"Door4 bedroom 36")]),
 ("Eat_stub","x",7.79,35.69,38.43,0.18,[]),
]
def boxes():
    out=[]
    for w in WALLS:
        if w[1]=="box": out.append((w[0],)+w[2]+(0,3.05)); continue
        n,ax,c,a0,a1,t,ops=w
        segs=[];p=a0
        for s,e,h,l in sorted(ops):
            if s>p: segs.append((p,s,0,3.05))
            segs.append((s,e,h,3.05)); p=e
        if p<a1: segs.append((p,a1,0,3.05))
        for s,e,z0,z1 in segs:
            out.append((n,s,c-t/2,e,c+t/2,z0,z1) if ax=="x" else (n,c-t/2,s,c+t/2,e,z0,z1))
    return out
