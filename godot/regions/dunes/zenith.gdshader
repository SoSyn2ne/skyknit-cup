shader_type spatial;
render_mode cull_disabled,unshaded,blend_add,shadows_disabled,depth_draw_never;
uniform sampler2D field:filter_linear_mipmap,repeat_enable;
void fragment(){
	float n=texture(field,vec2(UV.x*.56+TIME*.011,UV.y*.008)).r;
	float f=smoothstep(.016,.24,UV.y)*(1.-smoothstep(.45,1.,UV.y));
	float lines=abs(sin(11.*UV.x+TIME*.056))*.5+.5;
	ALBEDO=mix(vec3(.059,.199,.817),vec3(.53,.67,.97),n);
	ALPHA=f*(.15+.19*lines)*smoothstep(.13,.75,n)*smoothstep(5.,18.,length(VERTEX));
}
