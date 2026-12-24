shader_type spatial;
render_mode unshaded, blend_add, shadows_disabled, cull_disabled, depth_draw_never;
void fragment(){
	float t=UV.y*.051+UV2.x;
	float x=UV.x;
	float peak=pow(max(.0,sin(3.14159*UV2.y)),.54);
	float body=1.-smoothstep(.015,.34,abs(x));
	float tail=1.-smoothstep(.0,1.,abs(x));
	float flash=pow(max(0.,cos(t-TIME*1.65)),8.);
	ALBEDO=vec3(.077,.431,1.13)*(.45*tail+body*1.13)+vec3(.37,.65,.91)*flash;
	ALPHA=peak*(.57+.36*flash)*tail;
}
