shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never;
void fragment(){
	float x = UV.x;
	float beam = smoothstep(0.,.25,x)*smoothstep(0.,.28,1.-x);
	beam *= .66+.23*sin(x*31.)+.11*sin(x*90.);
	float fade = smoothstep(1.,16.,-VERTEX.z)*(1.-smoothstep(0.,1.,UV.y));
	ALBEDO = vec3(1.,.77,.36);
	ALPHA = .32*beam*fade;
}