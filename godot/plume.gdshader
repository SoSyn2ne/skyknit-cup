shader_type spatial;
render_mode unshaded, cull_disabled;
instance uniform float phase;
void vertex() {
	float beat = sin(TIME*5.3+phase)*smoothstep(-.3,.6,sin(TIME*1.3+phase));
	VERTEX.y += abs(VERTEX.x)*(.07+.41*beat);
}
void fragment() {
	ALBEDO = vec3(1.82,1.78,1.63);
}
