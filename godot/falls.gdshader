shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never;

uniform sampler2D eddies : filter_linear_mipmap, repeat_enable;
instance uniform vec3 span;
varying float offset;
varying float scale;

void vertex() {
	offset = dot(MODEL_MATRIX[3].xz, vec2(.162,-.47));
	scale = clamp(span.y * .061, .42, 2.75);
	// UV.y is elapsed fall time. Water arrives with horizontal momentum.
	float f = UV.y;
	float x = VERTEX.x / scale + offset;
	float rib = sin(x*3.6) + .53*sin(x*7.5 + .25*TIME) + .28*cos(x*13.8);
	float breakup = f * (sin(x*2.3 + f*11.0 - TIME*4.2) + rib);
	VERTEX.x = VERTEX.x * (1. + .13*f*f) + .086*scale*breakup;
	VERTEX.y = -span.y*f*f + (.055*scale*breakup) - .23*f;
	VERTEX.z = span.z*f + scale * (.12*rib + .22*breakup)*smoothstep(0., .19, f);
}

void fragment() {
	float t = UV.y;
	float x = (UV.x-.5)*span.x/scale + offset;
	float v = t*sqrt(span.y*.204) - TIME;
	float body = texture(eddies, vec2(x*.081, v*.165)).r;
	float warp = x + (body-.5)*(.43 + .95*t*t);
	float threads = texture(eddies, vec2(warp*.38, v*.252)).r;
	float lace = texture(eddies, vec2(warp*.84, v*.65)).r;
	float groove = texture(eddies, vec2(x*.176, .013*v)).r;
	float air = .48*threads + .31*groove + .21*body;
	float white = smoothstep(.412,.695,air+.09*t+.07*lace-.049);
	float crest = smoothstep(.59,.78,lace+.16*threads);
	float froth = smoothstep(.75,1.05,t + .32*(body-.48));
	vec3 teal = mix(vec3(.026,.15,.19), vec3(.105,.39,.42), body);
	vec3 pearl = vec3(.66,.79,.87) * (.69 + .58*lace);
	ALBEDO = mix(teal, pearl, white) + crest*vec3(.3,.32,.32) + .13*froth;
	float edge = min(UV.x,1.-UV.x) * span.x/scale;
	float fringe = smoothstep(.0,.44,edge + (threads-.58)*(.68+1.28*t));
	ALPHA = fringe * min(.985,.55 + white*.39 + crest*.2 + froth*.21);
}
