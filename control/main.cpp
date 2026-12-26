using uint64_t = unsigned long long;
extern "C" long write(int, const void*, unsigned long);
static uint64_t voxels[112*38*52];
int main() {
    uint64_t index = 0;
    for (uint64_t y=0; y<38; ++y) {
        for (uint64_t z=0; z<52; ++z) {
            for (uint64_t x=0; x<112; ++x) {
                uint64_t c = 0;
                uint64_t u = z;
                if (z > 25) { u = 51 - z; }
                uint64_t dx = x + 0;
                if (x < 55 && x <= 22) { dx = 22 - x; }
                if (x < 55 && x > 22) { dx = x - 22; }
                if (x >= 55 && x < 88) { dx = 88 - x; }
                if (x >= 88) { dx = x - 88; }
                uint64_t dy = y + 0;
                if (y < 10) { dy = 10 - y; }
                if (y >= 10) { dy = y - 10; }
                uint64_t rad = dx * dx + dy * dy;
                uint64_t edge = 3;
                if (x < 12) { edge = 3 + (12 - x) / 3; }
                if (x > 101) { edge = 3 + (x - 101) / 4; }
                if (dx > 15) { edge = edge + 1; }
                uint64_t deck = 18;
                if (x < 30) { deck = 13 + x / 5; }
                if (x >= 68) { deck = 20; }
                if (dx <= 13 && u < 10) { deck = 23 - dx * dx / 25; }
                if (x > 1 && x < 110 && u >= edge && y >= 4 && y <= deck) { c = 0x115aca; }
                if (c > 0 && y == deck) { c = 0x237dfa; }
                if (c > 0 && y >= 13 && y <= 14) { c = 0x539aff; }
                if (c > 0 && y <= 6) { c = 0x0e1826; }
                if (c > 0 && y == 7) { c = 0xffe293; }
                if (c > 0 && y == deck && u >= 20 && u <= 23) { c = 0xffe494; }
                if (c > 0 && x < 6 && y <= 11 && u >= 14) { c = 0x0c1623; }
                if (c > 0 && x < 7 && u < 14 && y >= 12) { c = 0xfff5cb; }
                if (c > 0 && x > 107 && u <= 22 && y >= 14 && y <= 16) { c = 0xe73947; }
                if (c > 0 && x > 107 && y == 9 && u < 14) { c = 0xa8b4ba; }
                if (c > 0 && u == edge && x >= 41 && x <= 69 && y == 16) { c = 0x112a52; }
                if (c > 0 && u == edge && x >= 62 && x <= 67 && y == 16) { c = 0xf4d69a; }
                if (y > 18 && y <= 32 && x >= 32 && x <= 92) { c = 0; }
                if (y > 18 && y <= 32 && x >= 32 + (y - 18) * 3 / 2 && x + (y - 18) * 11 / 7 <= 92 && u >= 5 + (y - 18) / 3) { c = 0x142a43; }
                if (c > 0 && y > 19 && x >= 33 && x <= 92 && u >= 8 && y % 5 == 2) { c = 0x355677; }
                if (c > 0 && y > 18 && x >= 33 && x < 92 && u >= 5 && x >= 63 && x <= 65) { c = 0x0a1624; }
                if (c > 0 && y >= 31) { c = 0x1769ea; }
                if (c > 0 && y == 32 && u >= 20 && u <= 23) { c = 0xffe494; }
                if (x >= 38 && x <= 43 && y >= 20 && y <= 22 && u >= 1 && u <= 6) { c = 0xffe494; }
                if (x >= 101 && x <= 102 && y >= 21 && y <= 24 && u >= 11 && u <= 12) { c = 0x162839; }
                if (x >= 100 && x <= 105 && y >= 24 && y <= 25 && u >= 4) { c = 0x183a74; }
                if (u <= 10 && rad < 145) { c = 0; }
                if (u >= 1 && u <= 10 && rad <= 110) { c = 0x101521; }
                if (u == 1 && rad >= 80 && rad < 100) { c = 0x28333f; }
                if (u >= 1 && u <= 3 && rad < 54) { c = 0xc0cbd1; }
                if (u == 1 && rad < 39) { c = 0x273441; }
                if (u == 1 && rad < 44 && (dx == 0 || dy == 0 || dx == dy)) { c = 0xb0bacd; }
                if (u == 1 && rad <= 5) { c = 0xffd77a; }
                voxels[index++] = c;
            }
        }
    }
    unsigned long offset=0;
    while (offset < sizeof(voxels)) {
        long n=write(1,reinterpret_cast<const char*>(voxels)+offset,sizeof(voxels)-offset);
        if(n<=0) return 1;
        offset+=n;
    }
}

