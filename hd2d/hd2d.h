// Entry points of the HD-2D view used by the rest of the program.
#ifndef HD2D_HD2D_H_
#define HD2D_HD2D_H_
#include <stdbool.h>
#ifdef __cplusplus
extern "C" {
#endif
// Draws the current game state into framebuffer `target`. `flat_tex` holds the
// original 2D picture; it is used for scenes without a 3D view and for the
// short cross-fade between both. Returns false if the caller has to draw the
// 2D picture itself. Needs a current OpenGL 3.3 context.
bool Hd2d_Draw(unsigned flat_tex, int flat_w, int flat_h, unsigned target, int width, int height);
// The original picture with the filters of the settings, into x, y, w, h of the window (y from below). False if none is on.
bool Hd2d_DrawFlat(unsigned flat_tex, int flat_h, unsigned target, int width, int height, int x, int y, int w, int h);
void Hd2d_Toggle(void);
struct Hd2dScene;
void Hd2d_DumpGround(const struct Hd2dScene *s, const char *path);
// Picture effects: colour grading, bloom, depth of field, fog, ... Off at the start.
void Hd2d_ToggleFilters(void);
// Fog, fireflies, falling leaves and the like. On at the start.
void Hd2d_ToggleEffects(void);
// Shows for a moment what was switched. Draws into a 32 bit picture, `red_shift` is 16 for BGRA, 0 for RGBA.
void Hd2d_DrawNotice(unsigned *pixels, int width, int height, int red_shift);
// Frame rate at the lower left. Hd2d_CountPicture has to be called for each picture that is shown.
void Hd2d_ToggleFps(void);
void Hd2d_CountPicture(void);
void Hd2d_DrawFps(unsigned *pixels, int width, int x, int y, int red_shift);
void Hd2d_SetEnabled(bool on, bool immediately);
// 0: 3D, 1: picture effects, 2: what is in the air, 3: frame rate
bool Hd2d_IsOn(int what);
void Hd2d_Switch(int what);
bool Hd2d_FpsOn(void);
void Hd2d_NoNotice(void);
void Hd2d_ShowText(const char *text);   // up to 40 letters
const char *Hd2d_TextShown(void);       // or NULL
void Hd2d_ShowHint(void);   // how to come to the settings
float Hd2d_Hour(void);      // of the day outside, 12 if it is always day
#ifdef __cplusplus
}
#endif
#endif
