shader_type spatial;
render_mode world_vertex_coords;

uniform sampler2D reflections : filter_linear, repeat_disable;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;
uniform sampler2D bed : filter_linear, repeat_disable;
uniform vec2 corner;
uniform vec2 extent;
uniform vec3 toward_sun;
uniform vec3 rider;
uniform vec2 heading;
uniform float air;
varying vec3 point;

void vertex(){
	point=VERTEX;
}

void fragment(){
	vec2 p=point.xz;
	float shore=texture(bed,(p-corner)/extent).r;
	vec3 eye=normalize(CAMERA_POSITION_WORLD-point);
	float d=length(VERTEX);
	float flow=TIME*.052;
	vec2 view=normalize(eye.xz+vec2(.00001));
	vec2 side=vec2(-view.y,view.x);
	float small=texture(field,vec2(.011,.047)*p+vec2(flow*.56,-flow)).r-.5;
	float large=texture(field,vec2(p.y,-p.x)*vec2(.037,.014)+flow*.51).r-.5;
	float skin=texture(field,vec2(p.x,p.y)*.108+vec2(small*.018,flow)).r-.5;
	float range=1.-smoothstep(50.,315.,d);
	vec2 grad=vec2(large+.52*small,.82*small+.37*skin);
	vec2 v=vec2(dot(side,grad),dot(view,grad));

	// Wake pressure rises at low altitude and fans out behind the wingtips.
	vec2 delta=p-rider.xz;
	float behind=-dot(delta,heading);
	float crosswind=abs(dot(delta,vec2(heading.y,-heading.x)));
	float wing=crosswind-1.41-max(behind,0.)*.52+small*1.82;
	float fan=smoothstep(-.6,2.2,behind)*(1.-smoothstep(7.,32.,behind))*air;
	float lip=exp(-abs(wing)*1.29)*fan;
	float line=lip+.27*exp(-abs(wing+2.3)*2.3)*fan;
	v+=vec2(sign(dot(delta,side)),-.43)*line;
	vec2 uv=vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+v*vec2(.022,.187)*(.27+.73*range);
	vec3 mirrored=texture(reflections,clamp(uv,.001,.999)).rgb;
	float fres=.23+.52*pow(1.-clamp(eye.y,0.,1.),1.4);
	vec3 n=normalize(vec3((large+skin)*.23,1.,small*.34));
	vec3 reflected=reflect(-eye,n);
	vec3 miss=reflected-toward_sun;
	float dx=dot(miss.xz,vec2(-toward_sun.z,toward_sun.x));
	float strip=exp(-dx*dx*136.-miss.y*miss.y*8.)*smoothstep(.58,.91,dot(reflected,toward_sun));
	float fringe=smoothstep(-3.5,1.,shore+small*2.)*(.56+.44*large);
	vec3 pigment=mix(vec3(.005,.012,.048),vec3(.012,.076,.143),.22+small*.51+fringe);
	vec3 surface=mix(pigment,mirrored*vec3(.93,.75,.87),fres);
	float flame=max(0.,mirrored.r-mirrored.b);
	surface+=vec3(1.,.38,.029)*flame*(.67+.96*skin);
	surface+=vec3(.61,.65,.97)*strip*(.13+1.28*smoothstep(-.08,.16,skin+large*.63));
	ALBEDO=pigment*.45;
	EMISSION=surface+vec3(.47,.75,1.)*(line*1.04+fringe*.15)*(.84+skin*2.);
	SPECULAR=.018;
	ROUGHNESS=.32;
}
