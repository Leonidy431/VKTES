// Держатель полосовой щётки (Mebax 85x5x5, алюминиевое основание 5×5) — печать ASA на Neptune 4 Pro.
// Обозначение по чертежу: БРЖ.01.002. Все размеры — параметры ниже; клей и болты не нужны:
// основание щётки задвигается в Т-паз с торца, держатель стягивается двумя стяжками PA66 с обручем/сеткой.
include <params.scad>
bh_L        = 150;   // длина (под отрезок щётки 140 + 2 × 5 упоры)
bh_W        = 26;    // ширина
bh_H        = 14;    // высота
bh_slot     = 5 + 2 * 0.25;   // паз под основание 5×5 с зазором 0.25 на сторону
bh_neck     = 3.2;   // горловина паза сверху (ворс проходит, основание не выпадает)
bh_stop     = 5;     // торцевые упоры
bh_tie_w    = 8;     // окно стяжки (ширина стяжки до 7.6)
bh_tie_h    = 2.6;
bh_tie_x    = 35;    // от центра
bh_groove_w = 20 + 0.6;  // паз снизу под полосу обруча 20 мм
bh_groove_h = 4 + 0.4;
bh_chamfer  = 1.5;

module brush_holder() {
    difference() {
        hull() for (x = [-1, 1], y = [-1, 1])
            translate([x * (bh_L / 2 - bh_chamfer), y * (bh_W / 2 - bh_chamfer), 0]) cylinder(r = bh_chamfer, h = bh_H, $fn = 16);
        // Т-паз под основание щётки (сквозной между упорами)
        translate([-(bh_L / 2 - bh_stop), -bh_slot / 2, bh_H - bh_neck - bh_slot]) cube([bh_L - 2 * bh_stop, bh_slot, bh_slot]);
        translate([-(bh_L / 2 - bh_stop), -bh_neck / 2, bh_H - bh_neck - eps]) cube([bh_L - 2 * bh_stop, bh_neck, bh_neck + 2 * eps]);
        // ввод основания с одного торца (второй торец — упор)
        translate([-bh_L / 2 - eps, -bh_slot / 2, bh_H - bh_neck - bh_slot]) cube([bh_stop + 2 * eps, bh_slot, bh_slot + bh_neck + eps]);
        // паз снизу под полосу обруча
        translate([-bh_L / 2 - eps, -bh_groove_w / 2, -eps]) cube([bh_L + 2 * eps, bh_groove_w, bh_groove_h + eps]);
        // два окна под стяжки поперёк
        for (x = [-bh_tie_x, bh_tie_x]) translate([x - bh_tie_w / 2, -bh_W / 2 - eps, bh_groove_h + 1.5]) cube([bh_tie_w, bh_W + 2 * eps, bh_tie_h]);
    }
}
// Отрезок щётки: основание 5×5 + блок ворса (условно)
module brush_strip(len = 140, pile = 85) {
    color("silver") translate([-len / 2, -2.5, 0]) cube([len, 5, 5]);
    color("black", 0.8) translate([-len / 2, -1.5, 5]) cube([len, 3, pile]);
}
brush_holder();
