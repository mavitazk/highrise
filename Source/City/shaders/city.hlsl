//@base
int st=(int)floor(UB.x+.001);int ri=(int)floor(saturate(UB.x-st)*256.+.5);float r=ri/256.;float hg=1-UB.y;float2 c=float2(UV.x,1-UV.y);
static const float3 WC[30]={float3(.045,.047,.05),float3(.10,.125,.13),float3(.27,.29,.30),float3(.36,.32,.265),float3(.52,.51,.48),float3(.31,.29,.26),float3(.40,.40,.39),float3(.20,.105,.075),float3(.38,.32,.235),float3(.115,.085,.07),
 float3(.30,.28,.25),float3(.33,.32,.29),float3(.29,.26,.22),float3(.30,.30,.30),float3(.33,.32,.30),float3(.30,.30,.30),float3(.42,.40,.36),float3(.3,.02,.01),float3(.45,.42,.4),float3(.55,.16,.04),float3(.62,.63,.62),float3(.30,.06,.04),float3(.026,.044,.022),float3(.10,.084,.066),float3(.5,.5,.5),float3(.05,.057,.062),float3(.3,.12,.08),float3(.60,.62,.60),float3(.02,.10,.07),float3(.20,.185,.165)};
static const float3 GC[16]={float3(.018,.021,.026),float3(.028,.055,.06),float3(.075,.095,.11),float3(.035,.045,.055),float3(.04,.05,.06),float3(.03,.036,.042),float3(.035,.055,.06),float3(.03,.033,.038),float3(.032,.035,.04),float3(.025,.022,.022),float3(.04,.045,.05),float3(.05,.055,.06),float3(.04,.046,.05),float3(.06,.06,.06),float3(.015,.015,.015),float3(.022,.028,.036)};
static const float2 WW[16]={float2(.94,.80),float2(.93,.82),float2(.90,.74),float2(.62,.60),float2(.66,.56),float2(1.,.50),float2(.80,.70),float2(.42,.50),float2(.46,.54),float2(.62,.86),float2(.72,.58),float2(.34,.44),float2(.52,.52),float2(.0,.0),float2(1.,.42),float2(.80,.92)};
float dist=length(CP-WP)/100.;bool wall=UV.x>-.5&&abs(N.z)<.35&&st<16;bool office=st<4||st==5||st==9||st==10||st==15;
float2 w=fwidth(c);w=min(w,8.);float win=0;if(wall){win=h.cov(c.x,WW[st].x,w.x)*h.cov(c.y,WW[st].y,w.y);}
int2 cell=(int2)floor(c);float ch=h.i(cell.x,cell.y,ri);float fine=1-smoothstep(.45,1.3,max(w.x,w.y));
float tone=frac(r*43.7);
//@color
float3 a=WC[st];
if(st<16){a*=.40+.72*tone;a=lerp(a,dot(a,.333),.45*frac(r*17.3)-.35);}
else if(st==16&&r<.3)a=float3(.05,.085,.085);
else if(st==18)a=r>.5?float3(.42,.05,.03):float3(.55,.55,.55);
else if(st==26)a=r<.25?float3(.32,.07,.05):r<.45?float3(.05,.12,.25):r<.6?float3(.45,.44,.42):r<.8?float3(.38,.17,.05):float3(.07,.18,.12);
else if(st==22||st==23)a*=.6+.9*r;
else if(st==29){if(N.z>.5){float k=P.x*.83+P.y*.55;a*=.72+.35*h.n(P.xy/11.)+.16*h.n(P.xy/2.5);a*=1-.30*h.cov(k/6.,.05,fwidth(k/6.));}else{float t=dot(P.xy,float2(-N.y,N.x))/3.4;float pz=P.z+259.76;float f=smoothstep(1.5,1.9,pz);a=lerp(lerp(float3(.012,.013,.014),float3(.11,.095,.075),h.cov(t,.26,fwidth(t))),float3(.27,.255,.23),f);}}
if(st==11&&r>.55)a=lerp(a,r<.68?float3(.18,.21,.24):r<.78?float3(.22,.10,.075):r<.9?float3(.16,.17,.12):float3(.46,.45,.42),.8);
if(wall){
 float3 g=GC[st];g*=lerp(1.,.55+.9*ch,fine*.8);if(ch>.86&&(st>5||st==4||st==3))g=lerp(g,float3(.24,.23,.20),fine*.75);
 if(st==0&&r>.90&&h.i(cell.x,(int)floor(c.y/2.),ri+300)>.80)a=float3(.55,.55,.54);
 a=lerp(a,g,win);
 a*=.80+.20*smoothstep(0.,.10,frac(c.y))*(1-win)+.20*win;
 if(hg<5.&&st!=11&&st!=13)a=lerp(a,float3(.035,.036,.04),.7*h.cov(P.x*.17+P.y*.17,.75,fwidth(P.x*.17+P.y*.17)));
}
if(N.z>.35&&(st<16)){
 float q=frac(r*7.77);float3 roof=q<.45?float3(.125,.122,.118):q<.72?float3(.27,.265,.25):float3(.06,.06,.062);
 if(st==11){roof=q<.4?float3(.075,.073,.072):q<.62?float3(.13,.10,.08):q<.76?float3(.15,.075,.05):q<.9?float3(.07,.085,.05):float3(.17,.17,.175);roof*=.8+.5*r;}
 else{float2 k=P.xy/5.;float b=h.r(floor(k)+r*31.);float2 f=abs(frac(k)-.5);float bx=step(max(f.x,f.y),.30)*step(.90,b)*(1-smoothstep(500.,1100.,dist));roof*=.78+.40*h.n(P.xy/7.)+.15*h.n(P.xy/1.7);roof=lerp(roof,b>.95?float3(.42,.42,.41):float3(.07,.07,.07),bx*.8);}
 a=roof;}
