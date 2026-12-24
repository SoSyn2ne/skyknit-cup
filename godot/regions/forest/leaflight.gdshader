shader_type spatial;
render_mode world_vertex_coords, cull_disabled;
uniform sampler2D spore: filter_linear_mipmap, repeat_enable;
varying vec3 world;
varying vec3 local_n;
void vertex() {
	world = VERTEX;
	local_n = NORMAL;
}
void fragment(){
	vec3 col = COLOR.rgb;
	vec3 face = pow(abs(normalize(local_n)),vec3(4.));
	face /= max(dot(face,vec3(1.)),.001);
	vec2 st = (face.x>.55 ? world.zy : (face.z>.52 ? world.xy : world.xz));
	vec2 q = st*.005 + vec2(-world.z,world.y)*.0017;
	float cloud = texture(spore,q).r;
	float leaves = texture(spore,st*.033+vec2(.021,.012)*cloud).r;
	float pattern = texture(spore,st*.105).r;
	float mass = .53*cloud+.35*leaves+.12*pattern;
	float spots = smoothstep(.46,.54,mass);
	float leaf = smoothstep(.47,.54,pattern*.36+leaves*.64);
	float green = smoothstep(-.033,.053,col.g-col.r*.68);
	float mood = texture(spore,world.xz*.00082).r;
	float vivid = (.32+.22*leaf+.28*spots+.066*pattern)*mix(.55,1.14,smoothstep(.25,.75,mood));
	vec3 crowns = mix(col*vec3(.62,.86,.97),col*vec3(.92,1.07,.75),spots)*vivid;
	crowns = mix(crowns,crowns*vec3(.28,.76,1.37),smoothstep(.34,.61,1.-mood)*.72);
	vec3 wood = col*(.58+texture(spore,st*vec2(.044,.007)).r*.76);
	ALBEDO = mix(wood,crowns,green);
	ROUGHNESS=.88;
	SPECULAR=.12;
}
