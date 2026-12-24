shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D spray:filter_linear_mipmap,repeat_enable;
varying vec3 p;
varying vec3 dir;
void vertex(){ p = VERTEX;dir=NORMAL; }
void fragment(){
	vec3 n = pow(abs(normalize(dir)),vec3(3.));
	n/=max(.01,dot(n,vec3(1.)));
	vec2 u = p.zy*vec2(.004,.008);
	vec2 v = p.xz*.0065;
	vec2 w = p.xy*vec2(.004,.008);
	float s = dot(n,vec3(texture(spray,u).r,texture(spray,v).r,texture(spray,w).r));
	float details = dot(n,vec3(texture(spray,u*8.).r,texture(spray,v*5.).r,texture(spray,w*8.).r));
	float tilt = p.x*.008-p.z*.006+.22*details;
	float band = p.y*.121+s*.39+tilt;
	float faults=.79+.21*smoothstep(.017,.1,abs(fract(band)-.5));
	float t = texture(spray,vec2(s,floor(band+.44)*.044)).r;
	float wash = clamp(.37*t+.47*s+.16*details,0.,1.);
	vec3 sediment=mix(vec3(.197,.049,.04),vec3(.75,.354,.131),smoothstep(.25,.78,wash));
	ALBEDO=mix(COLOR.rgb*faults,sediment*pow(faults,1.4),.6*(1.-smoothstep(.29,.75,dir.y)));
	ALBEDO *= .78+.38*details;
	float wet = smoothstep(9.,-.8,p.y);
	ALBEDO = mix(ALBEDO,vec3(.034,.122,.119),wet*.68);
	SPECULAR = .07+.44*wet;
	ROUGHNESS = .89-.58*wet;
}
