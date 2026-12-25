//@base
float El=UV.x*5000.;float2 g=P.xy;float a=h.n(g/420.),b=h.n(g/1300.+5);float dist=length(CP-WP)/100.;float c_=h.n(g/170.+3)*.6+h.n(g/70.)*.4;
//@color
float3 low=lerp(float3(.022,.036,.022),float3(.06,.066,.042),a*a);float snow=smoothstep(1000.,1750.,El+650*(a-.5)+450*(b-.5)+500*(c_-.5))*smoothstep(.38,.82,N.z+.20*a+.35*(c_-.5));
return lerp(low,float3(.62,.66,.72),snow);
//@rough
return .95;
//@spec
return .15;
//@emis
float snow=smoothstep(1000.,1750.,El+650*(a-.5)+450*(b-.5)+500*(c_-.5))*smoothstep(.38,.82,N.z+.20*a+.35*(c_-.5));float3 day=snow*Sun*float3(.90,.95,1.)*.17*smoothstep(35000.,80000.,dist)*(.55+.45*saturate(N.z*1.4-.2))*Peak;
if(Night<.002||El>260.)return day;float2 k=g/110.;float on=h.r(floor(k));float2 f=(frac(k)-.5)*110.;float den=smoothstep(.45,.75,h.n(g/1500.+2))*.35+.05;float s=22.+dist*.0011;
return day+Night*Glow*lerp(float3(1.,.317,.05),float3(1.,.510,.22),frac(on*37.))*step(on,den)*exp(-dot(f,f)/(s*s))*1.1*Street+Night*float3(.0008,.0008,.0009)*Amb;
