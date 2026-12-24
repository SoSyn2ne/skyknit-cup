shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D field: filter_linear_mipmap, repeat_enable;
uniform vec3 toward_sun;
varying vec3 world;
varying vec3 face;
void vertex(){
	world=VERTEX;
	face=NORMAL;
}
void fragment(){
	vec2 xz=world.xz;
	float far=length(VERTEX);
	vec2 uv=xz*.00481;
	float n=texture(field,uv).r;
	float blade=texture(field,xz*.135).r;
	float seed=texture(field,xz*.037).r;
	float cloud=smoothstep(.28,.7,texture(field,xz*.00062).r);
	vec3 grass=COLOR.rgb;
	float limestone=smoothstep(.43,.73,grass.b);
	float wheat=smoothstep(.92,1.43,grass.r/max(.008,grass.g));
	float strand=.5+.5*cos(dot(xz,vec2(1.34,-.68))+.85*n+.45*seed);
	float close=1.-smoothstep(66.,235.,far);
	float dapple=.73+.28*n+.29*seed+.31*(blade-.5);
	float layer=sin(world.y*1.75+n*1.41+seed*.68);
	float bed=.81+.12*n+.12*seed+.11*layer;
	dapple+=wheat*close*strand*.146;
	float shade=clamp(dot(face,toward_sun),0.,1.);
	grass=mix(grass,grass*vec3(.52,.79,1.05)+vec3(.014,.027,.048),.52*(1.-cloud));
	float rock=1.-smoothstep(.49,.81,face.y);
	float bedding=texture(field, vec2(.013*(xz.x+xz.y),.135*world.y+.061*seed)).r;
	float erosion=texture(field,vec2(dot(xz,vec2(.127,.094)),world.y*.048)).r;
	grass*=mix(dapple*(.95+.22*(blade-.5)),bed,limestone)*mix(vec3(.83,.82,.80),vec3(.75,.63,.46),wheat);
	grass=mix(grass,mix(vec3(.216,.219,.251),vec3(.842,.747,.61),clamp(.19+erosion*.42+bedding*.45+.11*layer,0.,1.)),rock*.87);
	float joint=smoothstep(.12,.27,abs(sin(.012*xz.x+.108*xz.y+.64*seed+world.y*.613)));
	grass*=mix(1.,.78+.19*joint+.21*(erosion-.5),rock);
	ALBEDO=grass;
	ROUGHNESS=.91;
	SPECULAR=.14;
	EMISSION=grass*(.076+smoothstep(240.,1030.,far)*.082);
}
