"""Side-by-side review sheets. python sheets.py <folder with ref pictures and renders>"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
R=sys.argv[1];D=os.path.dirname(os.path.abspath(__file__))+'/../../../Docs/Sheets/Furniture/';f=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',s)
def sheet(out,title,cols,rows,w=720,note=''):
    P=[];g=10
    for names,box in rows:
        r=[]
        for n in names:
            i=Image.open(f'{R}/{n}.png').convert('RGB');W,H=i.size;b=[int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)];i=i.crop(b);r.append(i.resize((w,round(w*i.height/i.width)),Image.LANCZOS))
        P.append(r)
    H=120+sum(r[0].height+g for r in P)+(46 if note else 0);S=Image.new('RGB',(len(cols)*(w+g)+g,H),'white');d=ImageDraw.Draw(S);d.text((g+4,8),title,font=f(36),fill='black')
    for k,c in enumerate(cols):d.text((g+4+k*(w+g),66),c,font=f(28),fill=(60,60,60))
    y=112
    for r in P:
        for k,i in enumerate(r):S.paste(i,(g+k*(w+g),y))
        y+=r[0].height+g
    if note:d.text((g+4,y+2),note,font=f(24),fill=(90,90,90))
    S.save(D+out,quality=92);print(out,S.size)
C=['Photo','Model in the app today','New model']
sheet('coffee-table.jpg','Coffee table (Blu Dot Super Swoval)',C,[(['p8654','old_8654','new_8654'],(0,.42,1,1)),(['p8651','old_8651','new_8651'],(0,.38,1,.85)),(['t7','old_t7','new_t7'],(0,.2,1,.8))],note='Same camera position in each row. Top two photos are yours, the bottom one is the maker\'s.')
sheet('swivel-chair.jpg','Swivel chair (Blu Dot Close Encounter)',C,[(['p8735','old_8735','new_8735'],(0,.24,1,.88)),(['p8736','old_8736','new_8736'],(0,.16,1,.82)),(['c0','old_c0','new_c0'],(.05,.08,1,.9))],note='Same camera position in each row. Top two photos are yours, the bottom one is the maker\'s (pink fabric).')
sheet('finish-choices.jpg','Finishes, close up (new shapes in both)',['Your photo','Finish in the app today','Finer finish from your photo'],[(['p8654','newold_8654','new_8654'],(.28,.555,.64,.82)),(['p8735','newold_8735','new_8735'],(.42,.27,.90,.56))])
sheet('bed.jpg','Bed: new duvet, sheets and fabrics (frame, headboard and pillow shapes are the approved ones)',C,[(['p8678','bo_p8678','bn_p8678'],(.33,.40,1,1)),(['q8746','bo_pillow','bn_pillow'],(0,.1,1,.9)),(['q8677','bo_corner','bn_corner'],(.08,.16,1,.72))],note='First row: same camera position. The other rows: a similar angle.')
sheet('heads-up.jpg','Heads Up chair (Blu Dot)',C,[(['p8702','ho_p8702','hu_p8702'],(.18,.05,.75,.9)),(['h1','ho_h1','hu_h1'],(.02,.0,1,1)),(['h4','ho_h4','hu_h4'],(.02,.0,1,1))],note="Same camera position in each row. Top photo is yours, the lower two are the maker's (orange there, yours is grey).")
sheet('sofa.jpg','Sofa (Paramount sectional): new shape, stitching, weave and piping. Pillows are the approved ones',C,[(['p8640','so_p8640','sn_p8640'],(0,0,1,1)),(['q8637','so_szoom','sn_szoom'],(0,0,1,1)),(['q8748','so_st2','sn_st2'],(0,.1,1,1))],note='First row: same camera position. The other rows show the stitching and the back from a different angle than the photo.')
sheet('acre.jpg','Acre lounge chair (Blu Dot)',C,[(['p8715','ao_p8715','an_p8715'],(0,.04,1,1)),(['a7','ao_a7','an_a7'],(.05,0,.95,1)),(['a4','ao_a4','an_a4'],(.05,0,.95,1))],note="Same camera position in each row. Top photo is yours, the lower two are the maker's.")
sheet('second-list-1.jpg','Media console, side table, office side table with lamp',C,[(['z_p8634','z_oc_p8634','z_nc_p8634'],(0,0,1,1)),(['z_p8638','z_os_p8638','z_nw_p8638'],(0,0,1,1)),(['z_p8667','z_om_p8667','z_nm_p8667'],(0,.1,1,1))],note='Same camera position in each row (your photos).')
sheet('second-list-2.jpg','Entry bench and dining table',C,[(['z_p8670','z_ob_p8670','z_nb_p8670'],(0,0,1,1)),(['z_p8762','ob_padz','nb_padz'],(0,0,1,1)),(['z_p8482','od_din','nd_din'],(0,0,1,1)),(['z_p8755','od_stone','nd_stone'],(0,0,1,1))],note='First row: same camera position. The other rows: a similar angle.')
sheet('dining-chair.jpg','Dining chair (Room & Board Erwin, fabric seat)',C,[(['z_p8655c','oe_p8655c','ne_p8655c'],(0,.1,1,1)),(['z_p8482c','oe_dchf','ne_dchf'],(0,0,1,1))],note='Both photos are yours, brightened. First row: same camera position. Second row: a similar angle.')
