#pragma once
#include <stdbool.h>
#ifdef __cplusplus
extern "C" {
#endif
// The program comes without any game data. At the first start the player shows it his own ROM, and the data is made from that.
// False: he closed the window.
bool Hd2dFirstStart(void);
bool Hd2dFirstStart_Needed(void);
void Hd2dText(unsigned *pixels, int width, int x, int y, const char *text, unsigned ink);
#ifdef __cplusplus
}
#endif
