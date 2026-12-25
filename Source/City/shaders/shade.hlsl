//@emis
float3 d=normalize(WP-CP);float a=0;
if(Wet>.01){
 float2 q=float2(atan2(d.y,d.x)*57.3,asin(d.z)*57.3);
 for(int i=0;i<3;i++){float k=1.6-.45*i;float2 g=float2(q.x*(7.+6.*i)+q.y*.25,q.y*(.42+.22*i)+Time*(5.5-1.1*i)+0);float col=h.r(float2(floor(g.x),i*7.));g.y+=col*17.;float r=h.r(floor(g)+i*31.);float2 f=frac(g);a+=step(.72,r)*smoothstep(.5,.15,abs(f.x-.5))*smoothstep(0.,.25,f.y)*smoothstep(1.,.45,f.y)*k*.055;}
 float3 w=WP/1.9;float2 p=float2(w.x+w.y,w.z);           // small drops on the glass, a few of them running down
 float2 c=floor(p);float r=h.r(c+5.);float2 o=float2(h.r(c+17.),h.r(c+41.))*.5+.25;float2 f=frac(p)-o;float s=lerp(.06,.22,frac(r*77.));float dd=length(f*float2(1.,.8))/s;
 a+=step(.80,r)*(1-smoothstep(.75,1.,dd))*(-.10-.32*f.y/s);
 float l=floor(p.x/9.);float t=frac(h.r(float2(l,3.))+Time*.035*(.5+h.r(float2(l,9.))));float y=frac(WP.z/260.);float x=(frac(p.x/9.)-.5)*9.+sin(WP.z*.11+l)*.5;float on=step(.72,h.r(float2(l,floor(Time*.035)+1.)));
 a+=on*exp(-x*x*9.)*(smoothstep(0.,.02,y-(1-t))*smoothstep(.35,0.,y-(1-t))*.10-exp(-pow((y-(1-t))*110.,2.))*.25);
}
return max(0.,Through*(1.+a*Wet));
