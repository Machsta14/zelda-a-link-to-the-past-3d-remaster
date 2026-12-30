#include <string.h>
#include "hd2d/map.h"
#include "hd2d/stage.h"
#include "src/assets.h"
#include "src/load_gfx.h"
#include "src/messaging.h"
#include "src/variables.h"

static MapState g_state;
static const uint16 kKey = 0x2871;  // as beside the count at the top of the game

// The world is 4096 pixels wide, a sixteenth of that in the middle of the picture.
static int ToPicture(int v) { return 128 + (v >> 4); }

void Map_Look(void) {
  static int last_x, last_y;  // where Link was last seen outside, in the world
  MapState s = { .x = -1, .y = -1, .boss_floor = -1 };
  int m = main_module_index;
  s.armor = link_armor;
  bool playing = m >= 6 && m <= 0x18 && m != 0x14 && m != 0x17;
  if (!playing) {
    last_x = last_y = 0;
  } else if (player_is_indoors && cur_palace_index_x2 < 28) {
    int dung = cur_palace_index_x2 >> 1, room_x, room_y;
    s.mode = kMap_Dungeon, s.palace = dung;
    s.floors = CompanionMap_Floors(dung, &s.basements);
    s.floor = s.basements + (int8)dung_cur_floor;
    if (CompanionMap_FindRoom(dung, s.floor, dungeon_room_index, &room_x, &room_y))
      s.x = room_x * 16 + ((link_x_coord & 0x1ff) >> 5), s.y = room_y * 16 + ((link_y_coord & 0x1ff) >> 5);
    s.has_map = (link_dungeon_map & kUpperBitmasks[dung]) != 0;
    s.has_compass = (link_compass & kUpperBitmasks[dung]) != 0;
    s.has_bigkey = (link_bigkey & kUpperBitmasks[dung]) != 0;
    s.keys = link_num_keys == 0xff ? 0 : link_num_keys;
    if (s.has_compass) s.boss_floor = CompanionMap_Boss(dung, &s.boss_x, &s.boss_y);
  } else {
    s.mode = kMap_World, s.dark = (savegame_is_darkworld & 0x40) != 0;
    if (!player_is_indoors && m == 9 && overworld_screen_index < 0x80)
      last_x = link_x_coord, last_y = link_y_coord;
    else if (player_is_indoors && (link_x_coord_spexit | link_y_coord_spexit))
      last_x = link_x_coord_spexit, last_y = link_y_coord_spexit;  // the door
    if (last_x | last_y) s.x = ToPicture(last_x), s.y = ToPicture(last_y);
    for (int i = 0; i < kMapIcons; i++) {
      int x, y, kind = CompanionMap_Icon(i, s.dark, &x, &y);
      if (kind) s.icon[s.icons][0] = ToPicture(x), s.icon[s.icons][1] = ToPicture(y), s.icon[s.icons++][2] = kind;
    }
  }
  g_state = s;
}

static uint32 Argb(uint16 c) {
  uint32 r = c & 31, g = c >> 5 & 31, b = c >> 10 & 31;
  return 0xff000000 | (r << 3 | r >> 2) << 16 | (g << 3 | g >> 2) << 8 | (b << 3 | b >> 2);
}

// ------------------------------------------------- the pictures of the game --
// Video memory and colours as the game sets them up for its maps, only here and not where it plays.
typedef struct Art { uint16 vram[0x8000], cgram[256]; } Art;

// Tiles with three bits for each pixel. high: they use the upper half of their colours.
static void Tiles3(uint16 *to, const uint8 *from, int n, bool high) {
  for (; n; n--, from += 24, to += 16)
    for (int i = 0; i < 8; i++) {
      uint8 a = from[i * 2], b = from[i * 2 + 1], c = from[16 + i];
      to[i] = a | b << 8, to[i + 8] = c | (high ? a | b | c : 0) << 8;
    }
}

