shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D reflections: filter_linear, repeat_disable;
uniform sampler2D veins: filter_linear_mipmap, repeat_enable;
uniform vec3 toward_sun;
varying vec3 surface;

vec2 shard(vec2 p) {
	vec2 tile = floor(p);
	vec2 f = fract(p);
	vec2 nearest = vec2(10.);
	for(int j=-1;j<=1;j++){
		for(int i=-1;i<=1;i++){
			vec2 cell = vec2(float(i),float(j));
			vec3 rgb = fract((tile+cell).xyx * vec3(.1031,.103,.0973));
			rgb += dot(rgb, rgb.yzx+33.33);
			vec2 c = cell + .1 + .8*fract((rgb.xx+rgb.yz)*rgb.zy) - f;
			float v = dot(c,c);
			nearest.y = min(nearest.y,max(nearest.x,v));
			nearest.x = min(nearest.x,v);
		}
	}
	return sqrt(nearest);
}
void vertex(){ surface = VERTEX; }
void fragment(){
	vec2 p = surface.xz;
	vec3 eye = normalize(CAMERA_POSITION_WORLD-surface);
	float d = length(VERTEX);
	vec2 uv = p*.0031;
	float broad = texture(veins,uv).x;
	float skew = texture(veins,uv*1.53+.2).x;
	float detail = texture(veins,uv*7.).x;
	vec2 plate = p*.022 + .26*vec2(broad,skew);
	plate.x += plate.y*.3;
	vec2 edge = shard(plate);
	float spacing = edge.y-edge.x;
	float line = 1.-smoothstep(.001,.007+fwidth(spacing),spacing);
	float band = exp(-spacing*15.)*max(0.,detail-.18);
	float thread = pow(clamp(1.-abs(.54-texture(veins,p*.019+detail*.016).x)*16.,0.,1.),3.);
	float close = 1.-smoothstep(86.,445.,d);
	float split = (line*(.25+detail) + .31*band + thread*.16)*close;
	vec3 blue = mix(vec3(.008,.047,.142),vec3(.004,.55,.81),smoothstep(.32,.79,broad*.75+detail*.25));
	float shimmer = texture(veins,vec2(p.x*.005,p.y*.061)).x-.5;
	vec2 wobble = vec2(.003*(skew-.5),.035*shimmer)*(.63+smoothstep(.3,1.,broad));
	vec2 ray = vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+wobble;
	vec3 image = texture(reflections,clamp(ray,.002,.998)).rgb;
	float fresnel = pow(1.-clamp(eye.y,0.,1.),2.);
	float shine = .075+fresnel*.50;
	vec3 fall = reflect(-eye,vec3(0.,1.,0.))-toward_sun;
	float hot = exp(-(dot(fall.xz,fall.xz)*125. + fall.y*fall.y*18.));
	ALBEDO = blue*(1.-shine)*.55;
	ROUGHNESS = .29;
	SPECULAR = .026;
	EMISSION = min(image,vec3(3.))*shine + vec3(.003,.056,.115)+blue*.14 + vec3(.31,1.14,1.48)*split + vec3(1.,.51,.18)*hot*(2.+shimmer*5.);
}
