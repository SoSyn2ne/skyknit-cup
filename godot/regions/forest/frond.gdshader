shader_type spatial;
render_mode cull_disabled;
uniform sampler2D spore : filter_linear_mipmap, repeat_enable;
varying vec3 world;
varying float height;
varying float fresh;
void vertex(){
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	height=smoothstep(.25,9.,VERTEX.y);
	fresh=.5+.5*sin(dot(MODEL_MATRIX[3].xz,vec2(1.397,1.145)));
	// Preserve the root and the common midrib, including in crosswinds.
	float wind=sin(dot(world.xz,vec2(.072,.106))+TIME*1.32);
	float quiver=sin(TIME*2.61+world.x*.48-world.z*.29);
	VERTEX.x+=height*(.115*wind+.026*quiver);
	VERTEX.z+=height*.064*wind;
}
void fragment(){
	float fleck=texture(spore,world.xz*.22+world.y*.14).r;
	float light=texture(spore,world.xz*.013+vec2(world.y*.009,.32)).r;
	float high=smoothstep(.29,.74,light*.58+fresh*.42);
	vec3 leaf=mix(vec3(.32,.64,1.14),vec3(.88,.93,.68),high)*COLOR.rgb;
	float purple=smoothstep(.01,.16,COLOR.b-COLOR.g);
	leaf=mix(leaf,COLOR.rgb*vec3(.94,.83,1.24),purple);
	vec3 n=normalize(NORMAL);
	// Two-sided leaflets catch a little sky on the underside of the fold.
	vec3 up=mat3(VIEW_MATRIX)*vec3(0.,1.,0.);
	NORMAL=normalize(n+.33*up);
	float thin=pow(1.-min(abs(dot(n,VIEW)),1.),2.);
	ALBEDO=leaf*(.64+.20*height+.29*fleck);
	EMISSION=leaf*vec3(.87,1.,.63)*(.063+.084*height+thin*.12);
	ROUGHNESS=.68;
	SPECULAR=.17;
}
