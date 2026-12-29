/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */
import{WebGLRenderTarget,CubeTexture,BoxGeometry,ShaderMaterial,NoBlending,BackSide,cloneUniforms as Ot,Mesh,LinearMipmapLinearFilter,LinearFilter,CubeCamera,CubeReflectionMapping,CubeRefractionMapping,LinearSRGBColorSpace,HalfFloatType,floorPowerOfTwo as Bt,Matrix3,Vector2,Color,mergeUniforms as ct,Vector3,Matrix4,ColorManagement,SRGBTransfer,PlaneGeometry,FrontSide,getUnlitUniformColorSpace as jt,EquirectangularReflectionMapping,EquirectangularRefractionMapping,IntType,warn,UnsignedByteType,FloatType,RGBAFormat,Plane,warnOnce,Uint32BufferAttribute,Uint16BufferAttribute,error,DataArrayTexture,Vector4,BufferGeometry,Float32BufferAttribute,RawShaderMaterial,OrthographicCamera,DepthTexture,DepthStencilFormat,UnsignedInt248Type,NoToneMapping,CustomToneMapping,NeutralToneMapping,AgXToneMapping,ACESFilmicToneMapping,CineonToneMapping,ReinhardToneMapping,LinearToneMapping,Data3DTexture,AlwaysCompare,Texture,CubeDepthTexture,GLSL3,VSMShadowMap,PCFShadowMap,AddOperation,MixOperation,MultiplyOperation,LinearTransfer,UniformsUtils,DoubleSide,NormalBlending,TangentSpaceNormalMap,ObjectSpaceNormalMap,Layers,RGFormat,RG11_EAC_Format,RED_GREEN_RGTC2_Format,MeshDepthMaterial,MeshDistanceMaterial,BufferAttribute,PCFSoftShadowMap,DepthFormat,NearestFilter,UnsignedIntType,GreaterEqualCompare,LessEqualCompare,Frustum,LessEqualDepth,ReverseSubtractEquation,SubtractEquation,AddEquation,OneMinusConstantAlphaFactor,ConstantAlphaFactor,OneMinusConstantColorFactor,ConstantColorFactor,OneMinusDstAlphaFactor,OneMinusDstColorFactor,OneMinusSrcAlphaFactor,OneMinusSrcColorFactor,DstAlphaFactor,DstColorFactor,SrcAlphaSaturateFactor,SrcAlphaFactor,SrcColorFactor,OneFactor,ZeroFactor,NotEqualDepth,GreaterDepth,GreaterEqualDepth,EqualDepth,LessDepth,AlwaysDepth,NeverDepth,CullFaceNone,CullFaceBack,CullFaceFront,CustomBlending,MultiplyBlending,SubtractiveBlending,AdditiveBlending,ReversedDepthFuncs as Kn,MinEquation,MaxEquation,MirroredRepeatWrapping,ClampToEdgeWrapping,RepeatWrapping,LinearMipmapNearestFilter,NearestMipmapLinearFilter,NearestMipmapNearestFilter,NotEqualCompare,GreaterCompare,EqualCompare,LessCompare,NeverCompare,NoColorSpace,getByteLength as en,UnsignedShortType,createElementNS as Yn,UnsignedShort4444Type,UnsignedShort5551Type,UnsignedInt5999Type,UnsignedInt101111Type,ByteType,ShortType,AlphaFormat,RGBFormat,RedFormat,RedIntegerFormat,RGIntegerFormat,RGBAIntegerFormat,RGB_S3TC_DXT1_Format,RGBA_S3TC_DXT1_Format,RGBA_S3TC_DXT3_Format,RGBA_S3TC_DXT5_Format,RGB_PVRTC_4BPPV1_Format,RGB_PVRTC_2BPPV1_Format,RGBA_PVRTC_4BPPV1_Format,RGBA_PVRTC_2BPPV1_Format,RGB_ETC1_Format,RGB_ETC2_Format,RGBA_ETC2_EAC_Format,R11_EAC_Format,SIGNED_R11_EAC_Format,SIGNED_RG11_EAC_Format,RGBA_ASTC_4x4_Format,RGBA_ASTC_5x4_Format,RGBA_ASTC_5x5_Format,RGBA_ASTC_6x5_Format,RGBA_ASTC_6x6_Format,RGBA_ASTC_8x5_Format,RGBA_ASTC_8x6_Format,RGBA_ASTC_8x8_Format,RGBA_ASTC_10x5_Format,RGBA_ASTC_10x6_Format,RGBA_ASTC_10x8_Format,RGBA_ASTC_10x10_Format,RGBA_ASTC_12x10_Format,RGBA_ASTC_12x12_Format,RGBA_BPTC_Format,RGB_BPTC_SIGNED_Format,RGB_BPTC_UNSIGNED_Format,RED_RGTC1_Format,SIGNED_RED_RGTC1_Format,SIGNED_RED_GREEN_RGTC2_Format,ExternalTexture,EventDispatcher,PerspectiveCamera,ArrayCamera,WebXRController,RAD2DEG as Zn,DataTexture,createCanvasElement,SRGBColorSpace,REVISION,log,FrustumArray,WebGLCoordinateSystem,probeAsync as $n}from"./three.core.js";export{AdditiveAnimationBlendMode,AlwaysStencilFunc,AmbientLight,AnimationAction,AnimationClip,AnimationLoader,AnimationMixer,AnimationObjectGroup,AnimationUtils,ArcCurve,ArrowHelper,AttachedBindMode,Audio,AudioAnalyser,AudioContext,AudioListener,AudioLoader,AxesHelper,BasicDepthPacking,BasicShadowMap,BatchedMesh,BezierInterpolant,Bone,BooleanKeyframeTrack,Box2,Box3,Box3Helper,BoxHelper,BufferGeometryLoader,Cache,Camera,CameraHelper,CanvasTexture,CapsuleGeometry,CatmullRomCurve3,CircleGeometry,Clock,ColorKeyframeTrack,Compatibility,CompressedArrayTexture,CompressedCubeTexture,CompressedTexture,CompressedTextureLoader,ConeGeometry,Controls,CubeTextureLoader,CubicBezierCurve,CubicBezierCurve3,CubicInterpolant,CullFaceFrontBack,Curve,CurvePath,CylinderGeometry,Cylindrical,DataTextureLoader,DataUtils,DecrementStencilOp,DecrementWrapStencilOp,DefaultLoadingManager,DetachedBindMode,DirectionalLight,DirectionalLightHelper,DiscreteInterpolant,DodecahedronGeometry,DynamicCopyUsage,DynamicDrawUsage,DynamicReadUsage,EdgesGeometry,EllipseCurve,EqualStencilFunc,Euler,ExtrudeGeometry,FileLoader,Float16BufferAttribute,Fog,FogExp2,FramebufferTexture,GLBufferAttribute,GLSL1,GreaterEqualStencilFunc,GreaterStencilFunc,GridHelper,Group,HTMLTexture,HemisphereLight,HemisphereLightHelper,IcosahedronGeometry,ImageBitmapLoader,ImageLoader,ImageUtils,IncrementStencilOp,IncrementWrapStencilOp,InstancedBufferAttribute,InstancedBufferGeometry,InstancedInterleavedBuffer,InstancedMesh,Int16BufferAttribute,Int32BufferAttribute,Int8BufferAttribute,InterleavedBuffer,InterleavedBufferAttribute,Interpolant,InterpolateBezier,InterpolateDiscrete,InterpolateLinear,InterpolateSmooth,InterpolationSamplingMode,InterpolationSamplingType,InvertStencilOp,KeepStencilOp,KeyframeTrack,LOD,LatheGeometry,LessEqualStencilFunc,LessStencilFunc,Light,LightProbe,LightShadow,Line,Line3,LineBasicMaterial,LineCurve,LineCurve3,LineDashedMaterial,LineLoop,LineSegments,LinearInterpolant,LinearMipMapLinearFilter,LinearMipMapNearestFilter,Loader,LoaderUtils,LoadingManager,LoopOnce,LoopPingPong,LoopRepeat,MOUSE,Material,MaterialBlending,MaterialLoader,MathUtils,Matrix2,MeshBasicMaterial,MeshLambertMaterial,MeshMatcapMaterial,MeshNormalMaterial,MeshPhongMaterial,MeshPhysicalMaterial,MeshStandardMaterial,MeshToonMaterial,NearestMipMapLinearFilter,NearestMipMapNearestFilter,NeverStencilFunc,NoNormalPacking,NormalAnimationBlendMode,NormalGAPacking,NormalRGPacking,NotEqualStencilFunc,NumberKeyframeTrack,Object3D,ObjectLoader,OctahedronGeometry,Path,PlaneHelper,PointLight,PointLightHelper,Points,PointsMaterial,PolarGridHelper,PolyhedronGeometry,PositionalAudio,PropertyBinding,PropertyMixer,QuadraticBezierCurve,QuadraticBezierCurve3,Quaternion,QuaternionKeyframeTrack,QuaternionLinearInterpolant,RGBADepthPacking,RGBDepthPacking,RGBIntegerFormat,RGDepthPacking,Ray,Raycaster,RectAreaLight,RenderObjectRefreshType,RenderTarget,RenderTarget3D,ReplaceStencilOp,RingGeometry,Scene,ShadowMaterial,Shape,ShapeGeometry,ShapePath,ShapeUtils,Skeleton,SkeletonHelper,SkinnedMesh,Source,Sphere,SphereGeometry,Spherical,SphericalHarmonics3,SplineCurve,SpotLight,SpotLightHelper,Sprite,SpriteMaterial,StaticCopyUsage,StaticDrawUsage,StaticReadUsage,StereoCamera,StreamCopyUsage,StreamDrawUsage,StreamReadUsage,StringKeyframeTrack,TOUCH,TetrahedronGeometry,TextureLoader,TextureSource,TextureUtils,Timer,TimestampQuery,TorusGeometry,TorusKnotGeometry,Triangle,TriangleFanDrawMode,TriangleStripDrawMode,TrianglesDrawMode,TubeGeometry,UVMapping,Uint8BufferAttribute,Uint8ClampedBufferAttribute,Uniform,UniformsGroup,VectorKeyframeTrack,VideoFrameTexture,VideoTexture,WebGL3DRenderTarget,WebGLArrayRenderTarget,WebGPUCoordinateSystem,WireframeGeometry,WrapAroundEnding,ZeroCurvatureEnding,ZeroSlopeEnding,ZeroStencilOp,getConsoleFunction,setConsoleFunction}from"./three.core.js";function tn(){let e=null,n=!1,t=null,i=null;function d(s,u){i=e.requestAnimationFrame(d);t(s,u)}return{start:function(){if(n===!0)return;if(t===null)return;if(e===null)return;i=e.requestAnimationFrame(d);n=!0},stop:function(){if(e!==null)e.cancelAnimationFrame(i);n=!1},setAnimationLoop:function(s){t=s},setContext:function(s){e=s}}}function Qn(e){const n=new WeakMap;function t(D,P){const{array:O,usage:U}=D,_=O.byteLength,b=e.createBuffer();e.bindBuffer(P,b);e.bufferData(P,O,U);D.onUploadCallback();let T;if(O instanceof Float32Array)T=e.FLOAT;else if(typeof Float16Array<"u"&&O instanceof Float16Array)T=e.HALF_FLOAT;else if(O instanceof Uint16Array)T=e.UNSIGNED_SHORT;else if(O instanceof Int16Array)T=e.SHORT;else if(O instanceof Uint32Array)T=e.UNSIGNED_INT;else if(O instanceof Int32Array)T=e.INT;else if(O instanceof Int8Array)T=e.BYTE;else if(O instanceof Uint8Array)T=e.UNSIGNED_BYTE;else if(O instanceof Uint8ClampedArray)T=e.UNSIGNED_BYTE;else throw Error("THREE.WebGLAttributes: Unsupported buffer data format: "+O);return{buffer:b,type:T,bytesPerElement:O.BYTES_PER_ELEMENT,version:D.version,size:_}}function i(D,P,O){const{array:U,updateRanges:_}=P;e.bindBuffer(O,D);if(_.length===0)e.bufferSubData(O,0,U);else{_.sort(d);let b=0;for(let T=1;T<_.length;T++){const G=_[b],c=_[T];if(c.start<=G.start+G.count+1)G.count=Math.max(G.count,c.start+c.count-G.start);else{++b;_[b]=c}}_.length=b+1;for(let T=0,G=_.length;T<G;T++){const c=_[T];e.bufferSubData(O,c.start*U.BYTES_PER_ELEMENT,U,c.start,c.count)}P.clearUpdateRanges()}P.onUploadCallback()}function d(D,P){return D.start-P.start}function s(D){if(D.isInterleavedBufferAttribute)D=D.data;return n.get(D)}function u(D){if(D.isInterleavedBufferAttribute)D=D.data;const P=n.get(D);if(P){e.deleteBuffer(P.buffer);n.delete(D)}}function E(D,P){if(D.isInterleavedBufferAttribute)D=D.data;if(D.isGLBufferAttribute){const U=n.get(D);if(!U||U.version<D.version)n.set(D,{buffer:D.buffer,type:D.type,bytesPerElement:D.elementSize,version:D.version});return}const O=n.get(D);if(O===void 0)n.set(D,t(D,P));else if(O.version<D.version){if(O.size!==D.array.byteLength)throw Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");i(O.buffer,D,P);O.version=D.version}}return{get:s,remove:u,update:E}}var Jn=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,jn=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,ei=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,ti=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,ni=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,ii=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,ri=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	#if defined( STANDARD )
		reflectedLight.indirectDiffuse *= computeMultiBounceOcclusion( ambientOcclusion, material.diffuseContribution );
	#else
		reflectedLight.indirectDiffuse *= ambientOcclusion;
	#endif
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= computeSpecularOcclusion( saturate( dot( geometryClearcoatNormal, geometryViewDir ) ), ambientOcclusion, material.clearcoatRoughness );
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		float specularOcclusion = computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
		reflectedLight.indirectSpecular *= computeMultiBounceOcclusion( specularOcclusion, material.specularColorBlended );
	#endif
#endif`,ai=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,oi=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec4 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 );
	}
#endif`,si=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,li=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,ci=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,fi=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,di=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,ui=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,pi=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,hi=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,mi=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,_i=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,gi=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,vi=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,Si=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,Ei=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
	vColor *= color;
#elif defined( USE_COLOR )
	vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
	vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
#endif`,Mi=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
#define inverseTransformDirection transformDirectionByInverseViewMatrix
vec3 transformNormalByInverseViewMatrix( in vec3 normal, in mat4 viewMatrix ) {
	return normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
}
vec3 transformDirectionByInverseViewMatrix( in vec3 dir, in mat4 viewMatrix ) {
	return normalize( ( vec4( dir, 0.0 ) * viewMatrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,xi=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
#endif`,Ti=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,Ai=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,Ri=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,bi=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,Ci="gl_FragColor = linearToOutputTexel( gl_FragColor );",Li=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,Pi=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * reflectVec );
		#ifdef ENVMAP_BLENDING_MULTIPLY
			outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_MIX )
			outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_ADD )
			outgoingLight += envColor.xyz * specularStrength * reflectivity;
		#endif
	#endif
#endif`,Di=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform mat3 envMapRotation;
	uniform samplerCube envMap;
	#ifdef ENVMAP_TYPE_PMREM
		float roughnessToMip( const in float roughness ) {
			float r = clamp( roughness, 0.0, 1.0 );
			return ENVMAP_MAX_LOD * r * ( 2.0 - r );
		}
	#endif
#endif`,wi=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,Ui=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,Ni=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,Ii=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,yi=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,Fi=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,Oi=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,Bi=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( textureLod( gradientMap, coord, 0.0 ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,Gi=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,Hi=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,Vi=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,Wi=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_SUN_LIGHTS > 0
	struct SunLight {
		vec3 direction;
		vec3 color;
	};
	uniform SunLight sunLights[ NUM_SUN_LIGHTS ];
	void getSunLightInfo( const in SunLight sunLight, out IncidentLight light ) {
		light.color = sunLight.color;
		light.direction = sunLight.direction;
		light.visible = true;
	}
#endif
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
	vec3 getHemisphereLightRadiance( const in HemisphereLight hemiLight, const in vec3 radianceVec, const in float roughness ) {
		float alpha = pow2( roughness );
		float t = 2.0 * alpha / ( 1.0 + alpha );
		float dotRL = dot( radianceVec, hemiLight.direction );
		float pixelHalfWidth = 0.5 * length( vec2( dFdx( dotRL ), dFdy( dotRL ) ) );
		float lobeWidth2 = pow2( t ) * ( 1.0 - pow2( dotRL ) );
		float upper = sqrt( pow2( dotRL + pixelHalfWidth ) + lobeWidth2 );
		float lower = sqrt( pow2( dotRL - pixelHalfWidth ) + lobeWidth2 );
		float hemiSpecularWeight = saturate( dotRL / max( upper + lower, 2e-4 ) + 0.5 );
		return mix( hemiLight.groundColor, hemiLight.skyColor, hemiSpecularWeight ) * RECIPROCAL_PI;
	}
#endif
vec3 getIndirectLightRadiance( const in vec3 lookupVec, const in vec3 lookupNormal, const in float roughness ) {
	vec3 radiance = getAmbientLightIrradiance( ambientLightColor ) * RECIPROCAL_PI;
	#if ( NUM_HEMI_LIGHTS > 0 )
		vec3 radianceVec = normalize( mix( lookupVec, lookupNormal, pow4( roughness ) ) );
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			radiance += getHemisphereLightRadiance( hemisphereLights[ i ], radianceVec, roughness );
		}
		#pragma unroll_loop_end
	#endif
	return radiance;
}
#include <lightprobes_pars_fragment>`,ki=`#ifdef USE_ANISOTROPY
	vec3 getAnisotropyBentNormal( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
		vec3 bentNormal = cross( bitangent, viewDir );
		bentNormal = normalize( cross( bentNormal, bitangent ) );
		return normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
	}
#endif
#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_PMREM
			vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
			vec4 envMapColor = textureLod( envMap, envMapRotation * worldNormal, ENVMAP_MAX_LOD );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_PMREM
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
			vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_RETROREFLECTION
		vec3 getIBLRetroRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
			#ifdef ENVMAP_TYPE_PMREM
				vec3 retroVec = normalize( mix( viewDir, normal, pow4( roughness ) ) );
				retroVec = transformDirectionByInverseViewMatrix( retroVec, viewMatrix );
				vec4 envMapColor = textureLod( envMap, envMapRotation * retroVec, roughnessToMip( roughness ) );
				return envMapColor.rgb * envMapIntensity;
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_PMREM
				return getIBLRadiance( viewDir, getAnisotropyBentNormal( viewDir, normal, roughness, bitangent, anisotropy ), roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
		#ifdef USE_RETROREFLECTION
			vec3 getIBLAnisotropyRetroRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
				#ifdef ENVMAP_TYPE_PMREM
					return getIBLRetroRadiance( viewDir, getAnisotropyBentNormal( viewDir, normal, roughness, bitangent, anisotropy ), roughness );
				#else
					return vec3( 0.0 );
				#endif
			}
		#endif
	#endif
#endif`,zi=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,Xi=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,qi=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,Ki=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,Yi=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.diffuseContribution = diffuseColor.rgb * ( 1.0 - metalnessFactor );
material.metalness = metalnessFactor;
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.045 );
material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef USE_DIFFUSE_ROUGHNESS
	float diffuseRoughnessFactor = diffuseRoughness;
	#ifdef USE_DIFFUSE_ROUGHNESSMAP
		diffuseRoughnessFactor *= texture2D( diffuseRoughnessMap, vDiffuseRoughnessMapUv ).r;
	#endif
	material.diffuseRoughness = saturate( diffuseRoughnessFactor );
#endif
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor;
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = vec3( 0.04 );
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.045 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_RETROREFLECTION
	material.retroreflectivity = retroreflectivity;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.0001, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,Zi=`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	vec3 diffuseContribution;
	vec3 specularColor;
	vec3 specularColorBlended;
	float roughness;
	float metalness;
	float specularF90;
	float dispersion;
	vec2 dfg;
	vec3 multiScatteringCompensation;
	#ifdef USE_DIFFUSE_ROUGHNESS
		float diffuseRoughness;
	#endif
	#ifdef USE_RETROREFLECTION
		float retroreflectivity;
	#endif
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0Dielectric;
		vec3 iridescenceF0Metallic;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
#ifdef USE_DIFFUSE_ROUGHNESS
	const float EON_EPSILON = 1e-7;
	float FON_DirectionalAlbedo( const in float mu, const in float roughness, const in float A ) {
		float muComp = 1.0 - mu;
		float gOverPi = muComp * ( 0.0571085289 + muComp * ( 0.491881867 + muComp * ( - 0.332181442 + muComp * 0.0714429953 ) ) );
		return A * ( 1.0 + roughness * gOverPi );
	}
	vec3 BRDF_EON( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 diffuseColor, const in float roughness ) {
		vec3 rho = saturate( diffuseColor );
		if ( roughness <= EON_EPSILON ) return BRDF_Lambert( rho );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float s = dot( lightDir, viewDir ) - dotNL * dotNV;
		float sOverT = ( s > 0.0 ) ? s / max( max( dotNL, dotNV ), EON_EPSILON ) : s;
		float A = 1.0 / ( 1.0 + ( 0.5 - 2.0 / ( 3.0 * PI ) ) * roughness );
		vec3 singleScatter = rho * RECIPROCAL_PI * A * ( 1.0 + roughness * sOverT );
		float averageAlbedo = A * ( 1.0 + ( 2.0 / 3.0 - 28.0 / ( 15.0 * PI ) ) * roughness );
		float albedoV = FON_DirectionalAlbedo( dotNV, roughness, A );
		float albedoL = FON_DirectionalAlbedo( dotNL, roughness, A );
		vec3 rhoMultiScatter = rho * rho * averageAlbedo / max( vec3( EON_EPSILON ), vec3( 1.0 ) - rho * ( 1.0 - averageAlbedo ) );
		vec3 multiScatter = rhoMultiScatter * RECIPROCAL_PI
			* max( EON_EPSILON, 1.0 - albedoV )
			* max( EON_EPSILON, 1.0 - albedoL )
			/ max( EON_EPSILON, 1.0 - averageAlbedo );
		return singleScatter + multiScatter;
	}
	vec3 EON_DirectionalAlbedo( const in vec3 diffuseColor, const in float roughness, const in float dotNV ) {
		vec3 rho = saturate( diffuseColor );
		if ( roughness <= EON_EPSILON ) return rho;
		float A = 1.0 / ( 1.0 + ( 0.5 - 2.0 / ( 3.0 * PI ) ) * roughness );
		float directionalAlbedo = FON_DirectionalAlbedo( dotNV, roughness, A );
		float averageAlbedo = A * ( 1.0 + ( 2.0 / 3.0 - 28.0 / ( 15.0 * PI ) ) * roughness );
		vec3 rhoMultiScatter = rho * rho * averageAlbedo / max( vec3( EON_EPSILON ), vec3( 1.0 ) - rho * ( 1.0 - averageAlbedo ) );
		return rho * directionalAlbedo + rhoMultiScatter * ( 1.0 - directionalAlbedo );
	}
#endif
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		return 0.5 / max( gv + gl, EPSILON );
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = max( material.clearcoatRoughness, 0.045 );
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColorBlended;
	float f90 = material.specularF90;
	float roughness = max( material.roughness, 0.045 );
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float alphaT = max( material.alphaT, alpha );
		float V = V_GGX_SmithCorrelated_Anisotropic( alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float rInv = 1.0 / ( roughness + 0.1 );
	float a = -1.9362 + 1.0678 * roughness + 0.4573 * r2 - 0.8469 * rInv;
	float b = -0.6014 + 0.5538 * roughness - 0.4670 * r2 - 0.1255 * rInv;
	float DG = exp( a * dotNV + b );
	return saturate( DG );
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = textureLod( dfgLUT, vec2( roughness, dotNV ), 0.0 ).rg;
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec2 fab, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec2 fab, const in vec3 specularColor, const in float specularF90, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = textureLod( ltc_1, uv, 0.0 );
		vec4 t2 = textureLod( ltc_2, uv, 0.0 );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColorBlended * t2.x + ( material.specularF90 - material.specularColorBlended ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseContribution * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
		#ifdef USE_CLEARCOAT
			vec3 Ncc = geometryClearcoatNormal;
			vec2 uvClearcoat = LTC_Uv( Ncc, viewDir, material.clearcoatRoughness );
			vec4 t1Clearcoat = textureLod( ltc_1, uvClearcoat, 0.0 );
			vec4 t2Clearcoat = textureLod( ltc_2, uvClearcoat, 0.0 );
			mat3 mInvClearcoat = mat3(
				vec3( t1Clearcoat.x, 0, t1Clearcoat.y ),
				vec3(             0, 1,             0 ),
				vec3( t1Clearcoat.z, 0, t1Clearcoat.w )
			);
			vec3 fresnelClearcoat = material.clearcoatF0 * t2Clearcoat.x + ( material.clearcoatF90 - material.clearcoatF0 ) * t2Clearcoat.y;
			clearcoatSpecularDirect += lightColor * fresnelClearcoat * LTC_Evaluate( Ncc, viewDir, position, mInvClearcoat, rectCoords );
		#endif
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
 
 		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
 
 		float sheenAlbedoV = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
 		float sheenAlbedoL = IBLSheenBRDF( geometryNormal, directLight.direction, material.sheenRoughness );
 
 		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * max( sheenAlbedoV, sheenAlbedoL );
 
 		irradiance *= sheenEnergyComp;
 
 	#endif
	vec3 specularBRDF = BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	#ifdef USE_RETROREFLECTION
		vec3 retroViewDir = reflect( - geometryViewDir, geometryNormal );
		vec3 retroSpecularBRDF = BRDF_GGX( directLight.direction, retroViewDir, geometryNormal, material );
		specularBRDF = mix( specularBRDF, retroSpecularBRDF, saturate( material.retroreflectivity ) );
	#endif
	reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;
	vec3 halfDir = normalize( directLight.direction + geometryViewDir );
	float dotVH = saturate( dot( geometryViewDir, halfDir ) );
	vec3 F = F_Schlick( material.specularColor, material.specularF90, dotVH );
	#ifdef USE_RETROREFLECTION
		vec3 retroHalfDir = normalize( directLight.direction + retroViewDir );
		float dotRetroVH = saturate( dot( retroViewDir, retroHalfDir ) );
		vec3 retroF = F_Schlick( material.specularColor, material.specularF90, dotRetroVH );
		F = mix( F, retroF, saturate( material.retroreflectivity ) );
	#endif
	#ifdef USE_DIFFUSE_ROUGHNESS
		vec3 diffuseBRDF = BRDF_EON( directLight.direction, geometryViewDir, geometryNormal, material.diffuseColor, material.diffuseRoughness ) * ( 1.0 - material.metalness );
	#else
		vec3 diffuseBRDF = BRDF_Lambert( material.diffuseContribution );
	#endif
	reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( material.dfg, material.specularColor, material.specularF90, material.iridescence, material.iridescenceF0Dielectric, singleScattering, multiScattering );
	#else
		computeMultiscattering( material.dfg, material.specularColor, material.specularF90, singleScattering, multiScattering );
	#endif
	#ifdef USE_DIFFUSE_ROUGHNESS
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		vec3 diffuseAlbedo = EON_DirectionalAlbedo( material.diffuseColor, material.diffuseRoughness, dotNV ) * ( 1.0 - material.metalness );
		vec3 diffuse = irradiance * RECIPROCAL_PI * diffuseAlbedo * ( 1.0 - singleScattering - multiScattering );
	#else
		vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution ) * ( 1.0 - singleScattering - multiScattering );
	#endif
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		sheenSpecularIndirect += irradiance * material.sheenColor * sheenAlbedo * RECIPROCAL_PI;
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		diffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectDiffuse += diffuse;
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	vec3 singleScatteringDielectric = vec3( 0.0 );
	vec3 multiScatteringDielectric = vec3( 0.0 );
	vec3 singleScatteringMetallic = vec3( 0.0 );
	vec3 multiScatteringMetallic = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( material.dfg, material.specularColor, material.specularF90, material.iridescence, material.iridescenceF0Dielectric, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscatteringIridescence( material.dfg, material.diffuseColor, material.specularF90, material.iridescence, material.iridescenceF0Metallic, singleScatteringMetallic, multiScatteringMetallic );
	#else
		computeMultiscattering( material.dfg, material.specularColor, material.specularF90, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscattering( material.dfg, material.diffuseColor, material.specularF90, singleScatteringMetallic, multiScatteringMetallic );
	#endif
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );
	vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
	vec3 indirectSpecular = radiance * ( singleScattering + multiScattering );
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		indirectSpecular *= sheenEnergyComp;
	#endif
	reflectedLight.indirectSpecular += indirectSpecular;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}
vec3 computeMultiBounceOcclusion( const in float visibility, const in vec3 albedo ) {
	vec3 a = 2.0404 * albedo - 0.3324;
	vec3 b = - 4.7951 * albedo + 0.6417;
	vec3 c = 2.7552 * albedo + 0.6903;
	return max( vec3( visibility ), ( ( visibility * a + b ) * visibility + c ) * visibility );
}`,$i=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		vec3 iridescenceFresnelDielectric = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		vec3 iridescenceFresnelMetallic = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.diffuseColor );
		material.iridescenceFresnel = mix( iridescenceFresnelDielectric, iridescenceFresnelMetallic, material.metalness );
		material.iridescenceF0Dielectric = Schlick_to_F0( iridescenceFresnelDielectric, 1.0, dotNVi );
		material.iridescenceF0Metallic = Schlick_to_F0( iridescenceFresnelMetallic, 1.0, dotNVi );
	}
#endif
#ifdef STANDARD
	float dotNVms = saturate( dot( geometryNormal, geometryViewDir ) );
	material.dfg = textureLod( dfgLUT, vec2( material.roughness, dotNVms ), 0.0 ).rg;
	#if ( NUM_SUN_LIGHTS > 0 || NUM_DIR_LIGHTS > 0 || NUM_POINT_LIGHTS > 0 || NUM_SPOT_LIGHTS > 0 )
		float EssMs = material.dfg.x + material.dfg.y;
		material.multiScatteringCompensation = 1.0 + material.specularColorBlended * ( 1.0 / EssMs - 1.0 );
	#endif
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS ) && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SUN_LIGHTS > 0 ) && defined( RE_Direct )
	SunLight sunLight;
	#if defined( USE_SHADOWMAP ) && NUM_SUN_LIGHT_SHADOWS > 0
	SunLightShadow sunLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SUN_LIGHTS; i ++ ) {
		sunLight = sunLights[ i ];
		getSunLightInfo( sunLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SUN_LIGHT_SHADOWS )
		sunLightShadow = sunLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getSunShadow( sunShadowMap[ i ], sunLightShadow, UNROLLED_LOOP_INDEX ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_LIGHT_PROBE_GRIDS > 0
		vec3 probeWorldPos = ( ( vec4( geometryPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
		vec3 probeWorldNormal = transformNormalByInverseViewMatrix( geometryNormal, viewMatrix );
		int probeGrid = - 1;
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_LIGHT_PROBE_GRIDS; i ++ ) {
			if ( isInsideLightProbeGrid( probeWorldPos, probeWorldNormal, probesMin[ i ], probesMax[ i ], probesResolution[ i ] ) ) probeGrid = UNROLLED_LOOP_INDEX;
		}
		#pragma unroll_loop_end
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_LIGHT_PROBE_GRIDS; i ++ ) {
			if ( probeGrid == UNROLLED_LOOP_INDEX ) irradiance += getLightProbeGridIrradiance( probesSH[ i ], probesMin[ i ], probesMax[ i ], probesResolution[ i ], probeWorldPos, probeWorldNormal ) * probesIntensity[ i ];
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		vec3 radianceNormal = getAnisotropyBentNormal( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		vec3 radianceNormal = geometryNormal;
	#endif
	vec3 radiance = getIndirectLightRadiance( reflect( - geometryViewDir, radianceNormal ), radianceNormal, material.roughness );
	#ifdef USE_RETROREFLECTION
		radiance = mix( radiance, getIndirectLightRadiance( geometryViewDir, radianceNormal, material.roughness ), saturate( material.retroreflectivity ) );
	#endif
	vec3 clearcoatRadiance = vec3( 0.0 );
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIndirectLightRadiance( reflect( - geometryViewDir, geometryClearcoatNormal ), geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,Qi=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_PMREM )
		#if defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG )
			irradiance += getIBLIrradiance( geometryNormal );
		#endif
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		vec3 iblRadiance = getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		vec3 iblRadiance = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_RETROREFLECTION
		#ifdef USE_ANISOTROPY
			vec3 retroIBLRadiance = getIBLAnisotropyRetroRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
		#else
			vec3 retroIBLRadiance = getIBLRetroRadiance( geometryViewDir, geometryNormal, material.roughness );
		#endif
		iblRadiance = mix( iblRadiance, retroIBLRadiance, saturate( material.retroreflectivity ) );
	#endif
	radiance += iblRadiance;
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,Ji=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,ji=`#if NUM_LIGHT_PROBE_GRIDS > 0
uniform highp sampler3D probesSH[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesMin[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesMax[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesResolution[ NUM_LIGHT_PROBE_GRIDS ];
uniform float probesIntensity[ NUM_LIGHT_PROBE_GRIDS ];
bool isInsideLightProbeGrid( vec3 worldPos, vec3 worldNormal, vec3 probesMin, vec3 probesMax, vec3 probesResolution ) {
	vec3 spacing = ( probesMax - probesMin ) / probesResolution;
	vec3 samplePos = worldPos + worldNormal * spacing * 0.5 * step( 1.5, probesResolution );
	vec3 margin = spacing * 0.01;
	return all( greaterThanEqual( samplePos, probesMin - margin ) ) && all( lessThanEqual( samplePos, probesMax + margin ) );
}
vec3 getLightProbeGridIrradiance( highp sampler3D probesSH, vec3 probesMin, vec3 probesMax, vec3 probesResolution, vec3 worldPos, vec3 worldNormal ) {
	vec3 res = probesResolution;
	vec3 gridRange = probesMax - probesMin;
	vec3 probeSpacing = gridRange / res;
	vec3 samplePos = worldPos + worldNormal * probeSpacing * 0.5;
	vec3 uvw = clamp( ( samplePos - probesMin ) / gridRange, 0.5 / res, 1.0 - 0.5 / res );
	float nz          = res.z;
	float paddedSlices = nz + 2.0;
	float atlasDepth  = 7.0 * paddedSlices;
	float uvZBase     = uvw.z * nz + 1.0;
	vec4 s0 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase                       ) / atlasDepth ), 0.0 );
	vec4 s1 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase +       paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s2 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 2.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s3 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 3.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s4 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 4.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s5 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 5.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s6 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 6.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec3 c0 = s0.xyz;
	vec3 c1 = vec3( s0.w, s1.xy );
	vec3 c2 = vec3( s1.zw, s2.x );
	vec3 c3 = s2.yzw;
	vec3 c4 = s3.xyz;
	vec3 c5 = vec3( s3.w, s4.xy );
	vec3 c6 = vec3( s4.zw, s5.x );
	vec3 c7 = s5.yzw;
	vec3 c8 = s6.xyz;
	float x = worldNormal.x, y = worldNormal.y, z = worldNormal.z;
	vec3 result = c0 * 0.886227;
	result += c1 * 2.0 * 0.511664 * y;
	result += c2 * 2.0 * 0.511664 * z;
	result += c3 * 2.0 * 0.511664 * x;
	result += c4 * 2.0 * 0.429043 * x * y;
	result += c5 * 2.0 * 0.429043 * y * z;
	result += c6 * ( 0.743125 * z * z - 0.247708 );
	result += c7 * 2.0 * 0.429043 * x * z;
	result += c8 * 0.429043 * ( x * x - y * y );
	return max( result, vec3( 0.0 ) );
}
#endif`,er=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,tr=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,nr=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,ir=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,rr=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,ar=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,or=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,sr=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,lr=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,cr=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,fr=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,dr=`#if defined( USE_MORPHCOLORS )
	#if defined( USE_COLOR_ALPHA )
		vColor *= morphTargetBaseInfluence;
	#elif defined( USE_COLOR )
		vColor.rgb *= morphTargetBaseInfluence;
	#endif
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor.rgb += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,ur=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,pr=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,hr=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,mr=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#ifdef DOUBLE_SIDED
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#ifdef DOUBLE_SIDED
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,_r=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#if defined( USE_PACKED_NORMALMAP )
		mapN = vec3( mapN.xy, sqrt( saturate( 1.0 - dot( mapN.xy, mapN.xy ) ) ) );
	#endif
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,gr=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,vr=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Sr=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
		#ifdef FLIP_SIDED
			vBitangent = - vBitangent;
		#endif
	#endif
#endif`,Er=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Mr=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,xr=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,Tr=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,Ar=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,Rr=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,br=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	#ifdef USE_REVERSED_DEPTH_BUFFER
	
		return depth * ( far - near ) - far;
	#else
		return depth * ( near - far ) - near;
	#endif
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	
	#ifdef USE_REVERSED_DEPTH_BUFFER
		return ( near * far ) / ( ( near - far ) * depth - near );
	#else
		return ( near * far ) / ( ( far - near ) * depth - far );
	#endif
}`,Cr=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,Lr=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,Pr=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,Dr=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,wr=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,Ur=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,Nr=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
		#define SUN_LIGHT_CASCADES 2
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow sunShadowMap[ NUM_SUN_LIGHT_SHADOWS ];
		#else
			uniform sampler2D sunShadowMap[ NUM_SUN_LIGHT_SHADOWS ];
		#endif
		uniform mat4 sunShadowMatrix[ NUM_SUN_LIGHT_SHADOWS * SUN_LIGHT_CASCADES ];
		uniform vec4 sunShadowCascade[ NUM_SUN_LIGHT_SHADOWS * SUN_LIGHT_CASCADES ];
		varying vec4 vSunShadowWorldPosition;
		varying vec3 vSunShadowWorldNormal;
		struct SunLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SunLightShadow sunLightShadows[ NUM_SUN_LIGHT_SHADOWS ];
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#else
			uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#endif
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#else
			uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#endif
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform samplerCubeShadow pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#elif defined( SHADOWMAP_TYPE_BASIC )
			uniform samplerCube pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#endif
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float interleavedGradientNoise( vec2 position ) {
			return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );
		}
		vec2 vogelDiskSample( int sampleIndex, int samplesCount, float phi ) {
			const float goldenAngle = 2.399963229728653;
			float r = sqrt( ( float( sampleIndex ) + 0.5 ) / float( samplesCount ) );
			float theta = float( sampleIndex ) * goldenAngle + phi;
			return vec2( cos( theta ), sin( theta ) ) * r;
		}
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float getShadow( sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
				vec2 radius = shadowRadius * texelSize;
				float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
				shadow = (
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 0, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 1, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 2, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 3, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 4, 5, phi ) * radius, shadowCoord.z ) )
				) * 0.2;
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#elif defined( SHADOWMAP_TYPE_VSM )
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 distribution = textureLod( shadowMap, shadowCoord.xy, 0.0 ).rg;
				float mean = distribution.x;
				float variance = distribution.y * distribution.y;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					float hard_shadow = step( mean, shadowCoord.z );
				#else
					float hard_shadow = step( shadowCoord.z, mean );
				#endif
				
				if ( hard_shadow == 1.0 ) {
					shadow = 1.0;
				} else {
					variance = max( variance, 0.0000001 );
					float d = shadowCoord.z - mean;
					float p_max = variance / ( variance + d * d );
					p_max = clamp( ( p_max - 0.3 ) / 0.65, 0.0, 1.0 );
					shadow = max( hard_shadow, p_max );
				}
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#else
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				float depth = textureLod( shadowMap, shadowCoord.xy, 0.0 ).r;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					shadow = step( depth, shadowCoord.z );
				#else
					shadow = step( shadowCoord.z, depth );
				#endif
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#endif
	#if NUM_SUN_LIGHT_SHADOWS > 0
		float getSunShadow(
			#if defined( SHADOWMAP_TYPE_PCF )
				sampler2DShadow shadowMap,
			#else
				sampler2D shadowMap,
			#endif
			SunLightShadow sunLightShadow,
			int shadowIndex
		) {
			vec4 shadowWorldPosition = vec4( vSunShadowWorldPosition.xyz + vSunShadowWorldNormal * sunLightShadow.shadowNormalBias, 1.0 );
			float viewDepth = vSunShadowWorldPosition.w;
			int cascadeOffset = shadowIndex * SUN_LIGHT_CASCADES;
			float shadow = 1.0;
			for ( int i = SUN_LIGHT_CASCADES - 1; i >= 0; i -- ) {
				vec4 cascade = sunShadowCascade[ cascadeOffset + i ];
				if ( viewDepth >= cascade.x && viewDepth < cascade.y ) {
					float cascadeShadow = getShadow(
						shadowMap,
						sunLightShadow.shadowMapSize,
						sunLightShadow.shadowIntensity,
						sunLightShadow.shadowBias,
						sunLightShadow.shadowRadius,
						sunShadowMatrix[ cascadeOffset + i ] * shadowWorldPosition
					);
					shadow = mix( cascadeShadow, shadow, smoothstep( cascade.z, cascade.y, viewDepth ) );
				}
			}
			return shadow;
		}
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	#if defined( SHADOWMAP_TYPE_PCF )
	float getPointShadow( samplerCubeShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 bd3D = normalize( lightToPosition );
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float lightDistance = length( lightToPosition );
			float depthRange = shadowCameraFar - shadowCameraNear;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				float depthA = - shadowCameraNear / depthRange - shadowBias;
				float depthB = shadowCameraNear * shadowCameraFar / ( depthRange * lightDistance );
			#else
				float depthA = shadowCameraFar / depthRange + shadowBias;
				float depthB = - shadowCameraNear * shadowCameraFar / ( depthRange * lightDistance );
			#endif
			float texelSize = shadowRadius / shadowMapSize.x;
			vec3 absDir = abs( bd3D );
			vec3 tangent = absDir.x > absDir.z ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 );
			tangent = normalize( cross( bd3D, tangent ) );
			vec3 bitangent = cross( bd3D, tangent );
			float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
			shadow = 0.0;
			for ( int i = 0; i < 5; i ++ ) {
				vec2 offset = vogelDiskSample( i, 5, phi );
				vec3 direction = bd3D + ( tangent * offset.x + bitangent * offset.y ) * texelSize;
				vec3 absDirection = abs( direction );
				float dp = depthA + depthB / max( max( absDirection.x, absDirection.y ), absDirection.z );
				shadow += texture( shadowMap, vec4( direction, dp ) );
			}
			shadow *= 0.2;
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#elif defined( SHADOWMAP_TYPE_BASIC )
	float getPointShadow( samplerCube shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			float depth = textureLod( shadowMap, bd3D, 0.0 ).r;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				depth = 1.0 - depth;
			#endif
			shadow = step( dp, depth );
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#endif
	#endif
#endif`,Ir=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
		varying vec4 vSunShadowWorldPosition;
		varying vec3 vSunShadowWorldNormal;
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,yr=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_SUN_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	#ifdef HAS_NORMAL
		vec3 shadowWorldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
	#else
		vec3 shadowWorldNormal = vec3( 0.0 );
	#endif
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_SUN_LIGHT_SHADOWS > 0
		vSunShadowWorldPosition = vec4( worldPosition.xyz, - mvPosition.z );
		vSunShadowWorldNormal = shadowWorldNormal;
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,Fr=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
	SunLightShadow sunLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SUN_LIGHT_SHADOWS; i ++ ) {
		sunLight = sunLightShadows[ i ];
		shadow *= receiveShadow ? getSunShadow( sunShadowMap[ i ], sunLight, UNROLLED_LOOP_INDEX ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0 && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,Or=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,Br=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,Gr=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,Hr=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,Vr=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,Wr=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,kr=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,zr=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,Xr=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = transformNormalByInverseViewMatrix( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseContribution, material.specularColorBlended, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,qr=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,Kr=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	varying vec2 vDiffuseRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Yr=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	uniform mat3 diffuseRoughnessMapTransform;
	varying vec2 vDiffuseRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Zr=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	vDiffuseRoughnessMapUv = ( diffuseRoughnessMapTransform * vec3( DIFFUSE_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,$r=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const Qr=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Jr=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,jr=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,ea=`uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <envmap_common_pars_fragment>
#ifndef ENVMAP_TYPE_PMREM
vec3 cubeDirection( int axis, float side, vec2 uv ) {
	vec3 d = vec3( 2.0 * uv - 1.0, side );
	return axis == 0 ? d.zxy : axis == 1 ? d.yzx : d;
}
vec4 sampleBlurred( vec3 direction ) {
	vec3 a = abs( direction );
	int axis = a.x > a.z && a.x > a.y ? 0 : a.z > a.y ? 2 : 1;
	vec3 d = direction / max( max( a.x, a.y ), a.z );
	float side = d[ axis ];
	vec2 uv = 0.5 * ( axis == 0 ? d.yz : axis == 1 ? d.zx : d.xy ) + 0.5;
	float size = float( textureSize( envMap, 0 ).x );
	vec2 p = uv * size - 0.5;
	vec2 i = floor( p );
	vec2 f = p - i;
	vec2 s1 = ( 1.0 + f * ( 3.0 + f * ( 3.0 - 2.0 * f ) ) ) / 6.0;
	vec2 s0 = 1.0 - s1;
	vec2 q = 1.0 - f;
	vec2 t0 = ( i + 0.5 - q * q * q / ( 6.0 * s0 ) ) / size;
	vec2 t1 = ( i + 1.5 + f * f * f / ( 6.0 * s1 ) ) / size;
	return mix(
		mix( textureCube( envMap, cubeDirection( axis, side, t0 ) ), textureCube( envMap, cubeDirection( axis, side, vec2( t1.x, t0.y ) ) ), s1.x ),
		mix( textureCube( envMap, cubeDirection( axis, side, vec2( t0.x, t1.y ) ) ), textureCube( envMap, cubeDirection( axis, side, t1 ) ), s1.x ),
		s1.y
	);
}
#endif
void main() {
	#ifdef ENVMAP_TYPE_PMREM
		vec4 texColor = textureLod( envMap, backgroundRotation * vWorldDirection, roughnessToMip( backgroundBlurriness ) );
	#else
		vec3 direction = backgroundRotation * vWorldDirection;
		vec4 texColor;
		if ( backgroundBlurriness > 0.0 ) {
			texColor = sampleBlurred( direction );
		} else {
			texColor = textureCube( envMap, direction );
		}
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,ta=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,na=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,ia=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,ra=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,aa=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,oa=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = vec4( dist, 0.0, 0.0, 1.0 );
}`,sa=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,la=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,ca=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,fa=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,da=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,ua=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,pa=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,ha=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ma=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,_a=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ga=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,va=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Sa=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Ea=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Ma=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,xa=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DIFFUSE_ROUGHNESS
	uniform float diffuseRoughness;
	#ifdef USE_DIFFUSE_ROUGHNESSMAP
		uniform sampler2D diffuseRoughnessMap;
	#endif
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_RETROREFLECTION
	uniform float retroreflectivity;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
 
		outgoingLight = outgoingLight + sheenSpecularDirect + sheenSpecularIndirect;
 
 	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Ta=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Aa=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Ra=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,ba=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Ca=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,La=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Pa=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Da=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,ShaderChunk={alphahash_fragment:Jn,alphahash_pars_fragment:jn,alphamap_fragment:ei,alphamap_pars_fragment:ti,alphatest_fragment:ni,alphatest_pars_fragment:ii,aomap_fragment:ri,aomap_pars_fragment:ai,batching_pars_vertex:oi,batching_vertex:si,begin_vertex:li,beginnormal_vertex:ci,bsdfs:fi,iridescence_fragment:di,bumpmap_pars_fragment:ui,clipping_planes_fragment:pi,clipping_planes_pars_fragment:hi,clipping_planes_pars_vertex:mi,clipping_planes_vertex:_i,color_fragment:gi,color_pars_fragment:vi,color_pars_vertex:Si,color_vertex:Ei,common:Mi,defaultnormal_vertex:xi,displacementmap_pars_vertex:Ti,displacementmap_vertex:Ai,emissivemap_fragment:Ri,emissivemap_pars_fragment:bi,colorspace_fragment:Ci,colorspace_pars_fragment:Li,envmap_fragment:Pi,envmap_common_pars_fragment:Di,envmap_pars_fragment:wi,envmap_pars_vertex:Ui,envmap_physical_pars_fragment:ki,envmap_vertex:Ni,fog_vertex:Ii,fog_pars_vertex:yi,fog_fragment:Fi,fog_pars_fragment:Oi,gradientmap_pars_fragment:Bi,lightmap_pars_fragment:Gi,lights_lambert_fragment:Hi,lights_lambert_pars_fragment:Vi,lights_pars_begin:Wi,lights_toon_fragment:zi,lights_toon_pars_fragment:Xi,lights_phong_fragment:qi,lights_phong_pars_fragment:Ki,lights_physical_fragment:Yi,lights_physical_pars_fragment:Zi,lights_fragment_begin:$i,lights_fragment_maps:Qi,lights_fragment_end:Ji,lightprobes_pars_fragment:ji,logdepthbuf_fragment:er,logdepthbuf_pars_fragment:tr,logdepthbuf_pars_vertex:nr,logdepthbuf_vertex:ir,map_fragment:rr,map_pars_fragment:ar,map_particle_fragment:or,map_particle_pars_fragment:sr,metalnessmap_fragment:lr,metalnessmap_pars_fragment:cr,morphinstance_vertex:fr,morphcolor_vertex:dr,morphnormal_vertex:ur,morphtarget_pars_vertex:pr,morphtarget_vertex:hr,normal_fragment_begin:mr,normal_fragment_maps:_r,normal_pars_fragment:gr,normal_pars_vertex:vr,normal_vertex:Sr,normalmap_pars_fragment:Er,clearcoat_normal_fragment_begin:Mr,clearcoat_normal_fragment_maps:xr,clearcoat_pars_fragment:Tr,iridescence_pars_fragment:Ar,opaque_fragment:Rr,packing:br,premultiplied_alpha_fragment:Cr,project_vertex:Lr,dithering_fragment:Pr,dithering_pars_fragment:Dr,roughnessmap_fragment:wr,roughnessmap_pars_fragment:Ur,shadowmap_pars_fragment:Nr,shadowmap_pars_vertex:Ir,shadowmap_vertex:yr,shadowmask_pars_fragment:Fr,skinbase_vertex:Or,skinning_pars_vertex:Br,skinning_vertex:Gr,skinnormal_vertex:Hr,specularmap_fragment:Vr,specularmap_pars_fragment:Wr,tonemapping_fragment:kr,tonemapping_pars_fragment:zr,transmission_fragment:Xr,transmission_pars_fragment:qr,uv_pars_fragment:Kr,uv_pars_vertex:Yr,uv_vertex:Zr,worldpos_vertex:$r,background_vert:Qr,background_frag:Jr,backgroundCube_vert:jr,backgroundCube_frag:ea,cube_vert:ta,cube_frag:na,depth_vert:ia,depth_frag:ra,distance_vert:aa,distance_frag:oa,equirect_vert:sa,equirect_frag:la,linedashed_vert:ca,linedashed_frag:fa,meshbasic_vert:da,meshbasic_frag:ua,meshlambert_vert:pa,meshlambert_frag:ha,meshmatcap_vert:ma,meshmatcap_frag:_a,meshnormal_vert:ga,meshnormal_frag:va,meshphong_vert:Sa,meshphong_frag:Ea,meshphysical_vert:Ma,meshphysical_frag:xa,meshtoon_vert:Ta,meshtoon_frag:Aa,points_vert:Ra,points_frag:ba,shadow_vert:Ca,shadow_frag:La,sprite_vert:Pa,sprite_frag:Da};class WebGLCubeRenderTarget extends WebGLRenderTarget{constructor(e=1,n={}){super(e,e,n);this.isWebGLCubeRenderTarget=!0;const t={width:e,height:e,depth:1},i=[t,t,t,t,t,t];this.texture=new CubeTexture(i);this._setTextureOptions(n);this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,n){this.texture.type=n.type;this.texture.colorSpace=n.colorSpace;this.texture.generateMipmaps=n.generateMipmaps;this.texture.minFilter=n.minFilter;this.texture.magFilter=n.magFilter;const t={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},i=new BoxGeometry(5,5,5),d=new ShaderMaterial({name:"CubemapFromEquirect",uniforms:Ot(t.uniforms),vertexShader:t.vertexShader,fragmentShader:t.fragmentShader,side:BackSide,blending:NoBlending});d.uniforms.tEquirect.value=n;const s=new Mesh(i,d),u=n.minFilter;if(n.minFilter===LinearMipmapLinearFilter)n.minFilter=LinearFilter;new CubeCamera(1,10,this).update(e,s);n.minFilter=u;s.geometry.dispose();s.material.dispose();return this}clear(e,n=!0,t=!0,i=!0){const d=e.getRenderTarget();for(let s=0;s<6;s++){e.setRenderTarget(this,s);e.clear(n,t,i)}e.setRenderTarget(d)}}class Wt{constructor(e,n){this._renderer=e;this._name=n;this._cubeCamera=new CubeCamera(1,10,null);this._boxMesh=new Mesh(new BoxGeometry(5,5,5),null);this._cubemapMaterial=null;this._equirectMaterial=null}fromTexture(e,n){let t;if(e.mapping===CubeReflectionMapping||e.mapping===CubeRefractionMapping){if(this._cubemapMaterial===null)this._cubemapMaterial=rn(this._name);t=this._cubemapMaterial;t.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1}else{if(this._equirectMaterial===null)this._equirectMaterial=nn(this._name);t=this._equirectMaterial}t.uniforms.envMap.value=e;this.render(n,0,t);return n}render(e,n,t){const i=this._boxMesh,d=this._cubeCamera;i.material=t;d.renderTarget=e;d.activeMipmapLevel=n;const s=e.width>>n;e.viewport.set(0,0,s,s);d.update(this._renderer,i);e.viewport.set(0,0,e.width,e.height)}compileCubemapShader(){if(this._cubemapMaterial===null){this._cubemapMaterial=rn(this._name);this._compileMaterial(this._cubemapMaterial)}}compileEquirectangularShader(){if(this._equirectMaterial===null){this._equirectMaterial=nn(this._name);this._compileMaterial(this._equirectMaterial)}}dispose(){if(this._cubemapMaterial!==null)this._cubemapMaterial.dispose();if(this._equirectMaterial!==null)this._equirectMaterial.dispose();this._boxMesh.geometry.dispose()}_compileMaterial(e){this._boxMesh.material=e;this._renderer.compile(this._boxMesh,this._cubeCamera.children[0])}}function Dt(e,n,t){return new WebGLCubeRenderTarget(e,{minFilter:LinearMipmapLinearFilter,generateMipmaps:n,type:HalfFloatType,colorSpace:LinearSRGBColorSpace,depthBuffer:t})}function xt(e,n,t){return new ShaderMaterial({name:e,uniforms:n,vertexShader:ShaderChunk.cube_vert,fragmentShader:t,side:BackSide,blending:NoBlending,depthTest:!1,depthWrite:!1})}function nn(e){return xt(e+"EquirectangularToCubemap",{envMap:{value:null}},`

		varying vec3 vWorldDirection;

		uniform sampler2D envMap;

		#include <common>

		void main() {

			// Average four subpixel samples to preserve small, bright features.
			vec3 direction = normalize( vWorldDirection );
			vec3 dx = dFdx( direction ) * 0.25;
			vec3 dy = dFdy( direction ) * 0.25;

			vec3 color = textureLod( envMap, equirectUv( normalize( direction - dx - dy ) ), 0.0 ).rgb;
			color += textureLod( envMap, equirectUv( normalize( direction + dx - dy ) ), 0.0 ).rgb;
			color += textureLod( envMap, equirectUv( normalize( direction - dx + dy ) ), 0.0 ).rgb;
			color += textureLod( envMap, equirectUv( normalize( direction + dx + dy ) ), 0.0 ).rgb;
			gl_FragColor = vec4( color * 0.25, 1.0 );

		}
	`)}function rn(e){return xt(e+"CubemapToCubemap",{envMap:{value:null},flipEnvMap:{value:-1}},`

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float flipEnvMap;

		void main() {

			gl_FragColor = vec4( textureLod( envMap, vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ), 0.0 ).rgb, 1.0 );

		}
	`)}const wa=256,an=256,Ua=512;class In{constructor(e){this._cubeMapGenerator=new Wt(e,"BackgroundBlur");this._sourceTarget=null;this._blurMaterial=null}fromTexture(e,n,t=null){const i=n*9-1,d=(i<0?Math.max(i+1,0):Math.pow(2,i))/64,s=Math.min(Math.max(Bt(6/d),16),wa),u=Math.min(2*s,an),E=2/u,D=2/s,P=Math.max(Math.sqrt(Math.max(d*d-D*D/3-E*E/6,0)),0.25*D);if(t!==null&&t.width!==s){t.dispose();t=null}if(t===null){t=Dt(s,!1,!1);t.texture.minFilter=LinearFilter}const O=this._getSourceTarget(e);if(this._blurMaterial===null)this._blurMaterial=Na();const U=this._blurMaterial.uniforms;U.envMap.value=O.texture;U.falloff.value=-0.5/(P*P);U.level.value=Math.log2(O.width/u);U.sourceSize.value=u;U.radius.value=s>16?Math.ceil(4*P/E):0;this._cubeMapGenerator.render(t,0,this._blurMaterial);return t}dispose(){if(this._sourceTarget!==null)this._sourceTarget.dispose();if(this._blurMaterial!==null)this._blurMaterial.dispose();this._cubeMapGenerator.dispose()}_getSourceTarget(e){const n=e.image,i=e.mapping===CubeReflectionMapping||e.mapping===CubeRefractionMapping?n[0].width||n[0].image.width:n.width/8,d=Math.min(Math.max(Bt(i),an),Ua);if(this._sourceTarget!==null&&this._sourceTarget.width!==d){this._sourceTarget.dispose();this._sourceTarget=null}if(this._sourceTarget===null)this._sourceTarget=Dt(d,!0,!1);this._cubeMapGenerator.fromTexture(e,this._sourceTarget);return this._sourceTarget}}function Na(){return xt("BackgroundBlur",{envMap:{value:null},falloff:{value:0},level:{value:0},sourceSize:{value:0},radius:{value:0}},`

		#include <common>

		uniform samplerCube envMap;
		uniform float falloff;
		uniform float level;
		uniform int sourceSize;
		uniform int radius;

		varying vec3 vWorldDirection;

		// The texels of a cube map get smaller towards the edges of a face.
		// Taps read a coarser level there, so that they do not skip texels.
		vec3 sampleSource( vec3 tap ) {

			vec3 a = abs( tap );

			float m = max( a.x, max( a.y, a.z ) );

			return textureLod( envMap, tap, m < 1.0 ? level - 2.0 * log2( m ) : level ).rgb;

		}

		void main() {

			vec3 direction = normalize( vWorldDirection );
			float spacing = 2.0 / float( sourceSize );
			vec3 color = vec3( 0.0 );
			float weightSum = 0.0;

			if ( radius > 0 ) {

				vec3 up = abs( direction.z ) < 0.999 ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
				vec3 tangent = normalize( cross( up, direction ) );
				vec3 bitangent = cross( direction, tangent );

				// Weight tangent-plane taps by angular Gaussian and solid angle.
				// Uniform bounds prevent loop unrolling.
				int radius2 = radius * radius;

				for ( int i = - radius; i <= radius; i ++ ) {

					int jMax = int( sqrt( float( radius2 - i * i ) + 0.5 ) );
					float ox = float( i ) * spacing;
					vec3 row = direction + ox * tangent;

					for ( int j = 0; j <= jMax; j ++ ) {

						float oy = float( j ) * spacing;
						float r2 = ox * ox + oy * oy;
						float theta = atan( sqrt( r2 ) );
						float invR = inversesqrt( 1.0 + r2 );
						float weight = exp( falloff * theta * theta ) * invR * invR * invR;
						vec3 dy = oy * bitangent;

						color += weight * sampleSource( row + dy );
						weightSum += weight;

						// Mirrored taps share Gaussian and solid angle weights.
						if ( j > 0 ) {

							color += weight * sampleSource( row - dy );
							weightSum += weight;

						}

					}

				}

			} else {

				// Wide blurs pair every texel of the source with its antipode.
				for ( int axis = 0; axis < 3; axis ++ ) {

					for ( int y = 0; y < sourceSize; y ++ ) {

						for ( int x = 0; x < sourceSize; x ++ ) {

							vec2 st = ( vec2( float( x ), float( y ) ) + 0.5 ) * spacing - 1.0;

							vec3 d = axis == 0 ? vec3( 1.0, st ) : axis == 1 ? vec3( st.x, 1.0, st.y ) : vec3( st, 1.0 );
							float r2 = dot( d, d );
							float solidAngle = inversesqrt( r2 * r2 * r2 );
							float theta = acos( clamp( dot( direction, d * inversesqrt( r2 ) ), - 1.0, 1.0 ) );
							float weight = exp( falloff * theta * theta ) * solidAngle;

							color += weight * textureLod( envMap, d, level ).rgb;
							weightSum += weight;

							theta = PI - theta;
							weight = exp( falloff * theta * theta ) * solidAngle;

							color += weight * textureLod( envMap, - d, level ).rgb;
							weightSum += weight;

						}

					}

				}

			}

			gl_FragColor = vec4( color / weightSum, 1.0 );

		}
	`)}const UniformsLib={common:{diffuse:{value:new Color(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new Matrix3},alphaMap:{value:null},alphaMapTransform:{value:new Matrix3},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new Matrix3}},envmap:{envMap:{value:null},envMapRotation:{value:new Matrix3},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:0.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new Matrix3}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new Matrix3}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new Matrix3},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new Matrix3},normalScale:{value:new Vector2(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new Matrix3},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new Matrix3}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new Matrix3}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new Matrix3}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:0.00025},fogNear:{value:1},fogFar:{value:2000},fogColor:{value:new Color(16777215)}},lights:{ambientLightColor:{value:[]},sunLights:{value:[],properties:{direction:{},color:{}}},sunLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},sunShadowMatrix:{value:[]},sunShadowCascade:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null},probesSH:{value:[]},probesMin:{value:[]},probesMax:{value:[]},probesResolution:{value:[]},probesIntensity:{value:[]}},points:{diffuse:{value:new Color(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new Matrix3},alphaTest:{value:0},uvTransform:{value:new Matrix3}},sprite:{diffuse:{value:new Color(16777215)},opacity:{value:1},center:{value:new Vector2(0.5,0.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new Matrix3},alphaMap:{value:null},alphaMapTransform:{value:new Matrix3},alphaTest:{value:0}}},ShaderLib={basic:{uniforms:ct([UniformsLib.common,UniformsLib.specularmap,UniformsLib.envmap,UniformsLib.aomap,UniformsLib.lightmap,UniformsLib.fog]),vertexShader:ShaderChunk.meshbasic_vert,fragmentShader:ShaderChunk.meshbasic_frag},lambert:{uniforms:ct([UniformsLib.common,UniformsLib.specularmap,UniformsLib.envmap,UniformsLib.aomap,UniformsLib.lightmap,UniformsLib.emissivemap,UniformsLib.bumpmap,UniformsLib.normalmap,UniformsLib.displacementmap,UniformsLib.fog,UniformsLib.lights,{emissive:{value:new Color(0)},envMapIntensity:{value:1}}]),vertexShader:ShaderChunk.meshlambert_vert,fragmentShader:ShaderChunk.meshlambert_frag},phong:{uniforms:ct([UniformsLib.common,UniformsLib.specularmap,UniformsLib.envmap,UniformsLib.aomap,UniformsLib.lightmap,UniformsLib.emissivemap,UniformsLib.bumpmap,UniformsLib.normalmap,UniformsLib.displacementmap,UniformsLib.fog,UniformsLib.lights,{emissive:{value:new Color(0)},specular:{value:new Color(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:ShaderChunk.meshphong_vert,fragmentShader:ShaderChunk.meshphong_frag},standard:{uniforms:ct([UniformsLib.common,UniformsLib.envmap,UniformsLib.aomap,UniformsLib.lightmap,UniformsLib.emissivemap,UniformsLib.bumpmap,UniformsLib.normalmap,UniformsLib.displacementmap,UniformsLib.roughnessmap,UniformsLib.metalnessmap,UniformsLib.fog,UniformsLib.lights,{emissive:{value:new Color(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:ShaderChunk.meshphysical_vert,fragmentShader:ShaderChunk.meshphysical_frag},toon:{uniforms:ct([UniformsLib.common,UniformsLib.aomap,UniformsLib.lightmap,UniformsLib.emissivemap,UniformsLib.bumpmap,UniformsLib.normalmap,UniformsLib.displacementmap,UniformsLib.gradientmap,UniformsLib.fog,UniformsLib.lights,{emissive:{value:new Color(0)}}]),vertexShader:ShaderChunk.meshtoon_vert,fragmentShader:ShaderChunk.meshtoon_frag},matcap:{uniforms:ct([UniformsLib.common,UniformsLib.bumpmap,UniformsLib.normalmap,UniformsLib.displacementmap,UniformsLib.fog,{matcap:{value:null}}]),vertexShader:ShaderChunk.meshmatcap_vert,fragmentShader:ShaderChunk.meshmatcap_frag},points:{uniforms:ct([UniformsLib.points,UniformsLib.fog]),vertexShader:ShaderChunk.points_vert,fragmentShader:ShaderChunk.points_frag},dashed:{uniforms:ct([UniformsLib.common,UniformsLib.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:ShaderChunk.linedashed_vert,fragmentShader:ShaderChunk.linedashed_frag},depth:{uniforms:ct([UniformsLib.common,UniformsLib.displacementmap]),vertexShader:ShaderChunk.depth_vert,fragmentShader:ShaderChunk.depth_frag},normal:{uniforms:ct([UniformsLib.common,UniformsLib.bumpmap,UniformsLib.normalmap,UniformsLib.displacementmap,{opacity:{value:1}}]),vertexShader:ShaderChunk.meshnormal_vert,fragmentShader:ShaderChunk.meshnormal_frag},sprite:{uniforms:ct([UniformsLib.sprite,UniformsLib.fog]),vertexShader:ShaderChunk.sprite_vert,fragmentShader:ShaderChunk.sprite_frag},background:{uniforms:{uvTransform:{value:new Matrix3},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:ShaderChunk.background_vert,fragmentShader:ShaderChunk.background_frag},backgroundCube:{uniforms:{envMap:{value:null},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new Matrix3}},vertexShader:ShaderChunk.backgroundCube_vert,fragmentShader:ShaderChunk.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:ShaderChunk.cube_vert,fragmentShader:ShaderChunk.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:ShaderChunk.equirect_vert,fragmentShader:ShaderChunk.equirect_frag},distance:{uniforms:ct([UniformsLib.common,UniformsLib.displacementmap,{referencePosition:{value:new Vector3},nearDistance:{value:1},farDistance:{value:1000}}]),vertexShader:ShaderChunk.distance_vert,fragmentShader:ShaderChunk.distance_frag},shadow:{uniforms:ct([UniformsLib.lights,UniformsLib.fog,{color:{value:new Color(0)},opacity:{value:1}}]),vertexShader:ShaderChunk.shadow_vert,fragmentShader:ShaderChunk.shadow_frag}};ShaderLib.physical={uniforms:ct([ShaderLib.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new Matrix3},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new Matrix3},clearcoatNormalScale:{value:new Vector2(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new Matrix3},diffuseRoughness:{value:0},diffuseRoughnessMap:{value:null},diffuseRoughnessMapTransform:{value:new Matrix3},dispersion:{value:0},retroreflectivity:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new Matrix3},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new Matrix3},sheen:{value:0},sheenColor:{value:new Color(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new Matrix3},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new Matrix3},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new Matrix3},transmissionSamplerSize:{value:new Vector2},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new Matrix3},attenuationDistance:{value:0},attenuationColor:{value:new Color(0)},specularColor:{value:new Color(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new Matrix3},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new Matrix3},anisotropyVector:{value:new Vector2},anisotropyMap:{value:null},anisotropyMapTransform:{value:new Matrix3}}]),vertexShader:ShaderChunk.meshphysical_vert,fragmentShader:ShaderChunk.meshphysical_frag};const wt={r:0,b:0,g:0},Ia=new Matrix4,on=new Matrix3;on.set(-1,0,0,0,1,0,0,0,1);function ya(e,n,t,i,d,s){const u=new Color(0);let E=d===!0?0:1,D,P,O=null,U=0,_=null,b=new WeakMap,T=null;function G(x){let v=x.isScene===!0?x.background:null;if(v&&v.isTexture){const r=v.mapping;if((r===CubeReflectionMapping||r===CubeRefractionMapping||r===EquirectangularReflectionMapping||r===EquirectangularRefractionMapping)&&x.backgroundBlurriness>0&&v.isPMREMTexture===!1)v=c(x);else v=n.get(v)}return v}function c(x){const v=x.background;let r=b.get(x);if(r===void 0){r={texture:null,version:0,blurriness:0,renderTarget:null,onTextureDispose:function(){r.texture.removeEventListener("dispose",r.onTextureDispose);r.texture=null;r.renderTarget.dispose();r.renderTarget=null}};b.set(x,r)}const p=x.backgroundBlurriness;if(r.texture!==v||r.version!==v.pmremVersion||r.blurriness!==p){const L=v.image;if(!(L&&(v.isCubeTexture===!0?L.length===6&&L.includes(void 0)===!1:L.height>0)))return null;if(T===null)T=new In(e);r.renderTarget=T.fromTexture(v,p,r.renderTarget);if(r.texture!==v){if(r.texture!==null)r.texture.removeEventListener("dispose",r.onTextureDispose);v.addEventListener("dispose",r.onTextureDispose);r.texture=v}r.version=v.pmremVersion;r.blurriness=p}return r.renderTarget.texture}function l(x){let v=!1;const r=G(x);if(r===null)y(u,E);else if(r&&r.isColor){y(r,1);v=!0}const p=e.xr.getEnvironmentBlendMode();if(p==="additive")t.buffers.color.setClear(0,0,0,1,s);else if(p==="alpha-blend")t.buffers.color.setClear(0,0,0,0,s);if(e.autoClear||v){t.buffers.depth.setTest(!0);t.buffers.depth.setMask(!0);t.buffers.color.setMask(!0);e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil)}}function M(x,v){const r=G(v);if(r&&r.isCubeTexture){if(P===void 0){P=new Mesh(new BoxGeometry(1,1,1),new ShaderMaterial({name:"BackgroundCubeMaterial",uniforms:Ot(ShaderLib.backgroundCube.uniforms),vertexShader:ShaderLib.backgroundCube.vertexShader,fragmentShader:ShaderLib.backgroundCube.fragmentShader,side:BackSide,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1}));P.geometry.deleteAttribute("normal");P.geometry.deleteAttribute("uv");P.onBeforeRender=function(p,L,V){this.matrixWorld.copyPosition(V.matrixWorld)};Object.defineProperty(P.material,"envMap",{get:function(){return this.uniforms.envMap.value}});i.update(P)}P.material.uniforms.envMap.value=r;P.material.uniforms.backgroundBlurriness.value=v.backgroundBlurriness;P.material.uniforms.backgroundIntensity.value=v.backgroundIntensity;P.material.uniforms.backgroundRotation.value.setFromMatrix4(Ia.makeRotationFromEuler(v.backgroundRotation)).transpose();if(r.isRenderTargetTexture===!1)P.material.uniforms.backgroundRotation.value.premultiply(on);P.material.toneMapped=ColorManagement.getTransfer(r.colorSpace)!==SRGBTransfer;if(O!==r||U!==r.version||_!==e.toneMapping){P.material.needsUpdate=!0;O=r;U=r.version;_=e.toneMapping}P.layers.enableAll();x.unshift(P,P.geometry,P.material,0,0,null)}else if(r&&r.isTexture){if(D===void 0){D=new Mesh(new PlaneGeometry(2,2),new ShaderMaterial({name:"BackgroundMaterial",uniforms:Ot(ShaderLib.background.uniforms),vertexShader:ShaderLib.background.vertexShader,fragmentShader:ShaderLib.background.fragmentShader,side:FrontSide,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1}));D.geometry.deleteAttribute("normal");Object.defineProperty(D.material,"map",{get:function(){return this.uniforms.t2D.value}});i.update(D)}D.material.uniforms.t2D.value=r;D.material.uniforms.backgroundIntensity.value=v.backgroundIntensity;D.material.toneMapped=ColorManagement.getTransfer(r.colorSpace)!==SRGBTransfer;if(r.matrixAutoUpdate===!0)r.updateMatrix();D.material.uniforms.uvTransform.value.copy(r.matrix);if(O!==r||U!==r.version||_!==e.toneMapping){D.material.needsUpdate=!0;O=r;U=r.version;_=e.toneMapping}D.layers.enableAll();x.unshift(D,D.geometry,D.material,0,0,null)}}function y(x,v){x.getRGB(wt,jt(e));t.buffers.color.setClear(wt.r,wt.g,wt.b,v,s)}function S(){if(P!==void 0){P.geometry.dispose();P.material.dispose();P=void 0}if(D!==void 0){D.geometry.dispose();D.material.dispose();D=void 0}b=new WeakMap;if(T!==null){T.dispose();T=null}}return{getClearColor:function(){return u},setClearColor:function(x,v=1){u.set(x);E=v;y(u,E)},getClearAlpha:function(){return E},setClearAlpha:function(x){E=x;y(u,E)},render:l,addToRenderList:M,dispose:S}}function Fa(e,n){const t=e.getParameter(e.MAX_VERTEX_ATTRIBS),i={},d=_(null);let s=d,u=!1;function E(w,X,B,W,Y){let j=!1;const I=U(w,W,B,X);if(s!==I){s=I;P(s.object)}j=b(w,W,B,Y);if(j)T(w,W,B,Y);if(Y!==null)n.update(Y,e.ELEMENT_ARRAY_BUFFER);if(j||u){u=!1;S(w,X,B,W);if(Y!==null)e.bindBuffer(e.ELEMENT_ARRAY_BUFFER,n.get(Y).buffer)}}function D(){return e.createVertexArray()}function P(w){return e.bindVertexArray(w)}function O(w){return e.deleteVertexArray(w)}function U(w,X,B,W){const Y=W.wireframe===!0;let j=i[X.id];if(j===void 0){j={};i[X.id]=j}const I=w.isInstancedMesh===!0?w.id:0;let ae=j[I];if(ae===void 0){ae={};j[I]=ae}let K=ae[B.id];if(K===void 0){K={};ae[B.id]=K}let J=K[Y];if(J===void 0){J=_(D());K[Y]=J}return J}function _(w){const X=[],B=[],W=[];for(let Y=0;Y<t;Y++){X[Y]=0;B[Y]=0;W[Y]=0}return{geometry:null,program:null,wireframe:!1,newAttributes:X,enabledAttributes:B,attributeDivisors:W,object:w,attributes:{},index:null}}function b(w,X,B,W){const Y=s.attributes,j=X.attributes;let I=0;const ae=B.getAttributes();for(const K in ae)if(ae[K].location>=0){const Ae=Y[K];let Ee=j[K];if(Ee===void 0){if(K==="instanceMatrix"&&w.instanceMatrix)Ee=w.instanceMatrix;if(K==="instanceColor"&&w.instanceColor)Ee=w.instanceColor}if(Ae===void 0)return!0;if(Ae.attribute!==Ee)return!0;if(Ee&&Ae.data!==Ee.data)return!0;I++}if(s.attributesNum!==I)return!0;if(s.index!==W)return!0;return!1}function T(w,X,B,W){const Y={},j=X.attributes;let I=0;const ae=B.getAttributes();for(const K in ae)if(ae[K].location>=0){let Ae=j[K];if(Ae===void 0){if(K==="instanceMatrix"&&w.instanceMatrix)Ae=w.instanceMatrix;if(K==="instanceColor"&&w.instanceColor)Ae=w.instanceColor}const Ee={};Ee.attribute=Ae;if(Ae&&Ae.data)Ee.data=Ae.data;Y[K]=Ee;I++}s.attributes=Y;s.attributesNum=I;s.index=W}function G(){const w=s.newAttributes;for(let X=0,B=w.length;X<B;X++)w[X]=0}function c(w){l(w,0)}function l(w,X){const B=s.newAttributes,W=s.enabledAttributes,Y=s.attributeDivisors;B[w]=1;if(W[w]===0){e.enableVertexAttribArray(w);W[w]=1}if(Y[w]!==X){e.vertexAttribDivisor(w,X);Y[w]=X}}function M(){const w=s.newAttributes,X=s.enabledAttributes;for(let B=0,W=X.length;B<W;B++)if(X[B]!==w[B]){e.disableVertexAttribArray(B);X[B]=0}}function y(w,X,B,W,Y,j,I){if(I===!0)e.vertexAttribIPointer(w,X,B,Y,j);else e.vertexAttribPointer(w,X,B,W,Y,j)}function S(w,X,B,W){G();const Y=W.attributes,j=B.getAttributes(),I=X.defaultAttributeValues;for(const ae in j){const K=j[ae];if(K.location>=0){let J=Y[ae];if(J===void 0){if(ae==="instanceMatrix"&&w.instanceMatrix)J=w.instanceMatrix;if(ae==="instanceColor"&&w.instanceColor)J=w.instanceColor}if(J!==void 0){const Ae=J.normalized,Ee=J.itemSize,Q=n.get(J);if(Q===void 0)continue;const{buffer:ie,type:ve,bytesPerElement:Re}=Q,Le=ve===e.INT||ve===e.UNSIGNED_INT||J.gpuType===IntType;if(J.isInterleavedBufferAttribute){const Me=J.data,Xe=Me.isInterleavedBuffer===!0?Me.stride:Me.itemSize,ye=J.offset;if(Me.isInstancedInterleavedBuffer||Me.isInstancedBufferAttribute){for(let Ne=0;Ne<K.locationSize;Ne++)l(K.location+Ne,Me.meshPerAttribute);if(w.isInstancedMesh!==!0&&W._maxInstanceCount===void 0)W._maxInstanceCount=Me.meshPerAttribute*Me.count}else for(let Ne=0;Ne<K.locationSize;Ne++)c(K.location+Ne);e.bindBuffer(e.ARRAY_BUFFER,ie);for(let Ne=0;Ne<K.locationSize;Ne++)y(K.location+Ne,Ee/K.locationSize,ve,Ae,Xe*Re,(ye+Ee/K.locationSize*Ne)*Re,Le)}else{if(J.isInstancedBufferAttribute){for(let Me=0;Me<K.locationSize;Me++)l(K.location+Me,J.meshPerAttribute);if(w.isInstancedMesh!==!0&&W._maxInstanceCount===void 0)W._maxInstanceCount=J.meshPerAttribute*J.count}else for(let Me=0;Me<K.locationSize;Me++)c(K.location+Me);e.bindBuffer(e.ARRAY_BUFFER,ie);for(let Me=0;Me<K.locationSize;Me++)y(K.location+Me,Ee/K.locationSize,ve,Ae,Ee*Re,Ee/K.locationSize*Me*Re,Le)}}else if(I!==void 0){const Ae=I[ae];if(Ae!==void 0)switch(Ae.length){case 2:e.vertexAttrib2fv(K.location,Ae);break;case 3:e.vertexAttrib3fv(K.location,Ae);break;case 4:e.vertexAttrib4fv(K.location,Ae);break;default:e.vertexAttrib1fv(K.location,Ae)}}}}M()}function x(){L();for(const w in i){const X=i[w];for(const B in X){const W=X[B];for(const Y in W){const j=W[Y];for(const I in j){O(j[I].object);delete j[I]}delete W[Y]}}delete i[w]}}function v(w){if(i[w.id]===void 0)return;const X=i[w.id];for(const B in X){const W=X[B];for(const Y in W){const j=W[Y];for(const I in j){O(j[I].object);delete j[I]}delete W[Y]}}delete i[w.id]}function r(w){for(const X in i){const B=i[X];for(const W in B){const Y=B[W];if(Y[w.id]===void 0)continue;const j=Y[w.id];for(const I in j){O(j[I].object);delete j[I]}delete Y[w.id]}}}function p(w){for(const X in i){const B=i[X],W=w.isInstancedMesh===!0?w.id:0,Y=B[W];if(Y===void 0)continue;for(const j in Y){const I=Y[j];for(const ae in I){O(I[ae].object);delete I[ae]}delete Y[j]}delete B[W];if(Object.keys(B).length===0)delete i[X]}}function L(){V();u=!0;if(s===d)return;s=d;P(s.object)}function V(){d.geometry=null;d.program=null;d.wireframe=!1}return{setup:E,reset:L,resetDefaultState:V,dispose:x,releaseStatesOfGeometry:v,releaseStatesOfObject:p,releaseStatesOfProgram:r,initAttributes:G,enableAttribute:c,disableUnusedAttributes:M}}function Oa(e,n,t){let i;function d(D){i=D}function s(D,P){e.drawArrays(i,D,P);t.update(P,i,1)}function u(D,P,O){if(O===0)return;e.drawArraysInstanced(i,D,P,O);t.update(P,i,O)}function E(D,P,O){if(O===0)return;n.get("WEBGL_multi_draw").multiDrawArraysWEBGL(i,D,0,P,0,O);let _=0;for(let b=0;b<O;b++)_+=P[b];t.update(_,i,1)}this.setMode=d;this.render=s;this.renderInstances=u;this.renderMultiDraw=E}function Ba(e,n,t,i){let d;function s(){if(d!==void 0)return d;if(n.has("EXT_texture_filter_anisotropic")===!0){const r=n.get("EXT_texture_filter_anisotropic");d=e.getParameter(r.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else d=0;return d}function u(r){if(r!==RGBAFormat&&i.convert(r)!==e.getParameter(e.IMPLEMENTATION_COLOR_READ_FORMAT))return!1;return!0}function E(r){const p=r===HalfFloatType&&(n.has("EXT_color_buffer_half_float")||n.has("EXT_color_buffer_float"));if(r!==UnsignedByteType&&r!==FloatType&&!p&&i.convert(r)!==e.getParameter(e.IMPLEMENTATION_COLOR_READ_TYPE))return!1;return!0}function D(r){if(r==="highp"){if(e.getShaderPrecisionFormat(e.VERTEX_SHADER,e.HIGH_FLOAT).precision>0&&e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.HIGH_FLOAT).precision>0)return"highp";r="mediump"}if(r==="mediump"){if(e.getShaderPrecisionFormat(e.VERTEX_SHADER,e.MEDIUM_FLOAT).precision>0&&e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.MEDIUM_FLOAT).precision>0)return"mediump"}return"lowp"}let P=t.precision!==void 0?t.precision:"highp";const O=D(P);if(O!==P){warn("WebGLRenderer:",P,"not supported, using",O,"instead.");P=O}const U=t.reversedDepthBuffer===!0&&n.has("EXT_clip_control"),_=t.logarithmicDepthBuffer===!0&&U===!1;if(t.reversedDepthBuffer===!0&&U===!1)warn("WebGLRenderer: Unable to use reversed depth buffer due to missing EXT_clip_control extension. Fallback to default depth buffer.");if(t.logarithmicDepthBuffer===!0&&U===!0)warn("WebGLRenderer: Logarithmic depth buffer is ignored when reversed depth buffer is enabled.");const b=e.getParameter(e.MAX_TEXTURE_IMAGE_UNITS),T=e.getParameter(e.MAX_VERTEX_TEXTURE_IMAGE_UNITS),G=e.getParameter(e.MAX_TEXTURE_SIZE),c=e.getParameter(e.MAX_CUBE_MAP_TEXTURE_SIZE),l=e.getParameter(e.MAX_VERTEX_ATTRIBS),M=e.getParameter(e.MAX_VERTEX_UNIFORM_VECTORS),y=e.getParameter(e.MAX_VARYING_VECTORS),S=e.getParameter(e.MAX_FRAGMENT_UNIFORM_VECTORS),x=e.getParameter(e.MAX_SAMPLES),v=e.getParameter(e.SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:s,getMaxPrecision:D,textureFormatReadable:u,textureTypeReadable:E,precision:P,logarithmicDepthBuffer:_,reversedDepthBuffer:U,maxTextures:b,maxVertexTextures:T,maxTextureSize:G,maxCubemapSize:c,maxAttributes:l,maxVertexUniforms:M,maxVaryings:y,maxFragmentUniforms:S,maxSamples:x,samples:v}}function Ga(e){const n=this;let t=null,i=0,d=!1,s=!1;const u=new Plane,E=new Matrix3,D={value:null,needsUpdate:!1};this.uniform=D;this.numPlanes=0;this.numIntersection=0;this.init=function(U,_){const b=U.length!==0||_||i!==0||d;d=_;i=U.length;return b};this.beginShadows=function(){s=!0;O(null)};this.endShadows=function(){s=!1};this.setGlobalState=function(U,_){t=O(U,_,0)};this.setState=function(U,_,b){const{clippingPlanes:T,clipIntersection:G,clipShadows:c}=U,l=e.get(U);if(!d||T===null||T.length===0||s&&!c)if(s)O(null);else P();else{const M=s?0:i,y=M*4;let S=l.clippingState||null;D.value=S;S=O(T,_,y,b);for(let x=0;x!==y;++x)S[x]=t[x];l.clippingState=S;this.numIntersection=G?this.numPlanes:0;this.numPlanes+=M}};function P(){if(D.value!==t){D.value=t;D.needsUpdate=i>0}n.numPlanes=i;n.numIntersection=0}function O(U,_,b,T){const G=U!==null?U.length:0;let c=null;if(G!==0){c=D.value;if(T!==!0||c===null){const l=b+G*4,M=_.matrixWorldInverse;E.getNormalMatrix(M);if(c===null||c.length<l)c=new Float32Array(l);for(let y=0,S=b;y!==G;++y,S+=4){u.copy(U[y]).applyMatrix4(M,E);u.normal.toArray(c,S);c[S+3]=u.constant}}D.value=c;D.needsUpdate=!0}n.numPlanes=G;n.numIntersection=0;return c}}const sn=256,Ha=3,Va=20,ln=256,cn=16,Wa=3,ka=new Vector3,za=new Color;class PMREMGenerator{constructor(e){this._renderer=e;this._cubeSize=0;this._sourceTarget=null;this._cubeMapGenerator=new Wt(e,"PMREM");this._blurMaterial=null;this._ggxMaterial=null;this._integrationMaterial=null}fromScene(e,n=0,t=0.1,i=100,d={}){const{size:s=256,position:u=ka}=d,E=this._renderer;this._setSize(s);const D=this._allocateTarget(),P=this._getSourceTarget(!0);if(n>0)P.texture.mipmapsAutoUpdate=!1;const{autoClear:O,autoClearColor:U,autoClearDepth:_,autoClearStencil:b}=E,T=e.background;E.autoClear=!0;E.autoClearColor=!0;E.autoClearDepth=!0;E.autoClearStencil=!0;if(T===null)e.background=E.getClearColor(za);const G=new CubeCamera(t,i,P);G.position.copy(u);G.update(E,e);E.autoClear=O;E.autoClearColor=U;E.autoClearDepth=_;E.autoClearStencil=b;e.background=T;if(n>0){P.texture.mipmapsAutoUpdate=!0;this._blur(D,n)}this._applyPMREM(D);return D}fromEquirectangular(e,n=null){return this._fromTexture(e,n)}fromCubemap(e,n=null){return this._fromTexture(e,n)}compileCubemapShader(){this._cubeMapGenerator.compileCubemapShader()}compileEquirectangularShader(){this._cubeMapGenerator.compileEquirectangularShader()}dispose(){if(this._sourceTarget!==null)this._sourceTarget.dispose();if(this._blurMaterial!==null)this._blurMaterial.dispose();if(this._ggxMaterial!==null)this._ggxMaterial.dispose();if(this._integrationMaterial!==null)this._integrationMaterial.dispose();this._cubeMapGenerator.dispose()}static lodToRoughness(e,n){return n>0?1-Math.sqrt(1-e/n):0}_setSize(e){this._cubeSize=Math.max(sn,Bt(e))}_fromTexture(e,n){if(e.mapping===CubeReflectionMapping||e.mapping===CubeRefractionMapping)this._setSize(e.image.length===0?sn:e.image[0].width||e.image[0].image.width);else this._setSize(e.image.width/4);const t=n||this._allocateTarget();this._cubeMapGenerator.fromTexture(e,this._getSourceTarget());this._applyPMREM(t);return t}_allocateTarget(){const e=this._cubeSize,n=Dt(e,!1,!1),t=Math.log2(e)-Ha;for(let i=0;i<=t;i++)n.texture.mipmaps.push({width:e>>i,height:e>>i});n.texture.name="PMREM";n.texture.isPMREMTexture=!0;return n}_getSourceTarget(e=!1){const n=this._cubeSize,t=this._sourceTarget;if(t===null||t.width!==n||e&&t.depthBuffer===!1){if(t!==null)t.dispose();this._sourceTarget=Dt(n,!0,e)}return this._sourceTarget}_applyPMREM(e){if(this._ggxMaterial===null){this._ggxMaterial=Xa();this._integrationMaterial=qa()}const n=this._cubeSize,t=e.texture.mipmaps.length-1,i=this._ggxMaterial.uniforms;i.envMap.value=this._sourceTarget.texture;const d=this._integrationMaterial.uniforms;d.envMap.value=this._sourceTarget.texture;d.sourceLod.value=Math.log2(n/cn);for(let s=0;s<=t;s++){const u=PMREMGenerator.lodToRoughness(s,t);if(s>t-Wa){d.roughness.value=u;this._cubeMapGenerator.render(e,s,this._integrationMaterial)}else{const E=u>0?Math.log2(n)+0.5*Math.log2(6/(ln*Math.pow(u,4)))+0.5:0;i.roughness.value=u;i.lodBias.value=E;this._cubeMapGenerator.render(e,s,this._ggxMaterial)}}}_blur(e,n){if(this._blurMaterial===null)this._blurMaterial=Ka();const t=this._blurMaterial,i=t.uniforms,d=this._sourceTarget;i.sigma.value=Math.min(n,Math.PI)/Math.SQRT2;i.envMap.value=d.texture;this._cubeMapGenerator.render(e,0,t);i.envMap.value=e.texture;this._cubeMapGenerator.render(d,0,t)}}function Xa(){return xt("PMREMGGXConvolution",{envMap:{value:null},roughness:{value:0},lodBias:{value:0}},`

		#define GGX_SAMPLES ${ln}u

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float roughness;
		uniform float lodBias;

		#include <common>

		// Van der Corput radical inverse
		float radicalInverse_VdC( uint bits ) {

			bits = ( bits << 16u ) | ( bits >> 16u );
			bits = ( ( bits & 0x55555555u ) << 1u ) | ( ( bits & 0xAAAAAAAAu ) >> 1u );
			bits = ( ( bits & 0x33333333u ) << 2u ) | ( ( bits & 0xCCCCCCCCu ) >> 2u );
			bits = ( ( bits & 0x0F0F0F0Fu ) << 4u ) | ( ( bits & 0xF0F0F0F0u ) >> 4u );
			bits = ( ( bits & 0x00FF00FFu ) << 8u ) | ( ( bits & 0xFF00FF00u ) >> 8u );
			return float( bits ) * 2.3283064365386963e-10; // / 0x100000000

		}

		// Hammersley sequence
		vec2 hammersley( uint i, uint N ) {

			return vec2( float( i ) / float( N ), radicalInverse_VdC( i ) );

		}

		void main() {

			vec3 N = normalize( vWorldDirection );

			// For very low roughness, just sample the environment directly
			if ( roughness < 0.001 ) {

				gl_FragColor = vec4( textureLod( envMap, N, 0.0 ).rgb, 1.0 );
				return;

			}

			float alpha = roughness * roughness;
			float alpha2 = alpha * alpha;

			// Tangent space basis for VNDF sampling
			vec3 up = abs( N.z ) < 0.999 ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
			vec3 tangent = normalize( cross( up, N ) );
			vec3 bitangent = cross( N, tangent );

			vec3 prefilteredColor = vec3( 0.0 );
			float totalWeight = 0.0;

			for ( uint i = 0u; i < GGX_SAMPLES; i ++ ) {

				vec2 Xi = hammersley( i, GGX_SAMPLES );

				// With V = N, sample the reflected direction directly.
				float invQ = 1.0 / ( 1.0 - Xi.x + alpha2 * Xi.x );
				float NdotL = ( 1.0 - Xi.x - alpha2 * Xi.x ) * invQ;

				if ( NdotL > 0.0 ) {

					float phi = 2.0 * PI * Xi.y;
					float sinTheta = 2.0 * alpha * sqrt( Xi.x * ( 1.0 - Xi.x ) ) * invQ;
					vec3 L = N * NdotL + ( tangent * cos( phi ) + bitangent * sin( phi ) ) * sinTheta;

					// Match the source mip to the sample's solid angle. The terms
					// independent of the sample are precomputed in lodBias.
					float d = alpha2 * invQ;
					float lod = max( log2( d ) + lodBias, 0.0 );

					// Weight by NdotL for the split-sum approximation
					prefilteredColor += textureLod( envMap, L, lod ).rgb * NdotL;
					totalWeight += NdotL;

				}

			}

			gl_FragColor = vec4( prefilteredColor / totalWeight, 1.0 );

		}
	`)}function qa(){return xt("PMREMGGXIntegration",{envMap:{value:null},roughness:{value:0},sourceLod:{value:0},sourceSize:{value:cn}},`

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float roughness;
		uniform float sourceLod;
		uniform int sourceSize;

		void main() {

			vec3 N = normalize( vWorldDirection );

			float alpha = roughness * roughness;
			float alpha2 = alpha * alpha;

			float texelSize = 2.0 / float( sourceSize );

			vec3 prefilteredColor = vec3( 0.0 );
			float totalWeight = 0.0;

			// Pair opposite texels: only the one in N's hemisphere contributes.
			for ( int face = 0; face < 3; face ++ ) {

				for ( int y = 0; y < sourceSize; y ++ ) {

					for ( int x = 0; x < sourceSize; x ++ ) {

						vec2 uv = ( vec2( x, y ) + 0.5 ) * texelSize - 1.0;
						vec3 texelDirection = face == 0 ? vec3( 1.0, uv ) : ( face == 1 ? vec3( uv.x, 1.0, uv.y ) : vec3( uv, 1.0 ) );

						float invDistance = inversesqrt( 1.0 + dot( uv, uv ) );
						float NdotL = dot( N, texelDirection );
						texelDirection *= NdotL < 0.0 ? - 1.0 : 1.0;
						NdotL = abs( NdotL ) * invDistance;

						// With V = N, NdotH squared is ( 1 + NdotL ) / 2. Common factors
						// in the GGX distribution and texel solid angle cancel when normalized.
						float d = 1.0 + alpha2 + ( alpha2 - 1.0 ) * NdotL;
						float weight = NdotL * invDistance * invDistance * invDistance / ( d * d );

						prefilteredColor += textureLod( envMap, texelDirection, sourceLod ).rgb * weight;
						totalWeight += weight;

					}

				}

			}

			gl_FragColor = vec4( prefilteredColor / totalWeight, 1.0 );

		}
	`)}function Ka(){return xt("PMREMSphericalGaussianBlur",{envMap:{value:null},sigma:{value:0}},`

		#define SAMPLES ${Va}
		#define GOLDEN_ANGLE 2.39996322973

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float sigma;

		#include <common>

		void main() {

			vec3 outputDirection = normalize( vWorldDirection );

			vec3 up = abs( outputDirection.z ) < 0.999 ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
			vec3 tangent = normalize( cross( up, outputDirection ) );
			vec3 bitangent = cross( outputDirection, tangent );

			// Truncate the kernel at three standard deviations or at the antipode.
			float thetaMax = min( 3.0 * sigma, PI );
			float truncation = 1.0 - exp( - 0.5 * thetaMax * thetaMax / ( sigma * sigma ) );

			vec3 accumColor = vec3( 0.0 );
			float accumWeight = 0.0;

			for ( int i = 0; i < SAMPLES; i ++ ) {

				// Stratified inverse-CDF sampling of the Gaussian, placed on a golden-angle spiral.
				float stratum = ( float( i ) + 0.5 ) / float( SAMPLES );
				float theta = sigma * sqrt( - 2.0 * log( 1.0 - stratum * truncation ) );
				float phi = float( i ) * GOLDEN_ANGLE;

				vec3 offset = cos( phi ) * tangent + sin( phi ) * bitangent;
				vec3 sampleDirection = cos( theta ) * outputDirection + sin( theta ) * offset;

				// Correct the planar sample density to solid angle.
				float weight = sin( theta ) / theta;

				accumColor += weight * textureLod( envMap, sampleDirection, 0.0 ).rgb;
				accumWeight += weight;

			}

			gl_FragColor = vec4( accumColor / accumWeight, 1.0 );

		}
	`)}function Ya(e){let n=new WeakMap,t=new WeakMap,i=null;function d(_,b=!1){if(_===null||_===void 0)return null;if(b)return u(_);return s(_)}function s(_){if(_&&_.isTexture){const b=_.mapping;if(b===EquirectangularReflectionMapping||b===EquirectangularRefractionMapping)if(n.has(_)){const T=n.get(_).texture;return E(T,_.mapping)}else{const T=_.image;if(T&&T.height>0){const G=new WebGLCubeRenderTarget(T.height);G.fromEquirectangularTexture(e,_);n.set(_,G);_.addEventListener("dispose",P);return E(G.texture,_.mapping)}else return null}}return _}function u(_){if(_&&_.isTexture&&_.isPMREMTexture!==!0){const b=_.mapping,T=b===EquirectangularReflectionMapping||b===EquirectangularRefractionMapping,G=b===CubeReflectionMapping||b===CubeRefractionMapping;if(T||G){let c=t.get(_);const l=c!==void 0?c.texture.pmremVersion:0;if(_.isRenderTargetTexture&&_.pmremVersion!==l){if(i===null)i=new PMREMGenerator(e);c=T?i.fromEquirectangular(_,c):i.fromCubemap(_,c);c.texture.pmremVersion=_.pmremVersion;t.set(_,c);return c.texture}else if(c!==void 0)return c.texture;else{const M=_.image;if(T&&M&&M.height>0||G&&M&&D(M)){if(i===null)i=new PMREMGenerator(e);c=T?i.fromEquirectangular(_):i.fromCubemap(_);c.texture.pmremVersion=_.pmremVersion;t.set(_,c);_.addEventListener("dispose",O);return c.texture}else return null}}}return _}function E(_,b){if(b===EquirectangularReflectionMapping)_.mapping=CubeReflectionMapping;else if(b===EquirectangularRefractionMapping)_.mapping=CubeRefractionMapping;return _}function D(_){let b=0;const T=6;for(let G=0;G<T;G++)if(_[G]!==void 0)b++;return b===T}function P(_){const b=_.target;b.removeEventListener("dispose",P);const T=n.get(b);if(T!==void 0){n.delete(b);T.dispose()}}function O(_){const b=_.target;b.removeEventListener("dispose",O);const T=t.get(b);if(T!==void 0){t.delete(b);T.dispose()}}function U(){n=new WeakMap;t=new WeakMap;if(i!==null){i.dispose();i=null}}return{get:d,dispose:U}}function Za(e){const n={};function t(i){if(n[i]!==void 0)return n[i];const d=e.getExtension(i);n[i]=d;return d}return{has:function(i){return t(i)!==null},init:function(){t("EXT_color_buffer_float");t("WEBGL_clip_cull_distance");t("OES_texture_float_linear");t("EXT_color_buffer_half_float");t("WEBGL_multisampled_render_to_texture");t("WEBGL_render_shared_exponent")},get:function(i){const d=t(i);if(d===null)warnOnce("WebGLRenderer: "+i+" extension not supported.");return d}}}function $a(e,n,t,i){const d={},s=new WeakMap,u=new FinalizationRegistry((T)=>delete d[T]);function E(T){D(T.target)}function D(T){if(T.index!==null)n.remove(T.index);for(const c in T.attributes)n.remove(T.attributes[c]);T.removeEventListener("dispose",E);delete d[T.id];u.unregister(T);const G=s.get(T);if(G){n.remove(G);s.delete(T)}i.releaseStatesOfGeometry(T);if(T.isInstancedBufferGeometry===!0)delete T._maxInstanceCount;t.memory.geometries--}function P(T,G){if(d[G.id]!==void 0)return G;G.addEventListener("dispose",E);d[G.id]=new WeakRef(G);u.register(G,G.id,G);t.memory.geometries++;return G}function O(T){const G=T.attributes;for(const c in G)n.update(G[c],e.ARRAY_BUFFER)}function U(T){const G=T.index,c=T.attributes.position;let l=0;if(c===void 0)return;const M=G!==null?G.count:c.count-1,S=new(c.count>=65535?Uint32BufferAttribute:Uint16BufferAttribute)(Math.ceil(M/3)*6,1),x=S.array;if(G!==null){const r=G.array;l=G.version;for(let p=0,L=0;p<M;p+=3){const V=r[p+0],w=r[p+1],X=r[p+2];x[L++]=V;x[L++]=w;x[L++]=w;x[L++]=X;x[L++]=X;x[L++]=V}}else{l=c.version;for(let r=0,p=0;r<M;r+=3){const L=r+0,V=r+1,w=r+2;x[p++]=L;x[p++]=V;x[p++]=V;x[p++]=w;x[p++]=w;x[p++]=L}}S.version=l;const v=s.get(T);if(v)n.remove(v);s.set(T,S)}function _(T){const G=s.get(T);if(G){const c=T.index;if(c!==null){if(G.version<c.version)U(T)}}else U(T);return s.get(T)}function b(){for(const T in d){const G=d[T].deref();if(G!==void 0)D(G)}}return{get:P,update:O,getWireframeAttribute:_,dispose:b}}function Qa(e,n,t){let i;function d(U){i=U}let s,u;function E(U){s=U.type;u=U.bytesPerElement}function D(U,_){e.drawElements(i,_,s,U*u);t.update(_,i,1)}function P(U,_,b){if(b===0)return;e.drawElementsInstanced(i,_,s,U*u,b);t.update(_,i,b)}function O(U,_,b){if(b===0)return;n.get("WEBGL_multi_draw").multiDrawElementsWEBGL(i,_,0,s,U,0,b);let G=0;for(let c=0;c<b;c++)G+=_[c];t.update(G,i,1)}this.setMode=d;this.setIndex=E;this.render=D;this.renderInstances=P;this.renderMultiDraw=O}function Ja(e){const n={geometries:0,textures:0},t={frame:0,calls:0,triangles:0,points:0,lines:0};function i(s,u,E){t.calls++;switch(u){case e.TRIANGLES:t.triangles+=E*(s/3);break;case e.LINES:t.lines+=E*(s/2);break;case e.LINE_STRIP:t.lines+=E*(s-1);break;case e.LINE_LOOP:t.lines+=E*s;break;case e.POINTS:t.points+=E*s;break;default:error("WebGLInfo: Unknown draw mode:",u);break}}function d(){t.calls=0;t.triangles=0;t.points=0;t.lines=0}return{memory:n,render:t,programs:null,autoReset:!0,reset:d,update:i}}function ja(e,n,t){const i=new WeakMap,d=new Vector4;function s(u,E,D){const P=u.morphTargetInfluences,O=E.morphAttributes.position||E.morphAttributes.normal||E.morphAttributes.color,U=O!==void 0?O.length:0;let _=i.get(E);if(_===void 0||_.count!==U){let L=function(){r.dispose();i.delete(E);E.removeEventListener("dispose",L)};if(_!==void 0)_.texture.dispose();const b=E.morphAttributes.position!==void 0,T=E.morphAttributes.normal!==void 0,G=E.morphAttributes.color!==void 0,c=E.morphAttributes.position||[],l=E.morphAttributes.normal||[],M=E.morphAttributes.color||[];let y=0;if(b===!0)y=1;if(T===!0)y=2;if(G===!0)y=3;let S=E.attributes.position.count*y,x=1;if(S>n.maxTextureSize){x=Math.ceil(S/n.maxTextureSize);S=n.maxTextureSize}const v=new Float32Array(S*x*4*U),r=new DataArrayTexture(v,S,x,U);r.type=FloatType;r.needsUpdate=!0;const p=y*4;for(let V=0;V<U;V++){const w=c[V],X=l[V],B=M[V],W=S*x*4*V;for(let Y=0;Y<w.count;Y++){const j=Y*p;if(b===!0){d.fromBufferAttribute(w,Y);v[W+j+0]=d.x;v[W+j+1]=d.y;v[W+j+2]=d.z;v[W+j+3]=0}if(T===!0){d.fromBufferAttribute(X,Y);v[W+j+4]=d.x;v[W+j+5]=d.y;v[W+j+6]=d.z;v[W+j+7]=0}if(G===!0){d.fromBufferAttribute(B,Y);v[W+j+8]=d.x;v[W+j+9]=d.y;v[W+j+10]=d.z;v[W+j+11]=B.itemSize===4?d.w:1}}}_={count:U,texture:r,size:new Vector2(S,x)};i.set(E,_);E.addEventListener("dispose",L)}if(u.isInstancedMesh===!0&&u.morphTexture!==null)D.getUniforms().setValue(e,"morphTexture",u.morphTexture,t);else{let b=0;for(let G=0;G<P.length;G++)b+=P[G];const T=E.morphTargetsRelative?1:1-b;D.getUniforms().setValue(e,"morphTargetBaseInfluence",T);D.getUniforms().setValue(e,"morphTargetInfluences",P)}D.getUniforms().setValue(e,"morphTargetsTexture",_.texture,t);D.getUniforms().setValue(e,"morphTargetsTextureSize",_.size)}return{update:s}}function eo(e,n,t,i,d){let s=new WeakMap;function u(P){const O=d.render.frame,U=P.geometry,_=n.get(P,U);if(s.get(_)!==O){n.update(_);s.set(_,O)}if(P.isInstancedMesh){if(P.hasEventListener("dispose",D)===!1)P.addEventListener("dispose",D);if(s.get(P)!==O){t.update(P.instanceMatrix,e.ARRAY_BUFFER);if(P.instanceColor!==null)t.update(P.instanceColor,e.ARRAY_BUFFER);s.set(P,O)}}if(P.isSkinnedMesh){const b=P.skeleton;if(s.get(b)!==O){b.update();s.set(b,O)}}return _}function E(){s=new WeakMap}function D(P){const O=P.target;O.removeEventListener("dispose",D);i.releaseStatesOfObject(O);t.remove(O.instanceMatrix);if(O.instanceColor!==null)t.remove(O.instanceColor)}return{update:u,dispose:E}}const to={[LinearToneMapping]:"LINEAR_TONE_MAPPING",[ReinhardToneMapping]:"REINHARD_TONE_MAPPING",[CineonToneMapping]:"CINEON_TONE_MAPPING",[ACESFilmicToneMapping]:"ACES_FILMIC_TONE_MAPPING",[AgXToneMapping]:"AGX_TONE_MAPPING",[NeutralToneMapping]:"NEUTRAL_TONE_MAPPING",[CustomToneMapping]:"CUSTOM_TONE_MAPPING"};function no(e,n,t,i,d,s){const u=new WebGLRenderTarget(n,t,{type:e,depthBuffer:d,stencilBuffer:s,samples:i?4:0,storeMultisampledDepthBuffer:!1,storeMultisampledStencilBuffer:!1,resolveDepthBuffer:!1,resolveStencilBuffer:!1});let E=null,D=null,P=null;const O=new BufferGeometry;O.setAttribute("position",new Float32BufferAttribute([-1,3,0,-1,-1,0,3,-1,0],3));O.setAttribute("uv",new Float32BufferAttribute([0,2,0,0,2,0],2));const U=new RawShaderMaterial({uniforms:{tDiffuse:{value:null}},vertexShader:`
			precision highp float;

			uniform mat4 modelViewMatrix;
			uniform mat4 projectionMatrix;

			attribute vec3 position;
			attribute vec2 uv;

			varying vec2 vUv;

			void main() {
				vUv = uv;
				gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
			}`,fragmentShader:`
			precision highp float;

			uniform sampler2D tDiffuse;

			varying vec2 vUv;

			#include <tonemapping_pars_fragment>
			#include <colorspace_pars_fragment>

			void main() {
				gl_FragColor = texture2D( tDiffuse, vUv );

				#ifdef LINEAR_TONE_MAPPING
					gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );
				#elif defined( REINHARD_TONE_MAPPING )
					gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );
				#elif defined( CINEON_TONE_MAPPING )
					gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );
				#elif defined( ACES_FILMIC_TONE_MAPPING )
					gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );
				#elif defined( AGX_TONE_MAPPING )
					gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );
				#elif defined( NEUTRAL_TONE_MAPPING )
					gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );
				#elif defined( CUSTOM_TONE_MAPPING )
					gl_FragColor.rgb = CustomToneMapping( gl_FragColor.rgb );
				#endif

				#ifdef SRGB_TRANSFER
					gl_FragColor = sRGBTransferOETF( gl_FragColor );
				#endif
			}`,depthTest:!1,depthWrite:!1}),_=new Mesh(O,U),b=new OrthographicCamera(-1,1,1,-1,0,1);let T=null,G=null,c=!1,l,M=null,y=[],S=!1,x=performance.now();this.setSize=function(v,r){u.setSize(v,r);if(E!==null)E.setSize(v,r);if(D!==null)D.setSize(v,r);for(let p=0;p<y.length;p++){const L=y[p];if(L.setSize)L.setSize(v,r)}};this.setEffects=function(v){y=v;S=y.length>0&&y[0].isRenderPass===!0;const{width:r,height:p}=u;if(y.length>0&&E===null){E=new WebGLRenderTarget(r,p,{type:HalfFloatType,depthBuffer:!1,stencilBuffer:!1});D=new WebGLRenderTarget(r,p,{type:HalfFloatType,depthBuffer:!1,stencilBuffer:!1})}const L=d===!0&&y.some((V)=>V.needsDepthTexture===!0);if(L!==(u.depthTexture!==null)){if(L===!0&&P===null){P=new DepthTexture(r,p);if(s===!0){P.format=DepthStencilFormat;P.type=UnsignedInt248Type}}u.dispose();u.depthTexture=L?P:null;u.resolveDepthBuffer=L;u.storeMultisampledDepthBuffer=L}for(let V=0;V<y.length;V++){const w=y[V];if(w.setSize)w.setSize(r,p);if(L&&w.needsDepthTexture===!0&&w.setDepthTexture)w.setDepthTexture(P)}};this.begin=function(v,r){if(c)return!1;if(v.toneMapping===NoToneMapping&&y.length===0)return!1;M=r;if(r!==null){const{width:p,height:L}=r;if(u.width!==p||u.height!==L)this.setSize(p,L)}if(S===!1)v.setRenderTarget(u);l=v.toneMapping;v.toneMapping=NoToneMapping;return!0};this.hasRenderPass=function(){return S};this.end=function(v){v.toneMapping=l;c=!0;const r=performance.now(),p=(r-x)/1000;x=r;let L=u,V=E;for(let w=0;w<y.length;w++){const X=y[w];if(X.enabled===!1)continue;X.render(v,V,L,p);if(X.needsSwap!==!1){L=V;V=V===E?D:E}}if(T!==v.outputColorSpace||G!==v.toneMapping){T=v.outputColorSpace;G=v.toneMapping;U.defines={};if(ColorManagement.getTransfer(T)===SRGBTransfer)U.defines.SRGB_TRANSFER="";const w=to[G];if(w)U.defines[w]="";U.needsUpdate=!0}U.uniforms.tDiffuse.value=L.texture;v.setRenderTarget(M);v.render(_,b);M=null;c=!1};this.isCompositing=function(){return c};this.dispose=function(){u.dispose();if(E!==null)E.dispose();if(D!==null)D.dispose();if(P!==null)P.dispose();O.dispose();U.dispose()}}const fn=new Texture,dn=new DepthTexture(1,1),un=new CubeDepthTexture(1),pn=new DataArrayTexture,hn=new Data3DTexture,mn=new CubeTexture,_n=[],gn=[],vn=new Float32Array(16),Sn=new Float32Array(9),En=new Float32Array(4);function Tt(e,n,t){const i=e[0];if(i<=0||i>0)return e;const d=n*t;let s=_n[d];if(s===void 0){s=new Float32Array(d);_n[d]=s}if(n!==0){i.toArray(s,0);for(let u=1,E=0;u!==n;++u){E+=t;e[u].toArray(s,E)}}return s}function Je(e,n){if(e.length!==n.length)return!1;for(let t=0,i=e.length;t<i;t++)if(e[t]!==n[t])return!1;return!0}function je(e,n){for(let t=0,i=n.length;t<i;t++)e[t]=n[t]}function Ut(e,n){let t=gn[n];if(t===void 0){t=new Int32Array(n);gn[n]=t}for(let i=0;i!==n;++i)t[i]=e.allocateTextureUnit();return t}function io(e,n){const t=this.cache;if(t[0]===n)return;e.uniform1f(this.addr,n);t[0]=n}function ro(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y){e.uniform2f(this.addr,n.x,n.y);t[0]=n.x;t[1]=n.y}}else{if(Je(t,n))return;e.uniform2fv(this.addr,n);je(t,n)}}function ao(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y||t[2]!==n.z){e.uniform3f(this.addr,n.x,n.y,n.z);t[0]=n.x;t[1]=n.y;t[2]=n.z}}else if(n.r!==void 0){if(t[0]!==n.r||t[1]!==n.g||t[2]!==n.b){e.uniform3f(this.addr,n.r,n.g,n.b);t[0]=n.r;t[1]=n.g;t[2]=n.b}}else{if(Je(t,n))return;e.uniform3fv(this.addr,n);je(t,n)}}function oo(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y||t[2]!==n.z||t[3]!==n.w){e.uniform4f(this.addr,n.x,n.y,n.z,n.w);t[0]=n.x;t[1]=n.y;t[2]=n.z;t[3]=n.w}}else{if(Je(t,n))return;e.uniform4fv(this.addr,n);je(t,n)}}function so(e,n){const t=this.cache,i=n.elements;if(i===void 0){if(Je(t,n))return;e.uniformMatrix2fv(this.addr,!1,n);je(t,n)}else{if(Je(t,i))return;En.set(i);e.uniformMatrix2fv(this.addr,!1,En);je(t,i)}}function lo(e,n){const t=this.cache,i=n.elements;if(i===void 0){if(Je(t,n))return;e.uniformMatrix3fv(this.addr,!1,n);je(t,n)}else{if(Je(t,i))return;Sn.set(i);e.uniformMatrix3fv(this.addr,!1,Sn);je(t,i)}}function co(e,n){const t=this.cache,i=n.elements;if(i===void 0){if(Je(t,n))return;e.uniformMatrix4fv(this.addr,!1,n);je(t,n)}else{if(Je(t,i))return;vn.set(i);e.uniformMatrix4fv(this.addr,!1,vn);je(t,i)}}function fo(e,n){const t=this.cache;n=Number(n);if(t[0]===n)return;e.uniform1i(this.addr,n);t[0]=n}function uo(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y){e.uniform2i(this.addr,n.x,n.y);t[0]=n.x;t[1]=n.y}}else{if(Je(t,n))return;e.uniform2iv(this.addr,n);je(t,n)}}function po(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y||t[2]!==n.z){e.uniform3i(this.addr,n.x,n.y,n.z);t[0]=n.x;t[1]=n.y;t[2]=n.z}}else{if(Je(t,n))return;e.uniform3iv(this.addr,n);je(t,n)}}function ho(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y||t[2]!==n.z||t[3]!==n.w){e.uniform4i(this.addr,n.x,n.y,n.z,n.w);t[0]=n.x;t[1]=n.y;t[2]=n.z;t[3]=n.w}}else{if(Je(t,n))return;e.uniform4iv(this.addr,n);je(t,n)}}function mo(e,n){const t=this.cache;if(t[0]===n)return;e.uniform1ui(this.addr,n);t[0]=n}function _o(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y){e.uniform2ui(this.addr,n.x,n.y);t[0]=n.x;t[1]=n.y}}else{if(Je(t,n))return;e.uniform2uiv(this.addr,n);je(t,n)}}function go(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y||t[2]!==n.z){e.uniform3ui(this.addr,n.x,n.y,n.z);t[0]=n.x;t[1]=n.y;t[2]=n.z}}else{if(Je(t,n))return;e.uniform3uiv(this.addr,n);je(t,n)}}function vo(e,n){const t=this.cache;if(n.x!==void 0){if(t[0]!==n.x||t[1]!==n.y||t[2]!==n.z||t[3]!==n.w){e.uniform4ui(this.addr,n.x,n.y,n.z,n.w);t[0]=n.x;t[1]=n.y;t[2]=n.z;t[3]=n.w}}else{if(Je(t,n))return;e.uniform4uiv(this.addr,n);je(t,n)}}function Nt(e){if(e.version===0){e.compareFunction=AlwaysCompare;e.needsUpdate=!0}return e}function So(e,n,t){const i=this.cache,d=t.allocateTextureUnit();if(i[0]!==d){e.uniform1i(this.addr,d);i[0]=d}let s;if(this.type===e.SAMPLER_2D_SHADOW)s=Nt(dn);else s=fn;t.setTexture2D(n||s,d)}function Eo(e,n,t){const i=this.cache,d=t.allocateTextureUnit();if(i[0]!==d){e.uniform1i(this.addr,d);i[0]=d}t.setTexture3D(n||hn,d)}function Mo(e,n,t){const i=this.cache,d=t.allocateTextureUnit();if(i[0]!==d){e.uniform1i(this.addr,d);i[0]=d}let s;if(this.type===e.SAMPLER_CUBE_SHADOW)s=Nt(un);else s=mn;t.setTextureCube(n||s,d)}function xo(e,n,t){const i=this.cache,d=t.allocateTextureUnit();if(i[0]!==d){e.uniform1i(this.addr,d);i[0]=d}t.setTexture2DArray(n||pn,d)}function To(e){switch(e){case 5126:return io;case 35664:return ro;case 35665:return ao;case 35666:return oo;case 35674:return so;case 35675:return lo;case 35676:return co;case 5124:case 35670:return fo;case 35667:case 35671:return uo;case 35668:case 35672:return po;case 35669:case 35673:return ho;case 5125:return mo;case 36294:return _o;case 36295:return go;case 36296:return vo;case 35678:case 36198:case 36298:case 36306:case 35682:return So;case 35679:case 36299:case 36307:return Eo;case 35680:case 36300:case 36308:case 36293:return Mo;case 36289:case 36303:case 36311:case 36292:return xo}}function Ao(e,n){e.uniform1fv(this.addr,n)}function Ro(e,n){const t=Tt(n,this.size,2);e.uniform2fv(this.addr,t)}function bo(e,n){const t=Tt(n,this.size,3);e.uniform3fv(this.addr,t)}function Co(e,n){const t=Tt(n,this.size,4);e.uniform4fv(this.addr,t)}function Lo(e,n){const t=Tt(n,this.size,4);e.uniformMatrix2fv(this.addr,!1,t)}function Po(e,n){const t=Tt(n,this.size,9);e.uniformMatrix3fv(this.addr,!1,t)}function Do(e,n){const t=Tt(n,this.size,16);e.uniformMatrix4fv(this.addr,!1,t)}function wo(e,n){e.uniform1iv(this.addr,n)}function Uo(e,n){e.uniform2iv(this.addr,n)}function No(e,n){e.uniform3iv(this.addr,n)}function Io(e,n){e.uniform4iv(this.addr,n)}function yo(e,n){e.uniform1uiv(this.addr,n)}function Fo(e,n){e.uniform2uiv(this.addr,n)}function Oo(e,n){e.uniform3uiv(this.addr,n)}function Bo(e,n){e.uniform4uiv(this.addr,n)}function Go(e,n,t){const i=this.cache,d=n.length,s=Ut(t,d);if(!Je(i,s)){e.uniform1iv(this.addr,s);je(i,s)}let u;if(this.type===e.SAMPLER_2D_SHADOW)u=Nt(dn);else u=fn;for(let E=0;E!==d;++E)t.setTexture2D(n[E]||u,s[E])}function Ho(e,n,t){const i=this.cache,d=n.length,s=Ut(t,d);if(!Je(i,s)){e.uniform1iv(this.addr,s);je(i,s)}for(let u=0;u!==d;++u)t.setTexture3D(n[u]||hn,s[u])}function Vo(e,n,t){const i=this.cache,d=n.length,s=Ut(t,d);if(!Je(i,s)){e.uniform1iv(this.addr,s);je(i,s)}let u;if(this.type===e.SAMPLER_CUBE_SHADOW)u=Nt(un);else u=mn;for(let E=0;E!==d;++E)t.setTextureCube(n[E]||u,s[E])}function Wo(e,n,t){const i=this.cache,d=n.length,s=Ut(t,d);if(!Je(i,s)){e.uniform1iv(this.addr,s);je(i,s)}for(let u=0;u!==d;++u)t.setTexture2DArray(n[u]||pn,s[u])}function ko(e){switch(e){case 5126:return Ao;case 35664:return Ro;case 35665:return bo;case 35666:return Co;case 35674:return Lo;case 35675:return Po;case 35676:return Do;case 5124:case 35670:return wo;case 35667:case 35671:return Uo;case 35668:case 35672:return No;case 35669:case 35673:return Io;case 5125:return yo;case 36294:return Fo;case 36295:return Oo;case 36296:return Bo;case 35678:case 36198:case 36298:case 36306:case 35682:return Go;case 35679:case 36299:case 36307:return Ho;case 35680:case 36300:case 36308:case 36293:return Vo;case 36289:case 36303:case 36311:case 36292:return Wo}}class yn{constructor(e,n,t){this.id=e;this.addr=t;this.cache=[];this.type=n.type;this.setValue=To(n.type)}}class Fn{constructor(e,n,t){this.id=e;this.addr=t;this.cache=[];this.type=n.type;this.size=n.size;this.setValue=ko(n.type)}}class On{constructor(e){this.id=e;this.seq=[];this.map={}}setValue(e,n,t){const i=this.seq;for(let d=0,s=i.length;d!==s;++d){const u=i[d];u.setValue(e,n[u.id],t)}}}const Gt=/(\w+)(\])?(\[|\.)?/g;function Mn(e,n){e.seq.push(n);e.map[n.id]=n}function zo(e,n,t){const i=e.name,d=i.length;Gt.lastIndex=0;while(!0){const s=Gt.exec(i),u=Gt.lastIndex;let E=s[1];const D=s[2]==="]",P=s[3];if(D)E=E|0;if(P===void 0||P==="["&&u+2===d){Mn(t,P===void 0?new yn(E,e,n):new Fn(E,e,n));break}else{let U=t.map[E];if(U===void 0){U=new On(E);Mn(t,U)}t=U}}}class Ct{constructor(e,n){this.seq=[];this.map={};const t=e.getProgramParameter(n,e.ACTIVE_UNIFORMS);for(let s=0;s<t;++s){const u=e.getActiveUniform(n,s),E=e.getUniformLocation(n,u.name);zo(u,E,this)}const i=[],d=[];for(const s of this.seq)if(s.type===e.SAMPLER_2D_SHADOW||s.type===e.SAMPLER_CUBE_SHADOW||s.type===e.SAMPLER_2D_ARRAY_SHADOW)i.push(s);else d.push(s);if(i.length>0)this.seq=i.concat(d)}setValue(e,n,t,i){const d=this.map[n];if(d!==void 0)d.setValue(e,t,i)}setOptional(e,n,t){const i=n[t];if(i!==void 0)this.setValue(e,t,i)}static upload(e,n,t,i){for(let d=0,s=n.length;d!==s;++d){const u=n[d],E=t[u.id];if(E.needsUpdate!==!1)u.setValue(e,E.value,i)}}static seqWithValue(e,n){const t=[];for(let i=0,d=e.length;i!==d;++i){const s=e[i];if(s.id in n)t.push(s)}return t}}function xn(e,n,t){const i=e.createShader(n);e.shaderSource(i,t);e.compileShader(i);return i}const Xo=37297;let qo=0;function Ko(e,n){const t=e.split(`
`),i=[],d=Math.max(n-6,0),s=Math.min(n+6,t.length);for(let u=d;u<s;u++){const E=u+1;i.push(`${E===n?">":" "} ${E}: ${t[u]}`)}return i.join(`
`)}const Tn=new Matrix3;function Yo(e){ColorManagement._getMatrix(Tn,ColorManagement.workingColorSpace,e);const n=`mat3( ${Tn.elements.map((t)=>t.toFixed(4))} )`;switch(ColorManagement.getTransfer(e)){case LinearTransfer:return[n,"LinearTransferOETF"];case SRGBTransfer:return[n,"sRGBTransferOETF"];default:warn("WebGLProgram: Unsupported color space: ",e);return[n,"LinearTransferOETF"]}}function An(e,n,t){const i=e.getShaderParameter(n,e.COMPILE_STATUS),s=(e.getShaderInfoLog(n)||"").trim();if(i&&s==="")return"";const u=/ERROR: 0:(\d+)/.exec(s);if(u){const E=parseInt(u[1]);return t.toUpperCase()+`

`+s+`

`+Ko(e.getShaderSource(n),E)}else return s}function Zo(e,n){const t=Yo(n);return[`vec4 ${e}( vec4 value ) {`,`	return ${t[1]}( vec4( ${t[0]} * value.rgb, value.a ) );`,"}"].join(`
`)}const $o={[LinearToneMapping]:"Linear",[ReinhardToneMapping]:"Reinhard",[CineonToneMapping]:"Cineon",[ACESFilmicToneMapping]:"ACESFilmic",[AgXToneMapping]:"AgX",[NeutralToneMapping]:"Neutral",[CustomToneMapping]:"Custom"};function Qo(e,n){const t=$o[n];if(t===void 0){warn("WebGLProgram: Unsupported toneMapping:",n);return"vec3 "+e+"( vec3 color ) { return LinearToneMapping( color ); }"}return"vec3 "+e+"( vec3 color ) { return "+t+"ToneMapping( color ); }"}const It=new Vector3;function Jo(){ColorManagement.getLuminanceCoefficients(It);const e=It.x.toFixed(4),n=It.y.toFixed(4),t=It.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${e}, ${n}, ${t} );`,"\treturn dot( weights, rgb );","}"].join(`
`)}function jo(e){return[e.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",e.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Rt).join(`
`)}function es(e){const n=[];for(const t in e){const i=e[t];if(i===!1)continue;n.push("#define "+t+" "+i)}return n.join(`
`)}function ts(e,n){const t={},i=e.getProgramParameter(n,e.ACTIVE_ATTRIBUTES);for(let d=0;d<i;d++){const s=e.getActiveAttrib(n,d),u=s.name;let E=1;if(s.type===e.FLOAT_MAT2)E=2;if(s.type===e.FLOAT_MAT3)E=3;if(s.type===e.FLOAT_MAT4)E=4;t[u]={type:s.type,location:e.getAttribLocation(n,u),locationSize:E}}return t}function Rt(e){return e!==""}function Rn(e,n){const t=n.numSpotLightShadows+n.numSpotLightMaps-n.numSpotLightShadowsWithMaps;return e.replace(/NUM_SUN_LIGHTS/g,n.numSunLights).replace(/NUM_DIR_LIGHTS/g,n.numDirLights).replace(/NUM_SPOT_LIGHTS/g,n.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,n.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,t).replace(/NUM_RECT_AREA_LIGHTS/g,n.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,n.numPointLights).replace(/NUM_HEMI_LIGHTS/g,n.numHemiLights).replace(/NUM_SUN_LIGHT_SHADOWS/g,n.numSunLightShadows).replace(/NUM_DIR_LIGHT_SHADOWS/g,n.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,n.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,n.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,n.numPointLightShadows).replace(/NUM_LIGHT_PROBE_GRIDS/g,n.numLightProbeGrids)}function bn(e,n){return e.replace(/NUM_CLIPPING_PLANES/g,n.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,n.numClippingPlanes-n.numClipIntersection)}const ns=/^[ \t]*#include +<([\w\d./]+)>/gm;function Ht(e){return e.replace(ns,is)}function is(e,n){const t=ShaderChunk[n];if(t===void 0)throw Error("THREE.WebGLProgram: Can not resolve #include <"+n+">");return Ht(t)}const rs=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function Cn(e){return e.replace(rs,as)}function as(e,n,t,i){let d="";for(let s=parseInt(n);s<parseInt(t);s++)d+=i.replace(/\[\s*i\s*\]/g,"[ "+s+" ]").replace(/UNROLLED_LOOP_INDEX/g,s);return d}function Ln(e){let n=`precision ${e.precision} float;
	precision ${e.precision} int;
	precision ${e.precision} sampler2D;
	precision ${e.precision} samplerCube;
	precision ${e.precision} sampler3D;
	precision ${e.precision} sampler2DArray;
	precision ${e.precision} sampler2DShadow;
	precision ${e.precision} samplerCubeShadow;
	precision ${e.precision} sampler2DArrayShadow;
	precision ${e.precision} isampler2D;
	precision ${e.precision} isampler3D;
	precision ${e.precision} isamplerCube;
	precision ${e.precision} isampler2DArray;
	precision ${e.precision} usampler2D;
	precision ${e.precision} usampler3D;
	precision ${e.precision} usamplerCube;
	precision ${e.precision} usampler2DArray;
	`;if(e.precision==="highp")n+=`
#define HIGH_PRECISION`;else if(e.precision==="mediump")n+=`
#define MEDIUM_PRECISION`;else if(e.precision==="lowp")n+=`
#define LOW_PRECISION`;return n}const os={[PCFShadowMap]:"SHADOWMAP_TYPE_PCF",[VSMShadowMap]:"SHADOWMAP_TYPE_VSM"};function ss(e){return os[e.shadowMapType]||"SHADOWMAP_TYPE_BASIC"}const ls={[CubeRefractionMapping]:"ENVMAP_MODE_REFRACTION"};function cs(e){if(e.envMap===!1)return"ENVMAP_MODE_REFLECTION";return ls[e.envMapMode]||"ENVMAP_MODE_REFLECTION"}const fs={[MultiplyOperation]:"ENVMAP_BLENDING_MULTIPLY",[MixOperation]:"ENVMAP_BLENDING_MIX",[AddOperation]:"ENVMAP_BLENDING_ADD"};function ds(e){if(e.envMap===!1)return"ENVMAP_BLENDING_NONE";return fs[e.combine]||"ENVMAP_BLENDING_NONE"}function us(e,n,t,i){const d=e.getContext(),s=t.defines;let{vertexShader:u,fragmentShader:E}=t;const D=ss(t),P=t.envMapPMREM===!0?"ENVMAP_TYPE_PMREM":"ENVMAP_TYPE_CUBE",O=cs(t),U=ds(t),_=jo(t),b=es(s),T=d.createProgram();let G,c,l=t.glslVersion?"#version "+t.glslVersion+`
`:"";if(t.isRawShaderMaterial){G=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,b].filter(Rt).join(`
`);if(G.length>0)G+=`
`;c=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,b].filter(Rt).join(`
`);if(c.length>0)c+=`
`}else{G=[Ln(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,b,t.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",t.batching?"#define USE_BATCHING":"",t.batchingColor?"#define USE_BATCHING_COLOR":"",t.instancing?"#define USE_INSTANCING":"",t.instancingColor?"#define USE_INSTANCING_COLOR":"",t.instancingMorph?"#define USE_INSTANCING_MORPH":"",t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.map?"#define USE_MAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+O:"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.displacementMap?"#define USE_DISPLACEMENTMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.diffuseRoughnessMap?"#define USE_DIFFUSE_ROUGHNESSMAP":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.mapUv?"#define MAP_UV "+t.mapUv:"",t.alphaMapUv?"#define ALPHAMAP_UV "+t.alphaMapUv:"",t.lightMapUv?"#define LIGHTMAP_UV "+t.lightMapUv:"",t.aoMapUv?"#define AOMAP_UV "+t.aoMapUv:"",t.emissiveMapUv?"#define EMISSIVEMAP_UV "+t.emissiveMapUv:"",t.bumpMapUv?"#define BUMPMAP_UV "+t.bumpMapUv:"",t.normalMapUv?"#define NORMALMAP_UV "+t.normalMapUv:"",t.displacementMapUv?"#define DISPLACEMENTMAP_UV "+t.displacementMapUv:"",t.metalnessMapUv?"#define METALNESSMAP_UV "+t.metalnessMapUv:"",t.roughnessMapUv?"#define ROUGHNESSMAP_UV "+t.roughnessMapUv:"",t.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+t.anisotropyMapUv:"",t.clearcoatMapUv?"#define CLEARCOATMAP_UV "+t.clearcoatMapUv:"",t.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+t.clearcoatNormalMapUv:"",t.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+t.clearcoatRoughnessMapUv:"",t.diffuseRoughnessMapUv?"#define DIFFUSE_ROUGHNESSMAP_UV "+t.diffuseRoughnessMapUv:"",t.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+t.iridescenceMapUv:"",t.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+t.iridescenceThicknessMapUv:"",t.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+t.sheenColorMapUv:"",t.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+t.sheenRoughnessMapUv:"",t.specularMapUv?"#define SPECULARMAP_UV "+t.specularMapUv:"",t.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+t.specularColorMapUv:"",t.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+t.specularIntensityMapUv:"",t.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+t.transmissionMapUv:"",t.thicknessMapUv?"#define THICKNESSMAP_UV "+t.thicknessMapUv:"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexNormals?"#define HAS_NORMAL":"",t.vertexColors?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.flatShading?"#define FLAT_SHADED":"",t.skinning?"#define USE_SKINNING":"",t.morphTargets?"#define USE_MORPHTARGETS":"",t.morphNormals&&t.flatShading===!1?"#define USE_MORPHNORMALS":"",t.morphColors?"#define USE_MORPHCOLORS":"",t.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+t.morphTextureStride:"",t.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+t.morphTargetsCount:"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+D:"",t.sizeAttenuation?"#define USE_SIZEATTENUATION":"",t.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",t.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","\tattribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","\tattribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","\tuniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","\tattribute vec2 uv1;","#endif","#ifdef USE_UV2","\tattribute vec2 uv2;","#endif","#ifdef USE_UV3","\tattribute vec2 uv3;","#endif","#ifdef USE_TANGENT","\tattribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","\tattribute vec4 color;","#elif defined( USE_COLOR )","\tattribute vec3 color;","#endif","#ifdef USE_SKINNING","\tattribute vec4 skinIndex;","\tattribute vec4 skinWeight;","#endif",`
`].filter(Rt).join(`
`);c=[Ln(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,b,t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",t.map?"#define USE_MAP":"",t.matcap?"#define USE_MATCAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+P:"",t.envMap?"#define "+O:"",t.envMap?"#define "+U:"",t.envMapPMREM?"#define ENVMAP_MAX_LOD "+t.envMapMaxLod+".0":"",t.envMapPMREM?"#define ENVMAP_SIZE "+t.envMapSize+".0":"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.packedNormalMap?"#define USE_PACKED_NORMALMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoat?"#define USE_CLEARCOAT":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.diffuseRoughness?"#define USE_DIFFUSE_ROUGHNESS":"",t.diffuseRoughnessMap?"#define USE_DIFFUSE_ROUGHNESSMAP":"",t.dispersion?"#define USE_DISPERSION":"",t.retroreflection?"#define USE_RETROREFLECTION":"",t.iridescence?"#define USE_IRIDESCENCE":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaTest?"#define USE_ALPHATEST":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.sheen?"#define USE_SHEEN":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors||t.instancingColor?"#define USE_COLOR":"",t.vertexAlphas||t.batchingColor?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.gradientMap?"#define USE_GRADIENTMAP":"",t.flatShading?"#define FLAT_SHADED":"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+D:"",t.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",t.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",t.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",t.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",t.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",t.toneMapping!==NoToneMapping?"#define TONE_MAPPING":"",t.toneMapping!==NoToneMapping?ShaderChunk.tonemapping_pars_fragment:"",t.toneMapping!==NoToneMapping?Qo("toneMapping",t.toneMapping):"",t.dithering?"#define DITHERING":"",t.opaque?"#define OPAQUE":"",ShaderChunk.colorspace_pars_fragment,Zo("linearToOutputTexel",t.outputColorSpace),Jo(),t.useDepthPacking?"#define DEPTH_PACKING "+t.depthPacking:"",`
`].filter(Rt).join(`
`)}u=Ht(u);u=Rn(u,t);u=bn(u,t);E=Ht(E);E=Rn(E,t);E=bn(E,t);u=Cn(u);E=Cn(E);if(t.isRawShaderMaterial!==!0){l=`#version 300 es
`;G=[_,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+G;c=["#define varying in",t.glslVersion===GLSL3?"":"layout(location = 0) out highp vec4 pc_fragColor;",t.glslVersion===GLSL3?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+c}const M=l+G+u,y=l+c+E,S=xn(d,d.VERTEX_SHADER,M),x=xn(d,d.FRAGMENT_SHADER,y);d.attachShader(T,S);d.attachShader(T,x);if(t.index0AttributeName!==void 0)d.bindAttribLocation(T,0,t.index0AttributeName);else if(t.hasPositionAttribute===!0)d.bindAttribLocation(T,0,"position");d.linkProgram(T);function v(V){if(e.debug.checkShaderErrors){const w=d.getProgramInfoLog(T)||"",X=d.getShaderInfoLog(S)||"",B=d.getShaderInfoLog(x)||"",W=w.trim(),Y=X.trim(),j=B.trim();let I=!0,ae=!0;if(d.getProgramParameter(T,d.LINK_STATUS)===!1){I=!1;if(typeof e.debug.onShaderError==="function")e.debug.onShaderError(d,T,S,x);else{const K=An(d,S,"vertex"),J=An(d,x,"fragment");error("WebGLProgram: Shader Error "+d.getError()+" - VALIDATE_STATUS "+d.getProgramParameter(T,d.VALIDATE_STATUS)+`

Material Name: `+V.name+`
Material Type: `+V.type+`

Program Info Log: `+W+`
`+K+`
`+J)}}else if(W!=="")warn("WebGLProgram: Program Info Log:",W);else if(Y===""||j==="")ae=!1;if(ae)V.diagnostics={runnable:I,programLog:W,vertexShader:{log:Y,prefix:G},fragmentShader:{log:j,prefix:c}}}d.deleteShader(S);d.deleteShader(x);r=new Ct(d,T);p=ts(d,T)}let r;this.getUniforms=function(){if(r===void 0)v(this);return r};let p;this.getAttributes=function(){if(p===void 0)v(this);return p};let L=t.rendererExtensionParallelShaderCompile===!1;this.isReady=function(){if(L===!1)L=d.getProgramParameter(T,Xo);return L};this.destroy=function(){i.releaseStatesOfProgram(this);d.deleteProgram(T);this.program=void 0};this.type=t.shaderType;this.name=t.shaderName;this.id=qo++;this.cacheKey=n;this.usedTimes=1;this.program=T;this.vertexShader=S;this.fragmentShader=x;return this}let ps=0;class Bn{constructor(){this.shaderCache=new Map;this.materialCache=new Map}update(e,n,t){const i=this._getShaderCacheForMaterial(e);if(i.has(n)===!1){i.add(n);n.usedTimes++}if(i.has(t)===!1){i.add(t);t.usedTimes++}return this}remove(e){const n=this.materialCache.get(e);for(const t of n){t.usedTimes--;if(t.usedTimes===0)this.shaderCache.delete(t.code)}this.materialCache.delete(e);return this}getVertexShaderStage(e){return this._getShaderStage(e.vertexShader)}getFragmentShaderStage(e){return this._getShaderStage(e.fragmentShader)}dispose(){this.shaderCache.clear();this.materialCache.clear()}_getShaderCacheForMaterial(e){const n=this.materialCache;let t=n.get(e);if(t===void 0){t=new Set;n.set(e,t)}return t}_getShaderStage(e){const n=this.shaderCache;let t=n.get(e);if(t===void 0){t=new Gn(e);n.set(e,t)}return t}}class Gn{constructor(e){this.id=ps++;this.code=e;this.usedTimes=0}}function hs(e){return e===RGFormat||e===RG11_EAC_Format||e===RED_GREEN_RGTC2_Format}function ms(e,n,t,i,d,s){const u=new Layers,E=new Bn,D=new Set,P=[],O=new Map,U=i.logarithmicDepthBuffer,_={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distance",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function b(r){D.add(r);if(r===0)return"uv";return`uv${r}`}function T(r,p,L,V,w,X){const B=V.fog,W=w.geometry,Y=r.isMeshStandardMaterial||r.isMeshLambertMaterial||r.isMeshPhongMaterial?V.environment:null,j=r.isMeshStandardMaterial||r.isMeshLambertMaterial&&!r.envMap||r.isMeshPhongMaterial&&!r.envMap,I=n.get(r.envMap||Y,j),ae=_[r.type];let K=i.precision;if(r.precision!==null){K=i.getMaxPrecision(r.precision);if(K!==r.precision)warn("WebGLProgram.getParameters:",r.precision,"not supported, using",K,"instead.")}const J=W.morphAttributes.position||W.morphAttributes.normal||W.morphAttributes.color,Ae=J!==void 0?J.length:0;let Ee=0;if(W.morphAttributes.position!==void 0)Ee=1;if(W.morphAttributes.normal!==void 0)Ee=2;if(W.morphAttributes.color!==void 0)Ee=3;let Q,ie,ve,Re;if(ae){const de=ShaderLib[ae];Q=de.vertexShader;ie=de.fragmentShader}else{Q=r.vertexShader;ie=r.fragmentShader;const de=E.getVertexShaderStage(r),we=E.getFragmentShaderStage(r);E.update(r,de,we);ve=de.id;Re=we.id}const Le=e.getRenderTarget(),Me=e.state.buffers.depth.getReversed(),Xe=w.isInstancedMesh===!0,ye=w.isBatchedMesh===!0,Ne=!!r.map,ke=!!r.matcap,Oe=!!I,Ke=Oe&&I.isPMREMTexture===!0,Ze=!!r.aoMap,nt=!!r.lightMap,ut=!!r.bumpMap&&r.wireframe===!1,Ye=!!r.normalMap,it=!!r.displacementMap,ft=!!r.emissiveMap,st=!!r.metalnessMap,pt=!!r.roughnessMap,g=r.anisotropy>0,ht=r.clearcoat>0,Ge=r.diffuseRoughness>0,et=r.dispersion>0,ce=r.retroreflectivity>0,Ve=r.iridescence>0,be=r.sheen>0,Pe=r.transmission>0,rt=g&&!!r.anisotropyMap,f=ht&&!!r.clearcoatMap,a=ht&&!!r.clearcoatNormalMap,A=ht&&!!r.clearcoatRoughnessMap,Z=Ge&&!!r.diffuseRoughnessMap,z=Ve&&!!r.iridescenceMap,te=Ve&&!!r.iridescenceThicknessMap,oe=be&&!!r.sheenColorMap,F=be&&!!r.sheenRoughnessMap,k=!!r.specularMap,re=!!r.specularColorMap,xe=!!r.specularIntensityMap,h=Pe&&!!r.transmissionMap,H=Pe&&!!r.thicknessMap,q=!!r.gradientMap,ee=!!r.alphaMap,fe=r.alphaTest>0,ue=!!r.alphaHash,he=!!r.extensions;let ne=NoToneMapping;if(r.toneMapped){if(Le===null||Le.isXRRenderTarget===!0)ne=e.toneMapping}const De=Ke?I.isCompressedCubeTexture?I.image[0].mipmaps:I.mipmaps:null,Se={shaderID:ae,shaderType:r.type,shaderName:r.name,vertexShader:Q,fragmentShader:ie,defines:r.defines,customVertexShaderID:ve,customFragmentShaderID:Re,isRawShaderMaterial:r.isRawShaderMaterial===!0,glslVersion:r.glslVersion,precision:K,batching:ye,batchingColor:ye&&w._colorsTexture!==null,instancing:Xe,instancingColor:Xe&&w.instanceColor!==null,instancingMorph:Xe&&w.morphTexture!==null,outputColorSpace:Le===null?e.outputColorSpace:Le.isXRRenderTarget===!0?Le.texture.colorSpace:ColorManagement.workingColorSpace,alphaToCoverage:!!r.alphaToCoverage,map:Ne,matcap:ke,envMap:Oe,envMapMode:Oe&&I.mapping,envMapPMREM:Ke,envMapMaxLod:Ke?De.length-1:null,envMapSize:Ke?De[0].width:null,aoMap:Ze,lightMap:nt,bumpMap:ut,normalMap:Ye,displacementMap:it,emissiveMap:ft,normalMapObjectSpace:Ye&&r.normalMapType===ObjectSpaceNormalMap,normalMapTangentSpace:Ye&&r.normalMapType===TangentSpaceNormalMap,packedNormalMap:Ye&&r.normalMapType===TangentSpaceNormalMap&&hs(r.normalMap.format),metalnessMap:st,roughnessMap:pt,anisotropy:g,anisotropyMap:rt,clearcoat:ht,clearcoatMap:f,clearcoatNormalMap:a,clearcoatRoughnessMap:A,diffuseRoughness:Ge,diffuseRoughnessMap:Z,dispersion:et,retroreflection:ce,iridescence:Ve,iridescenceMap:z,iridescenceThicknessMap:te,sheen:be,sheenColorMap:oe,sheenRoughnessMap:F,specularMap:k,specularColorMap:re,specularIntensityMap:xe,transmission:Pe,transmissionMap:h,thicknessMap:H,gradientMap:q,opaque:r.transparent===!1&&r.blending===NormalBlending&&r.alphaToCoverage===!1,alphaMap:ee,alphaTest:fe,alphaHash:ue,combine:r.combine,mapUv:Ne&&b(r.map.channel),aoMapUv:Ze&&b(r.aoMap.channel),lightMapUv:nt&&b(r.lightMap.channel),bumpMapUv:ut&&b(r.bumpMap.channel),normalMapUv:Ye&&b(r.normalMap.channel),displacementMapUv:it&&b(r.displacementMap.channel),emissiveMapUv:ft&&b(r.emissiveMap.channel),metalnessMapUv:st&&b(r.metalnessMap.channel),roughnessMapUv:pt&&b(r.roughnessMap.channel),anisotropyMapUv:rt&&b(r.anisotropyMap.channel),clearcoatMapUv:f&&b(r.clearcoatMap.channel),clearcoatNormalMapUv:a&&b(r.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:A&&b(r.clearcoatRoughnessMap.channel),diffuseRoughnessMapUv:Z&&b(r.diffuseRoughnessMap.channel),iridescenceMapUv:z&&b(r.iridescenceMap.channel),iridescenceThicknessMapUv:te&&b(r.iridescenceThicknessMap.channel),sheenColorMapUv:oe&&b(r.sheenColorMap.channel),sheenRoughnessMapUv:F&&b(r.sheenRoughnessMap.channel),specularMapUv:k&&b(r.specularMap.channel),specularColorMapUv:re&&b(r.specularColorMap.channel),specularIntensityMapUv:xe&&b(r.specularIntensityMap.channel),transmissionMapUv:h&&b(r.transmissionMap.channel),thicknessMapUv:H&&b(r.thicknessMap.channel),alphaMapUv:ee&&b(r.alphaMap.channel),vertexTangents:!!W.attributes.tangent&&(Ye||g),vertexNormals:!!W.attributes.normal,vertexColors:r.vertexColors,vertexAlphas:r.vertexColors===!0&&!!W.attributes.color&&W.attributes.color.itemSize===4,pointsUvs:w.isPoints===!0&&!!W.attributes.uv&&(Ne||ee),fog:!!B,useFog:r.fog===!0,fogExp2:!!B&&B.isFogExp2,flatShading:r.wireframe===!1&&(r.flatShading===!0||W.attributes.normal===void 0&&Ye===!1&&(r.isMeshLambertMaterial||r.isMeshPhongMaterial||r.isMeshStandardMaterial||r.isMeshPhysicalMaterial)),sizeAttenuation:r.sizeAttenuation===!0,logarithmicDepthBuffer:U,reversedDepthBuffer:Me,skinning:w.isSkinnedMesh===!0,hasPositionAttribute:W.attributes.position!==void 0,morphTargets:W.morphAttributes.position!==void 0,morphNormals:W.morphAttributes.normal!==void 0,morphColors:W.morphAttributes.color!==void 0,morphTargetsCount:Ae,morphTextureStride:Ee,numSunLights:p.sun.length,numDirLights:p.directional.length,numPointLights:p.point.length,numSpotLights:p.spot.length,numSpotLightMaps:p.spotLightMap.length,numRectAreaLights:p.rectArea.length,numHemiLights:p.hemi.length,numSunLightShadows:p.sunShadowMap.length,numDirLightShadows:p.directionalShadowMap.length,numPointLightShadows:p.pointShadowMap.length,numSpotLightShadows:p.spotShadowMap.length,numSpotLightShadowsWithMaps:p.numSpotLightShadowsWithMaps,numLightProbeGrids:X.filter((de)=>de.texture!==null).length,numClippingPlanes:s.numPlanes,numClipIntersection:s.numIntersection,dithering:r.dithering,shadowMapEnabled:e.shadowMap.enabled&&L.length>0,shadowMapType:e.shadowMap.type,toneMapping:ne,decodeVideoTexture:Ne&&r.map.isVideoTexture===!0&&ColorManagement.getTransfer(r.map.colorSpace)===SRGBTransfer,decodeVideoTextureEmissive:ft&&r.emissiveMap.isVideoTexture===!0&&ColorManagement.getTransfer(r.emissiveMap.colorSpace)===SRGBTransfer,premultipliedAlpha:r.premultipliedAlpha,doubleSided:r.side===DoubleSide,flipSided:r.side===BackSide,useDepthPacking:r.depthPacking>=0,depthPacking:r.depthPacking||0,index0AttributeName:r.index0AttributeName,extensionClipCullDistance:he&&r.extensions.clipCullDistance===!0&&t.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(he&&r.extensions.multiDraw===!0||ye)&&t.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:t.has("KHR_parallel_shader_compile"),customProgramCacheKey:r.customProgramCacheKey()};Se.vertexUv1s=D.has(1);Se.vertexUv2s=D.has(2);Se.vertexUv3s=D.has(3);D.clear();return Se}function G(r){const p=[];if(r.shaderID)p.push(r.shaderID);else{p.push(r.customVertexShaderID);p.push(r.customFragmentShaderID)}if(r.defines!==void 0)for(const L in r.defines){p.push(L);p.push(r.defines[L])}if(r.isRawShaderMaterial===!1){c(p,r);l(p,r)}p.push(r.customProgramCacheKey);return p.join()}function c(r,p){r.push(p.precision);r.push(p.outputColorSpace);r.push(p.envMapMode);r.push(p.envMapPMREM);r.push(p.envMapMaxLod);r.push(p.envMapSize);r.push(p.mapUv);r.push(p.alphaMapUv);r.push(p.lightMapUv);r.push(p.aoMapUv);r.push(p.bumpMapUv);r.push(p.normalMapUv);r.push(p.displacementMapUv);r.push(p.emissiveMapUv);r.push(p.metalnessMapUv);r.push(p.roughnessMapUv);r.push(p.anisotropyMapUv);r.push(p.clearcoatMapUv);r.push(p.clearcoatNormalMapUv);r.push(p.clearcoatRoughnessMapUv);r.push(p.diffuseRoughnessMapUv);r.push(p.iridescenceMapUv);r.push(p.iridescenceThicknessMapUv);r.push(p.sheenColorMapUv);r.push(p.sheenRoughnessMapUv);r.push(p.specularMapUv);r.push(p.specularColorMapUv);r.push(p.specularIntensityMapUv);r.push(p.transmissionMapUv);r.push(p.thicknessMapUv);r.push(p.combine);r.push(p.fogExp2);r.push(p.sizeAttenuation);r.push(p.morphTargetsCount);r.push(p.numSunLights);r.push(p.numDirLights);r.push(p.numPointLights);r.push(p.numSpotLights);r.push(p.numSpotLightMaps);r.push(p.numHemiLights);r.push(p.numRectAreaLights);r.push(p.numSunLightShadows);r.push(p.numDirLightShadows);r.push(p.numPointLightShadows);r.push(p.numSpotLightShadows);r.push(p.numSpotLightShadowsWithMaps);r.push(p.numLightProbeGrids);r.push(p.shadowMapType);r.push(p.toneMapping);r.push(p.numClippingPlanes);r.push(p.numClipIntersection);r.push(p.depthPacking)}function l(r,p){u.disableAll();if(p.instancing)u.enable(0);if(p.instancingColor)u.enable(1);if(p.instancingMorph)u.enable(2);if(p.matcap)u.enable(3);if(p.envMap)u.enable(4);if(p.normalMapObjectSpace)u.enable(5);if(p.normalMapTangentSpace)u.enable(6);if(p.clearcoat)u.enable(7);if(p.iridescence)u.enable(8);if(p.alphaTest)u.enable(9);if(p.vertexColors)u.enable(10);if(p.vertexAlphas)u.enable(11);if(p.vertexUv1s)u.enable(12);if(p.vertexUv2s)u.enable(13);if(p.vertexUv3s)u.enable(14);if(p.vertexTangents)u.enable(15);if(p.anisotropy)u.enable(16);if(p.alphaHash)u.enable(17);if(p.batching)u.enable(18);if(p.dispersion)u.enable(19);if(p.retroreflection)u.enable(24);if(p.diffuseRoughness)u.enable(25);if(p.batchingColor)u.enable(20);if(p.gradientMap)u.enable(21);if(p.packedNormalMap)u.enable(22);if(p.vertexNormals)u.enable(23);r.push(u.mask);u.disableAll();if(p.fog)u.enable(0);if(p.useFog)u.enable(1);if(p.flatShading)u.enable(2);if(p.logarithmicDepthBuffer)u.enable(3);if(p.reversedDepthBuffer)u.enable(4);if(p.skinning)u.enable(5);if(p.morphTargets)u.enable(6);if(p.morphNormals)u.enable(7);if(p.morphColors)u.enable(8);if(p.premultipliedAlpha)u.enable(9);if(p.shadowMapEnabled)u.enable(10);if(p.doubleSided)u.enable(11);if(p.flipSided)u.enable(12);if(p.useDepthPacking)u.enable(13);if(p.dithering)u.enable(14);if(p.transmission)u.enable(15);if(p.sheen)u.enable(16);if(p.opaque)u.enable(17);if(p.pointsUvs)u.enable(18);if(p.decodeVideoTexture)u.enable(19);if(p.decodeVideoTextureEmissive)u.enable(20);if(p.alphaToCoverage)u.enable(21);if(p.numLightProbeGrids>0)u.enable(22);if(p.hasPositionAttribute)u.enable(23);r.push(u.mask)}function M(r){const p=_[r.type];let L;if(p){const V=ShaderLib[p];L=UniformsUtils.clone(V.uniforms)}else L=r.uniforms;return L}function y(r,p){let L=O.get(p);if(L!==void 0)++L.usedTimes;else{L=new us(e,p,r,d);P.push(L);O.set(p,L)}return L}function S(r){if(--r.usedTimes===0){const p=P.indexOf(r);P[p]=P[P.length-1];P.pop();O.delete(r.cacheKey);r.destroy()}}function x(r){E.remove(r)}function v(){E.dispose()}return{getParameters:T,getProgramCacheKey:G,getUniforms:M,acquireProgram:y,releaseProgram:S,releaseShaderCache:x,programs:P,dispose:v}}function _s(){let e=new WeakMap;function n(u){return e.has(u)}function t(u){let E=e.get(u);if(E===void 0){E={};e.set(u,E)}return E}function i(u){e.delete(u)}function d(u,E,D){e.get(u)[E]=D}function s(){e=new WeakMap}return{has:n,get:t,remove:i,update:d,dispose:s}}function gs(e,n){if(e.groupOrder!==n.groupOrder)return e.groupOrder-n.groupOrder;else if(e.renderOrder!==n.renderOrder)return e.renderOrder-n.renderOrder;else if(e.material.id!==n.material.id)return e.material.id-n.material.id;else if(e.materialVariant!==n.materialVariant)return e.materialVariant-n.materialVariant;else if(e.z!==n.z)return e.z-n.z;else return e.id-n.id}function Pn(e,n){if(e.groupOrder!==n.groupOrder)return e.groupOrder-n.groupOrder;else if(e.renderOrder!==n.renderOrder)return e.renderOrder-n.renderOrder;else if(e.z!==n.z)return n.z-e.z;else return e.id-n.id}function Dn(){const e=[];let n=0;const t=[],i=[],d=[];function s(){n=0;t.length=0;i.length=0;d.length=0}function u(_){let b=0;if(_.isInstancedMesh)b+=2;if(_.isSkinnedMesh)b+=1;return b}function E(_,b,T,G,c,l){let M=e[n];if(M===void 0){M={id:_.id,object:_,geometry:b,material:T,materialVariant:u(_),groupOrder:G,renderOrder:_.renderOrder,z:c,group:l};e[n]=M}else{M.id=_.id;M.object=_;M.geometry=b;M.material=T;M.materialVariant=u(_);M.groupOrder=G;M.renderOrder=_.renderOrder;M.z=c;M.group=l}n++;return M}function D(_,b,T,G,c,l,M){if(M.reversedDepth===!0)c=-c;const y=E(_,b,T,G,c,l);if(T.transmission>0)i.push(y);else if(T.transparent===!0)d.push(y);else t.push(y)}function P(_,b,T,G,c,l){const M=E(_,b,T,G,c,l);if(T.transmission>0)i.unshift(M);else if(T.transparent===!0)d.unshift(M);else t.unshift(M)}function O(_,b){if(t.length>1)t.sort(_||gs);if(i.length>1)i.sort(b||Pn);if(d.length>1)d.sort(b||Pn)}function U(){for(let _=n,b=e.length;_<b;_++){const T=e[_];if(T.id===null)break;T.id=null;T.object=null;T.geometry=null;T.material=null;T.group=null}}return{opaque:t,transmissive:i,transparent:d,init:s,push:D,unshift:P,finish:U,sort:O}}function vs(){let e=new WeakMap;function n(i,d){const s=e.get(i);let u;if(s===void 0){u=new Dn;e.set(i,[u])}else if(d>=s.length){u=new Dn;s.push(u)}else u=s[d];return u}function t(){e=new WeakMap}return{get:n,dispose:t}}function Ss(){const e={};return{get:function(n){if(e[n.id]!==void 0)return e[n.id];let t;switch(n.type){case"SunLight":case"DirectionalLight":t={direction:new Vector3,color:new Color};break;case"SpotLight":t={position:new Vector3,direction:new Vector3,color:new Color,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":t={position:new Vector3,color:new Color,distance:0,decay:0};break;case"HemisphereLight":t={direction:new Vector3,skyColor:new Color,groundColor:new Color};break;case"RectAreaLight":t={color:new Color,position:new Vector3,halfWidth:new Vector3,halfHeight:new Vector3};break}e[n.id]=t;return t}}}function Es(){const e={};return{get:function(n){if(e[n.id]!==void 0)return e[n.id];let t;switch(n.type){case"SunLight":case"DirectionalLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Vector2};break;case"SpotLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Vector2};break;case"PointLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Vector2,shadowCameraNear:1,shadowCameraFar:1000};break}e[n.id]=t;return t}}}let Ms=0;function xs(e,n){return(n.castShadow?2:0)-(e.castShadow?2:0)+(n.map?1:0)-(e.map?1:0)}function Ts(e){const n=new Ss,t=Es(),i={version:0,hash:{sunLength:-1,directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numSunShadows:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1},ambient:[0,0,0],sun:[],sunShadow:[],sunShadowMap:[],sunShadowMatrix:[],sunShadowCascade:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0},d=new Vector3,s=new Matrix4,u=new Matrix4;function E(P){let O=0,U=0,_=0,b=0,T=0,G=0,c=0,l=0,M=0,y=0,S=0,x=0,v=0,r=0,p=0,L=0;P.sort(xs);for(let w=0,X=P.length;w<X;w++){const B=P[w],{color:W,intensity:Y,distance:j}=B;let I=null;if(B.shadow&&B.shadow.map)if(B.shadow.map.texture.format===RGFormat)I=B.shadow.map.texture;else I=B.shadow.map.depthTexture||B.shadow.map.texture;if(B.isAmbientLight){O+=W.r*Y;U+=W.g*Y;_+=W.b*Y}else if(B.isSunLight){const ae=n.get(B);ae.color.copy(B.color).multiplyScalar(B.intensity);if(B.castShadow){const K=B.shadow,J=t.get(B);J.shadowIntensity=K.intensity;J.shadowBias=K.bias;J.shadowNormalBias=K.normalBias;J.shadowRadius=K.radius;J.shadowMapSize.copy(K.mapSize).multiply(K.getFrameExtents());i.sunShadow[T]=J;i.sunShadowMap[T]=I;const Ae=K.getViewportCount();for(let Ee=0;Ee<Ae;Ee++){i.sunShadowMatrix[G+Ee]=K.getMatrix(Ee);i.sunShadowCascade[G+Ee]=K._cascadeData[Ee]}G+=Ae;T++}i.sun[b]=ae;b++}else if(B.isDirectionalLight){const ae=n.get(B);ae.color.copy(B.color).multiplyScalar(B.intensity);if(B.castShadow){const K=B.shadow,J=t.get(B);J.shadowIntensity=K.intensity;J.shadowBias=K.bias;J.shadowNormalBias=K.normalBias;J.shadowRadius=K.radius;J.shadowMapSize=K.mapSize;i.directionalShadow[c]=J;i.directionalShadowMap[c]=I;i.directionalShadowMatrix[c]=B.shadow.matrix;x++}i.directional[c]=ae;c++}else if(B.isSpotLight){const ae=n.get(B);ae.position.setFromMatrixPosition(B.matrixWorld);ae.color.copy(W).multiplyScalar(Y);ae.distance=j;ae.coneCos=Math.cos(B.angle);ae.penumbraCos=Math.cos(B.angle*(1-B.penumbra));ae.decay=B.decay;i.spot[M]=ae;const K=B.shadow;if(B.map){i.spotLightMap[p]=B.map;p++;K.updateMatrices(B);if(B.castShadow)L++}i.spotLightMatrix[M]=K.matrix;if(B.castShadow){const J=t.get(B);J.shadowIntensity=K.intensity;J.shadowBias=K.bias;J.shadowNormalBias=K.normalBias;J.shadowRadius=K.radius;J.shadowMapSize=K.mapSize;i.spotShadow[M]=J;i.spotShadowMap[M]=I;r++}M++}else if(B.isRectAreaLight){const ae=n.get(B);ae.color.copy(W).multiplyScalar(Y);ae.halfWidth.set(B.width*0.5,0,0);ae.halfHeight.set(0,B.height*0.5,0);i.rectArea[y]=ae;y++}else if(B.isPointLight){const ae=n.get(B);ae.color.copy(B.color).multiplyScalar(B.intensity);ae.distance=B.distance;ae.decay=B.decay;if(B.castShadow){const K=B.shadow,J=t.get(B);J.shadowIntensity=K.intensity;J.shadowBias=K.bias;J.shadowNormalBias=K.normalBias;J.shadowRadius=K.radius;J.shadowMapSize=K.mapSize;J.shadowCameraNear=K.camera.near;J.shadowCameraFar=K.camera.far;i.pointShadow[l]=J;i.pointShadowMap[l]=I;i.pointShadowMatrix[l]=B.shadow.matrix;v++}i.point[l]=ae;l++}else if(B.isHemisphereLight){const ae=n.get(B);ae.skyColor.copy(B.color).multiplyScalar(Y);ae.groundColor.copy(B.groundColor).multiplyScalar(Y);i.hemi[S]=ae;S++}}if(y>0)if(e.has("OES_texture_float_linear")===!0){i.rectAreaLTC1=UniformsLib.LTC_FLOAT_1;i.rectAreaLTC2=UniformsLib.LTC_FLOAT_2}else{i.rectAreaLTC1=UniformsLib.LTC_HALF_1;i.rectAreaLTC2=UniformsLib.LTC_HALF_2}i.ambient[0]=O;i.ambient[1]=U;i.ambient[2]=_;const V=i.hash;if(V.sunLength!==b||V.directionalLength!==c||V.pointLength!==l||V.spotLength!==M||V.rectAreaLength!==y||V.hemiLength!==S||V.numSunShadows!==T||V.numDirectionalShadows!==x||V.numPointShadows!==v||V.numSpotShadows!==r||V.numSpotMaps!==p){i.sun.length=b;i.directional.length=c;i.spot.length=M;i.rectArea.length=y;i.point.length=l;i.hemi.length=S;i.sunShadow.length=T;i.sunShadowMap.length=T;i.sunShadowMatrix.length=G;i.sunShadowCascade.length=G;i.directionalShadow.length=x;i.directionalShadowMap.length=x;i.directionalShadowMatrix.length=x;i.pointShadow.length=v;i.pointShadowMap.length=v;i.pointShadowMatrix.length=v;i.spotShadow.length=r;i.spotShadowMap.length=r;i.spotLightMatrix.length=r+p-L;i.spotLightMap.length=p;i.numSpotLightShadowsWithMaps=L;V.sunLength=b;V.directionalLength=c;V.pointLength=l;V.spotLength=M;V.rectAreaLength=y;V.hemiLength=S;V.numSunShadows=T;V.numDirectionalShadows=x;V.numPointShadows=v;V.numSpotShadows=r;V.numSpotMaps=p;i.version=Ms++}}function D(P,O){let U=0,_=0,b=0,T=0,G=0,c=0;const l=O.matrixWorldInverse;for(let M=0,y=P.length;M<y;M++){const S=P[M];if(S.isSunLight){const x=i.sun[U];x.direction.setFromMatrixPosition(S.matrixWorld);x.direction.transformDirection(l);U++}else if(S.isDirectionalLight){const x=i.directional[_];x.direction.setFromMatrixPosition(S.matrixWorld);d.setFromMatrixPosition(S.target.matrixWorld);x.direction.sub(d);x.direction.transformDirection(l);_++}else if(S.isSpotLight){const x=i.spot[T];x.position.setFromMatrixPosition(S.matrixWorld);x.position.applyMatrix4(l);x.direction.setFromMatrixPosition(S.matrixWorld);d.setFromMatrixPosition(S.target.matrixWorld);x.direction.sub(d);x.direction.transformDirection(l);T++}else if(S.isRectAreaLight){const x=i.rectArea[G];x.position.setFromMatrixPosition(S.matrixWorld);x.position.applyMatrix4(l);u.identity();s.copy(S.matrixWorld);s.premultiply(l);u.extractRotation(s);x.halfWidth.set(S.width*0.5,0,0);x.halfHeight.set(0,S.height*0.5,0);x.halfWidth.applyMatrix4(u);x.halfHeight.applyMatrix4(u);G++}else if(S.isPointLight){const x=i.point[b];x.position.setFromMatrixPosition(S.matrixWorld);x.position.applyMatrix4(l);b++}else if(S.isHemisphereLight){const x=i.hemi[c];x.direction.setFromMatrixPosition(S.matrixWorld);x.direction.transformDirection(l);c++}}}return{setup:E,setupView:D,state:i}}function wn(e){const n=new Ts(e),t=[],i=[],d=[];function s(U){O.camera=U;t.length=0;i.length=0;d.length=0}function u(U){if(U.isLightProbeGrid)d.push(U);else t.push(U)}function E(U){i.push(U)}function D(){n.setup(t);d.sort((U,_)=>U.priority-_.priority||U.id-_.id)}function P(U){n.setupView(t,U)}const O={lightsArray:t,shadowsArray:i,lightProbeGridArray:d,camera:null,lights:n,transmissionRenderTarget:{},textureUnits:0};return{init:s,state:O,setupLights:D,setupLightsView:P,pushLight:u,pushShadow:E}}function As(e){let n=new WeakMap;function t(d,s=0){const u=n.get(d);let E;if(u===void 0){E=new wn(e);n.set(d,[E])}else if(s>=u.length){E=new wn(e);u.push(E)}else E=u[s];return E}function i(){n=new WeakMap}return{get:t,dispose:i}}const Rs=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,bs=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = textureLod( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution, 0.0 ).rg;
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = textureLod( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution, 0.0 ).r;
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( max( 0.0, squared_mean - mean * mean ) );
	gl_FragColor = vec4( mean, std_dev, 0.0, 1.0 );
}`,Cs=[new Vector3(1,0,0),new Vector3(-1,0,0),new Vector3(0,1,0),new Vector3(0,-1,0),new Vector3(0,0,1),new Vector3(0,0,-1)],Ls=[new Vector3(0,-1,0),new Vector3(0,-1,0),new Vector3(0,0,1),new Vector3(0,0,-1),new Vector3(0,-1,0),new Vector3(0,-1,0)],Un=new Matrix4,bt=new Vector3,Vt=new Vector3;function Ps(e,n,t){let i=new Frustum;const d=new Vector2,s=new Vector2,u=new Vector4,E=new MeshDepthMaterial,D=new MeshDistanceMaterial,P={},O=t.maxTextureSize,U={[FrontSide]:BackSide,[BackSide]:FrontSide,[DoubleSide]:DoubleSide},_=new ShaderMaterial({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new Vector2},radius:{value:4}},vertexShader:Rs,fragmentShader:bs}),b=_.clone();b.defines.HORIZONTAL_PASS=1;const T=new BufferGeometry;T.setAttribute("position",new BufferAttribute(new Float32Array([-1,-1,0.5,3,-1,0.5,-1,3,0.5]),3));const G=new Mesh(T,_),c=this;this.enabled=!1;this.autoUpdate=!0;this.needsUpdate=!1;this.type=PCFShadowMap;let l=this.type;this.render=function(v,r,p){if(c.enabled===!1)return;if(c.autoUpdate===!1&&c.needsUpdate===!1)return;if(v.length===0)return;if(this.type===PCFSoftShadowMap){warn("WebGLShadowMap: PCFSoftShadowMap has been removed. Using PCFShadowMap instead.");this.type=PCFShadowMap}const L=e.getRenderTarget(),V=e.getActiveCubeFace(),w=e.getActiveMipmapLevel(),X=e.state;X.setBlending(NoBlending);if(X.buffers.depth.getReversed()===!0)X.buffers.color.setClear(0,0,0,0);else X.buffers.color.setClear(1,1,1,1);X.buffers.depth.setTest(!0);X.setScissorTest(!1);const B=l!==this.type;if(B)r.traverse(function(W){if(W.material)if(Array.isArray(W.material))W.material.forEach((Y)=>Y.needsUpdate=!0);else W.material.needsUpdate=!0});for(let W=0,Y=v.length;W<Y;W++){const j=v[W],I=j.shadow;if(I===void 0){warn("WebGLShadowMap:",j,"has no shadow.");continue}if(I.autoUpdate===!1&&I.needsUpdate===!1)continue;d.copy(I.mapSize);const ae=I.getFrameExtents();d.multiply(ae);s.copy(I.mapSize);if(d.x>O||d.y>O){if(d.x>O){s.x=Math.floor(O/ae.x);d.x=s.x*ae.x;I.mapSize.x=s.x}if(d.y>O){s.y=Math.floor(O/ae.y);d.y=s.y*ae.y;I.mapSize.y=s.y}}const K=e.state.buffers.depth.getReversed();I.camera._reversedDepth=K;if(I.map===null||B===!0){if(I.map!==null){if(I.map.depthTexture!==null){I.map.depthTexture.dispose();I.map.depthTexture=null}I.map.dispose()}if(this.type===VSMShadowMap){if(j.isPointLight){warn("WebGLShadowMap: VSM shadow maps are not supported for PointLights. Use PCF or BasicShadowMap instead.");continue}I.map=new WebGLRenderTarget(d.x,d.y,{format:RGFormat,type:HalfFloatType,minFilter:LinearFilter,magFilter:LinearFilter,generateMipmaps:!1});I.map.texture.name=j.name+".shadowMap";I.map.depthTexture=new DepthTexture(d.x,d.y,FloatType);I.map.depthTexture.name=j.name+".shadowMapDepth";I.map.depthTexture.format=DepthFormat;I.map.depthTexture.compareFunction=null;I.map.depthTexture.minFilter=NearestFilter;I.map.depthTexture.magFilter=NearestFilter}else{if(j.isPointLight){I.map=new WebGLCubeRenderTarget(d.x);I.map.depthTexture=new CubeDepthTexture(d.x,UnsignedIntType)}else{I.map=new WebGLRenderTarget(d.x,d.y);I.map.depthTexture=new DepthTexture(d.x,d.y,UnsignedIntType)}I.map.depthTexture.name=j.name+".shadowMap";I.map.depthTexture.format=DepthFormat;if(this.type===PCFShadowMap){I.map.depthTexture.compareFunction=K?GreaterEqualCompare:LessEqualCompare;I.map.depthTexture.minFilter=LinearFilter;I.map.depthTexture.magFilter=LinearFilter}else{I.map.depthTexture.compareFunction=null;I.map.depthTexture.minFilter=NearestFilter;I.map.depthTexture.magFilter=NearestFilter}}I.camera.updateProjectionMatrix()}if(I.map.isWebGLCubeRenderTarget!==!0&&(I.map.width!==d.x||I.map.height!==d.y))I.map.setSize(d.x,d.y);const J=I.map.isWebGLCubeRenderTarget?6:I.getViewportCount();if(j.isPointLight!==!0)I.updateMatrices(j,p);const Ae=(I.camera.layers.mask&4294967294)!==0?I.camera.layers:p.layers;for(let Ee=0;Ee<J;Ee++){const Q=I.getCamera(Ee);if(j.isPointLight){const{camera:ie,matrix:ve}=I,Re=j.distance||ie.far;if(Re!==ie.far){ie.far=Re;ie.updateProjectionMatrix()}bt.setFromMatrixPosition(j.matrixWorld);ie.position.copy(bt);Vt.copy(ie.position);Vt.add(Cs[Ee]);ie.up.copy(Ls[Ee]);ie.lookAt(Vt);ie.updateMatrixWorld();ve.makeTranslation(-bt.x,-bt.y,-bt.z);Un.multiplyMatrices(ie.projectionMatrix,ie.matrixWorldInverse);I._frustum.setFromProjectionMatrix(Un,ie.coordinateSystem,ie.reversedDepth)}if(I.map.isWebGLCubeRenderTarget){e.setRenderTarget(I.map,Ee);e.clear()}else{if(Ee===0){e.setRenderTarget(I.map);e.clear()}const ie=I.getViewport(Ee);u.set(s.x*ie.x,s.y*ie.y,s.x*ie.z,s.y*ie.w);X.viewport(u)}i=I.getFrustum(Ee);S(r,p,Q,j,Ae,this.type)}if(I.isPointLightShadow!==!0&&this.type===VSMShadowMap)M(I,p);I.needsUpdate=!1}l=this.type;c.needsUpdate=!1;e.setRenderTarget(L,V,w)};function M(v,r){const p=n.update(G);if(_.defines.VSM_SAMPLES!==v.blurSamples){_.defines.VSM_SAMPLES=v.blurSamples;b.defines.VSM_SAMPLES=v.blurSamples;_.needsUpdate=!0;b.needsUpdate=!0}if(v.mapPass===null)v.mapPass=new WebGLRenderTarget(d.x,d.y,{format:RGFormat,type:HalfFloatType});else if(v.mapPass.width!==v.map.width||v.mapPass.height!==v.map.height)v.mapPass.setSize(v.map.width,v.map.height);_.uniforms.shadow_pass.value=v.map.depthTexture;_.uniforms.resolution.value.set(v.map.width,v.map.height);_.uniforms.radius.value=v.radius;e.setRenderTarget(v.mapPass);e.clear();e.renderBufferDirect(r,null,p,_,G,null);b.uniforms.shadow_pass.value=v.mapPass.texture;b.uniforms.resolution.value.set(v.map.width,v.map.height);b.uniforms.radius.value=v.radius;e.setRenderTarget(v.map);e.clear();e.renderBufferDirect(r,null,p,b,G,null)}function y(v,r,p,L){let V=null;const w=p.isPointLight===!0?v.customDistanceMaterial:v.customDepthMaterial;if(w!==void 0)V=w;else{V=p.isPointLight===!0?D:E;if(e.localClippingEnabled&&r.clipShadows===!0&&Array.isArray(r.clippingPlanes)&&r.clippingPlanes.length!==0||r.displacementMap&&r.displacementScale!==0||r.alphaMap&&r.alphaTest>0||r.map&&r.alphaTest>0||r.alphaToCoverage===!0){const X=V.uuid,B=r.uuid;let W=P[X];if(W===void 0){W={};P[X]=W}let Y=W[B];if(Y===void 0){Y=V.clone();W[B]=Y;r.addEventListener("dispose",x)}V=Y}}V.visible=r.visible;V.wireframe=r.wireframe;if(L===VSMShadowMap)V.side=r.shadowSide!==null?r.shadowSide:r.side;else V.side=r.shadowSide!==null?r.shadowSide:U[r.side];V.alphaMap=r.alphaMap;V.alphaTest=r.alphaToCoverage===!0?0.5:r.alphaTest;V.map=r.map;V.clipShadows=r.clipShadows;V.clippingPlanes=r.clippingPlanes;V.clipIntersection=r.clipIntersection;V.displacementMap=r.displacementMap;V.displacementScale=r.displacementScale;V.displacementBias=r.displacementBias;V.wireframeLinewidth=r.wireframeLinewidth;V.linewidth=r.linewidth;if(p.isPointLight===!0&&V.isMeshDistanceMaterial===!0){const X=e.properties.get(V);X.light=p}return V}function S(v,r,p,L,V,w){if(v.visible===!1)return;if(v.layers.test(V)&&(v.isMesh||v.isLine||v.isPoints)){if((v.castShadow||v.receiveShadow&&w===VSMShadowMap)&&(!v.frustumCulled||v.intersectsFrustum(i))){v.modelViewMatrix.multiplyMatrices(p.matrixWorldInverse,v.matrixWorld);const W=n.update(v),Y=v.material;if(Array.isArray(Y)){const j=W.groups;for(let I=0,ae=j.length;I<ae;I++){const K=j[I],J=Y[K.materialIndex];if(J&&J.visible){const Ae=y(v,J,L,w);v.onBeforeShadow(e,v,r,p,W,Ae,K);e.renderBufferDirect(p,null,W,Ae,v,K);v.onAfterShadow(e,v,r,p,W,Ae,K)}}}else if(Y.visible){const j=y(v,Y,L,w);v.onBeforeShadow(e,v,r,p,W,j,null);e.renderBufferDirect(p,null,W,j,v,null);v.onAfterShadow(e,v,r,p,W,j,null)}}}const B=v.children;for(let W=0,Y=B.length;W<Y;W++)S(B[W],r,p,L,V,w)}function x(v){v.target.removeEventListener("dispose",x);for(const p in P){const L=P[p],V=v.target.uuid;if(V in L){L[V].dispose();delete L[V]}}}}function Ds(e,n){function t(){let h=!1;const H=new Vector4;let q=null;const ee=new Vector4(0,0,0,0);return{setMask:function(fe){if(q!==fe&&!h){e.colorMask(fe,fe,fe,fe);q=fe}},setLocked:function(fe){h=fe},setClear:function(fe,ue,he,ne,De){if(De===!0){fe*=ne;ue*=ne;he*=ne}H.set(fe,ue,he,ne);if(ee.equals(H)===!1){e.clearColor(fe,ue,he,ne);ee.copy(H)}},reset:function(){h=!1;q=null;ee.set(-1,0,0,0)}}}function i(){let h=!1,H=!1,q=null,ee=null,fe=null;return{setReversed:function(ue){if(H!==ue){const he=n.get("EXT_clip_control");if(ue)he.clipControlEXT(he.LOWER_LEFT_EXT,he.ZERO_TO_ONE_EXT);else he.clipControlEXT(he.LOWER_LEFT_EXT,he.NEGATIVE_ONE_TO_ONE_EXT);H=ue;const ne=fe;fe=null;this.setClear(ne)}},getReversed:function(){return H},setTest:function(ue){if(ue)Me(e.DEPTH_TEST);else Xe(e.DEPTH_TEST)},setMask:function(ue){if(q!==ue&&!h){e.depthMask(ue);q=ue}},setFunc:function(ue){if(H)ue=Kn[ue];if(ee!==ue){switch(ue){case NeverDepth:e.depthFunc(e.NEVER);break;case AlwaysDepth:e.depthFunc(e.ALWAYS);break;case LessDepth:e.depthFunc(e.LESS);break;case LessEqualDepth:e.depthFunc(e.LEQUAL);break;case EqualDepth:e.depthFunc(e.EQUAL);break;case GreaterEqualDepth:e.depthFunc(e.GEQUAL);break;case GreaterDepth:e.depthFunc(e.GREATER);break;case NotEqualDepth:e.depthFunc(e.NOTEQUAL);break;default:e.depthFunc(e.LEQUAL)}ee=ue}},setLocked:function(ue){h=ue},setClear:function(ue){if(fe!==ue){fe=ue;if(H)ue=1-ue;e.clearDepth(ue)}},reset:function(){h=!1;q=null;ee=null;fe=null;H=!1}}}function d(){let h=!1,H=null,q=null,ee=null,fe=null,ue=null,he=null,ne=null,De=null;return{setTest:function(Se){if(!h)if(Se)Me(e.STENCIL_TEST);else Xe(e.STENCIL_TEST)},setMask:function(Se){if(H!==Se&&!h){e.stencilMask(Se);H=Se}},setFunc:function(Se,de,we){if(q!==Se||ee!==de||fe!==we){e.stencilFunc(Se,de,we);q=Se;ee=de;fe=we}},setOp:function(Se,de,we){if(ue!==Se||he!==de||ne!==we){e.stencilOp(Se,de,we);ue=Se;he=de;ne=we}},setLocked:function(Se){h=Se},setClear:function(Se){if(De!==Se){e.clearStencil(Se);De=Se}},reset:function(){h=!1;H=null;q=null;ee=null;fe=null;ue=null;he=null;ne=null;De=null}}}const s=new t,u=new i,E=new d;let D={};const P=new WeakMap;let O={},U={},_={},b=new WeakMap,T=[],G=null,c=!1,l=null,M=null,y=null,S=null,x=null,v=null,r=null,p=new Color(0,0,0),L=0,V=!1,w=null,X=null,B=null,W=null,Y=null;const j=e.getParameter(e.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let I=!1,ae=0;const K=e.getParameter(e.VERSION);if(K.indexOf("WebGL")!==-1){ae=parseFloat(/^WebGL (\d)/.exec(K)[1]);I=ae>=1}else if(K.indexOf("OpenGL ES")!==-1){ae=parseFloat(/^OpenGL ES (\d)/.exec(K)[1]);I=ae>=2}let J=null,Ae={};const Ee=e.getParameter(e.SCISSOR_BOX),Q=e.getParameter(e.VIEWPORT),ie=new Vector4().fromArray(Ee),ve=new Vector4().fromArray(Q);function Re(h,H,q,ee){const fe=new Uint8Array(4),ue=e.createTexture();e.bindTexture(h,ue);e.texParameteri(h,e.TEXTURE_MIN_FILTER,e.NEAREST);e.texParameteri(h,e.TEXTURE_MAG_FILTER,e.NEAREST);for(let he=0;he<q;he++)if(h===e.TEXTURE_3D||h===e.TEXTURE_2D_ARRAY)e.texImage3D(H,0,e.RGBA,1,1,ee,0,e.RGBA,e.UNSIGNED_BYTE,fe);else e.texImage2D(H+he,0,e.RGBA,1,1,0,e.RGBA,e.UNSIGNED_BYTE,fe);return ue}const Le={};Le[e.TEXTURE_2D]=Re(e.TEXTURE_2D,e.TEXTURE_2D,1);Le[e.TEXTURE_CUBE_MAP]=Re(e.TEXTURE_CUBE_MAP,e.TEXTURE_CUBE_MAP_POSITIVE_X,6);Le[e.TEXTURE_2D_ARRAY]=Re(e.TEXTURE_2D_ARRAY,e.TEXTURE_2D_ARRAY,1,1);Le[e.TEXTURE_3D]=Re(e.TEXTURE_3D,e.TEXTURE_3D,1,1);s.setClear(0,0,0,1);u.setClear(1);E.setClear(0);Me(e.DEPTH_TEST);u.setFunc(LessEqualDepth);Ye(!1);it(CullFaceBack);Me(e.CULL_FACE);nt(NoBlending);function Me(h){if(O[h]!==!0){e.enable(h);O[h]=!0}}function Xe(h){if(O[h]!==!1){e.disable(h);O[h]=!1}}function ye(h,H){if(h===e.FRAMEBUFFER){if(_[e.DRAW_FRAMEBUFFER]===H&&_[e.READ_FRAMEBUFFER]===H)return!1;e.bindFramebuffer(e.FRAMEBUFFER,H);_[e.DRAW_FRAMEBUFFER]=H;_[e.READ_FRAMEBUFFER]=H;return!0}if(_[h]===H)return!1;e.bindFramebuffer(h,H);_[h]=H;return!0}function Ne(h){if(h===e.FRAMEBUFFER)h=e.DRAW_FRAMEBUFFER;return _[h]||null}function ke(h,H){let q=T,ee=!1;if(h){q=b.get(H);if(q===void 0){q=[];b.set(H,q)}const fe=h.textures;if(q.length!==fe.length||q[0]!==e.COLOR_ATTACHMENT0){for(let ue=0,he=fe.length;ue<he;ue++)q[ue]=e.COLOR_ATTACHMENT0+ue;q.length=fe.length;ee=!0}}else if(q[0]!==e.BACK){q[0]=e.BACK;ee=!0}if(ee)e.drawBuffers(q)}function Oe(h){if(G!==h){e.useProgram(h);G=h;return!0}return!1}const Ke={[AddEquation]:e.FUNC_ADD,[SubtractEquation]:e.FUNC_SUBTRACT,[ReverseSubtractEquation]:e.FUNC_REVERSE_SUBTRACT};Ke[MinEquation]=e.MIN;Ke[MaxEquation]=e.MAX;const Ze={[ZeroFactor]:e.ZERO,[OneFactor]:e.ONE,[SrcColorFactor]:e.SRC_COLOR,[SrcAlphaFactor]:e.SRC_ALPHA,[SrcAlphaSaturateFactor]:e.SRC_ALPHA_SATURATE,[DstColorFactor]:e.DST_COLOR,[DstAlphaFactor]:e.DST_ALPHA,[OneMinusSrcColorFactor]:e.ONE_MINUS_SRC_COLOR,[OneMinusSrcAlphaFactor]:e.ONE_MINUS_SRC_ALPHA,[OneMinusDstColorFactor]:e.ONE_MINUS_DST_COLOR,[OneMinusDstAlphaFactor]:e.ONE_MINUS_DST_ALPHA,[ConstantColorFactor]:e.CONSTANT_COLOR,[OneMinusConstantColorFactor]:e.ONE_MINUS_CONSTANT_COLOR,[ConstantAlphaFactor]:e.CONSTANT_ALPHA,[OneMinusConstantAlphaFactor]:e.ONE_MINUS_CONSTANT_ALPHA};function nt(h,H,q,ee,fe,ue,he,ne,De,Se){if(h===NoBlending){if(c===!0){Xe(e.BLEND);c=!1}return}if(c===!1){Me(e.BLEND);c=!0}if(h!==CustomBlending){if(h!==l||Se!==V){if(M!==AddEquation||x!==AddEquation){e.blendEquation(e.FUNC_ADD);M=AddEquation;x=AddEquation}if(Se)switch(h){case NormalBlending:e.blendFuncSeparate(e.ONE,e.ONE_MINUS_SRC_ALPHA,e.ONE,e.ONE_MINUS_SRC_ALPHA);break;case AdditiveBlending:e.blendFunc(e.ONE,e.ONE);break;case SubtractiveBlending:e.blendFuncSeparate(e.ZERO,e.ONE_MINUS_SRC_COLOR,e.ZERO,e.ONE);break;case MultiplyBlending:e.blendFuncSeparate(e.DST_COLOR,e.ONE_MINUS_SRC_ALPHA,e.ZERO,e.ONE);break;default:error("WebGLState: Invalid blending: ",h);break}else switch(h){case NormalBlending:e.blendFuncSeparate(e.SRC_ALPHA,e.ONE_MINUS_SRC_ALPHA,e.ONE,e.ONE_MINUS_SRC_ALPHA);break;case AdditiveBlending:e.blendFuncSeparate(e.SRC_ALPHA,e.ONE,e.ONE,e.ONE);break;case SubtractiveBlending:error("WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case MultiplyBlending:error("WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:error("WebGLState: Invalid blending: ",h);break}y=null;S=null;v=null;r=null;p.set(0,0,0);L=0;l=h;V=Se}return}fe=fe||H;ue=ue||q;he=he||ee;if(H!==M||fe!==x){e.blendEquationSeparate(Ke[H],Ke[fe]);M=H;x=fe}if(q!==y||ee!==S||ue!==v||he!==r){e.blendFuncSeparate(Ze[q],Ze[ee],Ze[ue],Ze[he]);y=q;S=ee;v=ue;r=he}if(ne.equals(p)===!1||De!==L){e.blendColor(ne.r,ne.g,ne.b,De);p.copy(ne);L=De}l=h;V=!1}function ut(h,H){h.side===DoubleSide?Xe(e.CULL_FACE):Me(e.CULL_FACE);let q=h.side===BackSide;if(H)q=!q;Ye(q);h.blending===NormalBlending&&h.transparent===!1?nt(NoBlending):nt(h.blending,h.blendEquation,h.blendSrc,h.blendDst,h.blendEquationAlpha,h.blendSrcAlpha,h.blendDstAlpha,h.blendColor,h.blendAlpha,h.premultipliedAlpha);u.setFunc(h.depthFunc);u.setTest(h.depthTest);u.setMask(h.depthWrite);s.setMask(h.colorWrite);const ee=h.stencilWrite;E.setTest(ee);if(ee){E.setMask(h.stencilWriteMask);E.setFunc(h.stencilFunc,h.stencilRef,h.stencilFuncMask);E.setOp(h.stencilFail,h.stencilZFail,h.stencilZPass)}st(h.polygonOffset,h.polygonOffsetFactor,h.polygonOffsetUnits);h.alphaToCoverage===!0?Me(e.SAMPLE_ALPHA_TO_COVERAGE):Xe(e.SAMPLE_ALPHA_TO_COVERAGE)}function Ye(h){if(w!==h){if(h)e.frontFace(e.CW);else e.frontFace(e.CCW);w=h}}function it(h){if(h!==CullFaceNone){Me(e.CULL_FACE);if(h!==X)if(h===CullFaceBack)e.cullFace(e.BACK);else if(h===CullFaceFront)e.cullFace(e.FRONT);else e.cullFace(e.FRONT_AND_BACK)}else Xe(e.CULL_FACE);X=h}function ft(h){if(h!==B){if(I)e.lineWidth(h);B=h}}function st(h,H,q){if(h){Me(e.POLYGON_OFFSET_FILL);if(W!==H||Y!==q){W=H;Y=q;if(u.getReversed()){H=-H;q=-q}e.polygonOffset(H,q)}}else Xe(e.POLYGON_OFFSET_FILL)}function pt(h){if(h)Me(e.SCISSOR_TEST);else Xe(e.SCISSOR_TEST)}function g(h){if(h===void 0)h=e.TEXTURE0+j-1;if(J!==h){e.activeTexture(h);J=h}}function ht(h,H,q){if(q===void 0)if(J===null)q=e.TEXTURE0+j-1;else q=J;let ee=Ae[q];if(ee===void 0){ee={type:void 0,texture:void 0};Ae[q]=ee}if(ee.type!==h||ee.texture!==H){if(J!==q){e.activeTexture(q);J=q}e.bindTexture(h,H||Le[h]);ee.type=h;ee.texture=H}}function Ge(){const h=Ae[J];if(h!==void 0&&h.type!==void 0){e.bindTexture(h.type,null);h.type=void 0;h.texture=void 0}}function et(){try{e.compressedTexImage2D(...arguments)}catch(h){error("WebGLState:",h)}}function ce(){try{e.compressedTexImage3D(...arguments)}catch(h){error("WebGLState:",h)}}function Ve(){try{e.texSubImage2D(...arguments)}catch(h){error("WebGLState:",h)}}function be(){try{e.texSubImage3D(...arguments)}catch(h){error("WebGLState:",h)}}function Pe(){try{e.compressedTexSubImage2D(...arguments)}catch(h){error("WebGLState:",h)}}function rt(){try{e.compressedTexSubImage3D(...arguments)}catch(h){error("WebGLState:",h)}}function f(){try{e.texStorage2D(...arguments)}catch(h){error("WebGLState:",h)}}function a(){try{e.texStorage3D(...arguments)}catch(h){error("WebGLState:",h)}}function A(){try{e.texImage2D(...arguments)}catch(h){error("WebGLState:",h)}}function Z(){try{e.texImage3D(...arguments)}catch(h){error("WebGLState:",h)}}function z(h){if(U[h]!==void 0)return U[h];else return e.getParameter(h)}function te(h,H){if(U[h]!==H){e.pixelStorei(h,H);U[h]=H}}function oe(h){if(ie.equals(h)===!1){e.scissor(h.x,h.y,h.z,h.w);ie.copy(h)}}function F(h){if(ve.equals(h)===!1){e.viewport(h.x,h.y,h.z,h.w);ve.copy(h)}}function k(h,H){let q=P.get(H);if(q===void 0){q=new WeakMap;P.set(H,q)}let ee=q.get(h);if(ee===void 0){ee=e.getUniformBlockIndex(H,h.name);e.uniformBlockBinding(H,ee,ee);q.set(h,ee)}}function re(h,H,q){const fe=P.get(H).get(h);if(D[fe]!==q){e.bindBufferBase(e.UNIFORM_BUFFER,fe,q);D[fe]=q}}function xe(){e.disable(e.BLEND);e.disable(e.CULL_FACE);e.disable(e.DEPTH_TEST);e.disable(e.POLYGON_OFFSET_FILL);e.disable(e.SCISSOR_TEST);e.disable(e.STENCIL_TEST);e.disable(e.SAMPLE_ALPHA_TO_COVERAGE);e.blendEquation(e.FUNC_ADD);e.blendFunc(e.ONE,e.ZERO);e.blendFuncSeparate(e.ONE,e.ZERO,e.ONE,e.ZERO);e.blendColor(0,0,0,0);e.colorMask(!0,!0,!0,!0);e.clearColor(0,0,0,0);e.depthMask(!0);e.depthFunc(e.LESS);u.setReversed(!1);e.clearDepth(1);e.stencilMask(4294967295);e.stencilFunc(e.ALWAYS,0,4294967295);e.stencilOp(e.KEEP,e.KEEP,e.KEEP);e.clearStencil(0);e.cullFace(e.BACK);e.frontFace(e.CCW);e.polygonOffset(0,0);e.activeTexture(e.TEXTURE0);e.bindFramebuffer(e.FRAMEBUFFER,null);e.bindFramebuffer(e.DRAW_FRAMEBUFFER,null);e.bindFramebuffer(e.READ_FRAMEBUFFER,null);e.useProgram(null);e.lineWidth(1);e.scissor(0,0,e.canvas.width,e.canvas.height);e.viewport(0,0,e.canvas.width,e.canvas.height);e.pixelStorei(e.PACK_ALIGNMENT,4);e.pixelStorei(e.UNPACK_ALIGNMENT,4);e.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,!1);e.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1);e.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,e.BROWSER_DEFAULT_WEBGL);e.pixelStorei(e.PACK_ROW_LENGTH,0);e.pixelStorei(e.PACK_SKIP_PIXELS,0);e.pixelStorei(e.PACK_SKIP_ROWS,0);e.pixelStorei(e.UNPACK_ROW_LENGTH,0);e.pixelStorei(e.UNPACK_IMAGE_HEIGHT,0);e.pixelStorei(e.UNPACK_SKIP_PIXELS,0);e.pixelStorei(e.UNPACK_SKIP_ROWS,0);e.pixelStorei(e.UNPACK_SKIP_IMAGES,0);O={};U={};J=null;Ae={};_={};D={};b=new WeakMap;T=[];G=null;c=!1;l=null;M=null;y=null;S=null;x=null;v=null;r=null;p=new Color(0,0,0);L=0;V=!1;w=null;X=null;B=null;W=null;Y=null;ie.set(0,0,e.canvas.width,e.canvas.height);ve.set(0,0,e.canvas.width,e.canvas.height);s.reset();u.reset();E.reset()}return{buffers:{color:s,depth:u,stencil:E},enable:Me,disable:Xe,bindFramebuffer:ye,getBoundFramebuffer:Ne,drawBuffers:ke,useProgram:Oe,setBlending:nt,setMaterial:ut,setFlipSided:Ye,setCullFace:it,setLineWidth:ft,setPolygonOffset:st,setScissorTest:pt,activeTexture:g,bindTexture:ht,unbindTexture:Ge,compressedTexImage2D:et,compressedTexImage3D:ce,texImage2D:A,texImage3D:Z,pixelStorei:te,getParameter:z,updateUBOMapping:k,uniformBlockBinding:re,texStorage2D:f,texStorage3D:a,texSubImage2D:Ve,texSubImage3D:be,compressedTexSubImage2D:Pe,compressedTexSubImage3D:rt,scissor:oe,viewport:F,reset:xe}}function ws(e,n,t,i,d,s,u){const E=n.has("WEBGL_multisampled_render_to_texture")?n.get("WEBGL_multisampled_render_to_texture"):null,D=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),P=new Vector2,O=new WeakMap,U=new Set;let _;const b=new WeakMap,T=new Set,G=new FinalizationRegistry((f)=>T.delete(f));let c=!1;try{c=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch(f){}function l(f,a){return c?new OffscreenCanvas(f,a):Yn("canvas")}function M(f,a,A){let Z=1;const z=rt(f);if(z.width>A||z.height>A)Z=A/Math.max(z.width,z.height);if(Z<1)if(typeof HTMLImageElement<"u"&&f instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&f instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&f instanceof ImageBitmap||typeof VideoFrame<"u"&&f instanceof VideoFrame){const te=Math.floor(Z*z.width),oe=Math.floor(Z*z.height);if(_===void 0)_=l(te,oe);const F=a?l(te,oe):_;F.width=te;F.height=oe;F.getContext("2d").drawImage(f,0,0,te,oe);warn("WebGLRenderer: Texture has been resized from ("+z.width+"x"+z.height+") to ("+te+"x"+oe+").");return F}else{if("data"in f)warn("WebGLRenderer: Image in DataTexture is too big ("+z.width+"x"+z.height+").");return f}return f}function y(f){if(f.type===FloatType&&(n.has("OES_texture_float_linear")===!1||n.has("EXT_color_buffer_float")===!1))return!1;return f.generateMipmaps}function S(f){e.generateMipmap(f)}function x(f){if(f.isWebGLCubeRenderTarget)return e.TEXTURE_CUBE_MAP;if(f.isWebGL3DRenderTarget)return e.TEXTURE_3D;if(f.isWebGLArrayRenderTarget||f.isCompressedArrayTexture)return e.TEXTURE_2D_ARRAY;return e.TEXTURE_2D}function v(f,a,A,Z,z,te=!1){if(f!==null){if(e[f]!==void 0)return e[f];warn("WebGLRenderer: Attempt to use non-existing WebGL internal format '"+f+"'")}let oe;if(Z){oe=n.get("EXT_texture_norm16");if(!oe)warn("WebGLRenderer: Unable to use normalized textures without EXT_texture_norm16 extension")}let F=a;if(a===e.RED){if(A===e.FLOAT)F=e.R32F;if(A===e.HALF_FLOAT)F=e.R16F;if(A===e.UNSIGNED_BYTE)F=e.R8;if(A===e.UNSIGNED_SHORT&&oe)F=oe.R16_EXT;if(A===e.SHORT&&oe)F=oe.R16_SNORM_EXT}if(a===e.RED_INTEGER){if(A===e.UNSIGNED_BYTE)F=e.R8UI;if(A===e.UNSIGNED_SHORT)F=e.R16UI;if(A===e.UNSIGNED_INT)F=e.R32UI;if(A===e.BYTE)F=e.R8I;if(A===e.SHORT)F=e.R16I;if(A===e.INT)F=e.R32I}if(a===e.RG){if(A===e.FLOAT)F=e.RG32F;if(A===e.HALF_FLOAT)F=e.RG16F;if(A===e.UNSIGNED_BYTE)F=e.RG8;if(A===e.UNSIGNED_SHORT&&oe)F=oe.RG16_EXT;if(A===e.SHORT&&oe)F=oe.RG16_SNORM_EXT}if(a===e.RG_INTEGER){if(A===e.UNSIGNED_BYTE)F=e.RG8UI;if(A===e.UNSIGNED_SHORT)F=e.RG16UI;if(A===e.UNSIGNED_INT)F=e.RG32UI;if(A===e.BYTE)F=e.RG8I;if(A===e.SHORT)F=e.RG16I;if(A===e.INT)F=e.RG32I}if(a===e.RGB_INTEGER){if(A===e.UNSIGNED_BYTE)F=e.RGB8UI;if(A===e.UNSIGNED_SHORT)F=e.RGB16UI;if(A===e.UNSIGNED_INT)F=e.RGB32UI;if(A===e.BYTE)F=e.RGB8I;if(A===e.SHORT)F=e.RGB16I;if(A===e.INT)F=e.RGB32I}if(a===e.RGBA_INTEGER){if(A===e.UNSIGNED_BYTE)F=e.RGBA8UI;if(A===e.UNSIGNED_SHORT)F=e.RGBA16UI;if(A===e.UNSIGNED_INT)F=e.RGBA32UI;if(A===e.BYTE)F=e.RGBA8I;if(A===e.SHORT)F=e.RGBA16I;if(A===e.INT)F=e.RGBA32I}if(a===e.RGB){if(A===e.UNSIGNED_SHORT&&oe)F=oe.RGB16_EXT;if(A===e.SHORT&&oe)F=oe.RGB16_SNORM_EXT;if(A===e.UNSIGNED_INT_5_9_9_9_REV)F=e.RGB9_E5;if(A===e.UNSIGNED_INT_10F_11F_11F_REV)F=e.R11F_G11F_B10F}if(a===e.RGBA){const k=te?LinearTransfer:ColorManagement.getTransfer(z);if(A===e.FLOAT)F=e.RGBA32F;if(A===e.HALF_FLOAT)F=e.RGBA16F;if(A===e.UNSIGNED_BYTE)F=k===SRGBTransfer?e.SRGB8_ALPHA8:e.RGBA8;if(A===e.UNSIGNED_SHORT&&oe)F=oe.RGBA16_EXT;if(A===e.SHORT&&oe)F=oe.RGBA16_SNORM_EXT;if(A===e.UNSIGNED_SHORT_4_4_4_4)F=e.RGBA4;if(A===e.UNSIGNED_SHORT_5_5_5_1)F=e.RGB5_A1}if(F===e.R16F||F===e.R32F||F===e.RG16F||F===e.RG32F||F===e.RGBA16F||F===e.RGBA32F)n.get("EXT_color_buffer_float");return F}function r(f,a){let A;if(f){if(a===null||a===UnsignedIntType||a===UnsignedInt248Type)A=e.DEPTH24_STENCIL8;else if(a===FloatType)A=e.DEPTH32F_STENCIL8;else if(a===UnsignedShortType){A=e.DEPTH24_STENCIL8;warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")}}else if(a===null||a===UnsignedIntType||a===UnsignedInt248Type)A=e.DEPTH_COMPONENT24;else if(a===FloatType)A=e.DEPTH_COMPONENT32F;else if(a===UnsignedShortType)A=e.DEPTH_COMPONENT16;return A}function p(f,a){if(y(f)===!0||f.isFramebufferTexture&&f.minFilter!==NearestFilter&&f.minFilter!==LinearFilter)return Math.log2(Math.max(a.width,a.height))+1;else if(f.mipmaps.length>0)return f.mipmaps.length;else if(f.isCompressedTexture&&Array.isArray(f.image))return a.mipmaps.length;else return 1}function L(f){const a=new WeakRef(f);i.get(f).__ref=a;T.add(a);G.register(f,a,a)}function V(f){const a=i.get(f).__ref;if(a===void 0)return;T.delete(a);G.unregister(a)}function w(f){B(f.target)}function X(f){W(f.target)}function B(f){f.removeEventListener("dispose",w);V(f);j(f);if(f.isVideoTexture)O.delete(f);if(f.isHTMLTexture)U.delete(f)}function W(f){f.removeEventListener("dispose",X);V(f);ae(f)}function Y(){for(const f of T){const a=f.deref();if(a===void 0)continue;if(a.isRenderTarget===!0)W(a);else B(a)}T.clear();U.clear()}function j(f){const a=i.get(f);if(a.__webglInit===void 0)return;const A=f.source,Z=b.get(A);if(Z){const z=Z[a.__cacheKey];z.usedTimes--;if(z.usedTimes===0)I(f);if(Object.keys(Z).length===0)b.delete(A)}i.remove(f)}function I(f){const a=i.get(f);e.deleteTexture(a.__webglTexture);const A=f.source,Z=b.get(A);delete Z[a.__cacheKey];u.memory.textures--}function ae(f){const a=i.get(f);if(a.__depthDisposeCallback)a.__depthDisposeCallback();const A=f.depthTexture;if(A&&A.renderTarget===f)B(A);if(f.isWebGLCubeRenderTarget)for(let z=0;z<6;z++){if(Array.isArray(a.__webglFramebuffer[z]))for(let te=0;te<a.__webglFramebuffer[z].length;te++)e.deleteFramebuffer(a.__webglFramebuffer[z][te]);else e.deleteFramebuffer(a.__webglFramebuffer[z]);if(a.__webglDepthbuffer)e.deleteRenderbuffer(a.__webglDepthbuffer[z])}else{if(Array.isArray(a.__webglFramebuffer))for(let z=0;z<a.__webglFramebuffer.length;z++)e.deleteFramebuffer(a.__webglFramebuffer[z]);else e.deleteFramebuffer(a.__webglFramebuffer);if(a.__webglDepthbuffer)e.deleteRenderbuffer(a.__webglDepthbuffer);if(a.__webglMultisampledFramebuffer)e.deleteFramebuffer(a.__webglMultisampledFramebuffer);if(a.__webglColorRenderbuffer){for(let z=0;z<a.__webglColorRenderbuffer.length;z++)if(a.__webglColorRenderbuffer[z])e.deleteRenderbuffer(a.__webglColorRenderbuffer[z])}if(a.__webglDepthRenderbuffer)e.deleteRenderbuffer(a.__webglDepthRenderbuffer)}const Z=f.textures;for(let z=0,te=Z.length;z<te;z++){const oe=i.get(Z[z]);if(oe.__webglTexture){e.deleteTexture(oe.__webglTexture);u.memory.textures--}i.remove(Z[z])}i.remove(f)}let K=0;function J(){K=0}function Ae(){return K}function Ee(f){K=f}function Q(){const f=K;if(f>=d.maxTextures)warn("WebGLTextures: Trying to use "+(f+1)+" texture units while this GPU supports only "+d.maxTextures);K+=1;return f}function ie(f){const a=[];a.push(f.wrapS);a.push(f.wrapT);a.push(f.wrapR||0);a.push(f.magFilter);a.push(f.minFilter);a.push(f.anisotropy);a.push(f.internalFormat);a.push(f.format);a.push(f.type);a.push(f.generateMipmaps);a.push(f.mipmapsAutoUpdate);a.push(f.premultiplyAlpha);a.push(f.flipY);a.push(f.unpackAlignment);a.push(f.colorSpace);return a.join()}function ve(f,a){const A=i.get(f);if(f.isVideoTexture)be(f);if(f.isRenderTargetTexture===!1&&f.isExternalTexture!==!0&&f.version>0&&A.__version!==f.version){const Z=f.image;if(Z===null)warn("WebGLRenderer: Texture marked for update but no image data found.");else if(Z.complete===!1)warn("WebGLRenderer: Texture marked for update but image is incomplete");else{nt(A,f,a);return}}else if(f.isExternalTexture)A.__webglTexture=f.sourceTexture?f.sourceTexture:null;t.bindTexture(e.TEXTURE_2D,A.__webglTexture,e.TEXTURE0+a)}function Re(f,a){const A=i.get(f);if(f.isRenderTargetTexture===!1&&f.version>0&&A.__version!==f.version){nt(A,f,a);return}else if(f.isExternalTexture)A.__webglTexture=f.sourceTexture?f.sourceTexture:null;t.bindTexture(e.TEXTURE_2D_ARRAY,A.__webglTexture,e.TEXTURE0+a)}function Le(f,a){const A=i.get(f);if(f.isRenderTargetTexture===!1&&f.version>0&&A.__version!==f.version){nt(A,f,a);return}t.bindTexture(e.TEXTURE_3D,A.__webglTexture,e.TEXTURE0+a)}function Me(f,a){const A=i.get(f);if(f.version>0&&A.__version!==f.version){ut(A,f,a);return}t.bindTexture(e.TEXTURE_CUBE_MAP,A.__webglTexture,e.TEXTURE0+a)}const Xe={[RepeatWrapping]:e.REPEAT,[ClampToEdgeWrapping]:e.CLAMP_TO_EDGE,[MirroredRepeatWrapping]:e.MIRRORED_REPEAT},ye={[NearestFilter]:e.NEAREST,[NearestMipmapNearestFilter]:e.NEAREST_MIPMAP_NEAREST,[NearestMipmapLinearFilter]:e.NEAREST_MIPMAP_LINEAR,[LinearFilter]:e.LINEAR,[LinearMipmapNearestFilter]:e.LINEAR_MIPMAP_NEAREST,[LinearMipmapLinearFilter]:e.LINEAR_MIPMAP_LINEAR},Ne={[NeverCompare]:e.NEVER,[AlwaysCompare]:e.ALWAYS,[LessCompare]:e.LESS,[LessEqualCompare]:e.LEQUAL,[EqualCompare]:e.EQUAL,[GreaterEqualCompare]:e.GEQUAL,[GreaterCompare]:e.GREATER,[NotEqualCompare]:e.NOTEQUAL};function ke(f,a){let{magFilter:A,minFilter:Z}=a;if(a.type===FloatType&&a.format!==DepthFormat&&a.format!==DepthStencilFormat&&n.has("OES_texture_float_linear")===!1){if(A!==NearestFilter||Z!==NearestFilter&&Z!==NearestMipmapNearestFilter)warnOnce("WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device. Falling back to nearest filtering.");A=NearestFilter;Z=Z!==NearestFilter&&Z!==LinearFilter&&a.mipmaps.length>0?NearestMipmapNearestFilter:NearestFilter}e.texParameteri(f,e.TEXTURE_WRAP_S,Xe[a.wrapS]);e.texParameteri(f,e.TEXTURE_WRAP_T,Xe[a.wrapT]);if(f===e.TEXTURE_3D||f===e.TEXTURE_2D_ARRAY)e.texParameteri(f,e.TEXTURE_WRAP_R,Xe[a.wrapR]);e.texParameteri(f,e.TEXTURE_MAG_FILTER,ye[A]);e.texParameteri(f,e.TEXTURE_MIN_FILTER,ye[Z]);if(a.compareFunction){e.texParameteri(f,e.TEXTURE_COMPARE_MODE,e.COMPARE_REF_TO_TEXTURE);e.texParameteri(f,e.TEXTURE_COMPARE_FUNC,Ne[a.compareFunction])}if(n.has("EXT_texture_filter_anisotropic")===!0){if(a.magFilter===NearestFilter)return;if(a.minFilter!==NearestMipmapLinearFilter&&a.minFilter!==LinearMipmapLinearFilter)return;if(a.type===FloatType&&n.has("OES_texture_float_linear")===!1)return;if(a.anisotropy>1||i.get(a).__currentAnisotropy){const z=n.get("EXT_texture_filter_anisotropic");e.texParameterf(f,z.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(a.anisotropy,d.getMaxAnisotropy()));i.get(a).__currentAnisotropy=a.anisotropy}}}function Oe(f,a){let A=!1;if(f.__webglInit===void 0){f.__webglInit=!0;a.addEventListener("dispose",w);L(a)}const Z=a.source;let z=b.get(Z);if(z===void 0){z={};b.set(Z,z)}const te=ie(a);if(te!==f.__cacheKey){if(z[te]===void 0){z[te]={texture:e.createTexture(),usedTimes:0};u.memory.textures++;A=!0}z[te].usedTimes++;const oe=z[f.__cacheKey];if(oe!==void 0){z[f.__cacheKey].usedTimes--;if(oe.usedTimes===0)I(a)}f.__cacheKey=te;f.__webglTexture=z[te].texture}return A}function Ke(f,a,A){return Math.floor(Math.floor(f/A)/a)}function Ze(f,a,A,Z){const z=4,te=f.updateRanges;if(te.length===0)t.texSubImage2D(e.TEXTURE_2D,0,0,0,a.width,a.height,A,Z,a.data);else{te.sort((xe,h)=>xe.start-h.start);let oe=0;for(let xe=1;xe<te.length;xe++){const h=te[oe],H=te[xe],q=h.start+h.count,ee=Ke(H.start,a.width,z),fe=Ke(h.start,a.width,z);if(H.start<=q+1&&ee===fe&&Ke(H.start+H.count-1,a.width,z)===ee)h.count=Math.max(h.count,H.start+H.count-h.start);else{++oe;te[oe]=H}}te.length=oe+1;const F=t.getParameter(e.UNPACK_ROW_LENGTH),k=t.getParameter(e.UNPACK_SKIP_PIXELS),re=t.getParameter(e.UNPACK_SKIP_ROWS);t.pixelStorei(e.UNPACK_ROW_LENGTH,a.width);for(let xe=0,h=te.length;xe<h;xe++){const H=te[xe],q=Math.floor(H.start/z),ee=Math.ceil(H.count/z),fe=q%a.width,ue=Math.floor(q/a.width),he=ee,ne=1;t.pixelStorei(e.UNPACK_SKIP_PIXELS,fe);t.pixelStorei(e.UNPACK_SKIP_ROWS,ue);t.texSubImage2D(e.TEXTURE_2D,0,fe,ue,he,ne,A,Z,a.data)}f.clearUpdateRanges();t.pixelStorei(e.UNPACK_ROW_LENGTH,F);t.pixelStorei(e.UNPACK_SKIP_PIXELS,k);t.pixelStorei(e.UNPACK_SKIP_ROWS,re)}}function nt(f,a,A){let Z=e.TEXTURE_2D;if(a.isDataArrayTexture||a.isCompressedArrayTexture)Z=e.TEXTURE_2D_ARRAY;if(a.isData3DTexture)Z=e.TEXTURE_3D;const z=Oe(f,a),te=a.source;t.bindTexture(Z,f.__webglTexture,e.TEXTURE0+A);const oe=i.get(te);if(te.version!==oe.__version||z===!0){t.activeTexture(e.TEXTURE0+A);if((typeof ImageBitmap<"u"&&a.image instanceof ImageBitmap)===!1){const ne=ColorManagement.getPrimaries(ColorManagement.workingColorSpace),De=a.colorSpace===NoColorSpace?null:ColorManagement.getPrimaries(a.colorSpace),Se=a.colorSpace===NoColorSpace||ne===De?e.NONE:e.BROWSER_DEFAULT_WEBGL;t.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,a.flipY);t.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,a.premultiplyAlpha);t.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,Se)}t.pixelStorei(e.UNPACK_ALIGNMENT,a.unpackAlignment);let k=M(a.image,!1,d.maxTextureSize);k=Pe(a,k);const re=s.convert(a.format,a.colorSpace),xe=s.convert(a.type);let h=v(a.internalFormat,re,xe,a.normalized,a.colorSpace,a.isVideoTexture);ke(Z,a);let H;const q=a.mipmaps,ee=a.isVideoTexture!==!0,fe=oe.__version===void 0||z===!0,ue=te.dataReady,he=p(a,k);if(a.isDepthTexture){h=r(a.format===DepthStencilFormat,a.type);if(fe)if(ee)t.texStorage2D(e.TEXTURE_2D,1,h,k.width,k.height);else t.texImage2D(e.TEXTURE_2D,0,h,k.width,k.height,0,re,xe,null)}else if(a.isDataTexture)if(q.length>0){if(ee&&fe)t.texStorage2D(e.TEXTURE_2D,he,h,q[0].width,q[0].height);for(let ne=0,De=q.length;ne<De;ne++){H=q[ne];if(ee){if(ue)t.texSubImage2D(e.TEXTURE_2D,ne,0,0,H.width,H.height,re,xe,H.data)}else t.texImage2D(e.TEXTURE_2D,ne,h,H.width,H.height,0,re,xe,H.data)}a.generateMipmaps=!1}else if(ee){if(fe)t.texStorage2D(e.TEXTURE_2D,he,h,k.width,k.height);if(ue)Ze(a,k,re,xe)}else t.texImage2D(e.TEXTURE_2D,0,h,k.width,k.height,0,re,xe,k.data);else if(a.isCompressedTexture)if(a.isCompressedArrayTexture){if(ee&&fe)t.texStorage3D(e.TEXTURE_2D_ARRAY,he,h,q[0].width,q[0].height,k.depth);for(let ne=0,De=q.length;ne<De;ne++){H=q[ne];if(a.format!==RGBAFormat)if(re!==null)if(ee){if(ue)if(a.layerUpdates.size>0){const Se=en(H.width,H.height,a.format,a.type);for(const de of a.layerUpdates){const we=H.data.subarray(de*Se/H.data.BYTES_PER_ELEMENT,(de+1)*Se/H.data.BYTES_PER_ELEMENT);t.compressedTexSubImage3D(e.TEXTURE_2D_ARRAY,ne,0,0,de,H.width,H.height,1,re,we)}}else t.compressedTexSubImage3D(e.TEXTURE_2D_ARRAY,ne,0,0,0,H.width,H.height,k.depth,re,H.data)}else t.compressedTexImage3D(e.TEXTURE_2D_ARRAY,ne,h,H.width,H.height,k.depth,0,H.data,0,0);else warn("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else if(ee){if(ue)t.texSubImage3D(e.TEXTURE_2D_ARRAY,ne,0,0,0,H.width,H.height,k.depth,re,xe,H.data)}else t.texImage3D(e.TEXTURE_2D_ARRAY,ne,h,H.width,H.height,k.depth,0,re,xe,H.data)}if(a.layerUpdates.size>0)a.clearLayerUpdates()}else{if(ee&&fe)t.texStorage2D(e.TEXTURE_2D,he,h,q[0].width,q[0].height);for(let ne=0,De=q.length;ne<De;ne++){H=q[ne];if(a.format!==RGBAFormat)if(re!==null)if(ee){if(ue)t.compressedTexSubImage2D(e.TEXTURE_2D,ne,0,0,H.width,H.height,re,H.data)}else t.compressedTexImage2D(e.TEXTURE_2D,ne,h,H.width,H.height,0,H.data);else warn("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else if(ee){if(ue)t.texSubImage2D(e.TEXTURE_2D,ne,0,0,H.width,H.height,re,xe,H.data)}else t.texImage2D(e.TEXTURE_2D,ne,h,H.width,H.height,0,re,xe,H.data)}}else if(a.isDataArrayTexture)if(ee){if(fe)t.texStorage3D(e.TEXTURE_2D_ARRAY,he,h,k.width,k.height,k.depth);if(ue)if(a.layerUpdates.size>0){const ne=en(k.width,k.height,a.format,a.type);for(const De of a.layerUpdates){const Se=k.data.subarray(De*ne/k.data.BYTES_PER_ELEMENT,(De+1)*ne/k.data.BYTES_PER_ELEMENT);t.texSubImage3D(e.TEXTURE_2D_ARRAY,0,0,0,De,k.width,k.height,1,re,xe,Se)}a.clearLayerUpdates()}else t.texSubImage3D(e.TEXTURE_2D_ARRAY,0,0,0,0,k.width,k.height,k.depth,re,xe,k.data)}else t.texImage3D(e.TEXTURE_2D_ARRAY,0,h,k.width,k.height,k.depth,0,re,xe,k.data);else if(a.isData3DTexture)if(ee){if(fe)t.texStorage3D(e.TEXTURE_3D,he,h,k.width,k.height,k.depth);if(ue)t.texSubImage3D(e.TEXTURE_3D,0,0,0,0,k.width,k.height,k.depth,re,xe,k.data)}else t.texImage3D(e.TEXTURE_3D,0,h,k.width,k.height,k.depth,0,re,xe,k.data);else if(a.isFramebufferTexture){if(fe)if(ee)t.texStorage2D(e.TEXTURE_2D,he,h,k.width,k.height);else{let ne=k.width,De=k.height;for(let Se=0;Se<he;Se++){t.texImage2D(e.TEXTURE_2D,Se,h,ne,De,0,re,xe,null);ne>>=1;De>>=1}}}else if(a.isHTMLTexture){if(typeof e.texElementSubImage2D==="function"){const ne=e.canvas;if(ne.getAttribute("content")!=="drawable")ne.setAttribute("content","drawable");if(!k.hasAttribute("drawable"))k.setAttribute("drawable","");if(k.parentNode!==ne){ne.appendChild(k);U.add(a);ne.onpaint=(we)=>{const $e=we.changedElements;for(const dt of U)if($e.includes(dt.image))dt.needsUpdate=!0};ne.requestPaint();return}let De;try{De=ne.getElementImageDefaultSize(k)}catch(we){if(we.name!=="InvalidStateError")throw we;ne.requestPaint();return}const Se=Math.ceil(De.width),de=Math.ceil(De.height);if(Se===0||de===0)return;if(fe||f.__width!==Se||f.__height!==de){t.texImage2D(e.TEXTURE_2D,0,e.RGBA8,Se,de,0,e.RGBA,e.UNSIGNED_BYTE,null);f.__width=Se;f.__height=de}e.texElementSubImage2D(e.TEXTURE_2D,0,0,0,k,{width:Se,height:de});e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MIN_FILTER,e.LINEAR);e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_S,e.CLAMP_TO_EDGE);e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_T,e.CLAMP_TO_EDGE)}}else if(q.length>0){if(ee&&fe){const ne=rt(q[0]);t.texStorage2D(e.TEXTURE_2D,he,h,ne.width,ne.height)}for(let ne=0,De=q.length;ne<De;ne++){H=q[ne];if(ee){if(ue)t.texSubImage2D(e.TEXTURE_2D,ne,0,0,re,xe,H)}else t.texImage2D(e.TEXTURE_2D,ne,h,re,xe,H)}a.generateMipmaps=!1}else if(ee){if(fe){const ne=rt(k);t.texStorage2D(e.TEXTURE_2D,he,h,ne.width,ne.height)}if(ue)t.texSubImage2D(e.TEXTURE_2D,0,0,0,re,xe,k)}else t.texImage2D(e.TEXTURE_2D,0,h,re,xe,k);if(y(a)&&a.mipmapsAutoUpdate===!0)S(Z);oe.__version=te.version;if(a.onUpdate)a.onUpdate(a)}f.__version=a.version}function ut(f,a,A){if(a.image.length!==6)return;const Z=Oe(f,a),z=a.source;t.bindTexture(e.TEXTURE_CUBE_MAP,f.__webglTexture,e.TEXTURE0+A);const te=i.get(z);if(z.version!==te.__version||Z===!0){t.activeTexture(e.TEXTURE0+A);const oe=ColorManagement.getPrimaries(ColorManagement.workingColorSpace),F=a.colorSpace===NoColorSpace?null:ColorManagement.getPrimaries(a.colorSpace),k=a.colorSpace===NoColorSpace||oe===F?e.NONE:e.BROWSER_DEFAULT_WEBGL;t.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,a.flipY);t.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,a.premultiplyAlpha);t.pixelStorei(e.UNPACK_ALIGNMENT,a.unpackAlignment);t.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,k);const re=a.isCompressedTexture||a.image[0].isCompressedTexture,xe=a.image[0]&&a.image[0].isDataTexture,h=[];for(let de=0;de<6;de++){if(!re&&!xe)h[de]=M(a.image[de],!0,d.maxCubemapSize);else h[de]=xe?a.image[de].image:a.image[de];h[de]=Pe(a,h[de])}const H=h[0],q=s.convert(a.format,a.colorSpace),ee=s.convert(a.type);let fe=v(a.internalFormat,q,ee,a.normalized,a.colorSpace);const ue=a.isVideoTexture!==!0,he=te.__version===void 0||Z===!0,ne=z.dataReady;let De=p(a,H);ke(e.TEXTURE_CUBE_MAP,a);let Se;if(a.isDepthTexture){fe=r(a.format===DepthStencilFormat,a.type);if(he)if(ue)t.texStorage2D(e.TEXTURE_CUBE_MAP,1,fe,H.width,H.height);else for(let de=0;de<6;de++)t.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,0,fe,H.width,H.height,0,q,ee,null)}else if(re){if(ue&&he)t.texStorage2D(e.TEXTURE_CUBE_MAP,De,fe,H.width,H.height);for(let de=0;de<6;de++){Se=h[de].mipmaps;for(let we=0;we<Se.length;we++){const $e=Se[we];if(a.format!==RGBAFormat)if(q!==null)if(ue){if(ne)t.compressedTexSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we,0,0,$e.width,$e.height,q,$e.data)}else t.compressedTexImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we,fe,$e.width,$e.height,0,$e.data);else warn("WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()");else if(ue){if(ne)t.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we,0,0,$e.width,$e.height,q,ee,$e.data)}else t.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we,fe,$e.width,$e.height,0,q,ee,$e.data)}}}else{Se=a.mipmaps;if(ue&&he){if(Se.length>0)De++;const de=rt(h[0]);t.texStorage2D(e.TEXTURE_CUBE_MAP,De,fe,de.width,de.height)}for(let de=0;de<6;de++)if(xe){if(ue){if(ne)t.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,0,0,0,h[de].width,h[de].height,q,ee,h[de].data)}else t.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,0,fe,h[de].width,h[de].height,0,q,ee,h[de].data);for(let we=0;we<Se.length;we++){const dt=Se[we].image[de].image;if(ue){if(ne)t.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we+1,0,0,dt.width,dt.height,q,ee,dt.data)}else t.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we+1,fe,dt.width,dt.height,0,q,ee,dt.data)}}else{if(ue){if(ne)t.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,0,0,0,q,ee,h[de])}else t.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,0,fe,q,ee,h[de]);for(let we=0;we<Se.length;we++){const $e=Se[we];if(ue){if(ne)t.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we+1,0,0,q,ee,$e.image[de])}else t.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+de,we+1,fe,q,ee,$e.image[de])}}}if(y(a)&&a.mipmapsAutoUpdate===!0)S(e.TEXTURE_CUBE_MAP);te.__version=z.version;if(a.onUpdate)a.onUpdate(a)}f.__version=a.version}function Ye(f,a,A,Z,z,te){const oe=s.convert(A.format,A.colorSpace),F=s.convert(A.type),k=v(A.internalFormat,oe,F,A.normalized,A.colorSpace),re=i.get(a),xe=i.get(A);xe.__renderTarget=a;if(!re.__hasExternalTextures){const h=Math.max(1,a.width>>te),H=Math.max(1,a.height>>te);if(z===e.TEXTURE_3D||z===e.TEXTURE_2D_ARRAY)t.texImage3D(z,te,k,h,H,a.depth,0,oe,F,null);else t.texImage2D(z,te,k,h,H,0,oe,F,null)}t.bindFramebuffer(e.FRAMEBUFFER,f);if(Ve(a))E.framebufferTexture2DMultisampleEXT(e.FRAMEBUFFER,Z,z,xe.__webglTexture,0,ce(a));else if(z===e.TEXTURE_2D||z>=e.TEXTURE_CUBE_MAP_POSITIVE_X&&z<=e.TEXTURE_CUBE_MAP_NEGATIVE_Z)e.framebufferTexture2D(e.FRAMEBUFFER,Z,z,xe.__webglTexture,te);t.bindFramebuffer(e.FRAMEBUFFER,null)}function it(f,a,A){e.bindRenderbuffer(e.RENDERBUFFER,f);if(a.depthBuffer){const Z=a.depthTexture,z=Z&&Z.isDepthTexture?Z.type:null,te=r(a.stencilBuffer,z),oe=a.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT;if(Ve(a))E.renderbufferStorageMultisampleEXT(e.RENDERBUFFER,ce(a),te,a.width,a.height);else if(A)e.renderbufferStorageMultisample(e.RENDERBUFFER,ce(a),te,a.width,a.height);else e.renderbufferStorage(e.RENDERBUFFER,te,a.width,a.height);e.framebufferRenderbuffer(e.FRAMEBUFFER,oe,e.RENDERBUFFER,f)}else{const Z=a.textures;for(let z=0;z<Z.length;z++){const te=Z[z],oe=s.convert(te.format,te.colorSpace),F=s.convert(te.type),k=v(te.internalFormat,oe,F,te.normalized,te.colorSpace);if(Ve(a))E.renderbufferStorageMultisampleEXT(e.RENDERBUFFER,ce(a),k,a.width,a.height);else if(A)e.renderbufferStorageMultisample(e.RENDERBUFFER,ce(a),k,a.width,a.height);else e.renderbufferStorage(e.RENDERBUFFER,k,a.width,a.height)}}e.bindRenderbuffer(e.RENDERBUFFER,null)}function ft(f,a,A){const Z=a.isWebGLCubeRenderTarget===!0;t.bindFramebuffer(e.FRAMEBUFFER,f);if(!(a.depthTexture&&a.depthTexture.isDepthTexture))throw Error("THREE.WebGLTextures: renderTarget.depthTexture must be an instance of THREE.DepthTexture.");const z=i.get(a.depthTexture);z.__renderTarget=a;const te=Z?a.depthTexture.image[0]:a.depthTexture.image;if(!z.__webglTexture||te.width!==a.width||te.height!==a.height){te.width=a.width;te.height=a.height;a.depthTexture.needsUpdate=!0}if(Z)Me(a.depthTexture,0);else ve(a.depthTexture,0);const oe=z.__webglTexture,F=ce(a),k=Z?e.TEXTURE_CUBE_MAP_POSITIVE_X+A:e.TEXTURE_2D,re=a.depthTexture.format===DepthStencilFormat?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT;if(a.depthTexture.format===DepthFormat)if(Ve(a))E.framebufferTexture2DMultisampleEXT(e.FRAMEBUFFER,re,k,oe,0,F);else e.framebufferTexture2D(e.FRAMEBUFFER,re,k,oe,0);else if(a.depthTexture.format===DepthStencilFormat)if(Ve(a))E.framebufferTexture2DMultisampleEXT(e.FRAMEBUFFER,re,k,oe,0,F);else e.framebufferTexture2D(e.FRAMEBUFFER,re,k,oe,0);else throw Error("THREE.WebGLTextures: Unknown depthTexture format.")}function st(f){const a=i.get(f),A=f.isWebGLCubeRenderTarget===!0;if(a.__boundDepthTexture!==f.depthTexture){const Z=f.depthTexture;if(a.__depthDisposeCallback)a.__depthDisposeCallback();if(Z){const z=()=>{delete a.__boundDepthTexture;delete a.__depthDisposeCallback;Z.removeEventListener("dispose",z)};Z.addEventListener("dispose",z);a.__depthDisposeCallback=z}a.__boundDepthTexture=Z}if(f.depthTexture&&!a.__autoAllocateDepthBuffer)if(A)for(let Z=0;Z<6;Z++)ft(a.__webglFramebuffer[Z],f,Z);else if(f.texture.mipmaps.length>0)ft(a.__webglFramebuffer[0],f,0);else ft(a.__webglFramebuffer,f,0);else if(A){a.__webglDepthbuffer=[];for(let Z=0;Z<6;Z++){t.bindFramebuffer(e.FRAMEBUFFER,a.__webglFramebuffer[Z]);if(a.__webglDepthbuffer[Z]===void 0){a.__webglDepthbuffer[Z]=e.createRenderbuffer();it(a.__webglDepthbuffer[Z],f,!1)}else{const z=f.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT,te=a.__webglDepthbuffer[Z];e.bindRenderbuffer(e.RENDERBUFFER,te);e.framebufferRenderbuffer(e.FRAMEBUFFER,z,e.RENDERBUFFER,te)}}}else{if(f.texture.mipmaps.length>0)t.bindFramebuffer(e.FRAMEBUFFER,a.__webglFramebuffer[0]);else t.bindFramebuffer(e.FRAMEBUFFER,a.__webglFramebuffer);if(a.__webglDepthbuffer===void 0){a.__webglDepthbuffer=e.createRenderbuffer();it(a.__webglDepthbuffer,f,!1)}else{const z=f.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT,te=a.__webglDepthbuffer;e.bindRenderbuffer(e.RENDERBUFFER,te);e.framebufferRenderbuffer(e.FRAMEBUFFER,z,e.RENDERBUFFER,te)}}t.bindFramebuffer(e.FRAMEBUFFER,null)}function pt(f,a,A){const Z=i.get(f);if(a!==void 0)Ye(Z.__webglFramebuffer,f,f.texture,e.COLOR_ATTACHMENT0,e.TEXTURE_2D,0);if(A!==void 0)st(f)}function g(f){const a=f.texture,A=i.get(f),Z=i.get(a);f.addEventListener("dispose",X);L(f);const z=f.textures,te=f.isWebGLCubeRenderTarget===!0,oe=z.length>1;if(!oe){if(Z.__webglTexture===void 0)Z.__webglTexture=e.createTexture();Z.__version=a.version;u.memory.textures++}if(te){A.__webglFramebuffer=[];for(let F=0;F<6;F++)if(a.mipmaps.length>0){A.__webglFramebuffer[F]=[];for(let k=0;k<a.mipmaps.length;k++)A.__webglFramebuffer[F][k]=e.createFramebuffer()}else A.__webglFramebuffer[F]=e.createFramebuffer()}else{if(a.mipmaps.length>0){A.__webglFramebuffer=[];for(let F=0;F<a.mipmaps.length;F++)A.__webglFramebuffer[F]=e.createFramebuffer()}else A.__webglFramebuffer=e.createFramebuffer();if(oe)for(let F=0,k=z.length;F<k;F++){const re=i.get(z[F]);if(re.__webglTexture===void 0){re.__webglTexture=e.createTexture();u.memory.textures++}}if(f.samples>0&&Ve(f)===!1){A.__webglMultisampledFramebuffer=e.createFramebuffer();A.__webglColorRenderbuffer=[];t.bindFramebuffer(e.FRAMEBUFFER,A.__webglMultisampledFramebuffer);for(let F=0;F<z.length;F++){const k=z[F];A.__webglColorRenderbuffer[F]=e.createRenderbuffer();e.bindRenderbuffer(e.RENDERBUFFER,A.__webglColorRenderbuffer[F]);const re=s.convert(k.format,k.colorSpace),xe=s.convert(k.type),h=v(k.internalFormat,re,xe,k.normalized,k.colorSpace,f.isXRRenderTarget===!0),H=ce(f);e.renderbufferStorageMultisample(e.RENDERBUFFER,H,h,f.width,f.height);e.framebufferRenderbuffer(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+F,e.RENDERBUFFER,A.__webglColorRenderbuffer[F])}e.bindRenderbuffer(e.RENDERBUFFER,null);if(f.depthBuffer){A.__webglDepthRenderbuffer=e.createRenderbuffer();it(A.__webglDepthRenderbuffer,f,!0)}t.bindFramebuffer(e.FRAMEBUFFER,null)}}if(te){t.bindTexture(e.TEXTURE_CUBE_MAP,Z.__webglTexture);ke(e.TEXTURE_CUBE_MAP,a);for(let F=0;F<6;F++)if(a.mipmaps.length>0)for(let k=0;k<a.mipmaps.length;k++)Ye(A.__webglFramebuffer[F][k],f,a,e.COLOR_ATTACHMENT0,e.TEXTURE_CUBE_MAP_POSITIVE_X+F,k);else Ye(A.__webglFramebuffer[F],f,a,e.COLOR_ATTACHMENT0,e.TEXTURE_CUBE_MAP_POSITIVE_X+F,0);if(y(a))S(e.TEXTURE_CUBE_MAP);else if(a.mipmaps.length>0)e.texParameteri(e.TEXTURE_CUBE_MAP,e.TEXTURE_MAX_LEVEL,a.mipmaps.length-1);t.unbindTexture()}else if(oe){for(let F=0,k=z.length;F<k;F++){const re=z[F],xe=i.get(re);let h=e.TEXTURE_2D;if(f.isWebGL3DRenderTarget||f.isWebGLArrayRenderTarget)h=f.isWebGL3DRenderTarget?e.TEXTURE_3D:e.TEXTURE_2D_ARRAY;t.bindTexture(h,xe.__webglTexture);ke(h,re);Ye(A.__webglFramebuffer,f,re,e.COLOR_ATTACHMENT0+F,h,0);if(y(re))S(h)}t.unbindTexture()}else{let F=e.TEXTURE_2D;if(f.isWebGL3DRenderTarget||f.isWebGLArrayRenderTarget)F=f.isWebGL3DRenderTarget?e.TEXTURE_3D:e.TEXTURE_2D_ARRAY;t.bindTexture(F,Z.__webglTexture);ke(F,a);if(a.mipmaps.length>0)for(let k=0;k<a.mipmaps.length;k++)Ye(A.__webglFramebuffer[k],f,a,e.COLOR_ATTACHMENT0,F,k);else Ye(A.__webglFramebuffer,f,a,e.COLOR_ATTACHMENT0,F,0);if(y(a))S(F);else if(a.mipmaps.length>0)e.texParameteri(F,e.TEXTURE_MAX_LEVEL,a.mipmaps.length-1);t.unbindTexture()}if(f.depthBuffer)st(f)}function ht(f){const a=f.textures;for(let A=0,Z=a.length;A<Z;A++){const z=a[A];if(y(z)&&z.mipmapsAutoUpdate===!0){const te=x(f),oe=i.get(z).__webglTexture;t.bindTexture(te,oe);S(te);t.unbindTexture()}}}const Ge=[];function et(f){if(f.samples>0){if(Ve(f)===!1){const{textures:a,width:A,height:Z}=f;let z=e.COLOR_BUFFER_BIT;const te=f.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT,oe=i.get(f),F=a.length>1;if(F)for(let re=0;re<a.length;re++){t.bindFramebuffer(e.FRAMEBUFFER,oe.__webglMultisampledFramebuffer);e.framebufferRenderbuffer(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+re,e.RENDERBUFFER,null);t.bindFramebuffer(e.FRAMEBUFFER,oe.__webglFramebuffer);e.framebufferTexture2D(e.DRAW_FRAMEBUFFER,e.COLOR_ATTACHMENT0+re,e.TEXTURE_2D,null,0)}t.bindFramebuffer(e.READ_FRAMEBUFFER,oe.__webglMultisampledFramebuffer);if(f.texture.mipmaps.length>0)t.bindFramebuffer(e.DRAW_FRAMEBUFFER,oe.__webglFramebuffer[0]);else t.bindFramebuffer(e.DRAW_FRAMEBUFFER,oe.__webglFramebuffer);for(let re=0;re<a.length;re++){if(f.resolveDepthBuffer){if(f.depthBuffer)z|=e.DEPTH_BUFFER_BIT;if(f.stencilBuffer&&f.resolveStencilBuffer)z|=e.STENCIL_BUFFER_BIT}if(F){e.framebufferRenderbuffer(e.READ_FRAMEBUFFER,e.COLOR_ATTACHMENT0,e.RENDERBUFFER,oe.__webglColorRenderbuffer[re]);const xe=i.get(a[re]).__webglTexture;e.framebufferTexture2D(e.DRAW_FRAMEBUFFER,e.COLOR_ATTACHMENT0,e.TEXTURE_2D,xe,0)}e.blitFramebuffer(0,0,A,Z,0,0,A,Z,z,e.NEAREST);if(D===!0){Ge.length=0;Ge.push(e.COLOR_ATTACHMENT0+re);if(f.depthBuffer&&f.storeMultisampledDepthBuffer===!1)Ge.push(te);e.invalidateFramebuffer(e.READ_FRAMEBUFFER,Ge)}}t.bindFramebuffer(e.READ_FRAMEBUFFER,null);t.bindFramebuffer(e.DRAW_FRAMEBUFFER,null);if(F)for(let re=0;re<a.length;re++){t.bindFramebuffer(e.FRAMEBUFFER,oe.__webglMultisampledFramebuffer);e.framebufferRenderbuffer(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+re,e.RENDERBUFFER,oe.__webglColorRenderbuffer[re]);const xe=i.get(a[re]).__webglTexture;t.bindFramebuffer(e.FRAMEBUFFER,oe.__webglFramebuffer);e.framebufferTexture2D(e.DRAW_FRAMEBUFFER,e.COLOR_ATTACHMENT0+re,e.TEXTURE_2D,xe,0)}t.bindFramebuffer(e.DRAW_FRAMEBUFFER,oe.__webglMultisampledFramebuffer)}else if(f.depthBuffer&&f.storeMultisampledDepthBuffer===!1&&D){const a=f.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT;e.invalidateFramebuffer(e.DRAW_FRAMEBUFFER,[a])}}}function ce(f){return Math.min(d.maxSamples,f.samples)}function Ve(f){const a=i.get(f);return f.samples>0&&n.has("WEBGL_multisampled_render_to_texture")===!0&&a.__useRenderToTexture!==!1}function be(f){const a=u.render.frame;if(O.get(f)!==a){O.set(f,a);f.update()}}function Pe(f,a){const{colorSpace:A,format:Z,type:z}=f;if(f.isCompressedTexture===!0||f.isVideoTexture===!0)return a;if(A!==LinearSRGBColorSpace&&A!==NoColorSpace)if(ColorManagement.getTransfer(A)===SRGBTransfer){if(Z!==RGBAFormat||z!==UnsignedByteType)warn("WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType.")}else error("WebGLTextures: Unsupported texture color space:",A);return a}function rt(f){if(typeof HTMLImageElement<"u"&&f instanceof HTMLImageElement){P.width=f.naturalWidth||f.width;P.height=f.naturalHeight||f.height}else if(typeof VideoFrame<"u"&&f instanceof VideoFrame){P.width=f.displayWidth;P.height=f.displayHeight}else{P.width=f.width;P.height=f.height}return P}this.allocateTextureUnit=Q;this.resetTextureUnits=J;this.getTextureUnits=Ae;this.setTextureUnits=Ee;this.setTexture2D=ve;this.setTexture2DArray=Re;this.setTexture3D=Le;this.setTextureCube=Me;this.rebindTextures=pt;this.setupRenderTarget=g;this.updateRenderTargetMipmap=ht;this.updateMultisampleRenderTarget=et;this.setupDepthRenderbuffer=st;this.setupFrameBufferTexture=Ye;this.useMultisampledRTT=Ve;this.dispose=Y}function WebGLUtils(e,n){function t(i,d=NoColorSpace){let s;const u=ColorManagement.getTransfer(d);if(i===UnsignedByteType)return e.UNSIGNED_BYTE;if(i===UnsignedShort4444Type)return e.UNSIGNED_SHORT_4_4_4_4;if(i===UnsignedShort5551Type)return e.UNSIGNED_SHORT_5_5_5_1;if(i===UnsignedInt5999Type)return e.UNSIGNED_INT_5_9_9_9_REV;if(i===UnsignedInt101111Type)return e.UNSIGNED_INT_10F_11F_11F_REV;if(i===ByteType)return e.BYTE;if(i===ShortType)return e.SHORT;if(i===UnsignedShortType)return e.UNSIGNED_SHORT;if(i===IntType)return e.INT;if(i===UnsignedIntType)return e.UNSIGNED_INT;if(i===FloatType)return e.FLOAT;if(i===HalfFloatType)return e.HALF_FLOAT;if(i===AlphaFormat)return e.ALPHA;if(i===RGBFormat)return e.RGB;if(i===RGBAFormat)return e.RGBA;if(i===DepthFormat)return e.DEPTH_COMPONENT;if(i===DepthStencilFormat)return e.DEPTH_STENCIL;if(i===RedFormat)return e.RED;if(i===RedIntegerFormat)return e.RED_INTEGER;if(i===RGFormat)return e.RG;if(i===RGIntegerFormat)return e.RG_INTEGER;if(i===RGBAIntegerFormat)return e.RGBA_INTEGER;if(i===RGB_S3TC_DXT1_Format||i===RGBA_S3TC_DXT1_Format||i===RGBA_S3TC_DXT3_Format||i===RGBA_S3TC_DXT5_Format)if(u===SRGBTransfer){s=n.get("WEBGL_compressed_texture_s3tc_srgb");if(s!==null){if(i===RGB_S3TC_DXT1_Format)return s.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(i===RGBA_S3TC_DXT1_Format)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(i===RGBA_S3TC_DXT3_Format)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(i===RGBA_S3TC_DXT5_Format)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null}else{s=n.get("WEBGL_compressed_texture_s3tc");if(s!==null){if(i===RGB_S3TC_DXT1_Format)return s.COMPRESSED_RGB_S3TC_DXT1_EXT;if(i===RGBA_S3TC_DXT1_Format)return s.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(i===RGBA_S3TC_DXT3_Format)return s.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(i===RGBA_S3TC_DXT5_Format)return s.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null}if(i===RGB_PVRTC_4BPPV1_Format||i===RGB_PVRTC_2BPPV1_Format||i===RGBA_PVRTC_4BPPV1_Format||i===RGBA_PVRTC_2BPPV1_Format){s=n.get("WEBGL_compressed_texture_pvrtc");if(s!==null){if(i===RGB_PVRTC_4BPPV1_Format)return s.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(i===RGB_PVRTC_2BPPV1_Format)return s.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(i===RGBA_PVRTC_4BPPV1_Format)return s.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(i===RGBA_PVRTC_2BPPV1_Format)return s.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null}if(i===RGB_ETC1_Format||i===RGB_ETC2_Format||i===RGBA_ETC2_EAC_Format||i===R11_EAC_Format||i===SIGNED_R11_EAC_Format||i===RG11_EAC_Format||i===SIGNED_RG11_EAC_Format){s=n.get("WEBGL_compressed_texture_etc");if(s!==null){if(i===RGB_ETC1_Format||i===RGB_ETC2_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ETC2:s.COMPRESSED_RGB8_ETC2;if(i===RGBA_ETC2_EAC_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:s.COMPRESSED_RGBA8_ETC2_EAC;if(i===R11_EAC_Format)return s.COMPRESSED_R11_EAC;if(i===SIGNED_R11_EAC_Format)return s.COMPRESSED_SIGNED_R11_EAC;if(i===RG11_EAC_Format)return s.COMPRESSED_RG11_EAC;if(i===SIGNED_RG11_EAC_Format)return s.COMPRESSED_SIGNED_RG11_EAC}else return null}if(i===RGBA_ASTC_4x4_Format||i===RGBA_ASTC_5x4_Format||i===RGBA_ASTC_5x5_Format||i===RGBA_ASTC_6x5_Format||i===RGBA_ASTC_6x6_Format||i===RGBA_ASTC_8x5_Format||i===RGBA_ASTC_8x6_Format||i===RGBA_ASTC_8x8_Format||i===RGBA_ASTC_10x5_Format||i===RGBA_ASTC_10x6_Format||i===RGBA_ASTC_10x8_Format||i===RGBA_ASTC_10x10_Format||i===RGBA_ASTC_12x10_Format||i===RGBA_ASTC_12x12_Format){s=n.get("WEBGL_compressed_texture_astc");if(s!==null){if(i===RGBA_ASTC_4x4_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:s.COMPRESSED_RGBA_ASTC_4x4_KHR;if(i===RGBA_ASTC_5x4_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:s.COMPRESSED_RGBA_ASTC_5x4_KHR;if(i===RGBA_ASTC_5x5_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:s.COMPRESSED_RGBA_ASTC_5x5_KHR;if(i===RGBA_ASTC_6x5_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:s.COMPRESSED_RGBA_ASTC_6x5_KHR;if(i===RGBA_ASTC_6x6_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:s.COMPRESSED_RGBA_ASTC_6x6_KHR;if(i===RGBA_ASTC_8x5_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:s.COMPRESSED_RGBA_ASTC_8x5_KHR;if(i===RGBA_ASTC_8x6_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:s.COMPRESSED_RGBA_ASTC_8x6_KHR;if(i===RGBA_ASTC_8x8_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:s.COMPRESSED_RGBA_ASTC_8x8_KHR;if(i===RGBA_ASTC_10x5_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:s.COMPRESSED_RGBA_ASTC_10x5_KHR;if(i===RGBA_ASTC_10x6_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:s.COMPRESSED_RGBA_ASTC_10x6_KHR;if(i===RGBA_ASTC_10x8_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:s.COMPRESSED_RGBA_ASTC_10x8_KHR;if(i===RGBA_ASTC_10x10_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:s.COMPRESSED_RGBA_ASTC_10x10_KHR;if(i===RGBA_ASTC_12x10_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:s.COMPRESSED_RGBA_ASTC_12x10_KHR;if(i===RGBA_ASTC_12x12_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:s.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null}if(i===RGBA_BPTC_Format||i===RGB_BPTC_SIGNED_Format||i===RGB_BPTC_UNSIGNED_Format){s=n.get("EXT_texture_compression_bptc");if(s!==null){if(i===RGBA_BPTC_Format)return u===SRGBTransfer?s.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:s.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(i===RGB_BPTC_SIGNED_Format)return s.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(i===RGB_BPTC_UNSIGNED_Format)return s.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null}if(i===RED_RGTC1_Format||i===SIGNED_RED_RGTC1_Format||i===RED_GREEN_RGTC2_Format||i===SIGNED_RED_GREEN_RGTC2_Format){s=n.get("EXT_texture_compression_rgtc");if(s!==null){if(i===RED_RGTC1_Format)return s.COMPRESSED_RED_RGTC1_EXT;if(i===SIGNED_RED_RGTC1_Format)return s.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(i===RED_GREEN_RGTC2_Format)return s.COMPRESSED_RED_GREEN_RGTC2_EXT;if(i===SIGNED_RED_GREEN_RGTC2_Format)return s.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null}if(i===UnsignedInt248Type)return e.UNSIGNED_INT_24_8;return e[i]!==void 0?e[i]:null}return{convert:t}}const Us=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,Ns=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class Hn{constructor(){this.texture=null;this.mesh=null;this.depthNear=0;this.depthFar=0}init(e,n){if(this.texture===null){const t=new ExternalTexture(e.texture);if(e.depthNear!==n.depthNear||e.depthFar!==n.depthFar){this.depthNear=e.depthNear;this.depthFar=e.depthFar}this.texture=t}}getMesh(e){if(this.texture!==null){if(this.mesh===null){const n=e.cameras[0].viewport,t=new ShaderMaterial({vertexShader:Us,fragmentShader:Ns,uniforms:{depthColor:{value:this.texture},depthWidth:{value:n.z},depthHeight:{value:n.w}}});this.mesh=new Mesh(new PlaneGeometry(20,20),t)}}return this.mesh}reset(){this.texture=null;this.mesh=null}getDepthTexture(){return this.texture}}class Vn extends EventDispatcher{constructor(e,n){super();const t=this;let i=null,d=1,s=null,u="local-floor",E=1,D=null,P=null,O=null,U=null,_=null,b=null;const T=typeof XRWebGLBinding<"u",G=new Hn,c={},l=n.getContextAttributes();let M=null,y=null;const S=[],x=[],v=new Vector2;let r=null,p=null;const L=new PerspectiveCamera;L.viewport=new Vector4;const V=new PerspectiveCamera;V.viewport=new Vector4;const w=[L,V],X=new ArrayCamera;let B=null,W=null;this.cameraAutoUpdate=!0;this.enabled=!1;this.isPresenting=!1;this.getController=function(Q){let ie=S[Q];if(ie===void 0){ie=new WebXRController;S[Q]=ie}return ie.getTargetRaySpace()};this.getControllerGrip=function(Q){let ie=S[Q];if(ie===void 0){ie=new WebXRController;S[Q]=ie}return ie.getGripSpace()};this.getHand=function(Q){let ie=S[Q];if(ie===void 0){ie=new WebXRController;S[Q]=ie}return ie.getHandSpace()};function Y(Q){const ie=x.indexOf(Q.inputSource);if(ie===-1)return;const ve=S[ie];if(ve!==void 0){ve.update(Q.inputSource,Q.frame,D||s);ve.dispatchEvent({type:Q.type,data:Q.inputSource})}}function j(){i.removeEventListener("select",Y);i.removeEventListener("selectstart",Y);i.removeEventListener("selectend",Y);i.removeEventListener("squeeze",Y);i.removeEventListener("squeezestart",Y);i.removeEventListener("squeezeend",Y);i.removeEventListener("end",j);i.removeEventListener("inputsourceschange",I);for(let Q=0;Q<S.length;Q++){const ie=x[Q];if(ie===null)continue;x[Q]=null;S[Q].disconnect(ie)}B=null;W=null;G.reset();for(const Q in c)delete c[Q];e.setRenderTarget(M);_=null;U=null;O=null;i=null;y=null;Ee.stop();t.isPresenting=!1;e.setPixelRatio(r);e.setSize(v.width,v.height,!1);if(p!==null){const Q=p.camera;Q.fov=p.fov;Q.zoom=p.zoom;Q.updateProjectionMatrix();p=null}t.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(Q){d=Q;if(t.isPresenting===!0)warn("WebXRManager: Cannot change framebuffer scale while presenting.")};this.setReferenceSpaceType=function(Q){u=Q;if(t.isPresenting===!0)warn("WebXRManager: Cannot change reference space type while presenting.")};this.getReferenceSpace=function(){return D||s};this.setReferenceSpace=function(Q){D=Q};this.getBaseLayer=function(){return U!==null?U:_};this.getBinding=function(){if(O===null&&T)O=new XRWebGLBinding(i,n);return O};this.getFrame=function(){return b};this.getSession=function(){return i};this.setSession=async function(Q){i=Q;if(i!==null){M=e.getRenderTarget();i.addEventListener("select",Y);i.addEventListener("selectstart",Y);i.addEventListener("selectend",Y);i.addEventListener("squeeze",Y);i.addEventListener("squeezestart",Y);i.addEventListener("squeezeend",Y);i.addEventListener("end",j);i.addEventListener("inputsourceschange",I);if(l.xrCompatible!==!0)await n.makeXRCompatible();r=e.getPixelRatio();e.getSize(v);if(!(T&&("createProjectionLayer"in XRWebGLBinding.prototype))){const ve={antialias:l.antialias,alpha:!0,depth:l.depth,stencil:l.stencil,framebufferScaleFactor:d};_=new XRWebGLLayer(i,n,ve);i.updateRenderState({baseLayer:_});e.setPixelRatio(1);e.setSize(_.framebufferWidth,_.framebufferHeight,!1);y=new WebGLRenderTarget(_.framebufferWidth,_.framebufferHeight,{format:RGBAFormat,type:UnsignedByteType,colorSpace:e.outputColorSpace,stencilBuffer:l.stencil,resolveDepthBuffer:_.ignoreDepthValues===!1,resolveStencilBuffer:_.ignoreDepthValues===!1,storeMultisampledDepthBuffer:_.ignoreDepthValues===!1,storeMultisampledStencilBuffer:_.ignoreDepthValues===!1})}else{let ve=null,Re=null,Le=null;if(l.depth){Le=l.stencil?n.DEPTH24_STENCIL8:n.DEPTH_COMPONENT24;ve=l.stencil?DepthStencilFormat:DepthFormat;Re=l.stencil?UnsignedInt248Type:UnsignedIntType}const Me={colorFormat:n.RGBA8,depthFormat:Le,scaleFactor:d};O=this.getBinding();U=O.createProjectionLayer(Me);i.updateRenderState({layers:[U]});e.setPixelRatio(1);e.setSize(U.textureWidth,U.textureHeight,!1);y=new WebGLRenderTarget(U.textureWidth,U.textureHeight,{format:RGBAFormat,type:UnsignedByteType,depthTexture:new DepthTexture(U.textureWidth,U.textureHeight,Re,void 0,void 0,void 0,void 0,void 0,void 0,ve),stencilBuffer:l.stencil,colorSpace:e.outputColorSpace,samples:l.antialias?4:0,resolveDepthBuffer:U.ignoreDepthValues===!1,resolveStencilBuffer:U.ignoreDepthValues===!1,storeMultisampledDepthBuffer:U.ignoreDepthValues===!1,storeMultisampledStencilBuffer:U.ignoreDepthValues===!1})}y.isXRRenderTarget=!0;this.setFoveation(E);D=null;s=await i.requestReferenceSpace(u);Ee.setContext(i);Ee.start();t.isPresenting=!0;t.dispatchEvent({type:"sessionstart"})}};this.getEnvironmentBlendMode=function(){if(i!==null)return i.environmentBlendMode};this.getDepthTexture=function(){return G.getDepthTexture()};function I(Q){for(let ie=0;ie<Q.removed.length;ie++){const ve=Q.removed[ie],Re=x.indexOf(ve);if(Re>=0){x[Re]=null;S[Re].disconnect(ve)}}for(let ie=0;ie<Q.added.length;ie++){const ve=Q.added[ie];let Re=x.indexOf(ve);if(Re===-1){for(let Me=0;Me<S.length;Me++)if(Me>=x.length){x.push(ve);Re=Me;break}else if(x[Me]===null){x[Me]=ve;Re=Me;break}if(Re===-1)break}const Le=S[Re];if(Le)Le.connect(ve)}}function ae(Q,ie){if(ie===null)Q.matrixWorld.copy(Q.matrix);else Q.matrixWorld.multiplyMatrices(ie.matrixWorld,Q.matrix);Q.matrixWorldInverse.copy(Q.matrixWorld).invert()}this.updateCamera=function(Q){if(i===null)return;let{near:ie,far:ve}=Q;if(G.texture!==null){if(G.depthNear>0)ie=G.depthNear;if(G.depthFar>0)ve=G.depthFar}X.near=V.near=L.near=ie;X.far=V.far=L.far=ve;if(B!==X.near||W!==X.far){i.updateRenderState({depthNear:X.near,depthFar:X.far});B=X.near;W=X.far}X.layers.mask=Q.layers.mask|6;L.layers.mask=X.layers.mask&-5;V.layers.mask=X.layers.mask&-3;const Re=Q.parent,Le=X.cameras;ae(X,Re);for(let Me=0;Me<Le.length;Me++)ae(Le[Me],Re);X.projectionMatrix.copy(L.projectionMatrix);X.projectionMatrixInverse.copy(L.projectionMatrixInverse);if(p===null&&Q.isPerspectiveCamera)p={camera:Q,fov:Q.fov,zoom:Q.zoom};K(Q,X,Re)};function K(Q,ie,ve){if(ve===null)Q.matrix.copy(ie.matrixWorld);else{Q.matrix.copy(ve.matrixWorld);Q.matrix.invert();Q.matrix.multiply(ie.matrixWorld)}Q.matrix.decompose(Q.position,Q.quaternion,Q.scale);Q.updateMatrixWorld(!0);Q.projectionMatrix.copy(ie.projectionMatrix);Q.projectionMatrixInverse.copy(ie.projectionMatrixInverse);if(Q.isPerspectiveCamera){Q.fov=Zn*2*Math.atan(1/Q.projectionMatrix.elements[5]);Q.zoom=1}}this.getCamera=function(){return X};this.getFoveation=function(){if(U===null&&_===null)return;return E};this.setFoveation=function(Q){E=Q;if(U!==null)U.fixedFoveation=Q;if(_!==null&&_.fixedFoveation!==void 0)_.fixedFoveation=Q};this.hasDepthSensing=function(){return G.texture!==null};this.getDepthSensingMesh=function(){return G.getMesh(X)};this.getCameraTexture=function(Q){return c[Q]};let J=null;function Ae(Q,ie){P=ie.getViewerPose(D||s);b=ie;if(P!==null){const ve=P.views;if(_!==null){e.setRenderTargetFramebuffer(y,_.framebuffer);e.setRenderTarget(y)}let Re=!1;if(ve.length!==X.cameras.length){X.cameras.length=0;Re=!0}for(let ye=0;ye<ve.length;ye++){const Ne=ve[ye];let ke=null;if(_!==null)ke=_.getViewport(Ne);else{const Ke=O.getViewSubImage(U,Ne);ke=Ke.viewport;if(ye===0){e.setRenderTargetTextures(y,Ke.colorTexture,Ke.depthStencilTexture);e.setRenderTarget(y)}}let Oe=w[ye];if(Oe===void 0){Oe=new PerspectiveCamera;Oe.layers.enable(ye);Oe.viewport=new Vector4;w[ye]=Oe}Oe.matrix.fromArray(Ne.transform.matrix);Oe.matrix.decompose(Oe.position,Oe.quaternion,Oe.scale);Oe.projectionMatrix.fromArray(Ne.projectionMatrix);Oe.projectionMatrixInverse.copy(Oe.projectionMatrix).invert();Oe.viewport.set(ke.x,ke.y,ke.width,ke.height);if(ye===0){X.matrix.copy(Oe.matrix);X.matrix.decompose(X.position,X.quaternion,X.scale)}if(Re===!0)X.cameras.push(Oe)}const Le=i.enabledFeatures;if(Le&&Le.includes("depth-sensing")&&i.depthUsage=="gpu-optimized"&&T){O=t.getBinding();const ye=O.getDepthInformation(ve[0]);if(ye&&ye.isValid&&ye.texture)G.init(ye,i.renderState)}if(Le&&Le.includes("camera-access")&&T){e.state.unbindTexture();O=t.getBinding();for(let ye=0;ye<ve.length;ye++){const Ne=ve[ye].camera;if(Ne){let ke=c[Ne];if(!ke){ke=new ExternalTexture;c[Ne]=ke}const Oe=O.getCameraImage(Ne);ke.sourceTexture=Oe}}}}for(let ve=0;ve<S.length;ve++){const Re=x[ve],Le=S[ve];if(Re!==null&&Le!==void 0)Le.update(Re,ie,D||s)}if(J)J(Q,ie);if(ie.detectedPlanes)t.dispatchEvent({type:"planesdetected",data:ie});b=null}const Ee=new tn;Ee.setAnimationLoop(Ae);this.setAnimationLoop=function(Q){J=Q};this.dispose=function(){}}}const Is=new Matrix4,Nn=new Matrix3;Nn.set(-1,0,0,0,1,0,0,0,1);function ys(e,n){function t(c,l){if(c.matrixAutoUpdate===!0)c.updateMatrix();l.value.copy(c.matrix)}function i(c,l){l.color.getRGB(c.fogColor.value,jt(e));if(l.isFog){c.fogNear.value=l.near;c.fogFar.value=l.far}else if(l.isFogExp2)c.fogDensity.value=l.density}function d(c,l,M,y,S){if(l.isNodeMaterial)l.uniformsNeedUpdate=!1;else if(l.isMeshBasicMaterial)s(c,l);else if(l.isMeshLambertMaterial){s(c,l);if(l.envMap)c.envMapIntensity.value=l.envMapIntensity}else if(l.isMeshToonMaterial){s(c,l);U(c,l)}else if(l.isMeshPhongMaterial){s(c,l);O(c,l);if(l.envMap)c.envMapIntensity.value=l.envMapIntensity}else if(l.isMeshStandardMaterial){s(c,l);_(c,l);if(l.isMeshPhysicalMaterial)b(c,l,S)}else if(l.isMeshMatcapMaterial){s(c,l);T(c,l)}else if(l.isMeshDepthMaterial)s(c,l);else if(l.isMeshDistanceMaterial){s(c,l);G(c,l)}else if(l.isMeshNormalMaterial)s(c,l);else if(l.isLineBasicMaterial){u(c,l);if(l.isLineDashedMaterial)E(c,l)}else if(l.isPointsMaterial)D(c,l,M,y);else if(l.isSpriteMaterial)P(c,l);else if(l.isShadowMaterial){c.color.value.copy(l.color);c.opacity.value=l.opacity}else if(l.isShaderMaterial)l.uniformsNeedUpdate=!1}function s(c,l){c.opacity.value=l.opacity;if(l.color)c.diffuse.value.copy(l.color);if(l.emissive)c.emissive.value.copy(l.emissive).multiplyScalar(l.emissiveIntensity);if(l.map){c.map.value=l.map;t(l.map,c.mapTransform)}if(l.alphaMap){c.alphaMap.value=l.alphaMap;t(l.alphaMap,c.alphaMapTransform)}if(l.bumpMap){c.bumpMap.value=l.bumpMap;t(l.bumpMap,c.bumpMapTransform);c.bumpScale.value=l.bumpScale;if(l.side===BackSide)c.bumpScale.value*=-1}if(l.normalMap){c.normalMap.value=l.normalMap;t(l.normalMap,c.normalMapTransform);c.normalScale.value.copy(l.normalScale);if(l.side===BackSide)c.normalScale.value.negate()}if(l.displacementMap){c.displacementMap.value=l.displacementMap;t(l.displacementMap,c.displacementMapTransform);c.displacementScale.value=l.displacementScale;c.displacementBias.value=l.displacementBias}if(l.emissiveMap){c.emissiveMap.value=l.emissiveMap;t(l.emissiveMap,c.emissiveMapTransform)}if(l.specularMap){c.specularMap.value=l.specularMap;t(l.specularMap,c.specularMapTransform)}if(l.alphaTest>0)c.alphaTest.value=l.alphaTest;const M=n.get(l),{envMap:y,envMapRotation:S}=M;if(y){c.envMap.value=y;c.envMapRotation.value.setFromMatrix4(Is.makeRotationFromEuler(S)).transpose();if(y.isCubeTexture&&y.isRenderTargetTexture===!1)c.envMapRotation.value.premultiply(Nn);c.reflectivity.value=l.reflectivity;c.ior.value=l.ior;c.refractionRatio.value=l.refractionRatio}if(l.lightMap){c.lightMap.value=l.lightMap;c.lightMapIntensity.value=l.lightMapIntensity;t(l.lightMap,c.lightMapTransform)}if(l.aoMap){c.aoMap.value=l.aoMap;c.aoMapIntensity.value=l.aoMapIntensity;t(l.aoMap,c.aoMapTransform)}}function u(c,l){c.diffuse.value.copy(l.color);c.opacity.value=l.opacity;if(l.map){c.map.value=l.map;t(l.map,c.mapTransform)}}function E(c,l){c.dashSize.value=l.dashSize;c.totalSize.value=l.dashSize+l.gapSize;c.scale.value=l.scale}function D(c,l,M,y){c.diffuse.value.copy(l.color);c.opacity.value=l.opacity;c.size.value=l.size*M;c.scale.value=y*0.5;if(l.map){c.map.value=l.map;t(l.map,c.uvTransform)}if(l.alphaMap){c.alphaMap.value=l.alphaMap;t(l.alphaMap,c.alphaMapTransform)}if(l.alphaTest>0)c.alphaTest.value=l.alphaTest}function P(c,l){c.diffuse.value.copy(l.color);c.opacity.value=l.opacity;c.rotation.value=l.rotation;if(l.map){c.map.value=l.map;t(l.map,c.mapTransform)}if(l.alphaMap){c.alphaMap.value=l.alphaMap;t(l.alphaMap,c.alphaMapTransform)}if(l.alphaTest>0)c.alphaTest.value=l.alphaTest}function O(c,l){c.specular.value.copy(l.specular);c.shininess.value=Math.max(l.shininess,0.0001)}function U(c,l){if(l.gradientMap)c.gradientMap.value=l.gradientMap}function _(c,l){c.metalness.value=l.metalness;if(l.metalnessMap){c.metalnessMap.value=l.metalnessMap;t(l.metalnessMap,c.metalnessMapTransform)}c.roughness.value=l.roughness;if(l.roughnessMap){c.roughnessMap.value=l.roughnessMap;t(l.roughnessMap,c.roughnessMapTransform)}if(l.envMap)c.envMapIntensity.value=l.envMapIntensity}function b(c,l,M){c.ior.value=l.ior;if(l.diffuseRoughness>0){c.diffuseRoughness.value=l.diffuseRoughness;if(l.diffuseRoughnessMap){c.diffuseRoughnessMap.value=l.diffuseRoughnessMap;t(l.diffuseRoughnessMap,c.diffuseRoughnessMapTransform)}}if(l.sheen>0){c.sheenColor.value.copy(l.sheenColor).multiplyScalar(l.sheen);c.sheenRoughness.value=l.sheenRoughness;if(l.sheenColorMap){c.sheenColorMap.value=l.sheenColorMap;t(l.sheenColorMap,c.sheenColorMapTransform)}if(l.sheenRoughnessMap){c.sheenRoughnessMap.value=l.sheenRoughnessMap;t(l.sheenRoughnessMap,c.sheenRoughnessMapTransform)}}if(l.clearcoat>0){c.clearcoat.value=l.clearcoat;c.clearcoatRoughness.value=l.clearcoatRoughness;if(l.clearcoatMap){c.clearcoatMap.value=l.clearcoatMap;t(l.clearcoatMap,c.clearcoatMapTransform)}if(l.clearcoatRoughnessMap){c.clearcoatRoughnessMap.value=l.clearcoatRoughnessMap;t(l.clearcoatRoughnessMap,c.clearcoatRoughnessMapTransform)}if(l.clearcoatNormalMap){c.clearcoatNormalMap.value=l.clearcoatNormalMap;t(l.clearcoatNormalMap,c.clearcoatNormalMapTransform);c.clearcoatNormalScale.value.copy(l.clearcoatNormalScale);if(l.side===BackSide)c.clearcoatNormalScale.value.negate()}}if(l.dispersion>0)c.dispersion.value=l.dispersion;if(l.retroreflectivity>0)c.retroreflectivity.value=l.retroreflectivity;if(l.iridescence>0){c.iridescence.value=l.iridescence;c.iridescenceIOR.value=l.iridescenceIOR;c.iridescenceThicknessMinimum.value=l.iridescenceThicknessMinimum;c.iridescenceThicknessMaximum.value=l.iridescenceThicknessMaximum;if(l.iridescenceMap){c.iridescenceMap.value=l.iridescenceMap;t(l.iridescenceMap,c.iridescenceMapTransform)}if(l.iridescenceThicknessMap){c.iridescenceThicknessMap.value=l.iridescenceThicknessMap;t(l.iridescenceThicknessMap,c.iridescenceThicknessMapTransform)}}if(l.transmission>0){c.transmission.value=l.transmission;c.transmissionSamplerMap.value=M.texture;c.transmissionSamplerSize.value.set(M.width,M.height);if(l.transmissionMap){c.transmissionMap.value=l.transmissionMap;t(l.transmissionMap,c.transmissionMapTransform)}c.thickness.value=l.thickness;if(l.thicknessMap){c.thicknessMap.value=l.thicknessMap;t(l.thicknessMap,c.thicknessMapTransform)}c.attenuationDistance.value=l.attenuationDistance;c.attenuationColor.value.copy(l.attenuationColor)}if(l.anisotropy>0){c.anisotropyVector.value.set(l.anisotropy*Math.cos(l.anisotropyRotation),l.anisotropy*Math.sin(l.anisotropyRotation));if(l.anisotropyMap){c.anisotropyMap.value=l.anisotropyMap;t(l.anisotropyMap,c.anisotropyMapTransform)}}c.specularIntensity.value=l.specularIntensity;c.specularColor.value.copy(l.specularColor);if(l.specularColorMap){c.specularColorMap.value=l.specularColorMap;t(l.specularColorMap,c.specularColorMapTransform)}if(l.specularIntensityMap){c.specularIntensityMap.value=l.specularIntensityMap;t(l.specularIntensityMap,c.specularIntensityMapTransform)}}function T(c,l){if(l.matcap)c.matcap.value=l.matcap}function G(c,l){const M=n.get(l).light;c.referencePosition.value.setFromMatrixPosition(M.matrixWorld);c.nearDistance.value=M.shadow.camera.near;c.farDistance.value=M.shadow.camera.far}return{refreshFogUniforms:i,refreshMaterialUniforms:d}}function Fs(e,n,t,i){let d={},s={};function u(M,y){const S=y.program;i.uniformBlockBinding(M,S,d[M.id])}function E(M,y){let S=d[M.id];if(S===void 0){T(M);S=D(M);d[M.id]=S;M.addEventListener("dispose",c)}const x=y.program;i.updateUBOMapping(M,x);const v=n.render.frame;if(s[M.id]!==v){P(M);s[M.id]=v}}function D(M){const y=e.createBuffer(),{__size:S,usage:x}=M;e.bindBuffer(e.UNIFORM_BUFFER,y);e.bufferData(e.UNIFORM_BUFFER,S,x);e.bindBuffer(e.UNIFORM_BUFFER,null);return y}function P(M){const y=d[M.id],{uniforms:S,__cache:x}=M;e.bindBuffer(e.UNIFORM_BUFFER,y);for(let v=0,r=S.length;v<r;v++){const p=S[v];if(Array.isArray(p))for(let L=0,V=p.length;L<V;L++)O(p[L],v,L,x);else O(p,v,0,x)}e.bindBuffer(e.UNIFORM_BUFFER,null)}function O(M,y,S,x){if(_(M,y,S,x)===!0){const{__offset:v,value:r}=M;if(Array.isArray(r)){let p=0;for(let L=0;L<r.length;L++){const V=r[L],w=G(V,!0);U(V,M.__data,p);p+=w.storage/Float32Array.BYTES_PER_ELEMENT}}else U(r,M.__data,0);e.bufferSubData(e.UNIFORM_BUFFER,v,M.__data)}}function U(M,y,S){if(typeof M==="number"||typeof M==="boolean")y[S]=M;else if(M.isMatrix3){y[S]=M.elements[0];y[S+1]=M.elements[1];y[S+2]=M.elements[2];y[S+3]=0;y[S+4]=M.elements[3];y[S+5]=M.elements[4];y[S+6]=M.elements[5];y[S+7]=0;y[S+8]=M.elements[6];y[S+9]=M.elements[7];y[S+10]=M.elements[8];y[S+11]=0}else if(ArrayBuffer.isView(M))y.set(M.subarray(0,y.length-S),S);else M.toArray(y,S)}function _(M,y,S,x){const v=M.value,r=y+"_"+S;if(Array.isArray(v)){if(x[r]===void 0)x[r]=[];const p=x[r];let L=!1;for(let V=0;V<v.length;V++)if(b(v[V],p,V)===!0)L=!0;return L}return b(v,x,r)}function b(M,y,S){if(y[S]===void 0){if(typeof M==="number"||typeof M==="boolean")y[S]=M;else if(ArrayBuffer.isView(M))y[S]=M.slice();else y[S]=M.clone();return!0}else{const x=y[S];if(typeof M==="number"||typeof M==="boolean"){if(x!==M){y[S]=M;return!0}}else if(ArrayBuffer.isView(M))return!0;else if(x.equals(M)===!1){x.copy(M);return!0}}return!1}function T(M){const y=M.uniforms;let S=0;const x=16;for(let r=0,p=y.length;r<p;r++){const L=Array.isArray(y[r])?y[r]:[y[r]];for(let V=0,w=L.length;V<w;V++){const X=L[V],B=Array.isArray(X.value)?X.value:[X.value],W=Array.isArray(y[r])||Array.isArray(X.value);let Y=S;for(let I=0,ae=B.length;I<ae;I++){const K=B[I],J=G(K,W),Ae=S%x,Ee=Ae%J.boundary,Q=Ae+Ee;S+=Ee;if(Q!==0&&x-Q<J.storage)S+=x-Q;if(I===0)Y=S;S+=J.storage}const j=X.type==="int"?Int32Array:X.type==="uint"?Uint32Array:Float32Array;X.__data=new j((S-Y)/Float32Array.BYTES_PER_ELEMENT);X.__offset=Y}}const v=S%x;if(v>0)S+=x-v;M.__size=S;M.__cache={};return this}function G(M,y){const S={boundary:0,storage:0};if(typeof M==="number"||typeof M==="boolean"){S.boundary=4;S.storage=4}else if(M.isVector2){S.boundary=8;S.storage=8}else if(M.isVector3||M.isColor){S.boundary=16;S.storage=12}else if(M.isVector4){S.boundary=16;S.storage=16}else if(M.isMatrix3){S.boundary=16;S.storage=48}else if(M.isMatrix4){S.boundary=16;S.storage=64}else if(M.isTexture)warn("WebGLRenderer: Texture samplers can not be part of an uniforms group.");else if(ArrayBuffer.isView(M)){S.boundary=16;S.storage=M.byteLength}else warn("WebGLRenderer: Unsupported uniform value type.",M);if(y===!0){S.boundary=16;S.storage=Math.ceil(S.storage/16)*16}return S}function c(M){const y=M.target;y.removeEventListener("dispose",c);e.deleteBuffer(d[y.id]);delete d[y.id];delete s[y.id]}function l(){for(const M in d)e.deleteBuffer(d[M]);d={};s={}}return{bind:u,update:E,dispose:l}}const Os=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]);let gt=null;function Bs(){if(gt===null){gt=new DataTexture(Os,16,16,RGFormat,HalfFloatType);gt.name="DFG_LUT";gt.minFilter=LinearFilter;gt.magFilter=LinearFilter;gt.wrapS=ClampToEdgeWrapping;gt.wrapT=ClampToEdgeWrapping;gt.generateMipmaps=!1;gt.needsUpdate=!0}return gt}class WebGLRenderer{constructor(e={}){const{canvas:n=createCanvasElement(),context:t=null,depth:i=!0,stencil:d=!1,alpha:s=!1,antialias:u=!1,premultipliedAlpha:E=!0,preserveDrawingBuffer:D=!1,powerPreference:P="default",failIfMajorPerformanceCaveat:O=!1,reversedDepthBuffer:U=!1,outputBufferType:_=UnsignedByteType}=e;this.isWebGLRenderer=!0;let b;if(t!==null){if(typeof WebGLRenderingContext<"u"&&t instanceof WebGLRenderingContext)throw Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");b=t.getContextAttributes().alpha}else b=s;const T=_,G=new Set([RGBAIntegerFormat,RGIntegerFormat,RedIntegerFormat]),c=new Set([UnsignedByteType,UnsignedIntType,UnsignedShortType,UnsignedInt248Type,UnsignedShort4444Type,UnsignedShort5551Type]),l=new Uint32Array(4),M=new Int32Array(4),y={textures:[],min:[],max:[],resolution:[],intensity:[]};let S=null,x=null;const v=[],r=[];let p=null;this.domElement=n;this.debug={checkShaderErrors:!0,diagnostics:{keywords:!1},onShaderError:null};this.autoClear=!0;this.autoClearColor=!0;this.autoClearDepth=!0;this.autoClearStencil=!0;this.sortObjects=!0;this.clippingPlanes=[];this.localClippingEnabled=!1;this.toneMapping=NoToneMapping;this.toneMappingExposure=1;this.transmissionResolutionScale=1;const L=this;let V=!1,w=null,X=null,B=null,W=null;this._outputColorSpace=SRGBColorSpace;let Y=0,j=0,I=null,ae=-1,K=null;const J=new Vector4,Ae=new Vector4;let Ee=null;const Q=new Color(0);let ie=0,{width:ve,height:Re}=n,Le=1,Me=null,Xe=null;const ye=new Vector4(0,0,ve,Re),Ne=new Vector4(0,0,ve,Re);let ke=!1;const Oe=new Frustum,Ke=new FrustumArray;let Ze=!1,nt=!1;const ut=new Matrix4,Ye=new Vector3,it=new Vector4,ft={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let st=!1;function pt(){return I===null?Le:1}let g=t;function ht(o,m){return n.getContext(o,m)}let Ge,et,ce,Ve,be,Pe,rt,f,a,A,Z,z,te,oe,F,k,re,xe,h,H,q,ee,fe;try{const o={alpha:!0,depth:i,stencil:d,antialias:u,premultipliedAlpha:E,preserveDrawingBuffer:D,powerPreference:P,failIfMajorPerformanceCaveat:O};if("setAttribute"in n)n.setAttribute("data-engine",`three.js r${REVISION}`);n.addEventListener("webglcontextlost",ne,!1);n.addEventListener("webglcontextrestored",De,!1);n.addEventListener("webglcontextcreationerror",Se,!1);if(g===null){const m="webgl2";g=ht(m,o);if(g===null)if(ht(m))throw Error("THREE.WebGLRenderer: Error creating WebGL context with your selected attributes.");else throw Error("THREE.WebGLRenderer: Error creating WebGL context.")}ue()}catch(o){n.removeEventListener("webglcontextlost",ne,!1);n.removeEventListener("webglcontextrestored",De,!1);n.removeEventListener("webglcontextcreationerror",Se,!1);error("WebGLRenderer: "+o.message);throw o}function ue(){Ge=new Za(g);Ge.init();q=new WebGLUtils(g,Ge);et=new Ba(g,Ge,e,q);ce=new Ds(g,Ge);if(et.reversedDepthBuffer&&U)ce.buffers.depth.setReversed(!0);X=g.createFramebuffer();B=g.createFramebuffer();W=g.createFramebuffer();Ve=new Ja(g);be=new _s;Pe=new ws(g,Ge,ce,be,et,q,Ve);rt=new Ya(L);f=new Qn(g);ee=new Fa(g,f);a=new $a(g,f,Ve,ee);A=new eo(g,a,f,ee,Ve);xe=new ja(g,et,Pe);F=new Ga(be);Z=new ms(L,rt,Ge,et,ee,F);z=new ys(L,be);te=new vs;oe=new As(Ge);re=new ya(L,rt,ce,A,b,E);k=new Ps(L,A,et);fe=new Fs(g,Ve,et,ce);h=new Oa(g,Ge,Ve);H=new Qa(g,Ge,Ve);Ve.programs=Z.programs;L.capabilities=et;L.extensions=Ge;L.properties=be;L.renderLists=te;L.shadowMap=k;L.state=ce;L.info=Ve}if(T!==UnsignedByteType)p=new no(T,n.width,n.height,u,i,d);const he=new Vn(L,g);this.xr=he;this.getContext=function(){return g};this.getContextAttributes=function(){return g.getContextAttributes()};this.forceContextLoss=function(){const o=Ge.get("WEBGL_lose_context");if(o)o.loseContext()};this.forceContextRestore=function(){const o=Ge.get("WEBGL_lose_context");if(o)o.restoreContext()};this.getPixelRatio=function(){return Le};this.setPixelRatio=function(o){if(o===void 0||o===Le)return;Le=o;this.setSize(ve,Re,!1)};this.getSize=function(o){return o.set(ve,Re)};this.setSize=function(o,m,N=!0){if(he.isPresenting){warn("WebGLRenderer: Can't change size while VR device is presenting.");return}ve=o;Re=m;n.width=Math.floor(o*Le);n.height=Math.floor(m*Le);if(N===!0){n.style.width=o+"px";n.style.height=m+"px"}if(p!==null)p.setSize(n.width,n.height);this.setViewport(0,0,o,m)};this.getDrawingBufferSize=function(o){return o.set(ve*Le,Re*Le).floor()};this.setDrawingBufferSize=function(o,m,N){ve=o;Re=m;Le=N;n.width=Math.floor(o*N);n.height=Math.floor(m*N);if(p!==null)p.setSize(n.width,n.height);this.setViewport(0,0,o,m)};this.setEffects=function(o){if(T===UnsignedByteType){error("WebGLRenderer: setEffects() requires outputBufferType set to HalfFloatType or FloatType.");return}if(o){for(let m=0;m<o.length;m++)if(o[m].isOutputPass===!0){warn("WebGLRenderer: OutputPass is not needed in setEffects(). Tone mapping and color space conversion are applied automatically.");break}}p.setEffects(o||[])};this.getCurrentViewport=function(o){return o.copy(J)};this.getViewport=function(o){return o.copy(ye)};this.setViewport=function(o,m,N,R){if(o.isVector4)ye.set(o.x,o.y,o.z,o.w);else ye.set(o,m,N,R);ce.viewport(J.copy(ye).multiplyScalar(pt()).round())};this.getScissor=function(o){return o.copy(Ne)};this.setScissor=function(o,m,N,R){if(o.isVector4)Ne.set(o.x,o.y,o.z,o.w);else Ne.set(o,m,N,R);ce.scissor(Ae.copy(Ne).multiplyScalar(pt()).round())};this.getScissorTest=function(){return ke};this.setScissorTest=function(o){ce.setScissorTest(ke=o)};this.setOpaqueSort=function(o){Me=o};this.setTransparentSort=function(o){Xe=o};this.getClearColor=function(o){return o.copy(re.getClearColor())};this.setClearColor=function(){re.setClearColor(...arguments)};this.getClearAlpha=function(){return re.getClearAlpha()};this.setClearAlpha=function(){re.setClearAlpha(...arguments)};this.clear=function(o=!0,m=!0,N=!0){let R=0;if(o){let C=!1;if(I!==null){const se=I.texture.format;C=G.has(se)}if(C){const se=I.texture.type,me=c.has(se),le=re.getClearColor(),pe=re.getClearAlpha(),{r:Te,g:Ce,b:Ie}=le;if(me){l[0]=Te;l[1]=Ce;l[2]=Ie;l[3]=pe;g.clearBufferuiv(g.COLOR,0,l)}else{M[0]=Te;M[1]=Ce;M[2]=Ie;M[3]=pe;g.clearBufferiv(g.COLOR,0,M)}}else R|=g.COLOR_BUFFER_BIT}if(m){R|=g.DEPTH_BUFFER_BIT;this.state.buffers.depth.setMask(!0)}if(N){R|=g.STENCIL_BUFFER_BIT;this.state.buffers.stencil.setMask(4294967295)}if(R!==0)g.clear(R)};this.clearColor=function(){this.clear(!0,!1,!1)};this.clearDepth=function(){this.clear(!1,!0,!1)};this.clearStencil=function(){this.clear(!1,!1,!0)};this.setNodesHandler=function(o){o.setRenderer(this);w=o};this.dispose=function(){n.removeEventListener("webglcontextlost",ne,!1);n.removeEventListener("webglcontextrestored",De,!1);n.removeEventListener("webglcontextcreationerror",Se,!1);if(p!==null)p.dispose();re.dispose();te.dispose();oe.dispose();Pe.dispose();be.dispose();rt.dispose();A.dispose();a.dispose();ee.dispose();fe.dispose();Z.dispose();he.dispose();he.removeEventListener("sessionstart",kt);he.removeEventListener("sessionend",zt);St.stop()};function ne(o){o.preventDefault();log("WebGLRenderer: Context Lost.");V=!0}function De(){log("WebGLRenderer: Context Restored.");V=!1;const o=Ve.autoReset,m=k.enabled,N=k.autoUpdate,R=k.needsUpdate,C=k.type;ue();Ve.autoReset=o;k.enabled=m;k.autoUpdate=N;k.needsUpdate=R;k.type=C}function Se(o){error("WebGLRenderer: A WebGL context could not be created. Reason: ",o.statusMessage)}function de(o){const m=o.target;m.removeEventListener("dispose",de);we(m)}function we(o){$e(o);be.remove(o)}function $e(o){const m=be.get(o).programs;if(m!==void 0){m.forEach(function(N){Z.releaseProgram(N)});if(o.isShaderMaterial||o.isNodeMaterial)Z.releaseShaderCache(o)}}this.renderBufferDirect=function(o,m,N,R,C,se){if(m===null)m=ft;const me=C.isMesh&&C.matrixWorld.determinantAffine()<0,le=zn(o,m,N,R,C);ce.setMaterial(R,me);let pe=N.index,Te=1;if(R.wireframe===!0){pe=a.getWireframeAttribute(N);if(pe===void 0)return;Te=2}const Ce=N.drawRange,Ie=N.attributes.position;let ge=Ce.start*Te,Ue=(Ce.start+Ce.count)*Te;if(se!==null){ge=Math.max(ge,se.start*Te);Ue=Math.min(Ue,(se.start+se.count)*Te)}if(pe!==null){ge=Math.max(ge,0);Ue=Math.min(Ue,pe.count)}else if(Ie!==void 0&&Ie!==null){ge=Math.max(ge,0);Ue=Math.min(Ue,Ie.count)}const qe=Ue-ge;if(qe<0||qe===1/0)return;ee.setup(C,R,le,N,pe);let We,He=h;if(pe!==null){We=f.get(pe);He=H;He.setIndex(We)}if(C.isMesh)if(R.wireframe===!0){ce.setLineWidth(R.wireframeLinewidth*pt());He.setMode(g.LINES)}else He.setMode(g.TRIANGLES);else if(C.isLine){let at=R.linewidth;if(at===void 0)at=1;ce.setLineWidth(at*pt());if(C.isLineSegments)He.setMode(g.LINES);else if(C.isLineLoop)He.setMode(g.LINE_LOOP);else He.setMode(g.LINE_STRIP)}else if(C.isPoints)He.setMode(g.POINTS);else if(C.isSprite)He.setMode(g.TRIANGLES);if(C.isBatchedMesh)if(!Ge.get("WEBGL_multi_draw")){const{_multiDrawStarts:at,_multiDrawCounts:_e,_multiDrawCount:lt}=C,Be=pe?f.get(pe).bytesPerElement:1,Et=be.get(R).currentProgram.getUniforms();for(let ot=0;ot<lt;ot++){Et.setValue(g,"_gl_DrawID",ot);He.render(at[ot]/Be,_e[ot])}}else He.renderMultiDraw(C._multiDrawStarts,C._multiDrawCounts,C._multiDrawCount);else if(C.isInstancedMesh)He.renderInstances(ge,qe,C.count);else if(N.isInstancedBufferGeometry){const at=N._maxInstanceCount!==void 0?N._maxInstanceCount:1/0,_e=Math.min(N.instanceCount,at);He.renderInstances(ge,qe,_e)}else He.render(ge,qe)};function dt(o,m,N,R){if(w!==null&&o.isNodeMaterial)w.setObject(R,o);if(Ze===!0)F.setState(o,N,!1);if(o.transparent===!0&&o.side===DoubleSide&&o.forceSinglePass===!1){o.side=BackSide;o.needsUpdate=!0;At(o,m,R);o.side=FrontSide;o.needsUpdate=!0;At(o,m,R);o.side=DoubleSide}else At(o,m,R)}this.compile=function(o,m,N=null){if(N===null)N=o;if(w!==null)w.renderStart(o,m,N);x=oe.get(N);x.init(m);r.push(x);N.traverseVisible(function(C){if(C.isLight&&C.layers.test(m.layers)){x.pushLight(C);if(C.castShadow)x.pushShadow(C)}});if(o!==N)o.traverseVisible(function(C){if(C.isLight&&C.layers.test(m.layers)){x.pushLight(C);if(C.castShadow)x.pushShadow(C)}});x.setupLights();if(w!==null)w.updateLights(x.state.lightsArray);nt=this.localClippingEnabled;Ze=F.init(this.clippingPlanes,nt);if(Ze===!0)F.setGlobalState(this.clippingPlanes,m);if(w!==null)k.render(x.state.shadowsArray,N,m);const R=new Set;o.traverse(function(C){if(!(C.isMesh||C.isPoints||C.isLine||C.isSprite))return;const se=C.material;if(se)if(Array.isArray(se))for(let me=0;me<se.length;me++){const le=se[me];dt(le,N,m,C);R.add(le)}else{dt(se,N,m,C);R.add(se)}});x=r.pop();if(w!==null)w.renderEnd();return R};this.compileAsync=function(o,m,N=null){const R=this.compile(o,m,N);return new Promise((C)=>{function se(){R.forEach(function(me){const pe=be.get(me).currentProgram;if(pe===void 0||pe.isReady())R.delete(me)});if(R.size===0){C(o);return}setTimeout(se,10)}if(Ge.get("KHR_parallel_shader_compile")!==null)se();else setTimeout(se,10)})};let yt=null;function Wn(o){if(yt)yt(o)}function kt(){St.stop()}function zt(){St.start()}const St=new tn;St.setAnimationLoop(Wn);if(typeof self<"u")St.setContext(self);this.setAnimationLoop=function(o){yt=o;he.setAnimationLoop(o);o===null?St.stop():St.start()};he.addEventListener("sessionstart",kt);he.addEventListener("sessionend",zt);this.render=function(o,m){if(m!==void 0&&m.isCamera!==!0){error("WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(V===!0)return;if(w!==null)w.renderStart(o,m);const N=he.enabled===!0&&he.isPresenting===!0,R=p!==null&&(I===null||N)&&p.begin(L,I);if(o.matrixWorldAutoUpdate===!0)o.updateMatrixWorld();if(m.parent===null&&m.matrixWorldAutoUpdate===!0)m.updateMatrixWorld();if(he.enabled===!0&&he.isPresenting===!0&&(p===null||p.isCompositing()===!1)){if(he.cameraAutoUpdate===!0)he.updateCamera(m);m=he.getCamera()}if(o.isScene===!0)o.onBeforeRender(L,o,m,I);x=oe.get(o,r.length);x.init(m);x.state.textureUnits=Pe.getTextureUnits();r.push(x);ut.multiplyMatrices(m.projectionMatrix,m.matrixWorldInverse);if(m.isArrayCamera)Ke.setFromArrayCamera(m);else Oe.setFromProjectionMatrix(ut,WebGLCoordinateSystem,m.reversedDepth);nt=this.localClippingEnabled;Ze=F.init(this.clippingPlanes,nt);S=te.get(o,v.length);S.init();v.push(S);this.info.render.frame++;if(he.enabled===!0&&he.isPresenting===!0){const me=L.xr.getDepthSensingMesh();if(me!==null)Ft(me,m,-1/0,L.sortObjects)}Ft(o,m,0,L.sortObjects);S.finish();if(w!==null)w.updateLights(x.state.lightsArray);if(L.sortObjects===!0)S.sort(Me,Xe);st=he.enabled===!1||he.isPresenting===!1||he.hasDepthSensing()===!1;if(st)re.addToRenderList(S,o);if(this.info.autoReset===!0)this.info.reset();if(Ze===!0)F.beginShadows();const C=x.state.shadowsArray;k.render(C,o,m);if(Ze===!0)F.endShadows();if((R&&p.hasRenderPass())===!1){const me=S.opaque,le=S.transmissive;x.setupLights();if(m.isArrayCamera){const pe=m.cameras;if(le.length>0)for(let Te=0,Ce=pe.length;Te<Ce;Te++){const Ie=pe[Te];qt(me,le,o,Ie)}if(st)re.render(o);for(let Te=0,Ce=pe.length;Te<Ce;Te++){const Ie=pe[Te];Xt(S,o,Ie,Ie.viewport)}}else{if(le.length>0)qt(me,le,o,m);if(st)re.render(o);Xt(S,o,m)}}if(I!==null&&j===0){Pe.updateMultisampleRenderTarget(I);Pe.updateRenderTargetMipmap(I)}if(R)p.end(L);if(o.isScene===!0)o.onAfterRender(L,o,m);ee.resetDefaultState();ae=-1;K=null;r.pop();if(r.length>0){x=r[r.length-1];Pe.setTextureUnits(x.state.textureUnits);if(Ze===!0)F.setGlobalState(L.clippingPlanes,x.state.camera)}else x=null;v.pop();if(v.length>0)S=v[v.length-1];else S=null;if(w!==null)w.renderEnd()};function Ft(o,m,N,R){if(o.visible===!1)return;if(o.layers.test(m.layers)){if(o.isGroup)N=o.renderOrder;else if(o.isLOD){if(o.autoUpdate===!0)o.update(m)}else if(o.isLight){x.pushLight(o);if(o.castShadow)x.pushShadow(o)}else if(o.isSprite){const me=m.isArrayCamera?Ke:Oe;if(!o.frustumCulled||o.intersectsFrustum(me)){if(R)it.setFromMatrixPosition(o.matrixWorld).applyMatrix4(ut);const le=A.update(o),pe=o.material;if(pe.visible)S.push(o,le,pe,N,it.z,null,m)}}else if(o.isMesh||o.isLine||o.isPoints){const me=m.isArrayCamera?Ke:Oe;if(!o.frustumCulled||o.intersectsFrustum(me)){const le=A.update(o),pe=o.material;if(R){if(o.boundingSphere!==void 0){if(o.boundingSphere===null)o.computeBoundingSphere();it.copy(o.boundingSphere.center)}else{if(le.boundingSphere===null)le.computeBoundingSphere();it.copy(le.boundingSphere.center)}it.applyMatrix4(o.matrixWorld).applyMatrix4(ut)}if(Array.isArray(pe)){const Te=le.groups;for(let Ce=0,Ie=Te.length;Ce<Ie;Ce++){const ge=Te[Ce],Ue=pe[ge.materialIndex];if(Ue&&Ue.visible)S.push(o,le,Ue,N,it.z,ge,m)}}else if(pe.visible)S.push(o,le,pe,N,it.z,null,m)}}}const se=o.children;for(let me=0,le=se.length;me<le;me++)Ft(se[me],m,N,R)}function Xt(o,m,N,R){const{opaque:C,transmissive:se,transparent:me}=o;x.setupLightsView(N);if(Ze===!0)F.setGlobalState(L.clippingPlanes,N);if(R)ce.viewport(J.copy(R));if(C.length>0)Lt(C,m,N);if(se.length>0)Lt(se,m,N);if(me.length>0)Lt(me,m,N);ce.buffers.depth.setTest(!0);ce.buffers.depth.setMask(!0);ce.buffers.color.setMask(!0);ce.setPolygonOffset(!1)}function qt(o,m,N,R){if((N.isScene===!0?N.overrideMaterial:null)!==null)return;if(x.state.transmissionRenderTarget[R.id]===void 0){const ge=Ge.has("EXT_color_buffer_half_float")||Ge.has("EXT_color_buffer_float");x.state.transmissionRenderTarget[R.id]=new WebGLRenderTarget(1,1,{generateMipmaps:!0,type:ge?HalfFloatType:UnsignedByteType,minFilter:LinearMipmapLinearFilter,samples:Math.max(4,et.samples),stencilBuffer:d,resolveDepthBuffer:!1,resolveStencilBuffer:!1,storeMultisampledDepthBuffer:!1,storeMultisampledStencilBuffer:!1,colorSpace:ColorManagement.workingColorSpace})}const se=x.state.transmissionRenderTarget[R.id],me=R.viewport||J;se.setSize(me.z*L.transmissionResolutionScale,me.w*L.transmissionResolutionScale);const le=L.getRenderTarget(),pe=L.getActiveCubeFace(),Te=L.getActiveMipmapLevel();L.setRenderTarget(se);L.getClearColor(Q);ie=L.getClearAlpha();if(ie<1)L.setClearColor(16777215,0.5);L.clear();if(st)re.render(N);const Ce=L.toneMapping;L.toneMapping=NoToneMapping;const Ie=R.viewport;if(R.viewport!==void 0)R.viewport=void 0;x.setupLightsView(R);if(Ze===!0)F.setGlobalState(L.clippingPlanes,R);Lt(o,N,R);Pe.updateMultisampleRenderTarget(se);Pe.updateRenderTargetMipmap(se);if(Ge.has("WEBGL_multisampled_render_to_texture")===!1){let ge=!1;for(let Ue=0,qe=m.length;Ue<qe;Ue++){const We=m[Ue],{object:He,geometry:at,material:_e,group:lt}=We;if(_e.side===DoubleSide&&He.layers.test(R.layers)){const Be=_e.side;_e.side=BackSide;_e.needsUpdate=!0;Kt(He,N,R,at,_e,lt);_e.side=Be;_e.needsUpdate=!0;ge=!0}}if(ge===!0){Pe.updateMultisampleRenderTarget(se);Pe.updateRenderTargetMipmap(se)}}L.setRenderTarget(le,pe,Te);L.setClearColor(Q,ie);if(Ie!==void 0)R.viewport=Ie;L.toneMapping=Ce}function Lt(o,m,N){const R=m.isScene===!0?m.overrideMaterial:null;for(let C=0,se=o.length;C<se;C++){const me=o[C],{object:le,geometry:pe,group:Te}=me;let Ce=me.material;if(Ce.allowOverride===!0&&R!==null)Ce=R;if(le.layers.test(N.layers))Kt(le,m,N,pe,Ce,Te)}}function Kt(o,m,N,R,C,se){if(w!==null&&C.isNodeMaterial)w.setObject(o,C);o.onBeforeRender(L,m,N,R,C,se);o.modelViewMatrix.multiplyMatrices(N.matrixWorldInverse,o.matrixWorld);o.normalMatrix.getNormalMatrix(o.modelViewMatrix);C.onBeforeRender(L,m,N,R,o,se);if(C.transparent===!0&&C.side===DoubleSide&&C.forceSinglePass===!1){C.side=BackSide;C.needsUpdate=!0;L.renderBufferDirect(N,m,R,C,o,se);C.side=FrontSide;C.needsUpdate=!0;L.renderBufferDirect(N,m,R,C,o,se);C.side=DoubleSide}else L.renderBufferDirect(N,m,R,C,o,se);o.onAfterRender(L,m,N,R,C,se)}function Yt(o){let m=0;for(const N of o)if(N.texture!==null)m++;return m}function At(o,m,N){if(m.isScene!==!0)m=ft;const R=be.get(o),C=x.state.lights,se=x.state.shadowsArray,me=C.state.version,le=Z.getParameters(o,C.state,se,m,N,x.state.lightProbeGridArray),pe=Z.getProgramCacheKey(le);let Te=R.programs;R.environment=o.isMeshStandardMaterial||o.isMeshLambertMaterial||o.isMeshPhongMaterial?m.environment:null;R.fog=m.fog;const Ce=o.isMeshStandardMaterial||o.isMeshLambertMaterial&&!o.envMap||o.isMeshPhongMaterial&&!o.envMap;R.envMap=rt.get(o.envMap||R.environment,Ce);R.envMapRotation=R.environment!==null&&o.envMap===null?m.environmentRotation:o.envMapRotation;if(Te===void 0){o.addEventListener("dispose",de);Te=new Map;R.programs=Te;R.programVariants=new Map}let Ie=Te.get(pe);if(Ie!==void 0){if(R.currentProgram===Ie&&R.lightsStateVersion===me){$t(o,le);return Ie}}else{le.uniforms=Z.getUniforms(o);if(w!==null&&o.isNodeMaterial)w.build(o,N,le);o.onBeforeCompile(le,L);Ie=Z.acquireProgram(le,pe);Te.set(pe,Ie);R.uniforms=le.uniforms}const ge=R.uniforms;if(!o.isShaderMaterial&&!o.isRawShaderMaterial||o.clipping===!0)ge.clippingPlanes=F.uniform;$t(o,le);R.needsLights=qn(o);R.lightsStateVersion=me;if(R.needsLights){ge.ambientLightColor.value=C.state.ambient;ge.sunLights.value=C.state.sun;ge.sunLightShadows.value=C.state.sunShadow;ge.directionalLights.value=C.state.directional;ge.directionalLightShadows.value=C.state.directionalShadow;ge.spotLights.value=C.state.spot;ge.spotLightShadows.value=C.state.spotShadow;ge.rectAreaLights.value=C.state.rectArea;ge.ltc_1.value=C.state.rectAreaLTC1;ge.ltc_2.value=C.state.rectAreaLTC2;ge.pointLights.value=C.state.point;ge.pointLightShadows.value=C.state.pointShadow;ge.hemisphereLights.value=C.state.hemi;ge.sunShadowMatrix.value=C.state.sunShadowMatrix;ge.sunShadowCascade.value=C.state.sunShadowCascade;ge.directionalShadowMatrix.value=C.state.directionalShadowMatrix;ge.spotLightMatrix.value=C.state.spotLightMatrix;ge.spotLightMap.value=C.state.spotLightMap;ge.pointShadowMatrix.value=C.state.pointShadowMatrix}R.numLightProbeGrids=Yt(x.state.lightProbeGridArray);R.currentProgram=Ie;R.uniformsList=null;return Ie}function kn(o,m,N,R,C){const se=be.get(o),me=se.currentProgram.id+","+R+","+C;let le=se.programVariants.get(me);if(le===void 0){le=At(o,m,N);se.programVariants.set(me,le)}else{se.currentProgram=le;se.uniformsList=null;se.outputColorSpace=R;se.toneMapping=C}return le}function Zt(o){if(o.uniformsList===null){const m=o.currentProgram.getUniforms();o.uniformsList=Ct.seqWithValue(m.seq,o.uniforms)}return o.uniformsList}function $t(o,m){const N=be.get(o);N.outputColorSpace=m.outputColorSpace;N.batching=m.batching;N.batchingColor=m.batchingColor;N.instancing=m.instancing;N.instancingColor=m.instancingColor;N.instancingMorph=m.instancingMorph;N.skinning=m.skinning;N.morphTargets=m.morphTargets;N.morphNormals=m.morphNormals;N.morphColors=m.morphColors;N.morphTargetsCount=m.morphTargetsCount;N.numClippingPlanes=m.numClippingPlanes;N.numIntersection=m.numClipIntersection;N.vertexAlphas=m.vertexAlphas;N.vertexTangents=m.vertexTangents;N.toneMapping=m.toneMapping}function zn(o,m,N,R,C){if(m.isScene!==!0)m=ft;Pe.resetTextureUnits();const se=m.fog,me=R.isMeshStandardMaterial||R.isMeshLambertMaterial||R.isMeshPhongMaterial?m.environment:null,le=I===null?L.outputColorSpace:I.isXRRenderTarget===!0?I.texture.colorSpace:ColorManagement.workingColorSpace,pe=R.isMeshStandardMaterial||R.isMeshLambertMaterial&&!R.envMap||R.isMeshPhongMaterial&&!R.envMap,Te=rt.get(R.envMap||me,pe),Ce=R.vertexColors===!0&&!!N.attributes.color&&N.attributes.color.itemSize===4,Ie=!!N.attributes.tangent&&(!!R.normalMap||R.anisotropy>0),ge=!!N.morphAttributes.position,Ue=!!N.morphAttributes.normal,qe=!!N.morphAttributes.color;let We=NoToneMapping;if(R.toneMapped){if(I===null||I.isXRRenderTarget===!0)We=L.toneMapping}const He=N.morphAttributes.position||N.morphAttributes.normal||N.morphAttributes.color,at=He!==void 0?He.length:0,_e=be.get(R),lt=x.state.lights;if(Ze===!0){if(nt===!0||o!==K){const ze=o===K&&R.id===ae;F.setState(R,o,ze)}}let Be=!1,Et=!1;if(R.version===_e.__version){if(_e.needsLights&&_e.lightsStateVersion!==lt.state.version)Be=!0;else if(C.isBatchedMesh&&_e.batching===!1)Be=!0;else if(!C.isBatchedMesh&&_e.batching===!0)Be=!0;else if(C.isBatchedMesh&&_e.batchingColor===!0&&C._colorsTexture===null)Be=!0;else if(C.isBatchedMesh&&_e.batchingColor===!1&&C._colorsTexture!==null)Be=!0;else if(C.isInstancedMesh&&_e.instancing===!1)Be=!0;else if(!C.isInstancedMesh&&_e.instancing===!0)Be=!0;else if(C.isSkinnedMesh&&_e.skinning===!1)Be=!0;else if(!C.isSkinnedMesh&&_e.skinning===!0)Be=!0;else if(C.isInstancedMesh&&_e.instancingColor===!0&&C.instanceColor===null)Be=!0;else if(C.isInstancedMesh&&_e.instancingColor===!1&&C.instanceColor!==null)Be=!0;else if(C.isInstancedMesh&&_e.instancingMorph===!0&&C.morphTexture===null)Be=!0;else if(C.isInstancedMesh&&_e.instancingMorph===!1&&C.morphTexture!==null)Be=!0;else if(_e.envMap!==Te)Be=!0;else if(R.fog===!0&&_e.fog!==se)Be=!0;else if(_e.numClippingPlanes!==void 0&&(_e.numClippingPlanes!==F.numPlanes||_e.numIntersection!==F.numIntersection))Be=!0;else if(_e.vertexAlphas!==Ce)Be=!0;else if(_e.vertexTangents!==Ie)Be=!0;else if(_e.morphTargets!==ge)Be=!0;else if(_e.morphNormals!==Ue)Be=!0;else if(_e.morphColors!==qe)Be=!0;else if(_e.morphTargetsCount!==at)Be=!0;else if(_e.numLightProbeGrids!==Yt(x.state.lightProbeGridArray))Be=!0;else if(_e.outputColorSpace!==le||_e.toneMapping!==We)Et=!0}else{Be=!0;_e.__version=R.version}let ot=_e.currentProgram;if(Be===!0||Et===!0){ot=Et===!0?kn(R,m,C,le,We):At(R,m,C);if(w&&R.isNodeMaterial)w.onUpdateProgram(R,ot,_e)}let Pt=!1,vt=!1,Mt=!1;const Fe=ot.getUniforms(),tt=_e.uniforms;if(ce.useProgram(ot.program)){Pt=!0;vt=!0;Mt=!0}if(R.id!==ae){ae=R.id;vt=!0}if(Pt||K!==o){if(ce.buffers.depth.getReversed()&&o.reversedDepth!==!0){o._reversedDepth=!0;o.updateProjectionMatrix()}Fe.setValue(g,"projectionMatrix",o.projectionMatrix);Fe.setValue(g,"viewMatrix",o.matrixWorldInverse);const Qe=Fe.map.cameraPosition;if(Qe!==void 0)Qe.setValue(g,Ye.setFromMatrixPosition(o.matrixWorld));if(et.logarithmicDepthBuffer)Fe.setValue(g,"logDepthBufFC",2/(Math.log(o.far+1)/Math.LN2));if(R.isMeshPhongMaterial||R.isMeshToonMaterial||R.isMeshLambertMaterial||R.isMeshBasicMaterial||R.isMeshStandardMaterial||R.isShaderMaterial)Fe.setValue(g,"isOrthographic",o.isOrthographicCamera===!0);if(K!==o){K=o;vt=!0;Mt=!0}}if(_e.needsLights){if(lt.state.sunShadowMap.length>0)Fe.setValue(g,"sunShadowMap",lt.state.sunShadowMap,Pe);if(lt.state.directionalShadowMap.length>0)Fe.setValue(g,"directionalShadowMap",lt.state.directionalShadowMap,Pe);if(lt.state.spotShadowMap.length>0)Fe.setValue(g,"spotShadowMap",lt.state.spotShadowMap,Pe);if(lt.state.pointShadowMap.length>0)Fe.setValue(g,"pointShadowMap",lt.state.pointShadowMap,Pe)}if(C.isSkinnedMesh){Fe.setOptional(g,C,"bindMatrix");Fe.setOptional(g,C,"bindMatrixInverse");const ze=C.skeleton;if(ze){if(ze.boneTexture===null)ze.computeBoneTexture();Fe.setValue(g,"boneTexture",ze.boneTexture,Pe)}}if(C.isBatchedMesh){Fe.setOptional(g,C,"batchingTexture");Fe.setValue(g,"batchingTexture",C._matricesTexture,Pe);Fe.setOptional(g,C,"batchingIdTexture");Fe.setValue(g,"batchingIdTexture",C._indirectTexture,Pe);Fe.setOptional(g,C,"batchingColorTexture");if(C._colorsTexture!==null)Fe.setValue(g,"batchingColorTexture",C._colorsTexture,Pe)}const mt=N.morphAttributes;if(mt.position!==void 0||mt.normal!==void 0||mt.color!==void 0)xe.update(C,N,ot);if(vt||_e.receiveShadow!==C.receiveShadow){_e.receiveShadow=C.receiveShadow;Fe.setValue(g,"receiveShadow",C.receiveShadow)}if((R.isMeshStandardMaterial||R.isMeshLambertMaterial||R.isMeshPhongMaterial)&&R.envMap===null&&m.environment!==null)tt.envMapIntensity.value=m.environmentIntensity;if(tt.dfgLUT!==void 0)tt.dfgLUT.value=Bs();if(vt){Fe.setValue(g,"toneMappingExposure",L.toneMappingExposure);if(_e.needsLights)Xn(tt,Mt);if(se&&R.fog===!0)z.refreshFogUniforms(tt,se);z.refreshMaterialUniforms(tt,R,Le,Re,x.state.transmissionRenderTarget[o.id]);if(_e.needsLights&&_e.numLightProbeGrids>0){const ze=y;let Qe=0;for(const _t of x.state.lightProbeGridArray){if(_t.texture===null)continue;ze.textures[Qe]=_t.texture;ze.min[Qe]=_t.boundingBox.min;ze.max[Qe]=_t.boundingBox.max;ze.resolution[Qe]=_t.resolution;ze.intensity[Qe]=_t.intensity;Qe++}for(const _t in ze)ze[_t].length=Qe;tt.probesSH.value=ze.textures;tt.probesMin.value=ze.min;tt.probesMax.value=ze.max;tt.probesResolution.value=ze.resolution;tt.probesIntensity.value=ze.intensity}Ct.upload(g,Zt(_e),tt,Pe)}if(R.isShaderMaterial&&R.uniformsNeedUpdate===!0){Ct.upload(g,Zt(_e),tt,Pe);R.uniformsNeedUpdate=!1}if(R.isSpriteMaterial)Fe.setValue(g,"center",C.center);Fe.setValue(g,"modelViewMatrix",C.modelViewMatrix);Fe.setValue(g,"normalMatrix",C.normalMatrix);Fe.setValue(g,"modelMatrix",C.matrixWorld);if(R.uniformsGroups!==void 0){const ze=R.uniformsGroups;for(let Qe=0,_t=ze.length;Qe<_t;Qe++){const Jt=ze[Qe];fe.update(Jt,ot);fe.bind(Jt,ot)}}return ot}function Xn(o,m){o.ambientLightColor.needsUpdate=m;o.sunLights.needsUpdate=m;o.sunLightShadows.needsUpdate=m;o.directionalLights.needsUpdate=m;o.directionalLightShadows.needsUpdate=m;o.pointLights.needsUpdate=m;o.pointLightShadows.needsUpdate=m;o.spotLights.needsUpdate=m;o.spotLightShadows.needsUpdate=m;o.rectAreaLights.needsUpdate=m;o.hemisphereLights.needsUpdate=m}function qn(o){return o.isMeshLambertMaterial||o.isMeshToonMaterial||o.isMeshPhongMaterial||o.isMeshStandardMaterial||o.isShadowMaterial||o.isShaderMaterial&&o.lights===!0}this.getActiveCubeFace=function(){return Y};this.getActiveMipmapLevel=function(){return j};this.getRenderTarget=function(){return I};this.setRenderTargetTextures=function(o,m,N){const R=be.get(o);R.__autoAllocateDepthBuffer=o.resolveDepthBuffer===!1;if(R.__autoAllocateDepthBuffer===!1)R.__useRenderToTexture=!1;be.get(o.texture).__webglTexture=m;be.get(o.depthTexture).__webglTexture=R.__autoAllocateDepthBuffer?void 0:N;R.__hasExternalTextures=!0};this.setRenderTargetFramebuffer=function(o,m){const N=be.get(o);N.__webglFramebuffer=m;N.__useDefaultFramebuffer=m===void 0};this.setRenderTarget=function(o,m=0,N=0){I=o;Y=m;j=N;let R=null,C=!1,se=!1;if(o){const le=be.get(o);if(le.__useDefaultFramebuffer!==void 0){ce.bindFramebuffer(g.FRAMEBUFFER,le.__webglFramebuffer);J.copy(o.viewport);Ae.copy(o.scissor);Ee=o.scissorTest;ce.viewport(J);ce.scissor(Ae);ce.setScissorTest(Ee);ae=-1;return}else if(le.__webglFramebuffer===void 0)Pe.setupRenderTarget(o);else if(le.__hasExternalTextures)Pe.rebindTextures(o,be.get(o.texture).__webglTexture,be.get(o.depthTexture).__webglTexture);else if(o.depthBuffer){const Ce=o.depthTexture;if(le.__boundDepthTexture!==Ce){if(Ce!==null&&be.has(Ce)&&(o.width!==Ce.image.width||o.height!==Ce.image.height))throw Error("THREE.WebGLRenderer: Attached DepthTexture is initialized to the incorrect size.");Pe.setupDepthRenderbuffer(o)}}const pe=o.texture;if(pe.isData3DTexture||pe.isDataArrayTexture||pe.isCompressedArrayTexture)se=!0;const Te=be.get(o).__webglFramebuffer;if(o.isWebGLCubeRenderTarget){if(Array.isArray(Te[m]))R=Te[m][N];else R=Te[m];C=!0}else if(o.samples>0&&Pe.useMultisampledRTT(o)===!1)R=be.get(o).__webglMultisampledFramebuffer;else if(Array.isArray(Te))R=Te[N];else R=Te;J.copy(o.viewport);Ae.copy(o.scissor);Ee=o.scissorTest}else{J.copy(ye).multiplyScalar(Le).round();Ae.copy(Ne).multiplyScalar(Le).round();Ee=ke}if(N!==0)R=X;if(ce.bindFramebuffer(g.FRAMEBUFFER,R))ce.drawBuffers(o,R);ce.viewport(J);ce.scissor(Ae);ce.setScissorTest(Ee);if(C){const le=be.get(o.texture);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_CUBE_MAP_POSITIVE_X+m,le.__webglTexture,N)}else if(se){const le=m;for(let pe=0;pe<o.textures.length;pe++){const Te=be.get(o.textures[pe]);g.framebufferTextureLayer(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0+pe,Te.__webglTexture,N,le)}}else if(o!==null&&N!==0){const le=be.get(o.texture);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,le.__webglTexture,N)}ae=-1};function Qt(o){const m=be.get(o);if(m.__readFormat!==o.format||m.__readType!==o.type){m.__readFormat=o.format;m.__readType=o.type;m.__formatReadable=et.textureFormatReadable(o.format);m.__typeReadable=et.textureTypeReadable(o.type)}return m}this.readRenderTargetPixels=function(o,m,N,R,C,se,me,le=0){if(!(o&&o.isWebGLRenderTarget)){error("WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let pe=be.get(o).__webglFramebuffer;if(o.isWebGLCubeRenderTarget&&me!==void 0)pe=pe[me];if(Array.isArray(pe))pe=pe[0];if(pe){const Te=ce.getBoundFramebuffer(g.READ_FRAMEBUFFER);ce.bindFramebuffer(g.READ_FRAMEBUFFER,pe);try{const Ce=o.textures[le],{format:Ie,type:ge}=Ce;if(o.textures.length>1)g.readBuffer(g.COLOR_ATTACHMENT0+le);const Ue=Qt(Ce);if(Ue.__formatReadable===!1){error("WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(Ue.__typeReadable===!1){error("WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}if(m>=0&&m<=o.width-R&&(N>=0&&N<=o.height-C))g.readPixels(m,N,R,C,q.convert(Ie),q.convert(ge),se)}finally{ce.bindFramebuffer(g.READ_FRAMEBUFFER,Te)}}};this.readRenderTargetPixelsAsync=async function(o,m,N,R,C,se,me,le=0){if(!(o&&o.isWebGLRenderTarget))throw Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let pe=be.get(o).__webglFramebuffer;if(o.isWebGLCubeRenderTarget&&me!==void 0)pe=pe[me];if(Array.isArray(pe))pe=pe[0];if(pe)if(m>=0&&m<=o.width-R&&(N>=0&&N<=o.height-C)){const Te=ce.getBoundFramebuffer(g.READ_FRAMEBUFFER);ce.bindFramebuffer(g.READ_FRAMEBUFFER,pe);const Ce=o.textures[le],{format:Ie,type:ge}=Ce;if(o.textures.length>1)g.readBuffer(g.COLOR_ATTACHMENT0+le);const Ue=Qt(Ce);if(Ue.__formatReadable===!1)throw Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(Ue.__typeReadable===!1)throw Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");const qe=g.createBuffer();g.bindBuffer(g.PIXEL_PACK_BUFFER,qe);g.bufferData(g.PIXEL_PACK_BUFFER,se.byteLength,g.STREAM_READ);g.readPixels(m,N,R,C,q.convert(Ie),q.convert(ge),0);g.bindBuffer(g.PIXEL_PACK_BUFFER,null);ce.bindFramebuffer(g.READ_FRAMEBUFFER,Te);const We=g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE,0);g.flush();await $n(g,We,4);g.bindBuffer(g.PIXEL_PACK_BUFFER,qe);g.getBufferSubData(g.PIXEL_PACK_BUFFER,0,se);g.bindBuffer(g.PIXEL_PACK_BUFFER,null);g.deleteBuffer(qe);g.deleteSync(We);return se}else throw Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")};this.copyFramebufferToTexture=function(o,m=null,N=0){const R=Math.pow(2,-N),C=Math.floor(o.image.width*R),se=Math.floor(o.image.height*R),me=m!==null?m.x:0,le=m!==null?m.y:0;Pe.setTexture2D(o,0);ce.activeTexture(g.TEXTURE0);g.copyTexSubImage2D(g.TEXTURE_2D,N,0,0,me,le,C,se);ce.unbindTexture()};this.copyTextureToTexture=function(o,m,N=null,R=null,C=0,se=0){let me,le,pe,Te,Ce,Ie,ge,Ue,qe;const We=o.isCompressedTexture?o.mipmaps[se]:o.image;if(N!==null){me=N.max.x-N.min.x;le=N.max.y-N.min.y;pe=N.isBox3?N.max.z-N.min.z:1;Te=N.min.x;Ce=N.min.y;Ie=N.isBox3?N.min.z:0}else{const Fe=Math.pow(2,-C);me=Math.floor(o.width*Fe);le=Math.floor(o.height*Fe);if(o.isDataArrayTexture)pe=We.depth;else if(o.isData3DTexture)pe=Math.floor(We.depth*Fe);else pe=1;Te=0;Ce=0;Ie=0}if(R!==null){ge=R.x;Ue=R.y;qe=R.z}else{ge=0;Ue=0;qe=0}const He=q.convert(m.format),at=q.convert(m.type);let _e;if(m.isData3DTexture){Pe.setTexture3D(m,0);_e=g.TEXTURE_3D}else if(m.isDataArrayTexture||m.isCompressedArrayTexture){Pe.setTexture2DArray(m,0);_e=g.TEXTURE_2D_ARRAY}else{Pe.setTexture2D(m,0);_e=g.TEXTURE_2D}ce.activeTexture(g.TEXTURE0);ce.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,m.flipY);ce.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,m.premultiplyAlpha);ce.pixelStorei(g.UNPACK_ALIGNMENT,m.unpackAlignment);const lt=ce.getParameter(g.UNPACK_ROW_LENGTH),Be=ce.getParameter(g.UNPACK_IMAGE_HEIGHT),Et=ce.getParameter(g.UNPACK_SKIP_PIXELS),ot=ce.getParameter(g.UNPACK_SKIP_ROWS),Pt=ce.getParameter(g.UNPACK_SKIP_IMAGES);ce.pixelStorei(g.UNPACK_ROW_LENGTH,We.width);ce.pixelStorei(g.UNPACK_IMAGE_HEIGHT,We.height);ce.pixelStorei(g.UNPACK_SKIP_PIXELS,Te);ce.pixelStorei(g.UNPACK_SKIP_ROWS,Ce);ce.pixelStorei(g.UNPACK_SKIP_IMAGES,Ie);const vt=o.isDataArrayTexture||o.isData3DTexture,Mt=m.isDataArrayTexture||m.isData3DTexture;if(o.isDepthTexture){const Fe=be.get(o),tt=be.get(m),mt=be.get(Fe.__renderTarget),ze=be.get(tt.__renderTarget);ce.bindFramebuffer(g.READ_FRAMEBUFFER,mt.__webglFramebuffer);ce.bindFramebuffer(g.DRAW_FRAMEBUFFER,ze.__webglFramebuffer);for(let Qe=0;Qe<pe;Qe++){if(vt){g.framebufferTextureLayer(g.READ_FRAMEBUFFER,g.COLOR_ATTACHMENT0,be.get(o).__webglTexture,C,Ie+Qe);g.framebufferTextureLayer(g.DRAW_FRAMEBUFFER,g.COLOR_ATTACHMENT0,be.get(m).__webglTexture,se,qe+Qe)}g.blitFramebuffer(Te,Ce,Te+me,Ce+le,ge,Ue,ge+me,Ue+le,g.DEPTH_BUFFER_BIT,g.NEAREST)}ce.bindFramebuffer(g.READ_FRAMEBUFFER,null);ce.bindFramebuffer(g.DRAW_FRAMEBUFFER,null)}else if(C!==0||o.isRenderTargetTexture||be.has(o)){const Fe=be.get(o),tt=be.get(m);ce.bindFramebuffer(g.READ_FRAMEBUFFER,B);ce.bindFramebuffer(g.DRAW_FRAMEBUFFER,W);for(let mt=0;mt<pe;mt++){if(vt)g.framebufferTextureLayer(g.READ_FRAMEBUFFER,g.COLOR_ATTACHMENT0,Fe.__webglTexture,C,Ie+mt);else g.framebufferTexture2D(g.READ_FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,Fe.__webglTexture,C);if(Mt)g.framebufferTextureLayer(g.DRAW_FRAMEBUFFER,g.COLOR_ATTACHMENT0,tt.__webglTexture,se,qe+mt);else g.framebufferTexture2D(g.DRAW_FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tt.__webglTexture,se);if(C!==0)g.blitFramebuffer(Te,Ce,Te+me,Ce+le,ge,Ue,ge+me,Ue+le,g.COLOR_BUFFER_BIT,g.NEAREST);else if(Mt)g.copyTexSubImage3D(_e,se,ge,Ue,qe+mt,Te,Ce,me,le);else g.copyTexSubImage2D(_e,se,ge,Ue,Te,Ce,me,le)}ce.bindFramebuffer(g.READ_FRAMEBUFFER,null);ce.bindFramebuffer(g.DRAW_FRAMEBUFFER,null)}else if(Mt)if(o.isDataTexture||o.isData3DTexture)g.texSubImage3D(_e,se,ge,Ue,qe,me,le,pe,He,at,We.data);else if(m.isCompressedArrayTexture)g.compressedTexSubImage3D(_e,se,ge,Ue,qe,We.width,We.height,pe,He,We.data);else g.texSubImage3D(_e,se,ge,Ue,qe,me,le,pe,He,at,We);else if(o.isDataTexture)g.texSubImage2D(g.TEXTURE_2D,se,ge,Ue,me,le,He,at,We.data);else if(o.isCompressedTexture)g.compressedTexSubImage2D(g.TEXTURE_2D,se,ge,Ue,We.width,We.height,He,We.data);else g.texSubImage2D(g.TEXTURE_2D,se,ge,Ue,me,le,He,at,We);ce.pixelStorei(g.UNPACK_ROW_LENGTH,lt);ce.pixelStorei(g.UNPACK_IMAGE_HEIGHT,Be);ce.pixelStorei(g.UNPACK_SKIP_PIXELS,Et);ce.pixelStorei(g.UNPACK_SKIP_ROWS,ot);ce.pixelStorei(g.UNPACK_SKIP_IMAGES,Pt);if(se===0&&m.generateMipmaps===!0&&m.mipmapsAutoUpdate===!0)g.generateMipmap(_e);ce.unbindTexture()};this.initRenderTarget=function(o){if(be.get(o).__webglFramebuffer===void 0)Pe.setupRenderTarget(o)};this.initTexture=function(o){if(o.isCubeTexture)Pe.setTextureCube(o,0);else if(o.isData3DTexture)Pe.setTexture3D(o,0);else if(o.isDataArrayTexture||o.isCompressedArrayTexture)Pe.setTexture2DArray(o,0);else Pe.setTexture2D(o,0);ce.unbindTexture()};this.resetState=function(){Y=0;j=0;I=null;ce.reset();ee.reset()};if(typeof __THREE_DEVTOOLS__<"u")__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return WebGLCoordinateSystem}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const n=this.getContext();n.drawingBufferColorSpace=ColorManagement._getDrawingBufferColorSpace(e);n.unpackColorSpace=ColorManagement._getUnpackColorSpace()}}export{ACESFilmicToneMapping,AddEquation,AddOperation,AdditiveBlending,AgXToneMapping,AlphaFormat,AlwaysCompare,AlwaysDepth,ArrayCamera,BackSide,BoxGeometry,BufferAttribute,BufferGeometry,ByteType,CineonToneMapping,ClampToEdgeWrapping,Color,ColorManagement,ConstantAlphaFactor,ConstantColorFactor,CubeCamera,CubeDepthTexture,CubeReflectionMapping,CubeRefractionMapping,CubeTexture,CullFaceBack,CullFaceFront,CullFaceNone,CustomBlending,CustomToneMapping,Data3DTexture,DataArrayTexture,DataTexture,DepthFormat,DepthStencilFormat,DepthTexture,DoubleSide,DstAlphaFactor,DstColorFactor,EqualCompare,EqualDepth,EquirectangularReflectionMapping,EquirectangularRefractionMapping,EventDispatcher,ExternalTexture,Float32BufferAttribute,FloatType,FrontSide,Frustum,FrustumArray,GLSL3,GreaterCompare,GreaterDepth,GreaterEqualCompare,GreaterEqualDepth,HalfFloatType,IntType,Layers,LessCompare,LessDepth,LessEqualCompare,LessEqualDepth,LinearFilter,LinearMipmapLinearFilter,LinearMipmapNearestFilter,LinearSRGBColorSpace,LinearToneMapping,LinearTransfer,Matrix3,Matrix4,MaxEquation,Mesh,MeshDepthMaterial,MeshDistanceMaterial,MinEquation,MirroredRepeatWrapping,MixOperation,MultiplyBlending,MultiplyOperation,NearestFilter,NearestMipmapLinearFilter,NearestMipmapNearestFilter,NeutralToneMapping,NeverCompare,NeverDepth,NoBlending,NoColorSpace,NoToneMapping,NormalBlending,NotEqualCompare,NotEqualDepth,ObjectSpaceNormalMap,OneFactor,OneMinusConstantAlphaFactor,OneMinusConstantColorFactor,OneMinusDstAlphaFactor,OneMinusDstColorFactor,OneMinusSrcAlphaFactor,OneMinusSrcColorFactor,OrthographicCamera,PCFShadowMap,PCFSoftShadowMap,PMREMGenerator,PerspectiveCamera,Plane,PlaneGeometry,R11_EAC_Format,RED_GREEN_RGTC2_Format,RED_RGTC1_Format,REVISION,RG11_EAC_Format,RGBAFormat,RGBAIntegerFormat,RGBA_ASTC_10x10_Format,RGBA_ASTC_10x5_Format,RGBA_ASTC_10x6_Format,RGBA_ASTC_10x8_Format,RGBA_ASTC_12x10_Format,RGBA_ASTC_12x12_Format,RGBA_ASTC_4x4_Format,RGBA_ASTC_5x4_Format,RGBA_ASTC_5x5_Format,RGBA_ASTC_6x5_Format,RGBA_ASTC_6x6_Format,RGBA_ASTC_8x5_Format,RGBA_ASTC_8x6_Format,RGBA_ASTC_8x8_Format,RGBA_BPTC_Format,RGBA_ETC2_EAC_Format,RGBA_PVRTC_2BPPV1_Format,RGBA_PVRTC_4BPPV1_Format,RGBA_S3TC_DXT1_Format,RGBA_S3TC_DXT3_Format,RGBA_S3TC_DXT5_Format,RGBFormat,RGB_BPTC_SIGNED_Format,RGB_BPTC_UNSIGNED_Format,RGB_ETC1_Format,RGB_ETC2_Format,RGB_PVRTC_2BPPV1_Format,RGB_PVRTC_4BPPV1_Format,RGB_S3TC_DXT1_Format,RGFormat,RGIntegerFormat,RawShaderMaterial,RedFormat,RedIntegerFormat,ReinhardToneMapping,RepeatWrapping,ReverseSubtractEquation,SIGNED_R11_EAC_Format,SIGNED_RED_GREEN_RGTC2_Format,SIGNED_RED_RGTC1_Format,SIGNED_RG11_EAC_Format,SRGBColorSpace,SRGBTransfer,ShaderChunk,ShaderLib,ShaderMaterial,ShortType,SrcAlphaFactor,SrcAlphaSaturateFactor,SrcColorFactor,SubtractEquation,SubtractiveBlending,TangentSpaceNormalMap,Texture,Uint16BufferAttribute,Uint32BufferAttribute,UniformsLib,UniformsUtils,UnsignedByteType,UnsignedInt101111Type,UnsignedInt248Type,UnsignedInt5999Type,UnsignedIntType,UnsignedShort4444Type,UnsignedShort5551Type,UnsignedShortType,VSMShadowMap,Vector2,Vector3,Vector4,WebGLCoordinateSystem,WebGLCubeRenderTarget,WebGLRenderTarget,WebGLRenderer,WebGLUtils,WebXRController,ZeroFactor,createCanvasElement,error,log,warn,warnOnce};