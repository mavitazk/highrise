float3 P=(WP-OP)/100.;
struct H{float i(int a,int b,int c){uint n=(uint)a*1597334677u^(uint)b*3812015801u^(uint)c*2798796415u;n=(n^(n>>15))*2246822519u;n=(n^(n>>13))*3266489917u;n^=n>>16;return (n&0xffffffu)/16777216.;}float r(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(r(i),r(i+float2(1,0)),f.x),lerp(r(i+float2(0,1)),r(i+float2(1,1)),f.x),f.y);}
float F(float x,float a){return floor(x)*a+clamp(frac(x)-(1-a)*.5,0,a);}
float cov(float x,float a,float w){w=max(w,.002);return (F(x+w*.5,a)-F(x-w*.5,a))/w;}
};H h;
