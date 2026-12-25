# --- v2 facade (2026-11-01): ledge depth per unit, U02 mullion spacing, pilasters (fins) outside the glass from the SVG.
def facade(GLASS, mull=1.42, K=0.204):
    G=0.013; F=0.033; out={"Wall_Paint":[],"Window_Frame":[],"Glass":[]}
    for ax,pl,inw,runs in GLASS:
        def B(a0,a1,n0,n1,z0,z1,m):
            n0,n1=sorted((pl+inw*n0,pl+inw*n1))
            out[m].append((n0,a0,z0,n1,a1,z1) if ax=="x" else (a0,n0,z0,a1,n1,z1))
        for a0,a1 in runs:
            B(a0,a1,0.02,K,0,0.53,"Wall_Paint"); B(a0,a1,0.02,K,2.49,3.05,"Wall_Paint")
            B(a0,a1,-G,G,0.56,2.49,"Glass")
            B(a0,a1,-0.03,K,0.53,0.56,"Window_Frame")
            B(a0,a1,-F,F,0.56,0.61,"Window_Frame"); B(a0,a1,-F,F,2.44,2.49,"Window_Frame")
            n=max(1,round((a1-a0)/mull))
            for i in range(n+1):
                m=a0+(a1-a0)*i/n; B(max(a0,m-0.03),min(a1,m+0.03),-0.08,0.02,0.56,2.49,"Window_Frame")
    return out
def pilasters(PIL):
    """PIL=[(axis,plane,outward_sign,a0,a1,depth)] -> boxes, slab to slab like U02 (z -0.3..3.35)"""
    out=[]
    for ax,pl,s,a0,a1,d in PIL:
        n0,n1=sorted((pl,pl+s*d))
        out.append((n0,a0,-0.3,n1,a1,3.35) if ax=="x" else (a0,n0,-0.3,a1,n1,3.35))
    return out
def rebuild_facade(U,GLASS,K,PIL,dx=0.0):
    sh=bpy.data.collections["%s_Shell"%U]
    f=facade(GLASS,K=K)
    for nm,mat,bx in [("%s_Knee_Wall_Paint"%U,"Wall_Paint",f["Wall_Paint"]),("%s_Frames_Window_Frame"%U,"Window_Frame",f["Window_Frame"]),("%s_Glass_Glass"%U,"Glass",f["Glass"]),("%s_Pilasters_Concrete"%U,"Concrete",pilasters(PIL))]:
        o=_obj(nm,bx,mat,sh); o.location.x=dx
