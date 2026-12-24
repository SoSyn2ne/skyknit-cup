shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
varying float strength;
void vertex(){
	float id = float(INSTANCE_ID);
	float life = fract(id*.381966 + TIME*(.36+.035*sin(id)));
	float angle = id*2.4+life*1.8+VERTEX.y*.027;
	float radius = 10.+sin(id*11.)*4.+life*3.;
	VERTEX.x += cos(angle)*radius;
	VERTEX.z += sin(angle)*radius;
	VERTEX.y += (life-.5)*42.;
	strength = sin(life*PI);
}
void fragment(){
	ALBEDO=vec3(1.85,1.6,.67);
	ALPHA=.62*strength*sin(PI*UV.y)*smoothstep(1.,11.,length(VERTEX));
}