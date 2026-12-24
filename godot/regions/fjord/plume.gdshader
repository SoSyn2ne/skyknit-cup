shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D mist: filter_linear_mipmap, repeat_enable;
void vertex(){
	float t = sin(TIME*.91+UV2.x*2.34);
	VERTEX += ((INV_VIEW_MATRIX[0].xyz*(UV.x-.5)+INV_VIEW_MATRIX[1].xyz*(UV.y-.5))*2.*UV2.y);
	VERTEX.y += t*3.;
}
void fragment(){
	float soft = texture(mist,UV*.32+vec2(UV2.x*.031,-TIME*.06)).x;
	float edge = 1.-smoothstep(.135,.52,length(UV-.5));
	ALBEDO = vec3(.75,.77,.99);
	ALPHA = edge*(.04+soft*.55);
}
