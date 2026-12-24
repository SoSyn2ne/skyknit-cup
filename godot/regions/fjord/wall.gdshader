shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D strata : filter_linear_mipmap, repeat_enable;
varying vec3 p;
varying vec3 facing;
void vertex(){ p=VERTEX; facing=NORMAL; }
void fragment(){
	vec3 w = pow(abs(normalize(facing)),vec3(3.5));
	w /= dot(w, vec3(1.));
	vec2 a = p.zy*vec2(.007,.0035);
	vec2 b = p.xz*.0027;
	vec2 c = p.xy*vec2(.0055,.0029);
	float grain = dot(w,vec3(texture(strata,a).x,texture(strata,b).x,texture(strata,c).x));
	float rubble = dot(w,vec3(texture(strata,a*3.1).x,texture(strata,b*4.).x,texture(strata,c*3.1).x));
	float chips = texture(strata,(a+b+c)*6.).x;
	float wall = smoothstep(.27,.79,.56*grain+.33*rubble+.11*chips);
	float seam = p.y*.095 + grain*.79 + p.x*.009 + p.z*.014;
	float chip = texture(strata,vec2((p.x+p.z)*.026, floor(seam)*.02)).x;
	float band = smoothstep(.012,.14,abs(fract(seam+chips*.12)-.5));
	float plane = floor((grain*.34+rubble*.36+chip*.30)*9.)/9.;
	wall = mix(wall,smoothstep(.13,.81,plane),.43);
	vec3 cliff = mix(vec3(.009,.022,.065),vec3(.127,.159,.251),wall);
	cliff *= .71+.32*band;
	float crown = smoothstep(.41,.78,facing.y+(rubble-.5)*.49);
	vec3 moss = mix(vec3(.021,.062,.013),vec3(.36,.44,.038),smoothstep(.22,.79,grain*.55+rubble*.45));
	vec3 base = mix(cliff,moss,crown*smoothstep(3.,12.,p.y));
	ALBEDO = mix(COLOR.rgb,base,.84)*mix(.62,1.,smoothstep(0.,7.,p.y));
	ROUGHNESS = .86;
	SPECULAR = .18;
}
