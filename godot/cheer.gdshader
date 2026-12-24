shader_type spatial;
render_mode cull_disabled;
varying vec3 fabric;
void vertex(){
	float id = float(INSTANCE_ID);
	float phase = sin(id*31.7)*5.1;
	float wave = TIME*(5.2+sin(id))+phase;
	float y = VERTEX.y;
	vec3 skin = mix(vec3(.33,.115,.028),vec3(.92,.47,.22),.5+.48*cos(id*27.4));
	fabric = y<.55 ? vec3(.052,.062,.091) : COLOR.rgb;
	if (y>1.3 && y<1.65) fabric = skin;
	if (y>1.65) fabric = vec3(.06,.026,.014);
	if (abs(VERTEX.x)>.31 && y>1.36) {
		VERTEX.x += .15*sin(wave);
		VERTEX.y += .21*cos(wave);
		fabric = skin;
	}
	VERTEX.y += max(0.,sin(wave))*.19;
	VERTEX.z += .06*cos(wave)*y;
}
void fragment(){
	ALBEDO = fabric;
	ROUGHNESS = .92;
}
