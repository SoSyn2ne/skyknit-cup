shader_type spatial;
render_mode cull_disabled,world_vertex_coords;
uniform float seconds=0.;
void vertex(){
	if(UV.y<39.){
		VERTEX.x += 2.8*sin(seconds*.59+UV.y);
		VERTEX.y += 2.6*cos(seconds*.83+UV.y)-UV.x*3.2*sin(seconds*4.-UV.x*11.);
		VERTEX.z += UV.x*sin(seconds*2.4+UV.y)*2.;
	}
}
void fragment(){
	ALBEDO=COLOR.rgb;
	EMISSION=COLOR.rgb*.42;
	NORMAL=FRONT_FACING?NORMAL:-NORMAL;
}
