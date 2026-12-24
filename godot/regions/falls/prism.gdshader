shader_type spatial;
render_mode unshaded, blend_add,cull_disabled,depth_draw_never,shadows_disabled;
uniform sampler2D spray:filter_linear_mipmap,repeat_enable;
void fragment(){
	float u = UV.y;
	vec3 hue = .55+.45*cos(6.28318*(u*.873+vec3(.064,.768,.372)));
	float w=texture(spray,UV*vec2(.63,.03)+vec2(-TIME*.04,0.)).r;
	float edge=sin(UV.x*3.14159)*sin(u*3.14159);
	ALBEDO=hue*hue;
	ALPHA=edge*(.39+.49*w)*smoothstep(13.,81.,length(VERTEX));
}
