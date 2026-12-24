shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D spray:filter_linear_mipmap,repeat_enable;
uniform sampler2D bed:filter_linear,repeat_disable;
uniform vec2 corner;
uniform vec2 extent;
uniform vec3 toward_sun;
varying vec3 p;
void vertex(){p = VERTEX;}
void fragment(){
	vec2 uv=p.xz;
	float t=TIME*.094;
	float depth=-texture(bed,(uv-corner)/extent).r;
	if(p.y>8.)depth=min(2.1,6.-abs(abs(uv.x)-41.));
	vec2 q=uv*vec2(.0071,.018)+vec2(0.,t);
	float r = texture(spray,q).r;
	float s = texture(spray,uv*.0077-t*.49).r;
	float chop = texture(spray,uv*.045+vec2(.11,t)).r;
	float e = texture(spray,q*.63-vec2(.001,.7*t)).r;
	float leading=smoothstep(.59,.78,.56*r+.31*chop+.13*s);
	float shore = (1.-smoothstep(.21,3.,depth+2.1*(chop-.5)))*smoothstep(.23,.58,s+chop*.28);
	float lacing = 1.-smoothstep(.006,.12,abs(.6*r+.4*e-.494));
	vec3 n=normalize(vec3(s-.476,2.06,.84*r+.16*chop-.5));
	vec3 eye=normalize(CAMERA_POSITION_WORLD-p);
	float radiance = pow(max(dot(reflect(-eye,n),toward_sun),0.),100.);
	float distance_blend = smoothstep(21.,374.,length(VERTEX));
	vec3 blue= mix(vec3(.002,.143,.245),vec3(.006,.382,.398),smoothstep(.34,.72,.58*s+.42*e));
	float shallow=1.-smoothstep(0.,8.,depth);
	float foam = clamp(shore+.41*leading+(.056+.21*shallow)*lacing,0.,1.);
	ALBEDO=mix(blue+vec3(.016,.077,.012)*shallow,vec3(.92,1.17,1.04),foam);
	EMISSION=vec3(.033,.288,.355)*(.21+shallow*.31+distance_blend*.36)+vec3(.25,.46,.51)*foam+vec3(1.6,1.57,1.26)*radiance;
	NORMAL=mat3(VIEW_MATRIX)*n;
	SPECULAR = .4;
	ROUGHNESS = .31;
}
