shader_type sky;
uniform vec3 toward_sun;
uniform sampler2D spray:filter_linear_mipmap,repeat_enable;
void sky(){
	vec3 d = EYEDIR;
	float h=max(0.,d.y);
	float bright = max(dot(d,toward_sun),0.);
	vec3 zenith = mix(vec3(.816,1.36,1.52),vec3(.012,.38,1.15),smoothstep(.01,.38,h));
	zenith = mix(zenith,vec3(.014,.141,.52),smoothstep(.24,.74,h));
	vec2 uv = d.xz/(h+.39)*.4+vec2(.00087*TIME,0.);
	float macro = textureLod(spray,uv,.17).r;
	float fine = textureLod(spray,uv*2.4,.82).r;
	float n = .69*macro+.31*fine;
	float peak = textureLod(spray,uv*1.01+vec2(.008,.016),1.).r;
	float mass = smoothstep(.537,.573,n);
	float halo = smoothstep(.49,.57,n);
	float contrast=clamp((peak-macro)*3.6+.44+h*.81,0.,1.);
	vec3 white = mix(vec3(.39,.84,1.31),vec3(2.33,2.61,2.82),contrast);
	vec3 sky = mix(zenith,white,halo*.33+mass*.67);
	sky += vec3(1.,.792,.418)*(.61*pow(bright,6.)+1.73*pow(bright,58.)+11.*pow(bright,857.));
	COLOR = mix(sky,vec3(.098,.42,.72),smoothstep(.014,.32,-d.y));
}
