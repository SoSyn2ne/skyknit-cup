shader_type spatial;
render_mode unshaded,blend_add,shadows_disabled,cull_disabled,depth_draw_never;
void vertex(){
	float t = UV2.x;
	vec3 p=VERTEX;
	p += vec3(sin(t+TIME*.41)*1.76,.86+.89*sin(TIME+t*4.),cos(t)*1.3);
	vec4 pos=MODELVIEW_MATRIX*vec4(p,1.);
	float stretch = mix(1.,1.95,step(.55,UV2.y));
	pos.xy+=UV*UV2.y*vec2(.96,stretch);
	POSITION=PROJECTION_MATRIX*pos;
}
void fragment(){
	float radius=length(UV);
	float ray=abs(UV.x*UV.y);
	float flare=pow(max(0.,1.-radius),3.)+(1.-smoothstep(.002,.037,ray))*(1.-smoothstep(.27,1.,radius));
	float blink=sin(UV2.x+TIME*1.65);
	ALBEDO=mix(vec3(1.25,.5,.048),vec3(2.93,2.22,1.39),flare);
	ALPHA=min(1.,flare)*(.67+.28*blink)*(1.-smoothstep(216.,473.,length(VERTEX)));
}
