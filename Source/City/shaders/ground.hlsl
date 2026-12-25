//@base
float dist=length(CP-WP)/100.;float2 q=P.xy;float2 uv=q/4096.+.5,uf=q/18000.+.5;float lod=log2(max(dist*.0009,1));float nr=max(abs(q.x),abs(q.y));bool in4=nr<2040.;
float4 M=in4?Texture2DSampleLevel(Near,NearSampler,uv,lod):Texture2DSampleLevel(Far,FarSampler,uf,max(0,lod-2.));if(nr>8990.)M=float4(0,0,.55,0);
M.a=max(0,M.a-.008);float a=h.n(q/90.),b=h.n(q/23.+7),d=h.n(q/6.+3);float z=P.z+259.76;
float car=0,side=0,cid=0;if(in4&&dist<3800.&&M.r>.05){float4 T=Texture2DSampleLevel(Traf,TrafSampler,uv,min(lod,1.));if(T.a>.15){
 float ph=atan2(T.g-.5,T.r-.5)/6.2831853;float s=T.b*2-1;side=s;float dir=s>0?1:-1;float sp=9.*(.8+.4*h.n(q/300.+5.));float x=(ph*64.+dir*Time*sp)/16.;cid=floor(x);x=(frac(x)-.5)*16.;
 float gate=h.n(q/70.+floor(Time*.05))*.6+T.a*.55;float wd=lerp(lerp(2.1,1.2,Night),3.4,saturate(dist/2500.));car=exp(-pow(x*x/(wd*wd),lerp(3.,1.,Night)))*exp(-pow((abs(s)-.45)/.22,2.))*step(.62,gate);}}
//@color
float3 road=float3(.040,.041,.043)*(.85+.3*b);float3 lot=lerp(float3(.050,.050,.047),float3(.092,.089,.080),b*.7+d*.3);float3 green=lerp(float3(.020,.032,.014),float3(.060,.064,.032),a*.6+b*.4);
float town=saturate(1.15-length(q+float2(150,0))/1900.);float3 g=lerp(lerp(green,lot,.22),lot,saturate(town*1.3));g=lerp(g,green,saturate(M.b*1.5));g=lerp(g,lot*1.1,smoothstep(.04,.25,M.a));if(z<9.&&M.b<.2)g=lerp(g,lot*.95,.75);
g=lerp(g,road,saturate(M.r*1.3));
if(in4&&dist<900.){float4 T=Texture2DSampleLevel(Traf,TrafSampler,uv,0);float s=abs(T.b*2-1);g=lerp(g,float3(.30,.27,.15),T.a*step(.4,T.a)*smoothstep(.10,.02,s)*.35);}
{float k=h.r(float2(cid,floor(side)+7.));g=lerp(g,k<.35?float3(.50,.50,.49):k<.6?float3(.03,.03,.033):k<.8?float3(.22,.23,.24):k<.9?float3(.25,.03,.025):float3(.04,.09,.20),car*(1-smoothstep(900.,2200.,dist)));}
g*=lerp(1.,.62,Wet);
return g;
//@rough
return lerp(lerp(.93,.62,M.r*Night),lerp(.55,.24+.22*b,saturate(M.r*1.2)),Wet);
//@spec
return lerp(.06,.10+.30*saturate(M.r*1.2),Wet);
//@emis
if(Night<.002)return 0;
float sg=M.g*M.g*1.6;float3 gold=lerp(float3(1.,.290,.025),float3(1.,.396,.09),h.n(q/160.));float3 e=gold*sg*(.05+.42*M.r)*7.3*Street;
float2 k=q/38.;float2 f=(frac(k)-.5)*38.;float on=h.r(floor(k));e+=M.a*float3(1.,.422,.13)*(.10+step(.35,on)*(2.2*exp(-dot(f,f)/7.)+.40*exp(-dot(f,f)/110.)))*Street*3.;
e+=(side>0?float3(1.,.78,.50):float3(1.,.045,.02))*car*(side>0?9.:8.)*Street;
if(!in4&&dist<9000.){float s=h.r(floor(q/9.));e+=M.r*(s>.88?float3(1.,.598,.38):s>.76?float3(1.,.06,.03):0)*3.*step(.4,M.g)*Street;}
e+=float3(.020,.014,.011)*.4*Amb;
return e*Night*Glow;
