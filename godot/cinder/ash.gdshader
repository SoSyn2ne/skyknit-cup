shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
uniform float clock;
varying float life;
varying vec3 offset;
void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz;
	float plume = length(MODEL_MATRIX[0].xyz);
	life = fract(clock*(.054+.022*INSTANCE_CUSTOM.b)+INSTANCE_CUSTOM.r);
	offset = INSTANCE_CUSTOM.gba;
	vec3 center = origin + vec3(life*life*.62,life*2.24+.12,-.43*life)*plume;
	center.x += sin(life*6.28+offset.x*6.28)*plume*.106;
	float extent = (.33+life*1.51)*plume;
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(center+extent*(right*VERTEX.x+up*VERTEX.y),1.);
}
void fragment() {
	vec2 p = (UV-.5)*2.;
	vec4 coarse = texture(currents,UV*.73 + offset.xy + vec2(.021,.032)*clock);
	vec4 curl = texture(currents,UV*1.15 + offset.yz + coarse.rg*.1 + vec2(.017,.04)*clock);
	float density = .7*coarse.r+.3*curl.r+.18*curl.g;
	float cloud = 1.-smoothstep(.09,.97,length(p)+(.56-density)*1.45);
	float weight = smoothstep(.015,.19,life)*(1.-smoothstep(.60,1.,life));
	vec3 ash = mix(vec3(.092,.068,.098),vec3(.321,.213,.227),density*.84);
	ash += vec3(1.5,.243,.023)*(1.-smoothstep(.08,.57,life))*(.31+curl.r);
	ALBEDO = ash;
	ALPHA = cloud*weight*.65;
}
