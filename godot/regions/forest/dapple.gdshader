shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform sampler2D spore: filter_linear_mipmap, repeat_enable;
void fragment(){
	float v = UV.x + UV2.x;
	float t = TIME*.009;
	float n = texture(spore,vec2(v*.258+t,t)).r;
	float r = texture(spore,vec2(v*.89,-t*1.8)).r;
	float lines = smoothstep(.25,.73,.66*n+.34*r);
	float width = pow(max(0.,sin(UV.x*3.1415926)),1.8);
	float weight = sin(UV.y*3.1415926);
	ALBEDO = vec3(1.,.70,.19);
	ALPHA = width * smoothstep(0.,.67,weight)*UV2.y*(.17+lines*1.41)*smoothstep(6.,34.,length(VERTEX));
}
