shader_type spatial;
render_mode cull_disabled;
uniform float seconds=0.;
void vertex(){
	vec3 anchor=MODEL_MATRIX[3].xyz;
	float phase=dot(anchor.xz,vec2(.113,.068))-seconds*2.8;
	float gust=.37+.47*sin(phase)+.145*sin(phase*1.73+seconds*.55);
	vec2 wind=vec2(.061*gust,.038*cos(phase));
	VERTEX += (inverse(mat3(MODEL_MATRIX))*vec3(wind.x,0.,wind.y))*pow(max(0.,VERTEX.y),1.71);
}
void fragment(){
	vec3 hue=COLOR.rgb;
	ALBEDO=hue*vec3(.89,.77,.64);
	ROUGHNESS=.86;
	BACKLIGHT=hue*.19;
	EMISSION=hue*.068;
	if(!FRONT_FACING) NORMAL=-NORMAL;
}
