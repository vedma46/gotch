// ================= shell =================
draw_set_color(make_color_rgb(226, 222, 214));
draw_roundrect_ext(8, 6, 232, 276, 60, 60, false);
draw_set_color(make_color_rgb(150, 145, 138));
draw_roundrect_ext(8, 6, 232, 276, 60, 60, true);

// keychain ring
draw_set_color(make_color_rgb(170, 166, 158));
draw_circle(120, 8, 9, true);
draw_circle(120, 8, 5, true);

// shell top highlight
draw_set_alpha(0.5);
draw_set_color(make_color_rgb(255, 252, 244));
draw_roundrect_ext(16, 10, 224, 40, 24, 24, false);
draw_set_alpha(1);

// brand
draw_px_text("GOTCHI", 90, 20, 2, make_color_rgb(120, 116, 132));

// ================= bezel + LCD =================
draw_set_color(make_color_rgb(52, 50, 60));
draw_roundrect_ext(28, 32, 212, 196, 10, 10, false);
draw_set_color(make_color_rgb(206, 214, 150));          // pale olive LCD
draw_rectangle(LCD_X, LCD_Y, LCD_X + LCD_W - 1, LCD_Y + LCD_H - 1, false);

// faint pixel grid
draw_set_alpha(0.06);
draw_set_color(make_color_rgb(60, 70, 40));
for (var gx = LCD_X + 4; gx < LCD_X + LCD_W; gx += 4)
    draw_line(gx, LCD_Y, gx, LCD_Y + LCD_H - 1);
for (var gy = LCD_Y + 4; gy < LCD_Y + LCD_H; gy += 4)
    draw_line(LCD_X, gy, LCD_X + LCD_W - 1, gy);
draw_set_alpha(1);

// ================= icons =================
for (var i = 0; i < 8; i++) {
    if (state != "main") break;                        // sub-screens take the LCD
    var cx = icon_cx(i), cy = icon_cy(i);
    // attention icon blinks when pet needs care
    if (i == 7 && needs_attention && (t div 18) mod 2 == 0) continue;
    if (sel == i) {
        draw_set_color(make_color_rgb(52, 50, 60));
        draw_roundrect_ext(cx - 15, cy - 15, cx + 15, cy + 15, 5, 5, false);
    }
    draw_sprite_ext(spr_icons, i, cx - 12, cy - 12, 2, 2, 0, c_white, 1);
    if (sel == i) {                                    // corner ticks
        draw_set_color(make_color_rgb(206, 214, 150));
        draw_rectangle(cx - 15, cy - 15, cx + 15, cy + 15, true);
    }
}

// ================= choose dog frame =================
var fr = 0;
var pet_dx = PET_X;
if (dead) fr = 9;
else if (anim == "eat")   fr = 5 + ((busy div 8) mod 2);
else if (anim == "happy") fr = 2 + ((t div 15) mod 2);
else if (anim == "sad")   fr = 4;
else if (anim == "med")   fr = busy > 30 ? 8 : 2;
else if (asleep)          fr = 7;
else if (sick)            fr = 8;
else if (hunger <= 0 || happy <= 0) fr = 4;
else fr = (t div 30) mod 2;

var bounce = 0;
if (!dead && !asleep && (fr <= 3))
    bounce = -((t div 30) mod 2) * 2;

// ================= per-state screen =================
switch (state) {

case "main":
case "food":
    // poop piles on the floor
    if (!dead) {
        if (anim == "flush") {
            var fy = 152 + (45 - busy) * 3;            // sliding out
            draw_set_alpha(max(0, 1 - (45 - busy) / 45));
            draw_sprite_ext(spr_poop, 0, 48, fy, 2, 2, 0, c_white, 1);
            draw_set_alpha(1);
        } else {
            if (poop >= 1) draw_sprite_ext(spr_poop, 0, 48, 150, 2, 2, 0, c_white, 1);
            if (poop >= 2) draw_sprite_ext(spr_poop, 0, 166, 150, 2, 2, 0, c_white, 1);
        }
    }

    // the pup itself (hidden while the food picker is up)
    if (state != "food") {
        draw_sprite_ext(spr_dog, fr, pet_dx - 32, PET_Y - 64 + bounce, 4, 4, 0, c_white, 1);

        // sick sweat drop
        if (sick && !dead) {
            draw_set_color(make_color_rgb(90, 140, 220));
            draw_circle(pet_dx + 26, PET_Y - 56 + (t div 10) mod 4, 2, false);
        }

        // snores
        if (asleep) {
            var zo = (t div 20) mod 3;
            draw_px_text("Z", pet_dx + 30, PET_Y - 80 - zo * 6, 2, make_color_rgb(90, 90, 120));
            draw_px_text("Z", pet_dx + 42, PET_Y - 92 - zo * 6, 1, make_color_rgb(120, 120, 150));
        }
    }

    // food picker overlay
    if (state == "food") {
        draw_set_alpha(0.85);
        draw_set_color(make_color_rgb(206, 214, 150));
        draw_rectangle(56, 84, 184, 128, false);
        draw_set_alpha(1);
        draw_set_color(make_color_rgb(52, 50, 60));
        draw_rectangle(56, 84, 184, 128, true);
        var fx = feed_i == 0 ? 90 : 150;
        draw_set_color(make_color_rgb(52, 50, 60));
        draw_roundrect_ext(fx - 21, 85, fx + 21, 127, 6, 6, false);
        draw_sprite_ext(spr_food, 0, 72, 90, 3, 3, 0, c_white, 1);
        draw_sprite_ext(spr_food, 1, 132, 90, 3, 3, 0, c_white, 1);
    }
    break;

case "game":
    if (g_phase == 2) fr = g_win ? 2 : 4;
    draw_sprite_ext(spr_dog, fr, pet_dx - 32, PET_Y - 64 + bounce, 4, 4, 0, c_white, 1);
    switch (g_phase) {
    case 0:                                            // pick a side
        draw_px_text("?", PET_X - 2, 92, 2, make_color_rgb(52, 50, 60));
        draw_sprite_ext(spr_arrow, 0, 56, 108, 2, 2, 0, c_white, 1);
        draw_sprite_ext(spr_arrow, 1, 164, 108, 2, 2, 0, c_white, 1);
        break;
    case 1:                                            // reveal
    case 2:
        draw_sprite_ext(spr_arrow, g_dir, PET_X - 10, 88, 2, 2, 0, c_white, 1);
        if (g_phase == 2) {
            var rx = g_win ? PET_X + 26 : PET_X - 34;
            draw_px_text(g_win ? "!" : "?", rx, 108, 2,
                         make_color_rgb(52, 50, 60));
        }
        break;
    }
    break;

case "stat":
    draw_sprite_ext(spr_food, 0, 50, 94, 2, 2, 0, c_white, 1);
    draw_hearts(80, 96, hunger, 2);
    draw_sprite_ext(spr_icons, 2, 52, 120, 2, 2, 0, c_white, 1);
    draw_hearts(80, 122, happy, 2);
    draw_px_text("AGE " + string(age), 50, 150, 2, make_color_rgb(52, 50, 60));
    draw_px_text("WT " + string(weight) + "KG", 50, 168, 2, make_color_rgb(52, 50, 60));
    break;
}

