//@base
float2 g=P.xy;float d=length(CP-WP)/100.;
// distance from land in metres (0 to 1200), then wind: long patches of rougher water that drift, calm lanes between them
float off=Texture2DSampleLevel(Shore,ShoreSampler,g/18000.+.5,0).r;off=off*off*1200.;float open=smoothstep(10.,420.,off);
float2 wd=float2(.819,.574),wn=float2(-.574,.819);float2 a1=float2(dot(g,wd),dot(g,wn));float t=Time*.0022;
float gust=h.n(a1/float2(1500.,430.)+float2(-t*2.,t))*.55+h.n(a1/float2(420.,150.)+float2(-t*5.,3.))*.30+h.n(a1/float2(130.,60.)+float2(-t*12.,8.))*.15;gust=smoothstep(.36,.64,gust);gust=lerp(gust,.55+.45*gust,Wet);
float rough=open*lerp(.68,1.25,gust)+(1-open)*.5;rough*=1+.75*Wet;
//@color
float gr=saturate(1-abs(normalize(CP-WP).z));float3 deep=lerp(float3(.010,.030,.045),float3(.035,.070,.095),pow(gr,5));deep=lerp(deep,deep*float3(1.15,1.12,.95)+float3(.004,.010,.007),(1-open)*.8);
float3 c=deep*lerp(1.18,.70,gust);
float2 q=a1/float2(5.5,2.6)+float2(-Time*.16,0);float2 k=floor(q);float w=h.r(k);float foam=step(1-.030*Wet*open*gust,w)*saturate(1.2-length(frac(q)-.5)*2.4)*saturate(1.6-d/1600.);
return lerp(c+Wet*open*gust*float3(.010,.012,.013),float3(.42,.45,.47),foam*.75);
//@rough
return saturate(lerp(.15,.33,saturate(d/6000.))*lerp(.62,1.18,saturate(rough))+.05*Wet);
//@spec
// the sun's path breaks up into streaks instead of one solid column
float3 hv=normalize(normalize(CP-WP)+normalize(SunDir));float2 sl=hv.xy/max(hv.z,.05);float p=exp(-dot(sl,sl)/.05)*(1-Calm)*step(Night,.5);if(p<.01)return .34;
float2 e=float2(atan2(g.y,g.x)/.016,atan(245./length(g))/.0014);float st=h.n(e+float2(0,Time*.12))*.55+h.n(e*float2(2.3,2.7)+float2(Time*.2,-Time*.25))*.45;
return .34*lerp(1.,lerp(.12,1.15,smoothstep(.36,.66,st)),p);
//@emis
float3 o=0;
#if 1
// sun glints: tiny mirrors that flash where a wave of the right slope can stand. The grid is fixed as seen from the tower, so a glint is about three pixels at any distance.
float3 V=normalize(CP-WP);float3 S=normalize(SunDir);
if(S.z>.01&&Night<.5&&Calm<.99){float3 hv=normalize(V+S);float2 sl=hv.xy/max(hv.z,.05);float s2=.0085*(.35+rough);float p=exp(-dot(sl,sl)/(2*s2));
 if(p>.004){float r0=length(g);float2 e=float2(atan2(g.y,g.x)/.00105,atan(245./r0)/.00085);float2 id=floor(e);float r1=h.r(id+17.),r2=h.r(id.yx+91.);float ph=Time*(.5+1.4*r2)+r1*37.;float tick_=floor(ph);float on=h.r(id+tick_*7.13);float f=frac(ph);float fl=sin(f*3.14159);
  float2 u_=frac(e)-.5;float dot_=exp(-dot(u_,u_)*9.);float hit=step(1-p*.11*(.4+.6*rough),on);o+=Sun*hit*fl*fl*dot_*Glint*(.4+1.2*r1)*smoothstep(.01,.06,S.z);
  o+=Sun*p*.0035*Glint*(.6+.8*gust);}
 o*=(1-Calm);}
#endif
if(Night<.002)return o;
float2 C=(CP-OP).xy/100.;float hc=max((CP-OP).z/100.+259.76,30.);float2 v=g-C;float dd=max(length(v),1.);v/=dd;float3 e=0;static const float Hl[6]={3,7,14,26,44,70};static const float Wt[6]={.30,.26,.20,.13,.08,.05};
for(int i=0;i<6;i++){float2 q=g+v*Hl[i]*dd/hc*lerp(.8,1.35,saturate(rough));float2 uv=q/18000.+.5;if(max(abs(q.x),abs(q.y))<8990.){float4 M=Texture2DSampleLevel(Far,FarSampler,uv,1.2);e+=Wt[i]*(float3(1.,.317,.05)*M.g*M.g*1.3+float3(1.,.422,.13)*max(0,M.a-.008)*2.4);}}
float2 t2=float2(dot(g,float2(-v.y,v.x)),dot(g,v));float rip=h.n(float2(t2.x/5.,t2.y/28.)+Time*.15)*.6+h.n(float2(t2.x/2.2,t2.y/9.)-Time*.2)*.4;rip=lerp(rip*rip*2.6,.8,saturate(d/7000.))*lerp(1.12,.78,gust);
return o+Night*Glow*e*rip*3.2*Street;
//@normal
float2 g=P.xy;float d=length(CP-WP)/100.;float off=Texture2DSampleLevel(Shore,ShoreSampler,g/18000.+.5,0).r;off=off*off*1200.;float open=smoothstep(10.,420.,off);
float2 wd=float2(.819,.574),wn=float2(-.574,.819);float2 a1=float2(dot(g,wd),dot(g,wn));float t=Time*.0022;
float gust=h.n(a1/float2(1500.,430.)+float2(-t*2.,t))*.55+h.n(a1/float2(420.,150.)+float2(-t*5.,3.))*.30+h.n(a1/float2(130.,60.)+float2(-t*12.,8.))*.15;gust=smoothstep(.36,.64,gust);gust=lerp(gust,.55+.45*gust,Wet);
float rough=open*lerp(.68,1.25,gust)+(1-open)*.5;rough*=1+.75*Wet;
float w=length(fwidth(g));float2 o=0;float a=.055*rough;float l=2.6;
for(int i=0;i<4;i++){float k=a*saturate(1.3-w/l*1.6);float2 q=float2(a1.x/l,a1.y/(l*1.7))+float2(i*17.3-Time*.35/sqrt(l),i*5.1);float n0=h.n(q);float2 s=float2(n0-h.n(q+float2(.5,0)),(n0-h.n(q+float2(0,.5)))/1.7);o+=k*(s.x*wd+s.y*wn);l*=3.1;a*=.8+.12*Wet;}
return normalize(float3(o*2,1));
