// Low clouds, from clouds/clouds.glsl (the fast path). Drawn on a box just outside the building, so no cloud can come into a room.
// p = (city x, height above the sea, city y) in metres. All light comes from Unreal's own sun and sky.
struct Cloud{
Texture2D F;SamplerState Fs;Texture2D W;SamplerState Ws;Texture3D N;SamplerState Ns;
float2 drift;float now,px,lift,top;float A,B,H0,gap,soft,thin;
float4 no(float3 q,float l){return Texture3DSampleLevel(N,Ns,q,l);}
float ld(float per,float t){return 1.6*max(log2((3.+t*.006)*128./per*.5),0.);}
float hg(float c,float g){return (1.-g*g)/(12.566*pow(1.+g*g-2.*g*c,1.5));}
float4 layer(float2 x,float t){
 float4 f=Texture2DSampleLevel(F,Fs,(x-drift)/4096.,max(log2(t*px/2.),0.));
 float slow=(no(float3(x-drift*.6,900.)/13000.,0.).b-.5)*26.;float2 u=x/2048.+.5,q=abs(u-.5);float m=max(q.x,q.y);
 float2 k=m>.495?(float2)0.:Texture2DSampleLevel(W,Ws,u,0.).rg*smoothstep(.495,.40,m);thin=k.g;f.rba+=slow+k.r+lift;return f;}
float den(float3 p,int detail,float t){
 gap=0.;if(p.y>top){gap=p.y-top+4.;return 0.;}
 float3 s=p-float3(drift.x,now*.35,drift.y);float4 w=no(s/410.,ld(410.,t));float near=1.-smoothstep(900.,3000.,t);
 float4 f=layer(p.xz+(w.ba-.5)*46.*(.35+.65*near),t);float by=1.-smoothstep(50.,230.,t);f.r=lerp(f.r,f.b*.5+f.a*.5,by*.8);
 float d=f.r-p.y;soft=f.g;float crisp=1.-soft;H0=f.r;B=f.b;A=f.a;if(d<-30.){gap=(-d-28.)*.75;return 0.;}
 float d0=d,torn=.5;float3 k=float3(dot(s.xz,float2(.85,.52))*.42,s.y*1.1,dot(s.xz,float2(-.52,.85)));
 if(detail>0){
  float4 n1=no(s/430.,ld(430.,t));d+=22.*((.25+crisp)*(n1.r*1.6-.78)*.8+(n1.b-.5)*(1.2+soft));torn=no((k+(w.arb-.5)*50.)/330.,ld(330.,t)).b;
  if(t<2600.){
   float nf=1.-smoothstep(1300.,2600.,t);float4 n2=no((s.zxy+(w.bar-.5)*40.)/118.,ld(118.,t));
   d+=13.*(.18+crisp)*((n2.r*1.2+n2.g*.6)-1.)*nf;torn+=(no(k.zxy/96.,ld(96.,t)).a-.5)*.55*nf;
   if(detail>1&&t<420.){float c=1.-smoothstep(140.,420.,t);torn+=(no(k.yzx/31.,ld(31.,t)).b-.5)*.42*c;d+=(no(k/38.,ld(38.,t)).a-.5)*7.*c;}}}
 float edge=lerp(6.,17.,soft)+16.*by+t*.004,body=saturate((d+2.)/edge);body*=body*(3.-2.*body);
 float reach=saturate(1.+d0/30.),veil=reach*reach*smoothstep(.46,.82,torn)*(.02+.11*soft);
 float r=max(body*lerp(.62,1.25,saturate(d0/62.)),veil);
 r*=lerp(1.,lerp(.06,1.7,smoothstep(.35,.64,torn)),.75*(1.-smoothstep(40.,95.,d0)));
 gap=r>0.?0.:max((-d-3.)*.6,0.);return r*(1.-.84*thin*(1.-smoothstep(25.,105.,d0)));}
};
Cloud c;c.F=Field;c.Fs=FieldSampler;c.W=Tow;c.Ws=TowSampler;c.N=Noise;c.Ns=NoiseSampler;
#define SKY(v) MaterialExpressionSkyAtmosphereViewLuminance(Parameters,normalize(v))
float3 dU=normalize(WP-CP);float3 cam=(CP-OP)/100.+float3(OffX,OffY,259.76);
float3 o=float3(cam.x,cam.z,-cam.y),rd=float3(dU.x,dU.z,-dU.y);
float3 lU=ResolvedView.AtmosphereLightDirection[0].xyz,sd=normalize(float3(lU.x,max(lU.z,.035),-lU.y));
float t0=length(WP-CP)/100.,end=min(t0*SD/PD,26000.);bool sky=t0*SD/PD>200000.;
c.now=Time+Shift;c.drift=4.*c.now*float2(cos(1.75),sin(1.75));c.lift=5.*sin(c.now/47.)+3.*sin(c.now/19.+1.)+Lift;c.top=246.+max(Lift,0.);c.px=max(length(ddx(dU)),1e-5);
int fr=View.StateFrameIndex&63;float2 sp=floor(Parameters.SvPosition.xy);float3 hq=frac(float3(sp.xyx)*.1031);hq+=dot(hq,hq.yzx+33.33);float r0=frac(frac((hq.x+hq.y)*hq.z)+fr*.61803),r1=frac(frac((hq.x+hq.z)*hq.y)+fr*.75488);
// light: the sun after the air has reddened it, and the sky in six directions
float up=smoothstep(-.03,.05,lU.z);float3 E=Sun*up;float el=dot(E,float3(.3,.59,.11));
float3 zen=SKY(float3(0,0,1)),ring=(SKY(float3(1,0,.36))+SKY(float3(-1,0,.36))+SKY(float3(0,1,.36))+SKY(float3(0,-1,.36)))*.25;
float day=smoothstep(.05,.2,lU.z);float3 hi=(zen*.45+ring*.55)*Amb*lerp(1.,.78,day);hi=lerp(hi,dot(hi,float3(.3,.59,.11))*float3(.78,1.,1.27),.6*(1.-day));float3 lo=hi*lerp(float3(.10,.13,.17),float3(.24,.28,.36),day),hz=SKY(float3(dU.xy,.012));
float3 low=SKY(float3(lU.xy,.06));hi+=low*.05;
float3 scat=lerp(E,el*float3(.86,.90,1.16),.8),city=Night*Glow*float3(1.,.50,.16)*City;
float cs=dot(rd,sd),T=1.,t=t0+.3+r0*2.5,lit=-1e9;float3 acc=0,S=0;
if(o.y>c.top){if(rd.y<0.)t=max(t,(o.y-c.top)/-rd.y);else t=1e9;}
float3 along=lerp(float3(.30,.36,.45),lerp(float3(1.05,1.08,1.12),float3(1.22,1.12,1.04),smoothstep(.3,1.,dot(normalize(rd.xz),normalize(sd.xz)))),exp(-abs(rd.y)*4.8));along=lerp(along,1.,.5*day);
[loop]for(int i=0;i<Steps;i++){
 if(t>end||T<.006)break;float3 p=o+rd*t;p.y+=t*t*6.7e-8;if(p.y>c.top&&rd.y>0.)break;
 if(p.y<128.+max(Lift,0.)){acc+=T*lo*.5;T=0.;break;}
 float d=c.den(p,2,t)*Amount;
 if(d<=.0005){t+=max(c.gap/(abs(rd.y)+.55),(1.6+t*.0045)*Step)*(.75+.4*frac(r1+i*.618));continue;}
 float H=c.H0,B=c.B,A=c.A,thin=c.thin;
 float ds=(1.5+min(t,6000.)*.0055)*(.7+.6*r1)*Step;if(t+ds<end)ds=max(ds,min(.16/(.05*max(d,.02)),10.+t*.012)*(.7+.6*r1));ds=min(ds,end-t+.01);
 if(t-lit>ds*1.6){lit=t;float2 h=normalize(sd.xz);
  float tau=c.den(p+sd*(6.+6.*r1),1,t+600.)*20.;float a1=c.layer(p.xz+h*28.,t+800.).a,lw=2.*A-a1;tau+=saturate((a1-p.y-sd.y*40.)/30.)*50.;
  [unroll]for(int k=0;k<2;k++){float s1=k==0?120.:380.;float3 q=p+sd*s1;tau+=saturate((c.layer(q.xz,t+2000.).a-q.y)/36.)*(k==0?90.:127.);}
  float3 sun=0;float a=1.,b=1.,g=.62;[unroll]for(int j=0;j<4;j++){sun+=lerp(E,scat,j/3.)*(a*exp(-tau*.05*b)*lerp(c.hg(cs,g),c.hg(cs,-.25*g),.35));a*=.5;b*=.26;g*=.55;}
  float open=exp(-max(H-p.y,0.)/34.),form=clamp(1.+(H-B)*.05+(lw-a1)/52.*lerp(2.4,3.2,day),.22,2.1);
  S=SunK*lerp(.10,.15,day)*sun+lerp(lo,hi,open)*form*along+city*(exp(-dot(p.xz,p.xz)/1.6e5)*.45+thin*.9)*exp(-max(p.y-128.,0.)/36.);
  S=lerp(S,hz,(1.-exp(-pow(t/30000.,1.25)))*.92);}
 float Ti=exp(-d*.05*ds);acc+=T*(1.-Ti)*S;T*=Ti;t+=ds;}
