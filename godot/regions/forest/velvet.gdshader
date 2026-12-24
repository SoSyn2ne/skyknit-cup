shader_type spatial;
render_mode world_vertex_coords, cull_disabled;
uniform sampler2D spore : filter_linear_mipmap, repeat_enable;
uniform bool heartwood=false;
varying vec3 p;
varying vec3 surface;
void vertex(){
	p=VERTEX;
	surface=NORMAL;
}
// Triplanar noise. In particular the lichen on the vertical side of a stone
// must have the same grain size as the moss growing across its upper face.
float colony(vec3 at, vec3 w){
	return dot(w,vec3(texture(spore,at.yz).r,texture(spore,at.zx+.37).r,texture(spore,at.xy-.43).r));
}
void fragment(){
	vec3 n=normalize(surface);
	vec3 w=n*n;
	w*=w;
	w/=dot(w,vec3(1.));
	float bed=colony(p*.034,w);
	float tuft=colony(p*.163+vec3(.33,.14,-.22),w);
	float speck=colony(p*.74,w);
	float velvet=smoothstep(.29,.7,.42*tuft+.35*bed+.23*speck);
	float green=smoothstep(.002,.038,COLOR.g-COLOR.b*1.13)*smoothstep(.0,.059,COLOR.g-COLOR.r*.74);
	vec3 color=COLOR.rgb;
	vec3 moss=mix(vec3(.012,.068,.032),vec3(.167,.315,.028),velvet);
	float dust=smoothstep(.56,.76,speck)*smoothstep(.39,.7,tuft);
	if(heartwood){
		float flank=smoothstep(28.,65.,abs(p.x));
		vec2 v=vec2(mix(p.y,p.x,flank)+p.z*.38,mix(p.x,p.y,flank)+.46*p.z);
		float fibre=texture(spore,v*vec2(.081,.017)+bed*.079).r;
		float groove=smoothstep(.18,.49,fibre);
		color*=mix(vec3(.51,.48,.51),vec3(1.09,1.03,.92),groove)*(.71+.58*fibre);
		float incline=.12*n.y+.032*flank;
		float patch=smoothstep(.58,.697,.52*bed+.22*tuft+.13*speck+.13*fibre+incline);
		green=max(green,patch);
		color=mix(color,moss,green*.85);
	} else {
		float wet=smoothstep(-.2,1.55,p.y+tuft*.56);
		color*=mix(vec3(.6,.74,.82),vec3(1.),wet)*(.67+.38*bed+.21*tuft+.15*speck);
		// Split the blue-grey stone into thin, tilted strata. Keep the
		// cool edge of a wet mineral vein visible below the lobes.
		float rock=(1.-green)*smoothstep(.0,.023,COLOR.b-COLOR.r*.94);
		float layer=p.y+.14*p.x-.086*p.z+.46*bed+.081*tuft;
		float edge=smoothstep(.76,.96,sin(5.1*layer)*.5+.5);
		color+=rock*(vec3(.041,.056,.049)*edge*(.22+.75*bed)+vec3(.024,.042,.044)*tuft);
		vec3 cushion=mix(color*vec3(.84,.97,.92),moss,.36)*(.74+.54*velvet);
		color=mix(color,cushion,green);
	}
	color+=vec3(.127,.128,.021)*green*dust;
	ALBEDO=color;
	EMISSION=color*green*.091;
	SPECULAR=mix(.34,.11,green);
	ROUGHNESS=mix(.52,.91,green);
}
