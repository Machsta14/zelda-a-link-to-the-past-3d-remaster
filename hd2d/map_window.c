#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "third_party/gl_core/gl_core_3_1.h"
#include "hd2d/map_window.h"
#include "hd2d/map.h"
#include "hd2d/settings.h"
#include "hd2d/stage.h"
#include "src/config.h"

// The dungeon map of the game needs 256 by 224 pixels, the title a line above it.
enum { kMapWidth = 256, kMapHeight = 236 };
enum { kMapDelay = 33 };  // milliseconds from one picture to the next

static SDL_Window *g_window;
static SDL_GLContext g_context;
static bool g_shown, g_near;
static int g_picked = -1, g_link_floor = -1;
static float g_dot = 1;  // how large a pixel of the game is
static MapPlaces g_places;

static bool Create(SDL_Window *game) {
  if (g_config.output_method == kOutputMethod_OpenGL_ES) {
    fprintf(stderr, "The map window needs OpenGL, not OpenGL ES\n");
    return false;
  }
  // On another screen if there is one, as large as fits there
  const int here = SDL_GetWindowDisplayIndex(game), screens = SDL_GetNumVideoDisplays();
  int screen = here < 0 ? 0 : here;
  for (int i = 0; i < screens; i++) if (i != here) { screen = i; break; }
  SDL_Rect room = { 0, 0, 3 * kMapWidth, 3 * kMapHeight };
  SDL_GetDisplayUsableBounds(screen, &room);
  int scale = 2;
  if (screen != here) while ((scale + 1) * kMapWidth <= room.w * 9 / 10 && (scale + 1) * kMapHeight <= room.h * 9 / 10) scale++;
  const int w = scale * kMapWidth, h = scale * kMapHeight;
  int x = room.x + (room.w - w) / 2, y = room.y + (room.h - h) / 2;
  if (screen == here) x = room.x + room.w - w, y = room.y + 40;  // in the corner, the game is in the middle

  if (g_config.output_method != kOutputMethod_OpenGL) {
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
  }
  g_window = SDL_CreateWindow("Map", x, y, w, h, SDL_WINDOW_OPENGL | SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI | SDL_WINDOW_HIDDEN);
  if (g_window) g_context = SDL_GL_CreateContext(g_window);
  if (g_context && g_config.output_method != kOutputMethod_OpenGL && (ogl_LoadFunctions() == ogl_LOAD_FAILED || !ogl_IsVersionGEQ(3, 3)))
    SDL_GL_DeleteContext(g_context), g_context = NULL;
  if (!g_context) {
    fprintf(stderr, "No map window: %s\n", SDL_GetError());
    if (g_window) SDL_DestroyWindow(g_window), g_window = NULL;
    return false;
  }
  SDL_SetWindowMinimumSize(g_window, kMapWidth, kMapHeight);
  SDL_GL_SetSwapInterval(0);  // the game must not wait for a second screen
  return true;
}

// Whole pixels, unless the window is too small for that.
static float DotFor(int w, int h) {
  const float most = fminf((float)w / kMapWidth, (float)h / kMapHeight), whole = floorf(most);
  return whole >= 1 && whole / most > 0.8f ? whole : fmaxf(most, 0.5f);
}

static void Draw(float dt) {
  static uint32 *panel;
  static int panel_size;
  int w, h;
  SDL_GL_GetDrawableSize(g_window, &w, &h);
  if (w < 1 || h < 1 || SDL_GetWindowFlags(g_window) & SDL_WINDOW_MINIMIZED) return;
  g_dot = DotFor(w, h);
  const int pw = (int)ceilf(w / g_dot), ph = (int)ceilf(h / g_dot);
  if (pw * ph > panel_size) {
    free(panel);
    panel_size = pw * ph, panel = malloc(panel_size * sizeof(*panel));
    if (!panel) { panel_size = 0; return; }
  }
  const uint32 now = SDL_GetTicks();
  const int tick = (int)((uint64)now * 60 / 1000);  // the clock of the pictures that change, as in the game
  Map_Look();
  Map_DrawPanel(panel, pw, ph, g_picked, tick, &g_places);
  if (g_places.link_floor != g_link_floor) {  // what was picked lasts until Link changes the floor
    g_link_floor = g_places.link_floor;
    if (g_picked >= 0) g_picked = -1, Map_DrawPanel(panel, pw, ph, g_picked, tick, &g_places);
  }
  Hd2dBeside_Draw(Map_World(g_near, tick), w, h, now % 3600000 / 1000.0f, dt, panel, pw, ph, g_dot);
  SDL_GL_SwapWindow(g_window);
}

void Hd2dMapWindow_Frame(SDL_Window *game) {
  static uint32 last;
  const bool wanted = g_hd2d_prefs.map_window != 0;
  if (!wanted && !g_shown) return;
  const uint32 now = SDL_GetTicks();
  if (wanted && g_shown && now - last < kMapDelay) return;
  SDL_Window *const window = SDL_GL_GetCurrentWindow();
  const SDL_GLContext context = SDL_GL_GetCurrentContext();
  if (wanted != g_shown) {
    if (wanted && !g_window && !Create(game)) {
      g_hd2d_prefs.map_window = 0;
    } else {
      g_shown = wanted;
      if (g_shown) SDL_ShowWindow(g_window), SDL_RaiseWindow(game);
      else SDL_HideWindow(g_window);
    }
  }
  if (g_shown && SDL_GL_MakeCurrent(g_window, g_context) == 0) Draw(fminf((now - last) / 1000.0f, 0.1f));
  last = now;
  if (context) SDL_GL_MakeCurrent(window, context);
}

static void Click(int x, int y) {
  int w, h, pixels_w, pixels_h;
  SDL_GetWindowSize(g_window, &w, &h), SDL_GL_GetDrawableSize(g_window, &pixels_w, &pixels_h);
  if (w < 1 || h < 1) return;
  x = (int)((float)x * pixels_w / w / g_dot), y = (int)((float)y * pixels_h / h / g_dot);
  if (g_places.mode == kMap_World) g_near = !g_near;
  for (int f = 0; f < g_places.floors; f++) {
    const int *at = g_places.floor_at[f];
    if (x >= at[0] && y >= at[1] && x < at[2] && y < at[3]) g_picked = f;
  }
}

bool Hd2dMapWindow_Event(const SDL_Event *event) {
  if (!g_window) return false;
  const uint32 id = SDL_GetWindowID(g_window);
  switch (event->type) {
  case SDL_WINDOWEVENT:
    if (event->window.windowID != id) return false;
    if (event->window.event == SDL_WINDOWEVENT_CLOSE) g_hd2d_prefs.map_window = 0, Hd2dSettings_Save();
    return true;
  case SDL_MOUSEBUTTONDOWN:
    if (event->button.windowID != id) return false;
    if (event->button.button == SDL_BUTTON_LEFT) Click(event->button.x, event->button.y);
    return true;
  case SDL_MOUSEWHEEL:
    return event->wheel.windowID == id;
  default:
    return false;  // the keys play the game whichever window is in front
  }
}
