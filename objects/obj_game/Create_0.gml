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

// guess-left/right game
g_dir   = 0;         // dog's hidden choice 0=left 1=right
g_guess = -1;
g_phase = 0;         // 0 pick, 1 reveal, 2 result
g_t     = 0;
g_win   = false;

// ---- timers (frames @60fps) ----
t        = 0;   // global anim clock
decay_h  = 0;   // hunger decay
decay_p  = 0;   // happiness decay
poop_t   = 0;
age_t    = 0;
neglect  = 0;   // time spent with an empty heart
sick_t   = 0;   // time spent sick
dead_t   = 0;
z_t      = 0;   // snore offset

// button press flash
btn_a = 0; btn_b = 0; btn_c = 0;

// side winding crank (acts like button A)
CRANK_X = 246; CRANK_Y = 118; CRANK_R = 10;
crank_t = 0;         // spin timer
crank_rot = 0;       // current rib angle

audio_play_sound(snd_bgm, 1, true);   // chill bgm loop

needs_attention = false;
