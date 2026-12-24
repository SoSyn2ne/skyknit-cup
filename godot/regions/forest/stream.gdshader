shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D spore : filter_linear_mipmap, repeat_enable;
uniform sampler2D shoal : filter_linear, repeat_disable;
uniform vec2 offset;
uniform vec2 extent;
uniform vec3 toward_sun;
varying vec2 pos;
void vertex(){pos=VERTEX.xz;}
void fragment(){
	float t = TIME*.06;
	float depth = -texture(shoal,(pos-offset)/extent).r;
	float rough = texture(spore,pos*.018+vec2(.01,t)).r;
	float ripple = texture(spore,pos*vec2(.039,.1)+vec2(-t*.36,t*.7)).r;
	float wave = texture(spore,pos*vec2(.04,.069)+vec2(.4,t*1.29)).r;
	float glint = texture(spore,pos*.166+vec2(.06,t*2.)).r;
	vec3 eye = normalize(CAMERA_POSITION_WORLD-vec3(pos.x,0.,pos.y));
	vec3 n = normalize(vec3(ripple-.52,3.4,wave+glint*.5-.79));
	vec3 reflected = reflect(-eye,n);
	float sun = pow(max(dot(reflected,toward_sun),0.),45.);
	float silver = 1.-smoothstep(.025,.061,abs(ripple+wave+rough*.36-1.18));
	float foam = (1.-smoothstep(-.1,1.1,depth+glint*2.6-1.3))*(.10+.47*glint);
	float r = smoothstep(.0,5.,depth+rough*3.-2.);
	vec3 bank = mix(vec3(.022,.344,.234),vec3(.002,.058,.086),r);
	float eddy = smoothstep(.43,.66,.66*rough+.34*wave);
	vec3 aqua = bank+vec3(.003,.181,.175)*eddy;
	ALBEDO = mix(aqua,vec3(.71,.99,.92),foam);
	EMISSION = aqua*(.54+silver*.32)+vec3(.055,.18,.24)*pow(1.-max(0.,eye.y),3.)
		+vec3(1.,.84,.34)*sun*(.29+4.*smoothstep(.42,.71,ripple+glint*.26))+vec3(.18,.42,.46)*foam
		+vec3(.49,.9,1.)*smoothstep(.64,.77,.68*glint+.32*wave);
	NORMAL = mat3(VIEW_MATRIX)*n;
	SPECULAR = .47;
	ROUGHNESS = .19;
}
