shader_type spatial;

uniform int layer;
uniform float seconds;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;
varying vec3 raw;

// The saddle and the torso move together, then the spine and flukes
// catch up. Both flippers are held under the rider's flight line.
void vertex() {
	vec3 p=VERTEX;
	raw=p;
	float w=1.42*seconds;
	float tail=smoothstep(31.,219.,p.z);
	float wave=w-.0161*(p.z-30.)-.003*abs(p.x);
	float amplitude=(p.z-30.)*.168*tail;
	VERTEX.y+=amplitude*sin(wave);
	VERTEX.x+=tail*(p.z-26.)*.054*cos(wave*.59+.74);
	VERTEX.z-=tail*5.5*sin(wave)*sin(wave);
	float tilt=tail*(.185*sin(wave)-.0161*amplitude*cos(wave));
	NORMAL=normalize(vec3(NORMAL.x,NORMAL.y,NORMAL.z-tilt*NORMAL.y));
	float span=max(0.,abs(p.x)-62.);
	float fin=smoothstep(0.,30.,span)*(1.-smoothstep(58.,110.,p.z));
	float drive=seconds*1.03-span*.0091+.27*sign(p.x);
	float change=fin*.197*sin(drive);
	VERTEX.y+=change*span;
	VERTEX.z+=fin*.087*span*cos(drive*.91);
	NORMAL=normalize(vec3(NORMAL.x-sign(p.x)*change*NORMAL.y,NORMAL.y,NORMAL.z));
	float orbit=length(vec2((p.z+98.)*.49,p.y-2.));
	float closes=pow(max(0.,cos(.784*seconds-4.5)),84.);
	float blink=closes*(1.-smoothstep(7.1,13.1,orbit))*smoothstep(56.,65.,abs(p.x));
	VERTEX.y-=blink*.936*(p.y-2.);
}
void fragment(){
	vec3 pigment=COLOR.rgb;
	float gloss=.41;
	float metal=.02;
	vec3 light=vec3(0.);
	float rim=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),3.4);
	if(layer==0 || layer==1) {
		vec2 uv=vec2(raw.z,raw.y+.31*raw.x);
		float skin=texture(field,uv*.017).r*.52+texture(field,uv*.13).r*.34+texture(field,uv*.41).r*.14;
		pigment*=.713+.566*skin;
		gloss=.36+.206*skin;
		light=(layer==0 ? vec3(.003,.017,.036) : vec3(.068,.036,.016)) + rim*vec3(.087,.225,.34);
	} else if(layer==2) {
		gloss=.28;
		metal=.54;
		light=vec3(.07,.026,.004);
	} else if(layer==3) {
		metal=.26;
		gloss=.32;
		light=vec3(.002,.038,.054);
	} else if(layer==4) {
		gloss=.31;
		light=rim*vec3(.012,.086,.13)+.27*pigment;
		float lens=length(vec2((raw.z+96.4)/1.32,(raw.y-1.72)/1.26));
		float iris=1.-smoothstep(4.52,4.91,lens);
		pigment*=1.-.5*iris;
		light+=vec3(.001,.246,.36)*iris*smoothstep(2.69,3.3,lens);
	} else if(layer==5) {
		light=vec3(.049,1.4,1.33)*(.82+.28*sin(.093*raw.z+seconds*1.31));
	} else {
		light=vec3(1.28,1.76,1.86);
	}
	ALBEDO=pigment;
	ROUGHNESS=gloss;
	METALLIC=metal;
	EMISSION=light;
}
