shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D mist : filter_linear_mipmap, repeat_enable;
varying vec3 p;
void vertex(){
	p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float n = textureLod(mist,p.xz*.00094,0.).r;
	VERTEX.y += n*23.;
}
void fragment(){
	vec2 uv = p.xz*.00125+vec2(TIME*.002,0.);
	float large = texture(mist,uv).r;
	float fine = texture(mist,uv*3.1).r;
	float wisps = texture(mist,uv*10.3).r;
	float mass = .74*large+.21*fine+.05*wisps;
	float in_range = smoothstep(99.,197.,CAMERA_POSITION_WORLD.y) * smoothstep(965.,1230.,-p.z);
	float light = smoothstep(.28,.68,mass+.10*(large-texture(mist,uv+vec2(.03)).r));
	ALBEDO = mix(vec3(.29,.33,.53),vec3(1.23,.96,.79),light);
	float valley = smoothstep(890.,1280.,-p.z);
	ALPHA = in_range*mix(.24,.77,smoothstep(.24,.72,mass))*valley*smoothstep(28.,101.,length(VERTEX));
}