// ================= death overlay =================
if (dead) {
    draw_set_alpha(0.85);
    draw_set_color(make_color_rgb(30, 30, 40));
    draw_rectangle(LCD_X, LCD_Y, LCD_X + LCD_W - 1, LCD_Y + LCD_H - 1, false);
    draw_set_alpha(1);
    draw_sprite_ext(spr_dog, 9, PET_X - 32, 90 + ((t div 40) mod 2) * 4, 4, 4, 0, c_white, 1);
    draw_px_text("RIP", PET_X - 14, 162, 2, make_color_rgb(220, 220, 230));
    if ((t div 40) mod 2 == 0)
        draw_px_text("PRESS B", 85, 176, 1, make_color_rgb(160, 160, 175));
}

// ================= lights out =================
if (asleep && !dead) {
    draw_set_alpha(0.6);
    draw_set_color(make_color_rgb(20, 24, 34));
    draw_rectangle(LCD_X, LCD_Y, LCD_X + LCD_W - 1, LCD_Y + LCD_H - 1, false);
    draw_set_alpha(1);
    draw_px_text("Z", PET_X + 30, 90 - ((t div 25) mod 3) * 5, 2,
                 make_color_rgb(140, 140, 170));
}

// ================= LCD glare =================
draw_set_alpha(0.08);
draw_set_color(c_white);
draw_roundrect_ext(LCD_X + 2, LCD_Y + 2, LCD_X + 70, LCD_Y + 30, 8, 8, false);
draw_set_alpha(1);

// ================= physical buttons =================
var bx = [60, 120, 180];
var bc = [make_color_rgb(58, 55, 70), make_color_rgb(58, 55, 70), make_color_rgb(58, 55, 70)];
var bp = [btn_a, btn_b, btn_c];
var bl = ["A", "B", "C"];
for (var i = 0; i < 3; i++) {
    var yy = BTN_Y + (bp[i] > 0 ? 2 : 0);
    draw_set_color(make_color_rgb(90, 86, 100));
    draw_circle(bx[i], BTN_Y + 3, BTN_R + 2, false);   // shadow
    draw_set_color(bc[i]);
    draw_circle(bx[i], yy, BTN_R, false);
    draw_set_color(make_color_rgb(30, 28, 38));
    draw_circle(bx[i], yy, BTN_R, true);
    draw_px_text(bl[i], bx[i] - 4, yy - 7, 2, make_color_rgb(235, 232, 240));
}

// speaker holes, right of buttons
draw_set_color(make_color_rgb(170, 166, 158));
for (var sx = 0; sx < 3; sx++)
    for (var sy = 0; sy < 2; sy++)
        draw_circle(206 + sx * 6, 234 + sy * 6, 2, false);

// ================= winding crank (right edge) =================
// stem into the shell
draw_set_color(make_color_rgb(140, 136, 128));
draw_rectangle(226, CRANK_Y - 4, CRANK_X + 2, CRANK_Y + 4, false);
// crown body
draw_set_color(make_color_rgb(188, 182, 168));
draw_circle(CRANK_X, CRANK_Y, CRANK_R, false);
draw_set_color(make_color_rgb(112, 108, 98));
draw_circle(CRANK_X, CRANK_Y, CRANK_R, true);
// ribs (spin while cranked)
draw_set_color(make_color_rgb(130, 125, 115));
for (var ri = 0; ri < 8; ri++) {
    var ra = crank_rot + ri * (pi / 4);
    draw_line_width(CRANK_X + cos(ra) * 3, CRANK_Y - sin(ra) * 3,
                    CRANK_X + cos(ra) * (CRANK_R - 1.5),
                    CRANK_Y - sin(ra) * (CRANK_R - 1.5), 2);
}
draw_set_color(make_color_rgb(96, 92, 84));
draw_circle(CRANK_X, CRANK_Y, 2.5, false);
