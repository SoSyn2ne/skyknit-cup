shader_type spatial;
render_mode unshaded;

uniform sampler2D field : filter_linear_mipmap, repeat_enable;
uniform vec3 toward_sun;
uniform float tempest;
uniform float seconds;
uniform bool squall;
varying vec3 p;
varying vec3 d;

void vertex(){
	p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	d=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	VERTEX+=NORMAL*.97*sin(.163*p.y+.057*p.x+.17*seconds)*cos(.14*p.z+.082*p.y);
}
void fragment() {
	vec2 t=vec2(p.x*.91+p.z*.47,p.y+p.z*.34)*.0066-vec2(seconds*.0023,0.);
	float wash=texture(field,t).r*.49+texture(field,t*2.22).r*.274;
	wash+=texture(field,t*5.11).r*.148+texture(field,t*11.3).r*.088;
	float scatter=dot(d,toward_sun)*.5+.5;
	float glow=pow(1.-clamp(dot(VIEW,NORMAL),0.,1.),2.);
	float face=smoothstep(.05,.96,scatter+wash*.65-.32);
	float forward=max(0.,dot(-VIEW,mat3(VIEW_MATRIX)*toward_sun));
	vec3 ink=COLOR.rgb;
	float diffuse=.34+.83*wash+face*.55+.2*glow;
	if(squall){
		ink*=diffuse*(.95-.32*tempest);
		ink+=vec3(.018,.242,.381)*glow*(.33+.67*face);
		ink+=vec3(.064,.14,.23)*pow(wash,2.8);
	} else {
		vec3 sky=mix(vec3(.086,.226,.438),vec3(.436,.689,.815),wash);
		ink=mix(sky,ink,.71);
		ink*=diffuse;
		ink+=vec3(.271,.219,.177)*(face*face+.72*glow);
		ink+=vec3(1.21,.68,.273)*pow(forward,3.)*(.29+.585*glow+face*.681);
		ink=mix(ink,ink*vec3(.205,.402,.656),tempest);
	}
	ALBEDO=ink;
}
