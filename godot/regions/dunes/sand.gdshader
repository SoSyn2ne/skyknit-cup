shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D field:filter_linear_mipmap,repeat_enable;
uniform vec3 toward_sun;
varying vec3 p;
varying vec3 face;
void vertex(){
	p=VERTEX;
	face=NORMAL;
}
void fragment(){
	vec2 xz=p.xz;
	float d=length(VERTEX);
	float haze = smoothstep(70.,650.,d);
	float soft = texture(field,xz*.00187).r;
	float medium = texture(field,xz*.0141).r;
	float specks = texture(field,xz*.314).r;
	float offset=sin(dot(xz,vec2(.19,.073)))*.28+sin(p.z*.439)*.07+.7*medium;
	float wave=dot(xz,vec2(.071,.246)) + offset;
	float ripple=pow(max(0.,sin(6.2832*wave)),3.)*(1.-smoothstep(27.,141.,d));
	float toward=max(.0,dot(face,toward_sun));
	float lee=1.-smoothstep(-.071,.238,dot(toward_sun,face));
	vec3 base=COLOR.rgb;
	float dust=smoothstep(.52,.72,medium)*.5+smoothstep(.02,.73,soft)*.4;
	base*=vec3(.88+.24*dust,.67+.35*soft,.59+.21*medium);
	vec3 sand=mix(base,base*vec3(.462,.263,1.42)+vec3(.052,.018,.064),lee*.83);
	ALBEDO=sand*(.88+.22*specks+.11*ripple);
	float glitter = smoothstep(.79,.926,specks)*(1.-haze)*smoothstep(.30,.79,soft+.23);
	float sparkling = pow(max(.0,sin(p.x*.371+p.z*.84+TIME*2.91)),5.);
	EMISSION=base*vec3(.27,.123,.06)*(.66+toward*1.6)+
		vec3(.153,.034,.106)*(.48+.7*lee)+vec3(.07,.019,.057)*haze+
		vec3(3.7,2.42,.59)*glitter*(.28+sparkling);
	ROUGHNESS=.92;
	SPECULAR=.22;
}
