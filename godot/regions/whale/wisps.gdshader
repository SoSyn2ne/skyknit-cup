shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;
uniform float seconds;

void vertex() {
	vec2 uv=UV-.5;
	vec2 size=vec2(UV2.y,UV2.y*.47);
	VERTEX+=2.*(INV_VIEW_MATRIX[0].xyz*uv.x*size.x+INV_VIEW_MATRIX[1].xyz*uv.y*size.y);
	VERTEX.x+=6.5*sin(seconds*.42+UV2.x*2.);
	VERTEX.y+=2.1*cos(UV2.x*7.8+seconds*.62);
}
void fragment() {
	float drift=texture(field,UV*.47+vec2(UV2.x*.61+.024*seconds,UV2.x*.77)).r;
	float holes=texture(field,UV*1.15+vec2(0.,seconds*.049)).r;
	float fade=1.-smoothstep(.082,.497,length(UV-.5));
	float haze=.09+.68*drift+.25*holes;
	ALBEDO=mix(vec3(.51,.782,.97),vec3(1.71,1.73,1.72),haze);
	ALPHA=min(.34,fade*haze*haze*.55)*smoothstep(7.,54.,length(VERTEX));
}
