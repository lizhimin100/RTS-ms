shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

// G01A / static, unrotated river in world metres. Godot +Z south.
// Base: Field_Base.png (sRGB); ORM: Field_ORM.png (linear, G roughness).
uniform sampler2D field_base : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D field_orm : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 northwest = vec2(-20.0, -16.0);
uniform vec2 extent = vec2(32.0, 32.0);
uniform bool use_world_xz = true;
uniform vec3 tint : source_color = vec3(1.0);
uniform float roughness_shift : hint_range(-0.3, 0.3) = 0.0;
// Optional greyscale, neutral 0.5 in linear space. Keep off at strategy zoom.
uniform sampler2D detail : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float detail_m : hint_range(0.3, 8.0) = 2.7;
uniform float detail_amount : hint_range(0.0, 0.15) = 0.0;
varying vec2 world_xz;
void vertex() {
    world_xz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}
void fragment() {
    vec2 uv_field = use_world_xz ? (world_xz - northwest) / max(extent, vec2(0.001)) : UV;
    vec3 base = texture(field_base, uv_field).rgb * tint;
    if (detail_amount > 0.0) {
        vec2 metric = use_world_xz ? world_xz : uv_field * extent;
        base *= 1.0 + (texture(detail, metric / detail_m).r - 0.5) * 2.0 * detail_amount;
    }
    ALBEDO = base;
    METALLIC = 0.0;
    ROUGHNESS = clamp(texture(field_orm, uv_field).g + roughness_shift, 0.04, 1.0);
}
