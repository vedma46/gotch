#macro FCHARS "0123456789!?ABCEGHIKOPRSTWZDXY"

// draw pixel text (spr_font is white -> tinted by _col). returns width drawn.
function draw_px_text(_str, _x, _y, _s, _col) {
    var ox = _x;
    for (var i = 1; i <= string_length(_str); i++) {
        var ch = string_char_at(_str, i);
        var idx = string_pos(ch, FCHARS) - 1;
        if (idx < 0) { ox += 3 * _s; continue; } // unknown char = space
        draw_sprite_ext(spr_font, idx, ox, _y, _s, _s, 0, _col, 1);
        ox += 5 * _s;
    }
    return ox - _x;
}

// slanted (italic-ish) pixel text: each glyph is drawn as 7 horizontal
// strips, top rows shifted right by _sk — classic pixel shear
function draw_px_text_slanted(_str, _x, _y, _s, _col, _sk) {
    var ox = _x;
    for (var i = 1; i <= string_length(_str); i++) {
        var ch = string_char_at(_str, i);
        var idx = string_pos(ch, FCHARS) - 1;
        if (idx < 0) { ox += 3 * _s; continue; }
        for (var r = 0; r < 7; r++) {
            var sh = round(_sk * (6 - r) / 6);
            draw_sprite_part_ext(spr_font, idx, 0, r, 4, 1,
                ox + sh, _y + r * _s, _s, _s, _col, 1);
        }
        ox += 5 * _s;
    }
    return ox - _x;
}

// draw a row of 4 hearts, _n filled
function draw_hearts(_x, _y, _n, _s) {
    for (var i = 0; i < 4; i++) {
        draw_sprite_ext(spr_heart, i < _n ? 0 : 1, _x + i * 8 * _s, _y, _s, _s, 0, c_white, 1);
    }
}

// icon center position on the LCD (0..3 top row, 4..7 bottom)
// centered in LCD 40..200 x, margins 32 / spacing 32; rows y=60/168
function icon_cx(i) { return 72 + (i mod 4) * 32; }
function icon_cy(i) { return i < 4 ? 60 : 168; }

// full game reset -> back to a newborn pup
function pet_reset() {
    hunger = 4; happy = 4; energy = 4; weight = 5; age = 0;
    poop = 0; sick = false; asleep = false; dead = false;
    sel = -1; state = "main"; busy = 0; anim = "";
    decay_h = 0; decay_p = 0; decay_e = 0; poop_t = 0; age_t = 0;
    neglect = 0; sick_t = 0; dead_t = 0;
    speed_x10 = false;
    audio_play_sound(snd_born, 1, false);
}
