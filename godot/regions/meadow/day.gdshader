shader_type sky;
uniform vec3 toward_sun;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;

// Self-shaded upper sheets and a lower bank of wind-lifted cumulus.
float sheet(vec2 p) {
	float n=textureLod(field,p,0.).r;
	n+=textureLod(field,mat2(vec2(1.7,1.19),vec2(-1.19,1.7))*p,0.).r*.51;
	n+=textureLod(field,4.07*p,0.).r*.225;
	n+=textureLod(field,9.4*p,0.).r*.117;
	n+=textureLod(field,19.1*p,0.).r*.046;
	return n-.45;
}
void sky(){
	vec3 d=EYEDIR;
	float y=max(.001,d.y);
	float sun=max(0.,dot(d,toward_sun));
	vec3 blue=mix(vec3(.78,1.57,2.2),vec3(.062,.427,1.4),smoothstep(.0,.32,y));
	blue=mix(blue,vec3(.023,.079,.55),sqrt(y));
	blue+=vec3(.81,.6,.37)*pow(sun,10.);
	vec2 uv=.091*d.xz/(.13+y)+vec2(.37,.23);
	float f=sheet(uv);
	float m=smoothstep(.651,.78,f);
	float shadow=sheet(uv+.006*toward_sun.xz+vec2(.0,.003));
	vec3 puff=mix(vec3(.473,.801,1.27),vec3(2.24,2.18,2.19),clamp(.58+4.5*(f-shadow)-.39*f,0.,1.));
	puff+=vec3(.36,.33,.27)*(1.-smoothstep(.55,.75,f));
	puff+=vec3(.98,.88,.68)*pow(sun,7.);
	vec3 air=mix(blue,puff,m);
	air=mix(vec3(.94,1.46,1.72),air,smoothstep(-.05,.144,d.y));
	air+=vec3(6.5,4.25,1.91)*pow(sun,234.)+vec3(21.,16.,12.)*smoothstep(.99965,.99982,sun);
	COLOR=air;
}