if(st!=24&&st!=16)a*=lerp(1.,N.z>.35?.60:.80*lerp(1.,1.25,win),Wet);
return saturate(a*float3(1.05,1.,.93));
//@rough
if(st==22||st==23)return 1.;float g=st<3||st==15||st==6||st==9?.16:.30;return lerp(lerp(.86,g,win),N.z>.35?.30:lerp(.6,g,win),Wet);
//@spec
return lerp(st>21&&st<24?.05:N.z>.35?lerp(.05,.30,Wet):.25,st==1||st==2||st==6?.75:.5,win);
//@metal
return win*(st==1||st==2?.14:st==0||st==15?.06:.02);
//@emis
if(Night<.002)return 0;
float2 q=P.xy+N.xy*5.;float R=length(q);float2 uv=q/4096.+.5,uf=q/18000.+.5;float lod=log2(max(dist*.0009,1));
float4 M=max(abs(q.x),abs(q.y))<2020.?Texture2DSampleLevel(Near,NearSampler,uv,lod):Texture2DSampleLevel(Far,FarSampler,uf,max(0,lod-2.));
float sg=M.g*M.g*1.6+max(0,M.a-.008)*.8;float3 gold=lerp(float3(1.,.290,.025),float3(1.,.396,.09),h.n(P.xy/160.));float3 e=0;
if(st<16){
 float town=1-smoothstep(1100.,2600.,length(P.xy+float2(150,0)));
 if(wall&&st!=13&&st!=14){
  float fh=h.i(cell.y,7,ri+600),bd=frac(r*31.7);float lit,avg,den;float3 col;
  if(office){den=fh<.30?.07:fh<.62?.42:.90;den*=lerp(.55,1.15,bd);float gr=h.i((int)floor((cell.x+(int)(fh*5.))/5.),cell.y,ri+900);lit=step(gr,den)*lerp(.45,1.,step(.12,ch));avg=.40*lerp(.55,1.15,bd);col=lerp(float3(1.,.308,.035),float3(1.,.475,.17),pow(frac(r*5.31),1.6));lit*=.72+.5*frac(ch*9.7);}
  else{den=st==11?.30:.27+.12*bd;lit=step(ch,den);avg=den;float k=frac(ch*53.1);col=k<.75?lerp(float3(1.,.264,.03),float3(1.,.405,.11),k*1.33):k<.96?float3(1.,.581,.32):float3(.62,.62,.66);lit*=.35+1.1*frac(ch*17.9);}
  lit*=lerp(1.,.62+.62*frac(c.y),fine);lit=lerp(avg*.75,lit,fine);
  e+=col*lit*win*(st==11?1.9:2.3)*Win*(1.+.8*smoothstep(700.,3500.,dist));
  if(town>.05&&hg<5.2&&hg>.6&&sg>.10&&st!=11){float b=h.i((int)floor((P.x+P.y)/9.),(int)floor((P.x-P.y)/9.),ri);float3 sc=b<.7?float3(1.,.352,.08):b<.86?float3(1.,.546,.28):b<.93?float3(1.,.264,.16):float3(.45,.65,1.);e+=sc*(.5+1.6*frac(b*7.))*town*1.5*Street;}
  if((st==8||st==3)&&frac(r*91.3)<.12&&town>.1&&hg>4.)e+=float3(1.,.352,.07)*.9*exp(-hg/14.)*(1-win)*Street;
 }
 if(st==14&&wall)e+=float3(1.,.80,.50)*win*.45*Win;
 float3 alb=WC[st];if(N.z>.35)alb=float3(.17,.17,.17);
 float up=N.z>.35?.22:1.;e+=gold*sg*alb*exp(-max(hg,0)/9.)*11.*up*Street;
 e+=float3(.020,.014,.011)*alb*1.3*lerp(1.,1.7,town)*Amb;
}
else if(st==16)e=float3(1.,.387,.10)*(.45+1.3*r)*Win*(N.z>.5?1.3:.75);
else if(st==17)e=float3(1.,.03,.015)*9.*(.25+.75*smoothstep(.2,.9,.5+.5*sin(Time*2.2+floor(P.x/60.)*1.7)));
else if(st==18)e=(r>.5?float3(.5,.03,.02):float3(.5,.42,.35))*.35;
else if(st==19)e=float3(1.,.396,.15)*.10;else if(st==20||st==28)e=float3(1.,.8,.55)*.10;
else if(st==24)e=float3(1.,.581,.36)*7.;else if(st==27)e=float3(1.,.510,.24)*h.cov(c.x,.6,w.x)*h.cov(c.y,.5,w.y)*1.8;
else if(st==22||st==23)e=gold*sg*float3(.05,.055,.03)*exp(-max(hg,0)/9.)*14.;
else e=float3(.006,.006,.006);
return e*Night*Glow;