static void LoadArt(Art *a, int palace, int dark, int armor) {
  uint8 raw[0x1000];
  memset(a, 0, sizeof(*a));
  // Link's face at 0, what marks places on the map of the world at 0x60, and the pictures of the dungeon map
  static const uint16 kFace[2] = { 0xe1c0, 0xa9c0 };  // kLinkDmaSources1 for the world and for a dungeon
  for (int i = 0; i < 2; i++) memcpy(a->vram + 0x4000 + i * 0x100, kLinkGraphics + kFace[palace >= 0] - 0x8000 + i * 0x200, 0x40);
  Tiles3(a->vram + 0x4600, kSprGfx(5).ptr + 0x300, 32, true);
  if (palace >= 0) {
    const uint8 *set = GetSpriteTileset(0x80 | palace);
    for (int i = 0; i < 4; i++) {
      Decomp_spr(raw, set[i]);
      Tiles3(a->vram + 0x5000 + i * 0x400, raw, 64, set[i] == 0x52 || set[i] == 0x53 || (set[i] >= 0x5a && set[i] <= 0x5f && set[i] != 0x5d));
    }
  }
  static const uint8 kSheets[3] = { 0x6a, 0x6b, 0x69 };
  for (int i = 0; i < 3; i++) Decomp_spr(raw, kSheets[i]), memcpy(a->vram + 0x7000 + i * 0x400, raw, 0x800);
  memcpy(a->cgram, kHudPalData + (palace >= 0 ? 32 : 0), 64);
  memcpy(a->cgram + 32, kPalette_PalaceMapBg, 6 * 32);
  for (int i = 0; i < 4; i++) memcpy(a->cgram + 128 + 16 + i * 16 + 1, kPalette_MainSpr + (dark ? 60 : 0) + i * 15, 30);
  if (palace >= 0) for (int i = 0; i < 3; i++) memcpy(a->cgram + 128 + 64 + i * 16 + 1, kPalette_PalaceMapSpr + i * 7, 14);
  memcpy(a->cgram + 128 + 7 * 16 + 1, kPalette_ArmorAndGloves + (armor < 5 ? armor : 0) * 15, 30);
}

typedef struct Canvas { uint32 *px; int w, h; } Canvas;

static inline void Dot(Canvas *c, int x, int y, uint32 color) {
  if (x >= 0 && y >= 0 && x < c->w && y < c->h) c->px[y * c->w + x] = color;
}

// t as in the maps of the background; bits: 2 or 4 for each pixel
static void Tile(Canvas *c, const Art *a, int base, int bits, uint16 t, int color, int x, int y) {
  const uint16 *p = a->vram + ((base + (t & 0x3ff) * bits * 4) & 0x7fff);
  for (int i = 0; i < 64; i++) {
    int row = t & 0x8000 ? 7 - (i >> 3) : i >> 3, k = t & 0x4000 ? i & 7 : 7 - (i & 7);
    int v = (p[row] >> k & 1) | (p[row] >> (k + 8) & 1) << 1;
    if (bits == 4) v |= (p[row + 8] >> k & 1) << 2 | (p[row + 8] >> (k + 8) & 1) << 3;
    if (v) Dot(c, x + (i & 7), y + (i >> 3), Argb(a->cgram[color + v]));
  }
}

static void Layer(Canvas *c, const Art *a, int map, int base, int bits, int ox, int oy) {
  for (int i = 0; i < 28 * 32 + 32; i++) {
    uint16 t = a->vram[map + i];
    Tile(c, a, base, bits, t, (t >> 10 & 7) * (bits == 4 ? 16 : 4), ox + (i & 31) * 8, oy + (i >> 5) * 8 - 1);
  }
}

// As SetOamPlain
static void Figure(Canvas *c, const Art *a, int x, int y, int ch, int flags, bool big) {
  for (int i = 0; i < (big ? 4 : 1); i++) {
    int u = i & 1, v = i >> 1, from_x = big && flags & 0x40 ? 1 - u : u, from_y = big && flags & 0x80 ? 1 - v : v;
    Tile(c, a, flags & 1 ? 0x5000 : 0x4000, 4, (ch + from_y * 16 + from_x) | (flags & 0xc0) << 8, 128 + (flags >> 1 & 7) * 16, x + u * 8, y + v * 8);
  }
}

