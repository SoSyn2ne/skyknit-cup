shader_type sky;

uniform vec3 toward_sun;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;

// A lavender river of cloud runs along the lower quarter of the sky.
float cell(vec2 q) {
	vec3 t = fract(q.xyx * vec3(.1031,.1030,.0973));
	t += dot(t,t.yzx+33.33);
	return fract((t.x+t.y)*t.z);
}
void sky() {
	vec3 d=EYEDIR;
	float y=max(0.,d.y);
	float moon=length(d-toward_sun);
	vec3 night=mix(vec3(.215,.156,.385),vec3(.021,.053,.245),smoothstep(.052,.397,y));
	night=mix(night,vec3(.004,.009,.063),smoothstep(.37,.96,y));
	vec2 star=(d.xz/(.36+y))*128.;
	vec2 offset=fract(star)-.5;
	float seed=cell(floor(star));
	float point=smoothstep(.967,.999,seed)*exp(-132.*dot(offset,offset));
	night+=vec3(.71,.83,1.)*(point*.9)*smoothstep(.15,.38,y);
	float pearl=exp(-6.*max(0.,moon-.071));
	night+=vec3(.64,.43,.48)*(.196*pearl+.5*pearl*pearl*pearl);
	vec2 lun=vec2(dot(d,normalize(vec3(-toward_sun.z,0.,toward_sun.x))),d.y-toward_sun.y);
	float maria=textureLod(field,lun*4.4,.7).r*.72+textureLod(field,lun*14.,.8).r*.28;
	vec3 silver=mix(vec3(.96,.62,.44),vec3(3.1,2.69,1.69),smoothstep(.24,.65,maria));
	night=mix(night,silver,1.-smoothstep(.071,.073,moon));
	vec2 band=d.xz/(.16+y)*vec2(.123,.245)+vec2(TIME*.0012,.0);
	float brush=textureLod(field,band,1.).r;
	float wisps=textureLod(field,band*4.6,1.2).r;
	float edge=textureLod(field,band+vec2(.014,.025),1.).r;
	float amount=brush*.79+.21*wisps;
	float haze=smoothstep(.38,.65,amount)*(1.-smoothstep(.17,.43,y))*smoothstep(.036,.195,y);
	vec3 bank=mix(vec3(.048,.037,.167),vec3(.379,.232,.44),smoothstep(-.04,.141,edge-brush));
	night=mix(night,bank,haze*.46);
	COLOR=mix(night,vec3(.096,.072,.25),smoothstep(.0,.08,-d.y));
}
