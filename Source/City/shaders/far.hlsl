//@base
float El=UV.x*5000.;float2 g=P.xy;float a=h.n(g/420.),b=h.n(g/1300.+5);float dist=length(CP-WP)/100.;
//@color
float3 low=lerp(float3(.022,.036,.022),float3(.06,.066,.042),a*a);float snow=smoothstep(900.,1500.,El+500*(a-.5)+350*(b-.5))*smoothstep(.30,.72,N.z+.25*a);
return lerp(low,float3(.62,.66,.72),snow);
//@rough
return .95;
//@spec
return .15;
//@emis
float snow=smoothstep(900.,1500.,El+500*(a-.5)+350*(b-.5))*smoothstep(.30,.72,N.z+.25*a);float3 day=snow*Sun*float3(.95,.97,1.)*.30*smoothstep(35000.,80000.,dist)*(.55+.45*saturate(N.z*1.4-.2))*Peak;
if(Night<.002||El>260.)return day;float2 k=g/110.;float on=h.r(floor(k));float2 f=(frac(k)-.5)*110.;float den=smoothstep(.45,.75,h.n(g/1500.+2))*.35+.05;float s=22.+dist*.0011;
return day+Night*Glow*lerp(float3(1.,.317,.05),float3(1.,.510,.22),frac(on*37.))*step(on,den)*exp(-dot(f,f)/(s*s))*1.1*Street+Night*float3(.0008,.0008,.0009)*Amb;
