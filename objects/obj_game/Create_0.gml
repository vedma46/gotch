gpu_set_texfilter(false);
randomize();

// ---- LCD layout ----
LCD_X  = 40;  LCD_Y = 42;
LCD_W  = 160; LCD_H = 144;
PET_X  = 120;        // dog anchor (center)
PET_Y  = 152;        // dog feet baseline
BTN_Y  = 240;        // A/B/C button row
BTN_R  = 17;

// ---- pet stats ----
hunger = 4;          // 0..4 hearts
happy  = 4;          // 0..4 hearts
energy = 4;          // 0..4 hearts — drains while awake, sleep restores
weight = 5;          // kg
age    = 0;          // years
poop   = 0;          // 0..2 piles on screen
sick   = false;
asleep = false;
dead   = false;

// ---- ui / state ----
// states: "main" | "food" | "game" | "stat"
state  = "main";
sel    = -1;         // highlighted icon 0..7, -1 = none
busy   = 0;          // >0 = animation playing, input locked
anim   = "";         // "eat" | "flush" | "med" | "happy" | "sad"
feed_i = 0;          // 0 meal / 1 snack

// ball-catch game: A/B move the pup between 3 lanes, catch 3 falling balls
g_dog    = 1;        // pup lane 0..2
g_ball   = 0;        // current ball lane 0..2
g_by     = 0;        // ball fall progress (px)
b_t      = 0;        // step counter (pixel-stepped fall)
g_round  = 0;        // ball number, 3 per game
g_score  = 0;        // caught count
g_phase  = 0;        // 0 falling, 1 land flash, 2 final result
g_t      = 0;
mouth_t  = 0;        // >0 = caught ball shown in the pup's mouth

// ---- timers (frames @60fps) ----
t        = 0;   // global anim clock
decay_h  = 0;   // hunger decay
decay_p  = 0;   // happiness decay
decay_e  = 0;   // energy decay / sleep recharge
poop_t   = 0;
age_t    = 0;
neglect  = 0;   // time spent with an empty heart
sick_t   = 0;   // time spent sick
dead_t   = 0;
z_t      = 0;   // snore offset

// button press flash
btn_a = 0; btn_b = 0; btn_c = 0;

speed_x10 = false;   // debug fast-forward, toggled on the stat screen

audio_play_sound(snd_bgm, 1, true);   // chill bgm loop

needs_attention = false;
