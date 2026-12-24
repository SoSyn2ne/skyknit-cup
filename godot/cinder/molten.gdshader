shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
uniform float clock;
void vertex() {
	float pulse = sin((UV.y-clock*.4)*35.+UV.x*4.);
	VERTEX.z += pulse*.41*smoothstep(.07,.57,UV.y);
	VERTEX.x += .23*sin((UV.y-clock*.29)*28.+UV.x)*UV.y;
}
void fragment() {
	vec2 uv = vec2(UV.x*.19,(UV.y-clock*.37)*.86);
	vec4 ribbon = texture(currents,uv);
	vec4 hot = texture(currents,uv*vec2(2.3,1.64)+ribbon.rg*.044);
	float f = .57*ribbon.r+.23*ribbon.g+.20*hot.g;
	f += .11*(1.-smoothstep(.0,.14,hot.b));
	f += .093*smoothstep(.81,.97,abs(UV.x));
	vec3 iron = mix(vec3(1.38,.017,.001),vec3(5.1,.55,.015),smoothstep(.29,.58,f));
	ALBEDO = mix(iron,vec3(8.,3.2,.37),smoothstep(.50,.82,f));
}
