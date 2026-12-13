// Борей CAGE_MILL v2 — шар-клетка, винты в 5 плоскостях, внешняя сфера на карданном подвесе.
include <params.scad>
use <brush_holder.scad>
sphere_r   = 770;   // v3: Ø1.54 м (было 2.1)                 // внешняя сфера: охватывает диски несущих винтов (600+381) + запас
cap_r      = 420;                  // радиус плоского нижнего среза (полоз)
cap_h      = sphere_r - sqrt(sphere_r*sphere_r - cap_r*cap_r);
core_z     = sphere_r - cap_h;     // сфера усечена снизу: плоский срез на z=0
bot_cap_z  = 0;                    // нижняя точка сферы (контакт с кровлей)
blade_z    = min_blade_clearance; // низ лопаток 30 мм над кровлей
mesh_n     = 18;                   // меридианы

module prop_disc(d) { color("silver", 0.35) cylinder(d = d, h = 4, center = true); }
module motor(d, h)  { color("dimgray") cylinder(d = d, h = h); }

// ---------- Внешняя сфера (стеклопластик + Dyneema), вращается свободно ----------
module outer_sphere() {
    intersection() { translate([-3000, -3000, skid_tube_d/2]) cube(6000); if (cage_woven) woven_cage(); else sphere_wires(); }
    skid();
}
module sphere_wires() {
    color("darkorange") translate([0, 0, core_z]) {
        for (a = [0 : 180 / mesh_n * 2 : 179]) rotate([0, 0, a]) rotate([90, 0, 0])
            rotate_extrude() translate([sphere_r, 0]) circle(d = 10);
        for (lat = [-60 : 30 : 60]) translate([0, 0, sphere_r * sin(lat)])
            rotate_extrude() translate([sphere_r * cos(lat), 0]) circle(d = 10);
    }
}
module skid() {
    // бампер-полоз UHMWPE по кромке нижнего среза
    color("white") translate([0, 0, skid_tube_d/2]) rotate_extrude() translate([cap_r, 0]) circle(d = skid_tube_d);
}
// ---------- Кардан: 2 кольца, ядро не вращается вместе со сферой ----------
module gimbal() {
    color("goldenrod") translate([0, 0, core_z]) {
        rotate([90, 0, 0]) rotate_extrude() translate([sphere_r - 40, 0]) circle(d = 16);
        rotate([90, 0, 90]) rotate_extrude() translate([sphere_r - 75, 0]) circle(d = 16);
    }
}
// ---------- Ядро ----------
module hub() { color("steelblue") translate([0, 0, core_z - hub_h/2]) cylinder(d = hub_d, h = hub_h); }
module plane1_lift() {     // плоскость 1: горизонтальная несущая
    for (i = [0 : lift_n - 1]) rotate([0, 0, i * 360 / lift_n]) {
        color("black") translate([0, 0, core_z]) rotate([0, 90, 0]) cylinder(d = arm_d, h = lift_arm_r);
        translate([lift_arm_r, 0, core_z]) rotate([(i % 2 == 0 ? 1 : -1) * lift_cant, -lift_dihedral, 0]) { motor(motor_d, motor_h); translate([0, 0, motor_h + 8]) prop_disc(lift_prop_d); }
    }
}
module planes2to5_side() { // плоскости 2–5: боковые, наклон side_tilt наружу (полная управляемость 6 DOF)
    for (i = [0 : side_n - 1]) rotate([0, 0, 45 + i * 360 / side_n]) {
        color("black") translate([0, 0, core_z - 110]) rotate([0, 90, 0]) cylinder(d = arm_d * .8, h = side_r);
        translate([side_r, 0, core_z - 110]) rotate([0, side_tilt, 0]) { motor(70, 35); translate([0, 0, 40]) prop_disc(side_prop_d); }
    }
}
// ---------- Чистящий ярус: у нижнего полюса, в улитке, вне потока несущих винтов ----------
module paddle_rotor() {
    color("darkslategray") cylinder(d = 50, h = paddle_h);
    for (k = [0 : paddle_n - 1]) rotate([0, 0, k * 360 / paddle_n]) color("black")
        linear_extrude(height = paddle_h, twist = paddle_twist, slices = 8)
            translate([20, -paddle_t/2]) square([cut_prop_d/2 - 20, paddle_t]);
}
cutter_r_eff = 180;   // роторы у полюса: внутри конуса тени ядра, воздух несущих идёт мимо
module cutter_tier() {
    for (i = [0 : 1]) rotate([0, 0, i * 180]) translate([cutter_r_eff, 0, blade_z]) {
        paddle_rotor(); translate([0, 0, paddle_h + 4]) motor(cut_motor_d, cut_motor_h);
    }
    color("orange", .55) difference() {    // улитка с боковым окном выброса
        translate([0, 0, blade_z - 10]) cylinder(r = cap_r - 25, h = volute_h);
        translate([0, 0, blade_z - 10 - eps]) cylinder(r = cap_r - 25 - volute_wall, h = volute_h + 2 * eps);
        translate([0, 0, blade_z]) rotate([0, 0, -eject_angle/2]) rotate_extrude(angle = eject_angle)
            translate([cap_r - 45, 0]) square([40, volute_h * .7]);
    }
    color("black") cylinder(d = arm_d, h = core_z);   // стойка к ядру
}
module tether_mast() { color("red") translate([0, 0, core_z + hub_h/2]) cylinder(d = tether_mast_d, h = sphere_r + tether_mast_h - hub_h/2); }

