shader_type sky;
uniform vec3 toward_sun;
uniform sampler2D clouds: filter_linear_mipmap, repeat_enable;
void sky(){
	vec3 d = EYEDIR;
	float h = max(.0,d.y);
	vec3 blue = mix(vec3(.70,1.38,1.55),vec3(.023,.372,.99),smoothstep(.0,.48,h));
	blue = mix(blue,vec3(.007,.104,.4),smoothstep(.4,.95,h));
	vec2 uv = d.xz/(h+.18)*vec2(.106,.236) + vec2(TIME*.001,0.);
	float n = textureLod(clouds,uv,.6).r*.78+textureLod(clouds,uv*3.,1.2).r*.22;
	float edge = textureLod(clouds,uv+vec2(.01,.006),.6).r*.81+textureLod(clouds,uv*6.,1.).r*.19;
	float light = clamp((edge-n)*4.3+.87,.21,1.);
	vec3 milk = mix(vec3(.37,.69,1.),vec3(2.45,2.27,1.7),light);
	blue = mix(blue,milk,smoothstep(.487,.602,n)*.93);
	float sphere = length(d-toward_sun);
	vec3 glow = vec3(1.,.79,.314)*(1.05*exp(-sphere*4.7)+1.7*exp(-sphere*12.)+5.*exp(-sphere*33.));
	COLOR = mix(blue+glow,vec3(.201,.692,.787),smoothstep(.01,.32,-d.y));
}
