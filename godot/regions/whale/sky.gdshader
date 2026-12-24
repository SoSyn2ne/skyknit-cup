shader_type sky;

uniform vec3 toward_sun;
uniform sampler2D field : filter_linear_mipmap, repeat_enable;
uniform float tempest=0.;

float mass(vec2 p) {
	float f=textureLod(field,p,.5).r;
	f+=.50*textureLod(field,p*2.06,.73).r;
	f+=.255*textureLod(field,p*4.31,1.2).r;
	f+=.12*textureLod(field,p*8.77,1.71).r;
	return f-.424;
}
void sky(){
	vec3 d=EYEDIR;
	float height=d.y;
	float gain=max(0.,dot(d,toward_sun));
	float sun=length(d-toward_sun);
	vec3 zenith=mix(vec3(.024,.29,.48),vec3(.011,.148,.395),smoothstep(.24,1.,height));
	vec3 horizon=mix(vec3(.92,1.39,1.66),vec3(3.11,1.28,.371),pow(gain,7.)*.88);
	vec3 air=mix(horizon,zenith,smoothstep(.0,.31,abs(height)));
	vec2 st=.103*d.xz/(.12+abs(height))+vec2(.31,.0012*TIME);
	float f=mass(st);
	float shade=mass(st+.015*toward_sun.xz);
	float veil=smoothstep(.514,.713,f);
	float iridescence=clamp(.76+2.95*(f-shade)-.56*f,0.,1.);
	vec3 white=mix(vec3(.38,.64,.948),vec3(2.4,2.26,2.24),iridescence);
	white+=vec3(2.28,1.14,.43)*(.31+.77*iridescence)*pow(gain,4.);
	vec3 puff=mix(air,white,veil);
	vec2 low=d.xz/(.14+max(0.,-height))*.074;
	float bed=mass(low);
	vec3 below=mix(vec3(.36,.73,.994),vec3(1.67,1.55,1.36),smoothstep(.28,.83,bed));
	puff=mix(puff,below,smoothstep(-.014,.244,-height));
	puff+=vec3(2.81,1.49,.27)*(.35*exp(-7.*sun)+.756*exp(-20.*sun));
	puff+=vec3(11.,7.,2.)*(1.-smoothstep(.025,.026,sun));
	vec3 thunder=mix(vec3(.006,.027,.086),vec3(.069,.231,.333),f);
	COLOR=mix(puff,thunder+white*.034,tempest*.92);
}
