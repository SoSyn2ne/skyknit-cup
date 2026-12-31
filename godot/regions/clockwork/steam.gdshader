shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never, shadows_disabled;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
uniform float train_time;
varying float life;

void vertex() {
	life = fract(train_time*.615+UV2.x);
	float radius = .79+5.9*life;
	vec3 chimney = vec3(6.8,11.65,0.);
	// The car faces +X. Each puff leaves the stack upright before trailing.
	chimney += vec3(-26.9*life*life,life*14.,life*2.1*sin(UV2.x*31.));
	vec4 eye = MODELVIEW_MATRIX*vec4(chimney,1.);
	POSITION = PROJECTION_MATRIX*(eye+vec4(VERTEX.xy*radius,0.,0.));
}

void fragment() {
	vec2 uv = UV*.28+vec2(UV2.x,.35*life);
	vec3 puff = texture(weather,uv).rgb;
	float r = length(2.*UV-1.) + (puff.b-.5)*.36;
	float fade = smoothstep(0.,.09,life)*(1.-smoothstep(.31,1.,life));
	ALBEDO = mix(vec3(.492,.352,.443),vec3(1.67,1.27,.97),puff.g);
	ALPHA = (1.-smoothstep(.35,1.,r))*fade*.55;
}
