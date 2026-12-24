shader_type sky;

uniform vec3 toward_sun;
uniform sampler2D field:filter_linear_mipmap,repeat_enable;

// Stable projected star clusters. Only the brighter stars scintillate.
float h3(vec3 p){
	p=fract(p*vec3(.1031,.11369,.13787));
	p+=dot(p,p.yzx+19.19);
	return fract((p.x+p.y)*p.z);
}
float sky_dust(vec3 ray,float count,float rarity,float thick){
	vec3 cell = floor(ray*count);
	vec3 f = fract(ray*count)-.5;
	float s = h3(cell+71.7);
	f += vec3(h3(cell),h3(cell+26.3),h3(cell+148.1))*.46-.23;
	float mask=smoothstep(rarity,1.,s);
	float v = max(0.,1.-length(f)/thick);
	return mask*v*v*(.77+.23*sin(TIME*(1.1+s)+dot(cell,vec3(1.73,.312,1.317))));
}

float streak(vec2 ray,vec2 at,float scale,float t){
	float stride=fract(t);
	vec2 delta=(ray-at)/scale+vec2(.32,.189)*stride;
	float front=dot(delta,vec2(.86,.5103));
	float width=dot(delta,vec2(-.5103,.86));
	return smoothstep(-.004,.002,front)*(1.-smoothstep(.005,.118,front))
		*(1.-smoothstep(.0004,.0028,abs(width)))*smoothstep(.05,.2,stride)*(1.-smoothstep(.35,.75,stride));
}

void sky(){
	vec3 d=EYEDIR;
	float h=max(.0,d.y);
	float sun=max(.0,dot(d,toward_sun));
	float q=clamp((d.y+.1)/.56,0.,1.);
	vec3 band=mix(vec3(1.47,.381,.181),vec3(.27,.096,.261),smoothstep(.14,.44,q));
	vec3 sky=mix(band,vec3(.0074,.034,.148),smoothstep(.21,.73,q));
	sky=mix(sky,vec3(.008,.008,.054),smoothstep(.5,1.,q));
	sky+=vec3(1.95,.89,.28)*(pow(sun,9.)*.37+pow(sun,42.)*.94+pow(sun,771.));
	sky+=vec3(6.82,5.24,2.39)*smoothstep(.99969,.99979,sun);

	// A great circle passes above the south rim. Spread stays constant as the
	// camera turns or tilts up into the zenith, even in the library oculus.
	float height = dot(d,normalize(vec3(-.174,.842,.309)));
	vec2 uv = vec2(d.x-d.z*.52,d.y*.95+d.z*1.11);
	float curl = textureLod(field,uv*.47,.5).r-.5;
	float clump = textureLod(field,uv*1.49,1.).r-.5;
	float nebula = textureLod(field,uv*3.43,.2).r;
	float core = abs(height+curl*.18+clump*.056);
	float stream = exp2(-core*13.)*smoothstep(.04,.32,h);
	float grains = sky_dust(d,251.,.24,.32);
	float gold = sky_dust(d,142.,.68,.29);
	float white = sky_dust(d,71.,.821,.189);
	sky += mix(vec3(.48,.039,.348),vec3(.089,.165,.476),smoothstep(-.16,.19,curl))
		*stream*(.5+smoothstep(.25,.96,.37+clump+nebula*.61)*1.86);
	sky += (vec3(6.8,2.1,1.16)*grains+vec3(.885,.294,.216)*pow(nebula,2.2))*stream*stream;
	sky += (vec3(.87,1.86,4.37)*gold + vec3(4.76,3.19,1.93)*white + grains*.63)*smoothstep(.071,.262,h);
	vec3 lune=normalize(vec3(.568,.339,-.802));
	float crescent = smoothstep(.99911,.99924,dot(d,lune));
	crescent*=1.-smoothstep(.99903,.99919,dot(d,normalize(lune+vec3(-.016,.011,-.004))));
	sky+=vec3(2.88,3.39,4.36)*crescent+vec3(.031,.084,.145)*pow(max(dot(d,lune),0.),112.);
	sky+=vec3(1.6,1.71,2.96)*(.43+smoothstep(.22,.78,h))*
		(streak(d.xy,vec2(.46,.269),.88,.73+TIME*.081)+streak(d.xy,vec2(-.152,.366),1.06,.318+TIME*.062));
	COLOR=mix(sky,vec3(.816,.235,.091),smoothstep(.015,.17,-d.y));
}
