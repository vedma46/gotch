t++;
btn_a = max(0, btn_a - 1);
btn_b = max(0, btn_b - 1);
btn_c = max(0, btn_c - 1);
crank_t = max(0, crank_t - 1);
if (crank_t > 0) crank_rot += 0.4;

// ---------------- input ----------------
var _a = keyboard_check_pressed(ord("Z")) || keyboard_check_pressed(vk_left)
      || keyboard_check_pressed(vk_right) || keyboard_check_pressed(vk_down);
var _b = keyboard_check_pressed(ord("X")) || keyboard_check_pressed(vk_enter)
      || keyboard_check_pressed(vk_space);
var _c = keyboard_check_pressed(ord("C")) || keyboard_check_pressed(vk_escape)
      || keyboard_check_pressed(vk_backspace);

// clickable shell buttons (A=60, B=120, C=180 on the BTN_Y row)
if (mouse_check_button_pressed(mb_left)) {
    if (point_in_circle(mouse_x, mouse_y,  60, BTN_Y, BTN_R + 4)) { _a = true; btn_a = 10; }
    if (point_in_circle(mouse_x, mouse_y, 120, BTN_Y, BTN_R + 4)) { _b = true; btn_b = 10; }
    if (point_in_circle(mouse_x, mouse_y, 180, BTN_Y, BTN_R + 4)) { _c = true; btn_c = 10; }
    if (point_in_circle(mouse_x, mouse_y, CRANK_X, CRANK_Y, CRANK_R + 4)) {
        _a = true; crank_t = 12;
        audio_play_sound(snd_ratchet, 1, false);
    }
}

// ---------------- dead -> rebirth ----------------
if (dead) {
    dead_t++;
    if (dead_t > 60 && (_a || _b || _c)) pet_reset();
    exit;
}

// ---------------- needs / attention ----------------
needs_attention = (hunger <= 0) || (happy <= 0) || sick || (poop > 0);
if (needs_attention && !asleep && t mod 300 == 0)
    audio_play_sound(snd_call, 1, false);

// ---------------- time decay ----------------
age_t++;
if (age_t >= 60 * 90) { age++; age_t = 0; }          // +1 year every 90 s

if (!asleep) {
    decay_h++;
    if (decay_h >= 60 * 35) { hunger = max(0, hunger - 1); decay_h = 0; }
    decay_p++;
    if (decay_p >= 60 * 50) { happy = max(0, happy - 1); decay_p = 0; }
    poop_t++;
    if (poop_t >= 60 * 60) { poop = min(2, poop + 1); poop_t = 0; }
}

if (hunger <= 0 || happy <= 0 || poop >= 2) neglect++; else neglect = 0;
if (neglect >= 60 * 45 && !sick) {
    sick = true;
    audio_play_sound(snd_sick, 1, false);
}
if (sick) {
    sick_t++;
    if (sick_t >= 60 * 120) {                        // 2 min untreated -> death
        dead = true; dead_t = 0; sick = false;
        audio_play_sound(snd_death, 1, false);
    }
} else sick_t = 0;

// ---------------- busy animation lock ----------------
if (busy > 0) {
    busy--;
    if (busy <= 0) anim = "";
    exit;
}

// ---------------- state machine ----------------
switch (state) {

case "main":
    if (_a) {
        sel = (sel + 1) mod 8;
        audio_play_sound(snd_move, 1, false);
    }
    if (_c && sel >= 0) { sel = -1; audio_play_sound(snd_cancel, 1, false); }

    if (_b && sel >= 0) {
        if (asleep) {
            if (sel == 1) {                          // wake up
                asleep = false;
                audio_play_sound(snd_confirm, 1, false);
            } else audio_play_sound(snd_cancel, 1, false);
        } else switch (sel) {
        case 0:                                      // food
            state = "food"; feed_i = 0;
            audio_play_sound(snd_confirm, 1, false);
            break;
        case 1:                                      // lights off -> sleep
            asleep = true;
            audio_play_sound(snd_sleep, 1, false);
            break;
        case 2:                                      // game
            if (sick) { anim = "sad"; busy = 40; audio_play_sound(snd_sad, 1, false); }
            else {
                state = "game"; g_phase = 0; g_guess = -1;
                g_dir = irandom(1); g_t = 0;
                audio_play_sound(snd_confirm, 1, false);
            }
            break;
        case 3:                                      // medicine
            if (sick) {
                sick = false; neglect = 0; sick_t = 0;
                anim = "med"; busy = 60;
                audio_play_sound(snd_happy, 1, false);
            } else { anim = "sad"; busy = 40; audio_play_sound(snd_sad, 1, false); }
            break;
        case 4:                                      // flush poop
            if (poop > 0) {
                poop = 0; anim = "flush"; busy = 45;
                audio_play_sound(snd_flush, 1, false);
            } else audio_play_sound(snd_cancel, 1, false);
            break;
        case 5:                                      // stats
            state = "stat";
            audio_play_sound(snd_confirm, 1, false);
            break;
        case 6:                                      // praise
            happy = min(4, happy + 1);
            anim = "happy"; busy = 50;
            audio_play_sound(snd_happy, 1, false);
            break;
        case 7:                                      // attention call
            anim = "happy"; busy = 40;
            audio_play_sound(snd_call, 1, false);
            break;
        }
    }
    break;

case "food":
    if (_a) { feed_i = 1 - feed_i; audio_play_sound(snd_move, 1, false); }
    if (_c) { state = "main"; audio_play_sound(snd_cancel, 1, false); }
    if (_b) {
        if (feed_i == 0) {                           // meal
            if (hunger < 4) {
                hunger++; weight += 1;
                anim = "eat"; busy = 70; state = "main";
                audio_play_sound(snd_eat, 1, false);
            } else { anim = "sad"; busy = 40; state = "main";
                     audio_play_sound(snd_sad, 1, false); }
        } else {                                     // snack
            if (happy < 4) {
                happy++; weight += 2;
                anim = "eat"; busy = 70; state = "main";
                audio_play_sound(snd_eat, 1, false);
            } else { anim = "sad"; busy = 40; state = "main";
                     audio_play_sound(snd_sad, 1, false); }
        }
    }
    break;

case "game":
    g_t++;
    if (_c) { state = "main"; audio_play_sound(snd_cancel, 1, false); }
    switch (g_phase) {
    case 0:                                          // waiting for a guess
        if (keyboard_check_pressed(vk_right)) { g_guess = 1; g_phase = 1; g_t = 0;
                  g_win = (g_dir == 1); audio_play_sound(snd_move, 1, false); }
        else if (_a) { g_guess = 0; g_phase = 1; g_t = 0; g_win = (g_dir == 0);
                  audio_play_sound(snd_move, 1, false); }
        else if (_b) { g_guess = 1; g_phase = 1; g_t = 0; g_win = (g_dir == 1);
                  audio_play_sound(snd_move, 1, false); }
        break;
    case 1:                                          // reveal
        if (g_t >= 30) {
            g_phase = 2; g_t = 0;
            if (g_win) { happy = min(4, happy + 1);
                         audio_play_sound(snd_happy, 1, false); }
            else audio_play_sound(snd_sad, 1, false);
        }
        break;
    case 2:                                          // show result, next round
        if (g_t >= 60) {
            g_phase = 0; g_t = 0; g_guess = -1; g_dir = irandom(1);
        }
        break;
    }
    break;

case "stat":
    if (_b || _c || _a) { state = "main"; audio_play_sound(snd_cancel, 1, false); }
    break;
}