// v4: лопатки на самой сетке — сгребают снег при качании сферы
module cage_paddles() {
    if (comb_full_cover) cage_combs_full();
    else cage_paddles_rows();
}
// исходные ряды v4–v4.3 (сохранены)
module cage_paddles_rows() {
    translate([0, 0, core_z]) for (i = [0 : paddle_on_cage_n - 1]) for (lat = cage_paddle_lats)
        rotate([0, 0, i * 360 / paddle_on_cage_n + (lat == cage_paddle_lats[0] ? 0 : 180 / paddle_on_cage_n)])
            rotate([0, -lat, 0]) translate([sphere_r - cage_paddle_h / 2, 0, 0])
                if (comb_enabled) comb_paddle();
                else color("black") cube([cage_paddle_h, cage_paddle_t, cage_paddle_w], center = true);
}
// v4.4: расчёски по всей сфере, зубья наружу; число в ряду ~ длина параллели / шаг
module cage_combs_full() {
    translate([0, 0, core_z]) for (lat = [comb_lat_min : comb_lat_step : comb_lat_max]) {
        n = max(4, round(2 * PI * sphere_r * cos(lat) / comb_arc_spacing));
        for (i = [0 : n - 1]) rotate([0, 0, i * 360 / n + (lat / comb_lat_step) % 2 * 180 / n])
            rotate([0, -lat, 0]) translate([sphere_r + (comb_outward ? cage_paddle_h / 2 : -cage_paddle_h / 2), 0, 0])
                rotate([0, comb_outward ? 180 : 0, 0]) comb_unit();
    }
}
// v4.6: узел расчёски — готовая полосовая щётка в держателе или расчёска EPDM v4.4
module comb_unit() {
    if (comb_type == "brush")
        // держатель лежит на сетке, ворс смотрит наружу (ось X локальной системы — радиально)
        translate([cage_paddle_h / 2, 0, 0]) rotate([0, -90, 0]) rotate([0, 0, 90]) { brush_holder(); translate([0, 0, 14 - 3.2 - 5.5]) brush_strip(brush_len, brush_pile); }
    else comb_paddle();
}
// v4.4: гнездо защёлки: цилиндр шипа + кольцевая канавка под буртик
module tine_socket() {
    cylinder(d = tine_snap_d + tine_clearance, h = tine_snap_h + eps);
    translate([0, 0, tine_snap_h - 2]) cylinder(d = tine_snap_d + 2 * tine_snap_lip + tine_clearance, h = 1.2);
}
// v4.3: лопатка-«расчёска»: корешок + гибкие зубья с круглыми концами вдоль радиуса
module comb_paddle() {
    n = floor(cage_paddle_w / comb_pitch);
    color("dimgray") difference() {
        translate([cage_paddle_h / 2 - comb_base_h / 2, 0, 0]) cube([comb_base_h, cage_paddle_t + 4, cage_paddle_w], center = true);
        for (k = [0 : n - 1]) translate([cage_paddle_h / 2 - comb_base_h - eps, 0, -cage_paddle_w / 2 + comb_pitch / 2 + k * comb_pitch])
            rotate([0, 90, 0]) tine_socket();   // гнездо защёлки сменного зуба
    }
    for (k = [0 : n - 1]) translate([0, 0, -cage_paddle_w / 2 + comb_pitch / 2 + k * comb_pitch]) color("black") {
        translate([-cage_paddle_h / 2 + comb_tip_r, 0, 0]) rotate([0, 90, 0]) cylinder(d = comb_tine_d, h = cage_paddle_h - comb_tip_r);
        translate([-cage_paddle_h / 2 + comb_tip_r, 0, 0]) sphere(r = comb_tip_r);
    }
}
// привод качания: мотор-редуктор на оси внутреннего кольца кардана
module gimbal_drive() {
    color("crimson") translate([0, sphere_r - 75, core_z]) rotate([90, 0, 0]) cylinder(d = 90, h = 70, center = true);
    color("crimson") translate([0, -(sphere_r - 75), core_z]) rotate([90, 0, 0]) cylinder(d = 60, h = 40, center = true);
}
// v4.2: третья ось кардана — рысканье ядра + слип-кольцо троса 400 В
module yaw_axis() {
    color("purple") translate([0, 0, core_z + hub_h/2]) cylinder(d = yaw_bearing_d, h = yaw_bearing_h);
    color("orchid") translate([0, 0, core_z + hub_h/2 + yaw_bearing_h]) cylinder(d = slipring_d, h = slipring_h);
}
// v4.2: сетка-отбойник над каждым несущим винтом (ячейка <= 10 мм) и упоры кардана ±70°
module deflectors() {
    for (i = [0 : lift_n - 1]) rotate([0, 0, i * 360 / lift_n])
        translate([lift_arm_r, 0, core_z]) rotate([(i % 2 == 0 ? 1 : -1) * lift_cant, -lift_dihedral, 0])
            color("lightgray", 0.35) translate([0, 0, motor_h + 60]) cylinder(d = lift_prop_d + 20, h = deflector_t);
}
module gimbal_stops() {
    for (a = [gimbal_stop_deg, -gimbal_stop_deg]) color("black")
        translate([0, 0, core_z]) rotate([a, 0, 0]) translate([0, sphere_r - 75, 0]) cube([30, 30, 30], center = true);
}
// v4.5: плетёная клетка такро — 6 обручей-больших кругов, нормали = оси вершин икосаэдра
phi = (1 + sqrt(5)) / 2;
hoop_axes = [[0, 1, phi], [0, -1, phi], [1, phi, 0], [-1, phi, 0], [phi, 0, 1], [-phi, 0, 1]];
module align_z(v) {   // повернуть ось Z вдоль вектора v
    n = v / norm(v);
    b = acos(n[2]); c = atan2(n[1], n[0]);
    rotate([0, 0, c]) rotate([0, b, 0]) children();
}
module woven_cage() {
    translate([0, 0, core_z]) for (a = hoop_axes) align_z(a)
        color("seagreen") rotate_extrude($fn = 96) translate([sphere_r - hoop_t, -hoop_w / 2]) square([hoop_t, hoop_w]);
}
module assembly() {
    yaw_axis(); deflectors(); gimbal_stops();
    outer_sphere(); gimbal(); gimbal_drive(); cage_paddles(); hub(); plane1_lift(); planes2to5_side(); tether_mast();
    if (cutter_enabled) cutter_tier();
}
assembly();
echo(str("D сферы, мм: ", 2 * sphere_r, "; зазор лопатки до кровли, мм: ", blade_z));
echo(str("Окружная скорость лопатки, м/с: ", PI * cut_prop_d / 1000 * cut_rpm / 60));
echo(str("v4: лопаток на сетке ", paddle_on_cage_n * len(cage_paddle_lats), ", кромка при рывке ±", swing_amp_deg, "° @", swing_hz, " Гц: v_max ≈ ", 2*PI*swing_hz*swing_amp_deg*PI/180*sphere_r/1000, " м/с"));
echo(str("Вертикальная доля тяги при наклоне: ", cos(lift_cant)*cos(lift_dihedral), "; боковая доля: ", sin(lift_cant)));
