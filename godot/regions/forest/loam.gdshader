shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D spore: filter_linear_mipmap,repeat_enable;
varying vec3 pos;
void vertex() {pos=VERTEX;}
void fragment(){
	vec2 uv = pos.xz+pos.y*vec2(.39,.53);
	float earth = texture(spore,uv*.023).r;
	float fleck = texture(spore,uv*.19).r;
	float grain = texture(spore,uv*.48).r;
	float moss = smoothstep(.27,.77,.49*earth+.35*fleck+.16*grain);
	float shore = 1.-smoothstep(-1.,1.,pos.y+(fleck-.52)*1.5);
	vec3 grass = COLOR.rgb*(.63+moss*.86);
	grass+=vec3(.107,.08,.008)*smoothstep(.56,.6,grain)*smoothstep(.4,.68,moss);
	float humus=1.-smoothstep(15.,48.,pos.y+3.*(grain-.48));
	float break_up=smoothstep(.38,.64,fleck*.69+grain*.31);
	vec3 peat=mix(vec3(.011,.044,.022),vec3(.073,.169,.021),moss);
	grass=mix(grass,mix(peat,grass*vec3(.66,.79,.84),.34*break_up),.88*humus);
	ALBEDO = mix(grass,vec3(.017,.077,.05),shore);
	SPECULAR=.14;
	ROUGHNESS=.81-.4*shore;
}
