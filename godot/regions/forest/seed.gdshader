shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled;
void vertex(){
	VERTEX += vec3(2.*sin(TIME*.73+UV2.x),3.3*cos(TIME*.71-UV2.x*2.),sin(TIME*.53+UV2.x));
	VERTEX += (INV_VIEW_MATRIX[0].xyz*(UV.x-.5)+INV_VIEW_MATRIX[1].xyz*(UV.y-.5))*UV2.y;
}
void fragment(){
	float d = length(UV-.5);
	float pulse = .61+.39*sin(TIME*2.5+UV2.x);
	ALBEDO = vec3(1.52,.93,.11);
	ALPHA = pulse * (1.46*exp(-d*21.)+.083*(1.-smoothstep(.08,.46,d)))*smoothstep(4.,15.,length(VERTEX));
}
