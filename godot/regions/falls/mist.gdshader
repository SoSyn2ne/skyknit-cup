shader_type spatial;
render_mode cull_disabled,unshaded,shadows_disabled,depth_draw_never;
uniform sampler2D spray:filter_linear_mipmap,repeat_enable;
void vertex(){
	VERTEX.y+=sin(TIME+UV2.x*2.)*UV2.y*.14;
	VERTEX+=((INV_VIEW_MATRIX[0].xyz*(UV.x-.5)+INV_VIEW_MATRIX[1].xyz*(UV.y-.5))*UV2.y*2.);
}
void fragment(){
	float n=texture(spray,UV*.23+vec2(UV2.x*.073,-TIME*.039)).r;
	float w=texture(spray,UV*.53+vec2(UV2.x+.017*TIME,-TIME*.064)).r;
	float edge=1.-smoothstep(.01,.496,length(UV-.5)+(n-.57)*.19);
	ALBEDO=mix(vec3(.44,.894,1.197),vec3(1.55,1.68,2.14),clamp(w,0.,1.));
	ALPHA=clamp(edge*(.047+n*.26+w*.164)*smoothstep(8.,48.,length(VERTEX)),0.,1.);
}
