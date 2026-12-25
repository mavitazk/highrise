//@base
float H=P.z+223.3;
//@color
return H>150.&&H<153.5?float3(.08,.09,.10):float3(.62,.61,.58);
//@rough
return .6;
//@emis
if(Night<.002)return 0;float s=smoothstep(143.,150.,H)*(1-smoothstep(163.,170.,H));float bands=.45+.55*step(.5,frac((H-150.)/3.4));
float3 e=float3(1.,.352,.07)*(.60*exp(-H/70.)+.26+s*bands*2.6+.5*smoothstep(168.,176.,H));e+=float3(1.,.05,.02)*6.*step(182.,H);return e*Night*Glow;
