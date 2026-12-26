use std::io::{self,Write};
fn main() {
    let mut voxels = Vec::with_capacity(1770496);
    let mut y = 0usize;
    while y < 38 {
        let mut z = 0usize;
        while z < 52 {
            let mut x = 0usize;
            while x < 112 {
                let mut c: usize = 0;
                // Half widths are measured from the channel between the two center voxels.
                let mut w: usize = 0;
                if z >= 26 { w = z - 26; } else { w = 25 - z; }
                let mut axle: usize = 21;
                let mut sidewall: usize = 22;
                if x >= 55 { axle = 88; sidewall = 23; }
                let mut dx: usize = 0;
                let mut dy: usize = 0;
                if x > axle { dx = 2*x-2*axle-1; } else { dx = 2*axle+1-2*x; }
                if y > 9 { dy = 2*y-19; } else { dy = 19-2*y; }
                let radius: usize = dx*dx+dy*dy;

                let indigo: usize = 0x09295c;
                let cobalt: usize = 0x0746a2;
                let blue: usize = 0x0864cf;
                let azure: usize = 0x1688f2;
                let glint: usize = 0x4faeff;
                let butter: usize = 0xffeb99;
                let cream: usize = 0xfff5bd;
                let ochre: usize = 0xe5bc5d;
                let black: usize = 0x070d18;
                let carbon: usize = 0x172439;
                let gunmetal: usize = 0x324259;
                let stripe: bool = w >= 1 && w <= 4;

                // The plan tapers at the nose, waist and tail. The two fenders
                // have their own profiles above the much lower central spine.
                let mut nose: usize = 1+w*w/135;
                if w > 18 { nose += (w-18)*(w-18)/7; }
                if w >= 11 && nose < 2+(w-11)/3 { nose = 2+(w-11)/3; }
                let mut tail: usize = 110-w*w/155;
                if w > 20 { tail -= (w-20)*(w-20)/4; }
                if y <= 4 { tail -= 5-y; }
                if y <= 7 && w < 10 { tail -= (8-y)/2; }
                let mut width: usize = 23;
                if x >= 36 && x < 68 { width = 22; }
                if x >= 73 && x <= 102 { width = 24; }
                let mut deck: usize = 12;
                if x < 11 { deck += (x+1)/3; }
                else if x < 32 { deck = 16+(x-11)/11; }
                else if x < 62 { deck = 18; }
                else if x < 78 { deck = 19; }
                else if x < 98 { deck = 20; }
                else if x < 106 { deck = 19; }
                else { deck = 20; }
                let mut hip: usize = deck;
                if x <= 35 {
                    if dx < 7 { hip = 22; }
                    else if dx < 13 { hip = 21; }
                    else if dx < 17 { hip = 20; }
                    else if dx < 21 { hip = 19; }
                    else if x < 12 { hip = 11+(x*2)/3; }
                    else { hip = 18; }
                } else if x >= 58 {
                    if dx < 17 { hip = 23; }
                    else if dx < 29 { hip = 22; }
                    else if dx < 39 { hip = 21; }
                    else if x < 70 { hip = 19+(x-58)/8; }
                    else { hip = 20; }
                }
                let mut cap: usize = deck;
                if hip > deck && w > 9 {
                    if w >= 18 { cap = hip; }
                    else { cap += ((hip-deck)*(w-9)+4)/9; }
                }
                if w+2 == width { cap -= 1; }
                if w+1 == width { cap -= 2; }
                if w == width { cap -= 3; }
                if dx < 25 && w >= 19 {
                    if w+1 == width { cap += 1; }
                    if w == width { cap += 2; }
                }
                let mut flank: usize = width;
                if y < 6 && dx >= 23 { flank -= 1; }
                if x >= 34 && x <= 74 && y >= 6 && y <= 11 { flank -= 1; }
                if x >= 39 && x <= 69 && y >= 7 && y <= 9 { flank -= 1; }
                if x >= 100 && y <= 8 { flank -= 1; }
                if y >= 3 && y <= cap && x >= nose && x <= tail && w <= flank {
                    c = blue;
                    if y < 12 { c = cobalt; }
                    if y < 7 { c = indigo; }
                    if y == 3 { c = carbon; }
                    if y >= cap-1 && w+2 < width { c = azure; }
                    if w+2 == width && y == cap { c = glint; }
                    if y >= deck-3 && w < 10 { c = blue; }
                    if y == deck && w < 10 { c = azure; }
                    if w == 5 && y == deck && x > 7 { c = 0x0e78e6; }
                    if stripe && y >= deck-3 {
                        c = butter;
                        if y == deck { c = cream; }
                    }
                    // Facets and two inset sets of hood cooling vanes.
                    if x >= 9 && x < 32 && w == 11+(x-9)/9 && y == cap { c = glint; }
                    if x >= 15 && x <= 26 && w >= 7 && w <= 8+(x-15)/5 && y+1 >= cap {
                        c = black;
                        if y == cap {
                            if x%3 == 2 { c = gunmetal; } else { c = 0; }
                        }
                    }
                    if x >= 91 && x <= 101 && w >= 7 && w <= 11-(x-91)/6 && y+1 >= cap {
                        c = black;
                        if y == cap {
                            if x%3 == 1 { c = cobalt; } else { c = 0; }
                        }
                    }
                    // Sculpted belt line, sill recess, panel gaps and recessed pulls.
                    if x >= 33 && x <= 77 && w+1 >= flank {
                        if y == 16+(x-33)/23 { c = glint; }
                        if y == 15+(x-33)/23 { c = azure; }
                        if y == 14+(x-33)/23 { c = cobalt; }
                        if y >= 6 && y <= 7+(x-33)/7 { c = indigo; }
                        if y == 8+(x-33)/7 && x >= 39 && x <= 66 { c = 0x114ca9; }
                        if y >= 6 && y <= 18 {
                            if x == 36+(18-y)/6 || x == 62+(y-6)/2 || (y == 6 && x >= 38 && x <= 62) { c = 0x082451; }
                        }
                        if y == 15 && x >= 59 && x <= 63 { c = indigo; }
                        if y == 15 && x >= 60 && x <= 62 && w == flank { c = 0x76b9ec; }
                        if x >= 33 && x <= 40 && y == 13 { c = black; }
                        if x >= 33 && x <= 37 && y == 12 { c = carbon; }
                    }
                    if x >= 63 && x <= 77 && y >= 6 && y <= 16 && w >= 19 {
                        let inlet: usize = 63+(y-6)*3/4;
                        if x >= inlet && x <= 74+(y-6)/4 {
                            c = black;
                            if w == flank && x > inlet && x < 74+(y-6)/4 && y < 16 { c = 0; }
                            if x == inlet || y == 16 { c = indigo; }
                            if w+1 == flank && x%3 == 0 && x > inlet { c = carbon; }
                        }
                    }
                }

                // Splitter and lower face. The central grille is recessed behind
                // the painted dividers and the two outboard cooling ducts.
                if x <= 13 && x+1 >= nose && w <= 23 && y >= 2 && y <= 3 {
                    c = black;
                    if y == 3 && (x < nose+2 || w >= 21) { c = butter; }
                }
                if x >= nose && x <= nose+5 && w <= 23 && y >= 4 && y <= 12 {
                    c = blue;
                    if y == 4 { c = cobalt; }
                    if y == 10 || y == 11 { c = azure; }
                    if stripe && y >= 10 { c = butter; }
                    if y >= 5 && y <= 9 && (w <= 12-(y-5)/2 || (w >= 15 && w <= 21)) {
                        c = 0;
                        if x >= nose+2 {
                            c = black;
                            if w < 13 && y%2 == 0 { c = carbon; }
                            if w < 13 && w%4 == 2 { c = black; }
                            if w > 14 && (y == 6 || y == 8) { c = gunmetal; }
                        }
                        if x == nose+1 && (w == 12-(y-5)/2 || w == 15 || w == 21 || y == 5) { c = carbon; }
                    }
                    if y == 4 && w >= 15 && w <= 20 { c = indigo; }
                }
                // Swept lamp pockets with a bent running light and paired projectors.
                if w >= 11 && w <= 21 && x >= nose && x <= 10 && y >= 10 && y <= cap+1 {
                    let leading: usize = 2+(w-11)/3;
                    let trailing: usize = 6+(w-11)/2;
                    if x >= leading && x <= trailing {
                        let lamp: usize = 12+(x-leading)*2/3+(w-11)/5;
                        if y > lamp { c = 0; }
                        else if y+1 >= lamp {
                            c = 0x0b2039;
                            if (x == leading || w == 21) && y == lamp { c = 0xf5ffff; }
                            if x == leading && y+1 == lamp { c = 0x8ae6ff; }
                            if x >= leading+2 && x <= leading+3 && (w == 13 || w == 14 || w == 17 || w == 18) {
                                c = 0xe5faff;
                                if y < lamp { c = 0x52bfff; }
                            }
                        } else if y <= 11 { c = blue; }
                    }
                }
                if x >= 8 && x <= 10 && w == 23 && y == 11 { c = 0xffae49; }
                if x >= 30 && x <= 80 && w >= 19 && w <= width && y >= 2 && y <= 4 {
                    c = carbon;
                    if y == 4 && x >= 31 && x <= 61 { c = butter; }
                    if y == 2 { c = black; }
                }
                if x >= 58 && x <= 73 && w >= 20 && w <= width && y >= 4 && y <= 13 {
                    let mut blade: usize = 59+(y-4)*3;
                    if y >= 6 { blade = 65+(y-6); }
                    if x >= blade && x <= blade+2 {
                        c = cream;
                        if w == width { c = butter; }
                        if x == blade+2 { c = ochre; }
                    }
                    if x > blade+2 && y >= 5 && w+1 == width && x <= 73 {
                        c = carbon;
                    }
                }

                // Canopy cross sections shrink in two directions as they rise.
                if y >= 19 && y <= 32 {
                    let rise: usize = y-18;
                    let mut corner: usize = 0;
                    if rise > 10 { corner = (rise-10)*(rise-10)/4; }
                    let windshield: usize = 30+rise*13/10+w*w/52+corner;
                    let hatch: usize = 94-rise*16/10-w*w/45-corner;
                    let mut cabin: usize = 19-rise*2/5;
                    if rise >= 13 { cabin -= (rise-12)*2; }
                    if w <= cabin && x >= windshield && x <= hatch && (y > cap || w < 17) {
                        c = azure;
                        if w+1 >= cabin { c = blue; }
                        if stripe && y >= 30 { c = cream; }
                        if y <= 30 && w+2 <= cabin && (x < 49+w*w/75 || x >= 71-w*w/96) {
                            c = 0x102840;
                            if y >= 23 { c = 0x193955; }
                            if y >= 27 { c = 0x295574; }
                            if y == 30 || w+2 == cabin || y == 19 { c = black; }
                            else if y == 29 { c = 0x3f7898; }
                            else if w+3 == cabin { c = 0x28506f; }
                            else if y >= 21 && y <= 27 && ((z >= y-11 && z <= y-9) || z == y-7) { c = 0x35658a; }
                            if x > 68 && y < 30 {
                                c = 0x11253c;
                                if y%3 == 0 { c = 0x203c56; }
                            }
                        }
                        if w+1 >= cabin && y <= 29 && x >= windshield+3 && x <= 66+(29-y)*6/5 && y >= 19+(x-30)/36 {
                            c = 0x0d2339;
                            if y >= 24 { c = 0x1c3e59; }
                            if y == 27 || y == 28 { c = 0x305976; }
                            if x >= y+24 && x <= y+27 { c = 0x29506a; }
                            if x == y+28 || x == y+31 { c = 0x386584; }
                            if x == windshield+3 || x == 64 || x == 65 || x >= 65+(29-y)*6/5 || y == 29 || y == 19+(x-30)/36 { c = black; }
                        }
                        if w+1 == cabin && y == 30 { c = glint; }
                    }
                }
                // Mirrors on underslung dark stalks.
                if w >= 18 && w <= 23 && x >= 39 && x <= 41 && y == 20 { c = black; }
                if w >= 21 && w <= 25 && x >= 38 && x <= 42 && y >= 21 && y <= 22 {
                    if w < 25 || (x >= 39 && x <= 41) {
                        c = butter;
                        if y == 21 { c = ochre; }
                        if y == 21 && w == 25 && x <= 40 { c = cream; }
                        if x == 42 { c = 0x5a88a7; }
                        if y == 22 && w == 21 { c = 0; }
                    }
                }

                // Ducktail, full-width dark rear fascia, forked ruby lamps.
                if x >= 105 && x <= tail+1 && w <= 22 && y == 21 { c = azure; if stripe { c = cream; } }
                if x >= 107 && x <= tail+1 && w <= 22 && y == 22 { c = carbon; if x == 107 { c = gunmetal; } }
                if x <= tail && x+3 >= tail && w <= 23 && y <= 19 && y >= 3 {
                    if y >= 13 && y <= 17 && w <= 21 {
                        c = black;
                        if y == 17 { c = carbon; }
                        if (y == 16 && w > 1) || (y == 14 && w >= 10 && w <= 19) || (w == 20 && y == 15) {
                            c = 0xf62a36;
                            if y == 16 && w >= 9 { c = 0xff6961; }
                        }
                        if y == 15 && w >= 10 && w < 20 { c = 0x81142e; }
                    }
                    if stripe && y >= 18 { c = butter; }
                    if y <= 9 && w <= 21 {
                        c = carbon;
                        if y <= 6 || (w < 10 && y <= 8) { c = black; }
                        if y <= 6 && w%4 == 2 { c = gunmetal; }
                        if y == 9 && w >= 10 { c = butter; }
                        if w >= 11 && w <= 19 && y >= 5 && y <= 8 {
                            let pipe: usize = (w-11)%5;
                            if pipe < 4 {
                                if pipe == 0 || pipe == 3 || y == 5 || y == 8 {
                                    c = 0x9dabb9;
                                    if y == 8 { c = 0xd4e1eb; }
                                    if (pipe == 0 || pipe == 3) && (y == 5 || y == 8) { c = gunmetal; }
                                } else { c = black; }
                            }
                        }
                    }
                }
                if x >= 99 && x <= tail && y == 9 && w >= 21 && w <= width { c = butter; }
                if x >= 101 && x <= tail && w >= 22 && w <= width && (y == 16 || y == 15) {
                    c = 0xc71835;
                    if y == 16 { c = 0xf62a36; }
                }
                if x >= 100 && x < 104 && y == 12 && w >= 23 && w <= width { c = 0xe53536; }

                // Round wheel wells. A painted rolled edge sits over the dark liner.
                if w >= 15 && radius < 546 {
                    if radius <= 474 {
                        if w >= 16 { c = 0; } else { c = black; }
                    } else if w <= sidewall+1 && y >= 4 && y <= cap+1 {
                        if w >= sidewall {
                            c = cobalt;
                            if y >= 11 { c = blue; }
                            if y >= 16 { c = azure; }
                            if radius < 500 { c = indigo; }
                            if radius >= 500 && y >= 17 { c = glint; }
                        }
                    }
                }
                if radius <= 400 && w >= 15 && w <= sidewall {
                    c = 0x101620;
                    if radius > 358 && (w%3 == 1 || w == sidewall) { c = 0x212c39; }
                    if w == sidewall && radius > 280 && radius < 320 { c = 0x1b2330; }
                    if radius <= 234 && w+2 >= sidewall {
                        // Brake rotor, caliper, dark barrel and diamond-cut wheel lip.
                        c = black;
                        if w+2 == sidewall && radius < 160 {
                            c = 0x485568;
                            if (x+y)%3 == 0 { c = gunmetal; }
                        }
                        if w+1 == sidewall && radius >= 36 && radius <= 150 && dy <= 7 && ((axle == 21 && x > axle) || (axle == 88 && x <= axle)) { c = 0xffbc3b; }
                        if w == sidewall || (w+1 == sidewall && c == black) {
                            c = 0;
                            if radius >= 194 { c = 0x94a7bc; if y >= 11 { c = 0xd4e1eb; } }
                            if radius >= 218 { c = 0x445267; }
                            // Distance to each of five radial axes, opening into a fork near the rim.
                            let mut spoke: usize = 9999;
                            if y > 9 {
                                spoke = dx*100;
                                let mut lateral: usize = 0;
                                if 95*dy > 31*dx { lateral = 95*dy-31*dx; } else { lateral = 31*dx-95*dy; }
                                if lateral < spoke { spoke = lateral; }
                            } else {
                                if 59*dy > 81*dx { spoke = 59*dy-81*dx; } else { spoke = 81*dx-59*dy; }
                            }
                            if (radius < 90 && spoke <= 156) || (radius >= 90 && radius < 194 && spoke > 70 && spoke <= 305) {
                                c = 0xacc2d5;
                                if spoke > 180 || w < sidewall { c = 0x617993; }
                                if y > 10 && w == sidewall && spoke < 180 { c = 0xe2f0fc; }
                            }
                            if radius <= 26 { c = 0x60758d; }
                            if radius <= 10 { c = carbon; }
                            if radius == 2 { c = butter; }
                        }
                    }
                }
                voxels.extend_from_slice(&c.to_le_bytes());
                x += 1;
            }
            z += 1;
        }
        y += 1;
    }
    io::stdout().write_all(&voxels).unwrap();
}