T=max(T-.006,0.)/.994;
if(sky&&dU.z>.007&&Ice>0.){ // high ice cloud: a few combed streaks
 float e=dU.z*57.3;float2 q=rd.xz/(rd.y+.10);q=float2(.80*q.x-.60*q.y,.60*q.x+.80*q.y);
 float n=c.no(float3(q.x*.05+.13,.31,q.y*.21),0.).b*.62+c.no(float3(q.x*.17,.72,q.y*.62),0.).a*.28+c.no(float3(q.x*.5,.12,q.y*1.6),0.).b*.10;
 float wide=smoothstep(-.9,1.,dot(normalize(rd.xz),normalize(sd.xz))),m=smoothstep(.55,.80,n)*smoothstep(.4,7.,e)*(1.-.65*smoothstep(28.,60.,e))*Ice*Amount;
 float3 ice=SKY(float3(dU.xy,.10))*lerp(.7,1.05,wide)+E*.018*wide;acc+=T*m*ice;T*=1.-m;}
if(sky&&dU.z>.004&&Bank>0.){ // a distant bank of cloud over the Olympics, rising to the north-west
 float e=dU.z*57.3,y=degrees(atan2(dU.y,dU.x));y+=y<0.?360.:0.;float z=smoothstep(84.,134.,y)*(1.-smoothstep(200.,262.,y));
 float n=c.no(float3(y*.012,.41,e*.035),1.).b*.6+c.no(float3(y*.02,.23,e*.09),1.).a*.4,streak=c.no(float3(y*.009,.77,e*.13),1.).b;
 float topE=.7+5.6*z+(n-.5)*3.4,m=smoothstep(0.,.08,z)*smoothstep(0.,1.5,topE-e)*smoothstep(.3,.9,e+(streak-.5)*.9)*(.9+.5*(streak-.5))*Bank*Amount;
 float3 k=SKY(float3(dU.xy,.03)),b=lerp(k,dot(k,float3(.3,.59,.11))*float3(.72,.96,1.32),.65)*lerp(.46,.68,saturate(e/max(topE,.1)));m=saturate(m);acc+=T*m*b;T*=1.-m;}
return float4(acc,1.-T);