// ------------------------------------------------------------- the letters --
static int Letter(char c) {  // the order of the game: kTextAlphabet_US
  return c >= 'A' && c <= 'Z' ? c - 'A' : c >= 'a' && c <= 'z' ? c - 'a' + 26 : c >= '0' && c <= '9' ? c - '0' + 52 : c == '-' ? 64 : c == '.' ? 65 : c == ',' ? 66 : c == '\'' ? 81 : 89;
}

static int TextWidth(const char *s) {
  const uint8 *widths = FindIndexInMemblk(kDialogueFont(0), 1).ptr;
  int w = 0;
  for (; *s; s++) w += widths[Letter(*s)];
  return w;
}

// The letters of the dialogues, 16 pixels high, in their colours and with a dark rim.
static void Text(Canvas *c, const char *s, int x, int y) {
  const uint8 *font = FindIndexInMemblk(kDialogueFont(0), 0).ptr, *widths = FindIndexInMemblk(kDialogueFont(0), 1).ptr;
  for (int pass = 0; pass < 2; pass++) {
    int at = x;
    for (const char *q = s; *q; q++) {
      int k = Letter(*q), w = widths[k];
      for (int i = 0; i < 16; i++) {
        const uint8 *row = font + ((k & 0x70) * 2 + (k & 15) + (i >> 3) * 16) * 16 + (i & 7) * 2;
        for (int j = 0; j < w && j < 8; j++) {
          int v = (row[0] >> (7 - j) & 1) | (row[1] >> (7 - j) & 1) << 1;
          if (!v) continue;
          if (pass) Dot(c, at + j, y + i, Argb(kHudPalData[24 + v]));
          else for (int d = 0; d < 9; d++) Dot(c, at + j + d % 3 - 1, y + i + d / 3 - 1, 0xff000000);
        }
      }
      at += w;
    }
  }
}

// ----------------------------------------------------- what lies over the island --
static void Place(int *to, int x0, int y0, int x1, int y1) { to[0] = x0, to[1] = y0, to[2] = x1, to[3] = y1; }

static void DrawFloors(Canvas *c, const Art *a, const MapState *s, int floor, int tick, MapPlaces *places) {
  static Art art;  // with the frames and the rooms
  art = *a;
  int ox = (c->w - 256) >> 1, oy = (c->h - 224) >> 1, upper = floor > 0 || s->floors < 2 ? floor : 1, dung = s->palace;
  // The game shows two floors, the one of Link above, or below if there is none lower.
  CompanionMap_Frame(dung, art.vram);
  CompanionMap_FloorFrame(dung, upper, false, art.vram);
  if (upper > 0) CompanionMap_FloorFrame(dung, upper - 1, true, art.vram);
  for (int i = 0; i < c->w * c->h; i++) c->px[i] = Argb(art.cgram[0]);
  Layer(c, &art, 0x1000, 0x2000, 4, ox, oy);
  Layer(c, &art, 0, 0x2000, 4, ox, oy);
  for (int f = 0; f < s->floors && f < kMapFloors; f++) {
    int y = CompanionMap_FloorY(dung, f) + oy, number = f - s->basements;
    Place(places->floor_at[f], ox + 0x18, y - 4, ox + 0x50, y + 12);
    if ((f == upper || f == upper - 1) && tick & 0x10)
      for (int i = 0; i < 8; i++) Figure(c, a, ox + 40 + (i & 3) * 8, y - 4 + (i >> 2) * 8, (i & 3) % 3 ? 0x38 : 0x37, 0x3d | ((i & 3) == 3 ? 0x40 : 0) | (i > 3 ? 0x80 : 0), false);
    Figure(c, a, ox + 0x30, y + 1, number < 0 ? 0x1c : 0x1e + number, 0x3d, false);
    Figure(c, a, ox + 0x38, y + 1, number < 0 ? 0x1e + ~number : 0x1d, 0x3d, false);
    if (f == s->floor) Figure(c, a, ox + 0x19, y - 4, 0, 0x3e, true);
    if (f == s->boss_floor && (tick & 15) < 10) Figure(c, a, ox + 0x4c, y, 0x31, 0x33, false);
  }
  for (int i = 0; i < 2; i++) {
    int f = upper - i, top = oy + (i ? 0x7f : 0x1f);
    if (f < 0) break;
    if (s->x >= 0)
      for (int k = 0; k < 4; k++) {
        static const uint8 kTurn[4] = { 0xf1, 0xb1, 0x71, 0x31 };
        int fr = (tick >> 2 & 1) + (f == s->floor ? 2 : 0), color = fr < 2 ? 0xc : fr == 2 ? 8 : 0xa;
        Figure(c, a, ox + 0x90 + (s->x & 0xf0) + (k & 1 ? 8 : -9), top + (s->y & 0xf0) + (k & 2 ? 9 : -8), 0, kTurn[k] | color, true);
      }
    if (f == s->boss_floor && (tick & 15) < 10) Figure(c, a, ox + 0x90 + s->boss_x - 4, top + s->boss_y - 4, 0x31, 0x33, false);
    static const uint8 kBlink[4] = { 0x39, 0x3b, 0x3d, 0x3b };
    if (f == s->floor && s->x >= 0) Figure(c, a, ox + 0x90 + s->x - 3, top + s->y - 3, 0x34, kBlink[tick >> 2 & 3], false);
  }
  Layer(c, &art, 0x6000, 0x7000, 2, ox, oy);  // the wall and the sign
  // Its wall goes on to all sides.
  for (int y = 0; y < c->h; y++)
    for (int x = 0; x < c->w; x++) {
      int sx = x < ox ? ox : x > ox + 255 ? ox + 255 : x, sy = y < oy ? oy : y > oy + 223 ? oy + 223 : y;
      if (sx != x || sy != y) c->px[y * c->w + x] = c->px[sy * c->w + sx];
    }
}

