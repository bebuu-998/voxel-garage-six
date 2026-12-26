using uint64_t = unsigned long long;
extern "C" long write(int, const void*, unsigned long);
static uint64_t voxels[112*38*52];
int main() {
    uint64_t index = 0;
    for (uint64_t y=0; y<38; ++y) {
        for (uint64_t z=0; z<52; ++z) {
            for (uint64_t x=0; x<112; ++x) {
                uint64_t c = 0;
                // Half-width, axle and wheel-well coordinates.
                uint64_t u = z;
                if (z > 25) { u = 51 - z; }
                uint64_t rear = (x > 55);
                uint64_t axle = 22 + 66 * rear;
                uint64_t hub = 10 + rear;
                uint64_t dx = 0;
                uint64_t dy = 0;
                if (x < axle) { dx = axle - x; } else { dx = x - axle; }
                if (y < hub) { dy = hub - y; } else { dy = y - hub; }
                uint64_t radius2 = dx*dx + dy*dy;
                uint64_t arch = dx*dx;
                if (y > hub) { arch = radius2; }
                uint64_t clearance = 137 + rear*24;
                uint64_t rimBand = (arch >= clearance && arch < clearance + 32);
                uint64_t stripe = (u >= 21 && u <= 24);
                uint64_t gold = 0xffe68d;
                uint64_t butter = 0xfff2a4;

                // The corners are swept back in plan. The waist pinches in at the doors.
                uint64_t nose = 1;
                uint64_t tail = 110;
                if (u < 13) { nose = 2; tail = 109; }
                if (u < 9) { nose = 3; }
                if (u < 7) { nose = 4; tail = 108; }
                if (u < 6) { nose = 5; tail = 107; }
                if (u < 5) { nose = 6; tail = 106; }
                if (u < 4) { nose = 8; tail = 104; }
                if (u < 3) { nose = 12; tail = 102; }
                if (u < 2) { nose = 75; tail = 98; }
                if (u == 0) { nose = 112; tail = 0; }
                uint64_t edge = 2;
                if (x < 12 || (x > 32 && x < 70)) { edge = 3; }
                if (x < 8 || (x > 37 && x < 64)) { edge = 4; }
                if (x < 6 || (x > 47 && x < 56)) { edge = 5; }
                if (x >= 75 && x <= 98) { edge = 1; }
                if (x > 102) { edge = 3; }
                if (x > 104) { edge = 4; }
                if (x > 106) { edge = 5; }
                if (x > 107) { edge = 6; }
                uint64_t inset = 0;
                if (u > edge) { inset = u - edge; }

                // Blend the gently rising center section into raised wheel fairings.
                uint64_t deck = 13;
                if (x >= 4) { deck = 14; }
                if (x >= 8) { deck = 15; }
                if (x >= 15) { deck = 16; }
                if (x >= 24) { deck = 17; }
                if (x >= 31) { deck = 18; }
                if (x >= 36) { deck = 19; }
                if (x >= 60) { deck = 20; }
                if (x >= 70) { deck = 21; }
                if (x >= 80 && x < 89) { deck = 22; }
                if (x >= 100 && x < 108) { deck = 20; }
                uint64_t crown = 19;
                if (x < 11) { crown = 14 + x/2; }
                if (x >= 11 && x <= 37) { crown = 20; }
                if (x >= 12 && x <= 33) { crown = 21; }
                if (x >= 14 && x <= 30) { crown = 22; }
                if (x >= 18 && x <= 26) { crown = 23; }
                if (x >= 60) { crown = 20; }
                if (x >= 64) { crown = 21; }
                if (x >= 69) { crown = 22; }
                if (x >= 73 && x <= 103) { crown = 23; }
                if (x >= 77 && x <= 99) { crown = 24; }
                if (x >= 82 && x <= 94) { crown = 25; }
                uint64_t skin = crown;
                if (inset == 0) { skin = crown - 2; }
                if (inset == 1) { skin = crown - 1; }
                if (inset > 5 && inset < 14 && crown > deck) {
                    skin = deck + ((crown-deck)*(14-inset)+4)/9;
                }
                if (inset >= 14) { skin = deck; }
                if (x >= 9 && x <= 32 && u == 17) { skin = skin + 1; }
                uint64_t wall = edge;
                if (y >= 6 && y <= 12) { wall = edge + 1; }
                if (y >= 7 && y <= 10 && arch > clearance + 65) { wall = edge + 2; }
                if (rimBand) { wall = edge; }
                if (x >= 34 && x <= 76 && y <= 5) { wall = 3; }
                if (x < 10 || x > 100) { wall = 1; }
                uint64_t well = (arch < clearance && u <= 11+rear);

                // Undertray and painted body shell.
                if (x >= 5 && x <= 107 && y >= 2 && y <= 4 && u >= 8 && !well) {
                    c = 0x101726;
                }
                if (x >= nose && x <= tail && u >= wall && y >= 3 && y <= skin && !well) {
                    c = 0x0842a4;
                    if (y <= 4) { c = 0x092970; }
                    if (y >= 10) { c = 0x0955ce; }
                    if (y >= 13) { c = 0x106ceb; }
                    if (y >= 15) { c = 0x147dfa; }
                    if (y+3 == crown && inset <= 2) { c = 0x4ab7ff; }
                    if (y+2 == crown && inset <= 2) { c = 0x218cfb; }
                    if (y == skin) {
                        c = 0x1985ff;
                        if (inset <= 1) { c = 0x329cff; }
                        if (inset == 2 || inset == 3) { c = 0x57b7ff; }
                        if (inset >= 7 && inset <= 12) { c = 0x1065df; }
                        if (u == 17 && x <= 32 && x >= 9) { c = 0x5cbcff; }
                        if (u == 18 && x <= 32 && x >= 9) { c = 0x1162da; }
                    }
                    if (stripe && (y+1 >= skin || (x <= 3 && y >= 11) || x >= 108)) {
                        c = gold;
                        if (y == skin) { c = butter; }
                    }
                    if (rimBand && inset <= 2) {
                        c = 0x1674ea;
                        if (y > hub+2) { c = 0x2f9aff; }
                        if (arch < clearance+12) { c = 0x0a3476; }
                    }
                    if (arch >= clearance && arch < clearance+4 && inset <= 3) { c = 0x07182e; }
                    if (y == 3) { c = 0x141f35; }

                    // Door shut lines, shoulder, lower scallop and inset door latch.
                    if (inset <= 3 && x >= 35 && x <= 75) {
                        if (y == 12 && x >= 41 && x <= 64) { c = 0x1975e3; }
                        if (y == 6) { c = 0x072c73; }
                        if (y >= 7 && y <= 19 && (x == 39+(19-y)/5 || x == 60+(y-7)/2)) {
                            c = 0x0a367f;
                        }
                        if (y == 7 && x >= 41 && x <= 60) { c = 0x0a367f; }
                        if (y == 16 && x >= 59 && x <= 63) { c = 0x081c4a; }
                        if (y == 17 && x >= 60 && x <= 62) { c = 0x96d9fc; }
                        if (y >= 9 && y <= 15 && x >= 35+(15-y)/4 && x <= 38) {
                            c = 0x08162e;
                            if ((y%2)==0) { c = 0x254678; }
                        }
                        if (y >= 7 && y <= 17 && x >= 62+(y-7)/2 && x <= 72+(y-7)/4) {
                            c = 0x061025;
                            if (y == 17 || x == 62+(y-7)/2) { c = 0x0b3980; }
                            if (x == 71+(y-7)/4) { c = 0x173666; }
                            if (x == 69+(y-7)/4) { c = 0x24518b; }
                        }
                        if (y == 4 || (y == 5 && x > 39 && x < 64)) { c = gold; }
                        if (x >= 63 && x <= 72 && (y+58 == x || y+59 == x || y+60 == x)) { c = gold; }
                        if (x >= 63 && x <= 72 && y+58 == x) { c = butter; }
                    }
                    // Louvred bonnet outlets.
                    if (x >= 16 && x <= 28 && u >= 12+(x-16)/6 && u <= 16 && y+1 >= skin) {
                        c = 0x082254;
                        if (x == 17 || x == 20 || x == 23 || x == 26) { c = 0x164798; }
                        if (x == 19 || x == 22 || x == 25) { c = 0x071633; }
                    }

                    // Recessed front cooling mesh, brake ducts and stepped bumper.
                    if (x <= nose+3 && y <= 13) {
                        if (y >= 5 && y <= 11 && u >= 13+(11-y)/2) {
                            c = 0x050d1b;
                            if (y == 11 || u == 13+(11-y)/2) { c = 0x132543; }
                            if ((z+y)%3 == 0 && y < 11) { c = 0x152339; }
                            if (x == nose && y > 5 && y < 11 && u > 13+(11-y)/2) { c = 0; }
                        }
                        if (y >= 5 && y <= 10 && u >= 5 && u <= 11) {
                            c = 0x070f1d;
                            if (y == 7 || y == 9) { c = 0x273952; }
                            if (x == nose && (y == 6 || y == 8 || y == 10)) { c = 0; }
                        }
                        if (y == 4 && u <= 13) { c = gold; }
                        if (y == 12 && u >= 14 && !stripe) { c = 0x2798ff; }
                    }
                    // Swept headlamp pods with daytime blades and amber corner lamps.
                    if (u >= 4 && u <= 14 && x <= nose+5 && y >= 11 && y+4 >= skin) {
                        c = 0x061633;
                        if (u >= 5 && u <= 13 && x <= nose+4) {
                            if (y == 12 || (y == skin && x == nose+1)) { c = 0xf0ffff; }
                            if (u >= 7 && u <= 12 && x == nose+3 && u != 10) { c = 0x86d8ff; }
                            if (u == 6 && x <= nose+4 && y+1 >= skin) { c = 0xe7ffff; }
                            if (u == 5 && x <= nose+2 && y >= 12) { c = 0xffb333; }
                        }
                    }
                    // Recessed filler cap on the rear quarter.
                    if (x >= 93 && x <= 99 && z >= 5 && z <= 11 && y+1 >= skin) {
                        uint64_t capX = 0;
                        uint64_t capZ = 0;
                        if (x < 96) { capX = 96-x; } else { capX = x-96; }
                        if (z < 8) { capZ = 8-z; } else { capZ = z-8; }
                        uint64_t capR = capX*capX+capZ*capZ;
                        if (capR <= 7) { c = 0x123362; }
                        if (capR <= 3) { c = 0xa5cde9; }
                        if (capR <= 1 && z == 8) { c = 0x486882; }
                    }
                    // Dark tail inset with concentric twin round lamps.
                    if (x >= 104 && y >= 12 && y <= 19 && u >= 4) {
                        c = 0x080f20;
                        if ((u+y)%3 == 0) { c = 0x152138; }
                        uint64_t lampZ = 8;
                        if (u >= 12) { lampZ = 15; }
                        uint64_t ldu = 0;
                        uint64_t ldy = 0;
                        if (u < lampZ) { ldu = lampZ-u; } else { ldu = u-lampZ; }
                        if (y < 16) { ldy = 16-y; } else { ldy = y-16; }
                        uint64_t lampR = ldu*ldu+ldy*ldy;
                        if (lampR <= 11) { c = 0x63102a; }
                        if (lampR <= 9 && lampR >= 4) { c = 0xff2339; }
                        if (lampR >= 4 && lampR <= 8 && y >= 16) { c = 0xff684d; }
                        if (y == 18 && (u == lampZ || u+1 == lampZ)) { c = 0xffc595; }
                        if (lampR < 4) { c = 0x320c23; }
                        if (lampR == 0) { c = 0xe21a31; }
                        if (u >= 21 && y == 18) { c = 0xff3843; }
                    }
                    if (x >= 103 && y <= 8 && u >= 4) {
                        c = 0x10192a;
                        if (y == 8) { c = 0x24344b; }
                        if (u >= 13 && y <= 5 && u%4 != 1) { c = 0x060c16; }
                        if (u >= 13 && y <= 5 && u%4 == 1) { c = 0x38516b; }
                    }
                }

                // Carbon front splitter, sill and diffuser fins.
                if (x+1 >= nose && x <= 10 && y >= 2 && y <= 3 && u >= 3 && !well) {
                    c = 0x0e192c;
                    if (y == 3 && u <= 14) { c = gold; }
                }
                if (x >= 34 && x <= 75 && y >= 2 && y <= 3 && u >= 2 && !well) {
                    c = 0x0e182b;
                    if (y == 3 && u == 2) { c = 0x30527e; }
                }
                if (x >= 102 && x <= 111 && u >= 13 && u%4 == 1 && y >= 2 && y <= 5) {
                    c = 0x1e3045;
                }
                if (x >= 106 && x <= 111 && u >= 5 && u <= 11 && y >= 3 && y <= 9) {
                    uint64_t eu = 0;
                    uint64_t ey = 0;
                    if (u >= 8) { eu = u-8; } else { eu = 8-u; }
                    if (y >= 6) { ey = y-6; } else { ey = 6-y; }
                    uint64_t exhaust = eu*eu+ey*ey;
                    if (exhaust <= 7) {
                        c = 0x060b15;
                        if (exhaust >= 4) { c = 0x7c98ad; }
                        if (exhaust >= 4 && y > 6) { c = 0xe5f4ff; }
                    }
                }

                // Raked wraparound greenhouse. The side lights taper in plan and elevation.
                uint64_t roof = 0;
                if (x >= 31 && x <= 50) { roof = 18 + (2*(x-31)+1)/3; }
                if (x >= 51 && x <= 53) { roof = 31; }
                if (x >= 54 && x <= 66) { roof = 32; }
                if (x >= 67 && x <= 69) { roof = 31; }
                if (x >= 70 && x <= 89) { roof = 30-(x-70)/2; }
                if (roof >= 19 && y >= 18) {
                    uint64_t glazingEdge = 6 + (y-18)/4;
                    if (u < 12) { roof = roof-1; }
                    if (u < 10) { roof = roof-1; }
                    if (u >= glazingEdge && y <= roof && y >= skin) {
                        c = 0x126ae6;
                        if (y == roof) { c = 0x248dff; }
                        if (u == glazingEdge || u == 11) { c = 0x50baff; }
                        if (stripe) { c = butter; }
                        uint64_t glass = 0;
                        uint64_t sideGlass = 0;
                        if (x >= 34 && x <= 49 && u >= glazingEdge+2 && y+2 >= roof) { glass = 1; }
                        if (x >= 71 && x <= 86 && u >= glazingEdge+2 && y+2 >= roof) { glass = 2; }
                        if (y >= 20 && y <= 29 && x >= 40+(y-20)*13/10 && x+((y-20)*3)/2 <= 81 && u <= glazingEdge+1) {
                            sideGlass = 1;
                        }
                        if (glass) {
                            c = 0x153555;
                            if (x >= 40 && x <= 80) { c = 0x1c4b76; }
                            if (x >= 45 && x <= 76) { c = 0x28638b; }
                            uint64_t ray = z+x;
                            if ((ray >= 55 && ray <= 57) || (ray >= 61 && ray <= 65) || (ray >= 109 && ray <= 112)) { c = 0x377ca2; }
                            if ((ray == 56 || ray == 65 || ray == 109) && u >= glazingEdge+4) { c = 0x5797b4; }
                            if (u == glazingEdge+2 || x == 34 || x == 49 || x == 71 || x == 86) { c = 0x0a1f39; }
                            if (x == 35 && u > 10 && u < 23) { c = 0x0b162b; }
                        }
                        if (sideGlass) {
                            c = 0x0d243f;
                            if (y >= 23) { c = 0x123350; }
                            if (y >= 27) { c = 0x205579; }
                            if (x+y >= 73 && x+y <= 76) { c = 0x2c668b; }
                            if (x+y == 79 || x+y == 80) { c = 0x397da1; }
                            if (y == 20 || y == 29 || x == 40+(y-20)*13/10 || x+((y-20)*3)/2 == 81 || x == 63 || x == 64) { c = 0x08172c; }
                        }
                        if (x >= 34 && x <= 51 && u == glazingEdge+1 && y+1 >= roof) { c = 0x329cff; }
                        if (x >= 34 && x <= 51 && u == glazingEdge && y == roof) { c = 0x57b7ff; }
                    }
                }

                // Wing mirrors on narrow swept pedestals.
                if (x >= 40 && x <= 42 && u >= 3 && u <= 7 && y >= 20 && y <= 21) { c = 0x0b2545; }
                if (x >= 40 && x <= 44 && u <= 4 && y >= 21 && y <= 23) {
                    if ((x >= 41 || u >= 2) && (y <= 22 || u >= 1)) {
                        c = gold;
                        if (y == 21) { c = 0x0c2852; }
                        if (y == 23) { c = butter; }
                        if (x == 44 && u >= 1 && u <= 3 && y == 22) { c = 0xa2d8f5; }
                    }
                }

                // Floating tailplane with dark uprights and deep blue endplates.
                if (x >= 102 && x <= 105 && u >= 13 && u <= 14 && y >= 20 && y <= 24) { c = 0x0d2540; }
                if (x >= 102 && x <= 107 && u >= 3 && y >= 24 && y <= 25) {
                    c = 0x0b397e;
                    if (y == 25) { c = 0x177af3; }
                    if (x == 107) { c = gold; }
                    if (stripe) { c = butter; }
                }
                if (x >= 101 && x <= 108 && u >= 3 && u <= 4 && y >= 23 && y <= 26) {
                    c = 0x0952b8;
                    if (y == 26) { c = 0x4aaaff; }
                }

                // Wide chamfered tires. Recessed drilled rotors, calipers, five polished spokes.
                uint64_t face = 2-rear;
                uint64_t tire = 113+rear*20;
                uint64_t bead = 64+rear*12;
                if (u >= face && u <= 10+rear && radius2 <= tire) {
                    c = 0x141925;
                    if ((dx+dy+u)%5 == 0 && radius2+18 >= tire) { c = 0x080f1a; }
                    if (u == face || u == 10+rear) {
                        c = 0x1b2232;
                        if (radius2+17 > tire) { c = 0x0b101d; }
                        if (radius2 > bead+10 && radius2 <= bead+17) { c = 0x303848; }
                        if (radius2+10 >= tire) { c = 0; }
                    }
                    if (u <= face+2 && radius2 <= bead) {
                        c = 0x111c2c;
                        if (radius2+15 >= bead) {
                            c = 0x88a5be;
                            if (y >= hub) { c = 0xd9efff; }
                        } else {
                            c = 0x27374d;
                            if ((dx+2*dy)%4 == 0 || radius2 > 32+rear*7) { c = 0x0b1426; }
                            if (dx >= 4 && dx <= 5 && x < axle && dy <= 3) { c = 0xf4ac36; }
                            if (u == face) { c = 0; }
                            uint64_t spokeD = 0;
                            if (y >= hub) {
                                if (dx > dy*3) { spokeD = dx-dy*3; } else { spokeD = dy*3-dx; }
                                if (dx == 0) { spokeD = 0; }
                                if (dx == 1 && dy >= 3) { spokeD = 4; }
                            } else {
                                if (dx*4 > dy*3) { spokeD = dx*4-dy*3; } else { spokeD = dy*3-dx*4; }
                            }
                            if (spokeD <= 4) {
                                c = 0x7594ae;
                                if (spokeD <= 2) { c = 0xc4e0f4; }
                                if (spokeD <= 1) { c = 0xf2fcff; }
                            }
                            if (radius2 <= 5) { c = 0xb3cde1; }
                            if (radius2 <= 2) { c = 0x142d51; }
                            if (radius2 == 0) { c = butter; }
                        }
                    }
                }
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

