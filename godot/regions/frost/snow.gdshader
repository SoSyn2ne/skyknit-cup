shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D field: filter_linear_mipmap, repeat_enable;
varying vec3 ground;
varying vec3 slope;
void vertex(){
	ground = VERTEX;
	slope = NORMAL;
}
void fragment() {
	// Tri-planar projection keeps marks the same width on steep cliff cuts.
	vec3 weight = pow(abs(normalize(slope)),vec3(4.));
	weight /= dot(weight,vec3(1.));
	vec2 a = ground.zy*.005;
	vec2 b = ground.xz*.005;
	vec2 c = ground.xy*.005;
	float wide = dot(weight,vec3(texture(field,a).x,texture(field,b).x,texture(field,c).x));
	float chips = dot(weight,vec3(texture(field,a*3.6).x,texture(field,b*3.6).x,texture(field,c*3.6).x));
	float frost = texture(field,(a+b+c)*9.).x;
	float broken = sin(ground.y*.89+wide*13.+chips*3.);
	float tide = smoothstep(-.5,3.6,ground.y+2.*wide);
	float cover = smoothstep(.5,.79,slope.y+(wide-.5)*.53+(chips-.5)*.44+(frost-.54)*.17);
	vec3 schist = mix(vec3(.028,.068,.147),vec3(.24,.34,.53),smoothstep(.21,.74,chips*.73+wide*.27+.1*broken));
	vec3 firn = mix(vec3(.317,.52,.84),vec3(.96,.92,.98),smoothstep(.15,.8,.55*wide+.25*chips+.2*frost));
	vec3 color = mix(schist,firn,cover);
	ALBEDO = mix(vec3(.035,.33,.53),mix(color,COLOR.rgb,.19),.22+.78*tide);
	ROUGHNESS = .82;
	SPECULAR = .09;
}
