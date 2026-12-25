//@base
float2 g=P.xy;float d=length(CP-WP)/100.;
//@color
float gr=saturate(1-abs(normalize(CP-WP).z));float s=h.n(g/float2(900.,260.))*.6+h.n(g/float2(310.,95.)+9)*.4;float3 c=lerp(float3(.010,.030,.045),float3(.035,.070,.095),pow(gr,5));return c*(.80+.40*s);
//@rough
return lerp(.16,.34,saturate(d/6000.));
//@spec
return .34;
//@emis
if(Night<.002)return 0;
float2 C=(CP-OP).xy/100.;float hc=max((CP-OP).z/100.+259.76,30.);float2 v=g-C;float dd=max(length(v),1.);v/=dd;float3 e=0;static const float Hl[6]={3,7,14,26,44,70};static const float Wt[6]={.30,.26,.20,.13,.08,.05};
for(int i=0;i<6;i++){float2 q=g+v*Hl[i]*dd/hc;float2 uv=q/18000.+.5;if(max(abs(q.x),abs(q.y))<8990.){float4 M=Texture2DSampleLevel(Far,FarSampler,uv,1.2);e+=Wt[i]*(float3(1.,.317,.05)*M.g*M.g*1.3+float3(1.,.422,.13)*max(0,M.a-.008)*2.4);}}
float2 t=float2(dot(g,float2(-v.y,v.x)),dot(g,v));float rip=h.n(float2(t.x/5.,t.y/28.)+Time*.15)*.6+h.n(float2(t.x/2.2,t.y/9.)-Time*.2)*.4;rip=lerp(rip*rip*2.6,.8,saturate(d/7000.));
return Night*Glow*e*rip*3.2*Street;
//@normal
float2 g=P.xy;float w=length(fwidth(g));float2 o=0;float a=.055;float l=2.6;
for(int i=0;i<4;i++){float k=a*saturate(1.3-w/l*1.6);float2 q=g/l+float2(i*17.3,Time*.35/sqrt(l));o+=k*float2(h.n(q)-h.n(q+float2(.5,0)),h.n(q)-h.n(q+float2(0,.5)));l*=3.1;a*=.8;}
return normalize(float3(o*2,1));
