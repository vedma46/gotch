// ================= shell =================
draw_set_color(make_color_rgb(226, 222, 214));
draw_roundrect_ext(8, 6, 232, 276, 60, 60, false);
draw_set_color(make_color_rgb(150, 145, 138));
draw_roundrect_ext(8, 6, 232, 276, 60, 60, true);

// keychain ring
draw_set_color(make_color_rgb(170, 166, 158));
draw_circle(120, 3, 7, true);
draw_circle(120, 3, 4, true);

// shell top highlight
draw_set_alpha(0.5);
draw_set_color(make_color_rgb(255, 252, 244));
draw_roundrect_ext(16, 10, 224, 40, 24, 24, false);
draw_set_alpha(1);

// brand — slanted pixel logo, centered on the shell (text width 90 + skew 4)
draw_px_text_slanted("GOTCHIDOG", 73, 15, 2, make_color_rgb(120, 116, 132), 4);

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
    if (sel == i) {                                    // translucent selection square
        draw_set_alpha(0.35);
        draw_set_color(make_color_rgb(52, 50, 60));
        draw_rectangle(cx - 15, cy - 15, cx + 15, cy + 15, false);
        draw_set_alpha(1);
    }
    draw_sprite_ext(spr_icons, i, cx - 12, cy - 12, 2, 2, 0, c_white, 1);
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

// growth stages: pup -> juvenile at 5y -> adult at 10y (bigger + red collar)
var gs = age >= 10 ? 5 : (age >= 5 ? 4.5 : 4);

// ================= per-state screen =================
switch (state) {

case "main":
case "food":
    // poop piles on the floor
    if (!dead) {
        if (anim == "flush") {
            var fy = 128 + (45 - busy) * 0.25;         // sinks into the floor, stays inside the LCD
            draw_set_alpha(max(0, 1 - (45 - busy) / 45));
            draw_sprite_ext(spr_poop, 0, 44, fy, 2, 2, 0, c_white, 1);
            draw_set_alpha(1);
        } else {
            // piles sit at the floor beside the pup, clear of the icon rows
            if (poop >= 1) draw_sprite_ext(spr_poop, 0, 44, 128, 2, 2, 0, c_white, 1);
            if (poop >= 2) draw_sprite_ext(spr_poop, 0, 168, 128, 2, 2, 0, c_white, 1);
        }
    }

    // the pup itself (hidden while the food picker is up)
    if (state != "food") {
        var _dy = PET_Y - 16 * gs + bounce;
        draw_sprite_ext(spr_dog, fr, pet_dx - 8 * gs, _dy, gs, gs, 0, c_white, 1);
        if (age >= 5 && !dead && !asleep) {            // red collar from juvenile on
            draw_set_color(make_color_rgb(215, 60, 70));
            draw_rectangle(pet_dx - 6 * gs, _dy + 10 * gs,
                           pet_dx + 6 * gs, _dy + 11 * gs, false);
        }

        // sick sweat drop
        if (sick && !dead) {
            draw_set_color(make_color_rgb(90, 140, 220));
            draw_circle(pet_dx + 6.5 * gs, _dy + 2 * gs + (t div 10) mod 4, 2, false);
        }

        // snores
        if (asleep) {
            var zo = (t div 20) mod 3;
            draw_px_text("Z", pet_dx + 30, PET_Y - 80 - zo * 6, 2, make_color_rgb(90, 90, 120));
            draw_px_text("Z", pet_dx + 42, PET_Y - 92 - zo * 6, 1, make_color_rgb(120, 120, 150));
        }

        // low energy — drowsy cue so you know it's bedtime
        if (!dead && !asleep && energy <= 1 && (t div 30) mod 2 == 0)
            draw_px_text("Z", pet_dx + 6 * gs, _dy - 8, 1, make_color_rgb(90, 90, 120));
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
    // score pips on top
    for (var i = 0; i < 3; i++) {
        draw_set_alpha(i < g_score ? 1 : 0.25);
        draw_sprite_ext(spr_ball, 0, 96 + i * 22, 50, 2, 2, 0, c_white, 1);
    }
    draw_set_alpha(1);

    var lanes = [80, 120, 160];                        // kept away from the LCD edges
    var _dy2 = PET_Y - 16 * gs + bounce;
    if (mouth_t > 0) fr = 2;
    draw_sprite_ext(spr_dog, fr, lanes[g_dog] - 8 * gs, _dy2, gs, gs, 0, c_white, 1);

    // caught ball held in the mouth for a moment
    if (mouth_t > 0)
        draw_sprite_ext(spr_ball, 0, lanes[g_dog] + 2 * gs - 8,
                        _dy2 + 8.5 * gs - 8, 2, 2, 0, c_white, 1);

    if (g_phase == 0) {                                // falling balls
        for (var i = 0; i < 3; i++)
            if (b_st[i] == 1)
                draw_sprite_ext(spr_ball, 0, lanes[i] - 8, 54 + b_y[i],
                                2, 2, 0, c_white, 1);
    } else if (g_phase == 2) {                         // final result
        draw_px_text(g_score >= 2 ? "WIN" : "TRY", PET_X - 18, 92, 2,
                     make_color_rgb(52, 50, 60));
    }
    break;

case "stat":
    draw_sprite_ext(spr_food, 0, 50, 66, 2, 2, 0, c_white, 1);
    draw_hearts(80, 70, hunger, 2);
    draw_sprite_ext(spr_icons, 2, 50, 90, 2, 2, 0, c_white, 1);
    draw_hearts(80, 94, happy, 2);
    draw_sprite_ext(spr_icons, 1, 50, 114, 2, 2, 0, c_white, 1);
    draw_hearts(80, 118, energy, 2);
    draw_px_text("AGE " + string(age), 50, 142, 2, make_color_rgb(52, 50, 60));
    draw_px_text("WT " + string(weight) + "KG", 50, 156, 2, make_color_rgb(52, 50, 60));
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

// ================= x10 badge (shell, bottom right) =================
if (speed_x10) {
    draw_set_color(make_color_rgb(52, 50, 60));
    draw_roundrect_ext(158, 203, 198, 219, 5, 5, false);
    draw_px_text("X10", 164, 206, 2, make_color_rgb(250, 210, 80));
} else {
    draw_set_alpha(0.45);
    draw_px_text("X10", 164, 206, 2, make_color_rgb(120, 116, 132));
    draw_set_alpha(1);
}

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