void Map_DrawPanel(uint32 *out, int w, int h, int picked, int tick, MapPlaces *places) {
  static const char *const kNames[14] = { "Sewers", "Hyrule Castle", "Eastern Palace", "Desert Palace", "Castle Tower", "Swamp Palace", "Palace of Darkness", "Misery Mire",
    "Skull Woods", "Ice Palace", "Tower of Hera", "Thieves' Town", "Turtle Rock", "Ganon's Tower" };
  static Art art, hud;
  static int art_for = -1;
  const MapState s = g_state;
  Canvas c = { out, w, h };
  memset(places, 0, sizeof(*places));
  places->mode = s.mode;
  int palace = s.mode == kMap_Dungeon ? s.palace : 0, want = palace << 8 | s.dark << 4 | s.armor;
  if (art_for != want) LoadArt(&art, palace, s.dark, s.armor), LoadArt(&hud, -1, s.dark, s.armor), art_for = want;

  const char *title = "";
  if (s.mode == kMap_World) {
    memset(out, 0, w * h * sizeof(*out));
    title = s.dark ? "Dark World" : "Light World";
  } else if (s.mode == kMap_Dungeon) {
    places->floors = s.floors < kMapFloors ? s.floors : kMapFloors, places->link_floor = s.floor;
    places->floor = picked >= 0 && picked < s.floors ? picked : s.floor;
    DrawFloors(&c, &art, &s, places->floor, tick, places);
    title = kNames[palace];
  } else {
    const char *wait = "The map appears once you are playing.";
    for (int i = 0; i < w * h; i++) out[i] = Argb(art.cgram[0]);
    Text(&c, wait, (w - TextWidth(wait)) / 2, h / 2 - 8);
  }
  int top = s.mode == kMap_Dungeon ? (h - 224) / 4 : 4, right = w - 6;
  if (top > 6) top = 6;
  Text(&c, title, 8, top);
  if (s.mode == kMap_Dungeon) {  // what was found here, with the pictures of the menu
    static const uint16 kItems[3][4] = { { 0x28d6, 0x68d6, 0x28e6, 0x28e7 }, { 0x24bf, 0x64bf, 0x2ccf, 0x6ccf }, { 0x28de, 0x28df, 0x28ee, 0x28ef } };
    const int has[3] = { s.has_bigkey, s.has_compass, s.has_map };
    for (int i = 0; i < 3; i++) {
      if (!has[i]) continue;
      right -= 18;
      for (int k = 0; k < 4; k++) Tile(&c, &hud, 0x7000, 2, kItems[i][k], (kItems[i][k] >> 10 & 7) * 4, right + (k & 1) * 8, top + (k >> 1) * 8);
    }
    char keys[8] = { (char)('0' + s.keys / 10 % 10), (char)('0' + s.keys % 10), 0 };
    const char *shown = keys + (s.keys < 10);
    right -= TextWidth(shown) + 6, Text(&c, shown, right, top);
    right -= 10;
    Tile(&c, &hud, 0x7000, 2, kKey, (kKey >> 10 & 7) * 4, right, top + 4);
  }
}

