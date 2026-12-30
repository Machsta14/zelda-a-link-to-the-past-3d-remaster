#pragma once
#include <stdbool.h>
#include <SDL.h>
// The second window with the live map (key N, or "Map window" in the settings). g_hd2d_prefs.map_window says whether it is open.
bool Hd2dMapWindow_Event(const SDL_Event *event);  // true if it was meant for this window and is done
void Hd2dMapWindow_Frame(SDL_Window *game);        // opens, closes or draws it. The OpenGL context of the game stays the current one
