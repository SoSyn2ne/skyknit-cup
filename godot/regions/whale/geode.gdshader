shader_type spatial;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;
varying vec3 stone;
varying float vertical;

void vertex(){
	stone=VERTEX;
	vertical=NORMAL.y;
}

float fissure(vec2 t) {
	float coarse=texture(field,t).r;
	float fine=texture(field,t*2.73+.154).r;
	float dust=texture(field,t*7.7).r;
	vec2 fracture=floor((t+vec2(fine*.016,dust*.009))*15.)/15.;
	float block=texture(field,fracture).r;
	float crease=abs(coarse+.169*fine-.565);
	return .31*block+.24*coarse+.16*fine+.21*dust+.105*smoothstep(.018,.052,crease);
}
void fragment(){
	vec3 pigment=COLOR.rgb;
	float grass=smoothstep(.09,.22,pigment.g-pigment.r)*smoothstep(.12,.19,pigment.g-pigment.b);
	float turf=grass*smoothstep(.11,.83,vertical);
	float rock=1.-turf;
	vec2 t=vec2(stone.x+.753*stone.z,stone.y-.11*stone.x+.17*stone.z)*vec2(.0078,.0035);
	t+=.014*vec2(sin(stone.y*.178),sin(stone.x*.23));
	float face=fissure(t);
	float detail=fissure(stone.xz*.018);
	float chisel=clamp((face-.5)*3.01+.491,0.,1.);
	float ledges=smoothstep(.21,.52,chisel)-smoothstep(.528,.766,chisel);
	float grit=texture(field,t*18.84).r;
	float foil=texture(field,stone.xz*.067).r;
	vec3 sand=mix(vec3(.32,.44,.61),vec3(1.55,1.14,.815),chisel);
	vec3 cliff=pigment*sand*(.42+.53*grit+.275*ledges);
	cliff*=.81+smoothstep(.1,.45,face)*.3;
	cliff+=smoothstep(.585,.69,face)*vec3(.123,.069,.032);
	vec3 meadow=pigment*mix(vec3(.21,.469,.372),vec3(1.03,1.,.46),smoothstep(.27,.68,detail+.19*foil-.09));
	meadow+=vec3(.211,.187,.07)*smoothstep(.731,.82,foil);
	ALBEDO=mix(cliff,meadow,turf);
	ROUGHNESS=.77+.15*grit;
	vec3 slope=normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));
	if(dot(slope,NORMAL)<0.)slope*= -1.;
	NORMAL=normalize(mix(NORMAL,slope,rock*.45));
}
