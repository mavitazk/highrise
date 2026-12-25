"""Draws the four sides of the tower, floors 41 to 57, in true proportions from windows.json. python Source/Units/homes/draw_sides.py -> Docs/Sheets/Units/tower-four-sides.png"""
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[H,H+'/../../Tools/python-libs']
import check_windows as cw;from PIL import Image,ImageDraw,ImageFont
Z=.27;ST=335;W=int(20*cw.S*Z);FH=ST*Z;GAP=70;LX=90;TOP=250;n=len(cw.FLOORS);HT=int(n*FH);F=lambda s:ImageFont.load_default(size=s)
SIDES=[('4th','4th Avenue','Union','University'),('university','University Street','4th','5th'),('5th','5th Avenue','University','Union'),('union','Union Street','5th','4th')]
im=Image.new('RGB',(LX+4*W+3*GAP+60,TOP+HT+60),'#faf9f7');d=ImageDraw.Draw(im)
d.text((LX,28),'The four sides of the tower, floors 41 to 57',font=F(46),fill='#222')
x=LX
for c,o,t,w in(('#d9d4ca','#8d877b','solid panel',26),('#ffd9a8','#d9480f','opening window',30),('#ffffff','#d9480f','opening window, not visible on this floor, assumed',30),('#16242e','#16242e','post',5)):
    d.rectangle([x,108,x+w,142],fill=c,outline=o,width=2);d.text((x+w+12,110),t,font=F(26),fill='#444');x+=w+50+d.textlength(t,font=F(26))
for k,(s,name,l,r) in enumerate(SIDES):
    X=LX+k*(W+GAP);d.text((X+W/2,TOP-52),name,font=F(38),fill='#222',anchor='mm');d.text((X,TOP-14),'< '+l,font=F(22),fill='#777',anchor='ls');d.text((X+W,TOP-14),r+' >',font=F(22),fill='#777',anchor='rs')
    for i,f in enumerate(reversed(cw.FLOORS)):
        y=TOP+i*FH;w=cw.wall(s,f);un=cw.J['sides'][s].get('unsure',{}).get(str(f),'').split();at=lambda z:y+(ST-z)*Z
        d.rectangle([X,y,X+W,y+FH],fill='#3f6785');d.rectangle([X,y,X+W,at(255)],fill='#2c4a61')                # glass, darker band in front of the ceiling and floor
        for p in w['post']:d.line([X+p*Z,y,X+p*Z,y+FH],fill='#16242e',width=3)
        for a,c in w['panel']:d.rectangle([X+a*Z,y,X+c*Z,y+FH],fill='#d9d4ca',outline='#8d877b')
        for q,a,c in w['open']:d.rectangle([X+a*Z+1,at(247),X+c*Z-1,at(56)],fill='#ffffff' if q in un else '#ffd9a8',outline='#d9480f',width=3)
        d.line([X,y,X+W,y],fill='#111c24',width=3)
        if str(f) in cw.J['sides'][s]['floors']:d.text((X+W+8,y+FH/2),'*',font=F(40),fill='#d9480f',anchor='lm')
        if k==0:d.text((X-14,y+FH/2),str(f),font=F(26),fill='#333',anchor='rm')
    d.rectangle([X,TOP,X+W,TOP+HT],outline='#111c24',width=4)
d.text((LX,TOP+HT+16),'Each side as you see it from outside. Reading right, you walk around the tower.   * differs from the other floors with the same pattern',font=F(24),fill='#666')
im.save(os.path.normpath(H+'/../../../Docs/Sheets/Units/tower-four-sides.png'));print(im.size)
