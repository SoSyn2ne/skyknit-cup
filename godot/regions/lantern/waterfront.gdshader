shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;
varying vec3 pos;
varying float slope;

void vertex() {
	pos=VERTEX;
	slope=NORMAL.y;
}
void fragment() {
	vec2 uv=pos.xz;
	float grit=texture(field,uv*.152+pos.y*.175).r;
	float stain=texture(field,uv*.011-vec2(.01,.03)*pos.y).r;
	vec3 base=COLOR.rgb*(.71+.32*stain+.22*grit);
	float sediment=sin(pos.y*1.41+grit*.82+stain*21.);
	float exposed=1.-smoothstep(.65,.919,slope);
	base*=1.+exposed*sediment*.145;
	// Staggered stone paving by the water gives way to moss on the hills.
	vec2 raw=uv*vec2(.19,.369);
	raw.x+=step(.5,fract(raw.y*.5))*.5;
	vec2 tile=abs(fract(raw)-.50);
	float seam=smoothstep(.415,.482,max(tile.x,.98*tile.y));
	float town=(1.-smoothstep(8.,12.,pos.y))*(1.-exposed);
	vec3 stone=mix(vec3(.081,.074,.142),vec3(.196,.182,.23),stain);
	stone*=.87+grit*.29-.23*seam*(1.-smoothstep(44.,164.,length(VERTEX)));
	base=mix(base,stone,.77*town);
	float wet=1.-smoothstep(.4,5.,pos.y);
	ALBEDO=base*(1.-.44*wet);
	ROUGHNESS=.84-.14*stain-wet*.24;
	SPECULAR=.23+.29*wet;
}
