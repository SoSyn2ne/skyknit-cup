shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D field : filter_linear_mipmap, repeat_enable;
uniform float seconds;
varying vec3 p;

void vertex(){
	p=VERTEX;
	vec2 axis=normalize(p.xy);
	float r=length(p.xy);
	VERTEX.z+=sin(.045*r+dot(axis,vec2(2.3,3.1))+seconds*.65)*6.1;
}

void fragment(){
	float radius=length(p.xy);
	vec2 angle=normalize(p.xy);
	float rotation=.017*radius+seconds*.109+.0098*p.z;
	mat2 turn=mat2(vec2(cos(rotation),sin(rotation)),vec2(-sin(rotation),cos(rotation)));
	vec2 spiral=turn*angle;
	vec2 flow=spiral*vec2(.335,.389)+.0016*p.z+vec2(seconds*.01,0.);
	float turbulence=texture(field,flow).r*.561+texture(field,flow*2.47).r*.254;
	turbulence+=texture(field,flow*5.97).r*.118+texture(field,flow*10.4).r*.067;
	float curl=.733*cos((spiral.x+spiral.y)*11.+turbulence*8.)+.267*sin(spiral.x*34.-spiral.y*8.);
	float drizzle=texture(field,flow*7.8+turbulence*.24).r;
	float wave=clamp(.089+.74*turbulence+.217*curl+.18*drizzle,.01,1.);
	float eye=1.-smoothstep(69.,139.,radius-18.*turbulence);
	vec3 navy=mix(vec3(.002,.008,.028),vec3(.078,.225,.374),wave*wave);
	navy+=vec3(.068,.164,.178)*smoothstep(.752,1.,wave);
	float ring=smoothstep(134.,208.,radius);
	navy+=ring*vec3(.101,.234,.367)*smoothstep(.53,.78,drizzle*.6+turbulence*.5);
	vec3 gold=mix(vec3(.179,.048,.021),vec3(1.92,.57,.067),smoothstep(.24,.96,wave));
	gold+=vec3(1.37,.875,.27)*pow(eye,6.);
	ALBEDO=mix(navy,gold,eye*eye)*(.748+.49*drizzle);
}
