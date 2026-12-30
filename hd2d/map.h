#pragma once
#include "src/types.h"
// The live map in the second window (map_window.c), made of the pictures and the letters of the game: the world as
// the island of stage_draw.h, everything else in whole pixels over it. It only reads what the game does.
enum { kMap_None, kMap_World, kMap_Dungeon };
enum { kMapIcons = 9, kMapFloors = 8 };
typedef struct MapState {
  int mode, dark, x, y;                     // x, y: Link, in pixels of the picture, -1 = unknown
  int palace, floor, floors, basements;     // floor counts from the lowest one
  int has_map, has_compass, has_bigkey, keys;
  int boss_floor, boss_x, boss_y, icons;
  int icon[kMapIcons][3];                   // x, y, kind (see CompanionMap_Icon)
  int armor;                                // the colours of Link
} MapState;
typedef struct MapPlaces {  // what can be clicked: left, top, right, bottom
  int mode, floors, floor, link_floor, floor_at[kMapFloors][4];
} MapPlaces;
void Map_Look(void);  // at the game, before each picture
// ARGB, 0 where the island is to be seen. picked: the floor to show or -1.
void Map_DrawPanel(uint32 *out, int w, int h, int picked, int tick, MapPlaces *places);
struct Hd2dStage;
const struct Hd2dStage *Map_World(bool near, int tick);  // for Hd2dBeside_Draw, or NULL if Link is in a dungeon