// --------------------------------------------------------------- the island --
static Hd2dStage g_stage;
static Art g_marks;

static void Mark(int x, int y, int ch, int flags, bool big) {
  Hd2dMarker *m = &g_stage.markers[g_stage.num_markers++];
  Canvas c = { m->px, 16, 16 };
  memset(m->px, 0, sizeof(m->px));
  Figure(&c, &g_marks, 0, 0, ch, flags, big);
  for (int i = 0; i < 256; i++) m->px[i] = (m->px[i] & 0xff00ff00) | (m->px[i] >> 16 & 255) | (m->px[i] & 255) << 16;
  m->x = x, m->y = y, m->size = big ? 16 : 8;
}

const Hd2dStage *Map_World(bool near, int tick) {
  static uint16 vram[0x4000], cgram[128];
  static int made_for = -1;
  const MapState s = g_state;
  if (s.mode != kMap_World) return NULL;
  int want = s.dark << 4 | s.armor;
  if (made_for != want) {
    // The map as the game puts it together: 64 by 64 tiles, the dark world replaces the middle.
    for (int i = 0; i < 0x4000; i++) vram[i] = kOverworldMapGfx[i] << 8;
    for (int i = 0; i < 4096; i++) {
      int tx = i & 63, ty = i >> 6, tile = kLightOverworldTilemap[(ty >> 5) * 2048 + (tx >> 5) * 1024 + (ty & 31) * 32 + (tx & 31)];
      if (s.dark && tx >= 16 && tx < 48 && ty >= 16 && ty < 48) tile = kDarkOverworldTilemap[(ty - 16) * 32 + tx - 16];
      vram[ty * 128 + tx] |= tile;
    }
    memcpy(cgram, kOverworldMapPaletteData + (s.dark ? 128 : 0), sizeof(cgram));
    LoadArt(&g_marks, -1, s.dark, s.armor);
    made_for = want;
  }
  Hd2dStage *st = &g_stage;
  st->kind = kHd2dStage_Map, st->brightness = 1, st->map_vram = vram, st->cgram = cgram, st->num_markers = 0;
  near = near && s.x >= 0;
  st->map_near = near ? 0.62f : 0, st->map_x = near ? s.x : 256, st->map_y = near ? s.y : 256;
  if (s.x >= 0) Mark(s.x, s.y, 0, 0x3e, true);  // always there, it takes turns with nothing in the game
  for (int i = 0; i < s.icons; i++) {
    static const uint8 kCross[4] = { 0x68, 0x69, 0x78, 0x69 }, kPortal[4] = { 0x34, 0x74, 0xf4, 0xb4 };
    int x = s.icon[i][0], y = s.icon[i][1], kind = s.icon[i][2], ch = kind >> 8 & 255;
    if (kind == 2) Mark(x, y, 0x6a, kPortal[tick >> 1 & 3], true);
    else if (kind == 1) Mark(x, y, kCross[tick >> 3 & 3], 0x32, false);
    else if (ch == 100 && !(tick & 0x10)) Mark(x, y, kind >> 16 & 255, 0x32, false);
    else Mark(x, y, ch, kind & 255, true);
  }
  return st;
}
