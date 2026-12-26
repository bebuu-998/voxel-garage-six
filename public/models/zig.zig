const std = @import("std");
var voxels: [112*38*52]u64 = undefined;
pub fn main() void {
    var index: usize = 0;
    var y: u64 = 0;
    while (y < 38) : (y += 1) {
        var z: u64 = 0;
        while (z < 52) : (z += 1) {
            var x: u64 = 0;
            while (x < 112) : (x += 1) {
                var c: u64 = 0;
                // Half breadth measured from the outside, then from the centre seam.
                const u: u64 = if (z < 26) z else 51 - z;
                const d: u64 = 25 - u;
                const ink: u64 = 0x081123;
                const shade: u64 = 0x062761;
                const marine: u64 = 0x073f9b;
                const blue: u64 = 0x0859d5;
                const azure: u64 = 0x137bfa;
                const sky: u64 = 0x399cff;
                const glint: u64 = 0x75c7ff;
                const cream: u64 = 0xffed98;
                const light: u64 = 0xfff7bf;
                const honey: u64 = 0xe9b653;
                const carbon: u64 = 0x172234;
                const steel: u64 = 0x536a80;
                const silver: u64 = 0xd7edfa;
                const led: u64 = 0xeeffff;
                const stripe = d >= 1 and d <= 4;

                // Wheel centres are between cells. All wheel distances use half cells.
                const front = x < 55;
                const axle: u64 = if (front) 44 else 178;
                const wheel: u64 = if (front) 1 else 0;
                const dx: u64 = if (2*x+1 > axle) 2*x+1-axle else axle-2*x-1;
                const dy: u64 = if (y < 11) 21-2*y else 2*y-21;
                const rr: u64 = dx*dx + dy*dy;
                const arch: u64 = if (y < 11) dx*dx else rr;

                // Plan view and the two wheel crowns.
                const nose: u64 = if (u >= 13) 1 else if (u >= 10) 2 else if (u >= 8) 3 else if (u >= 6) 4 else if (u == 5) 5 else if (u == 4) 6 else if (u == 3) 8 else if (u == 2) 10 else if (u == 1) 13 else 17;
                const tail: u64 = if (u >= 10) 110 else if (u >= 6) 109 else if (u >= 4) 108 else if (u >= 3) 107 else if (u == 2) 105 else if (u == 1) 102 else 98;
                const waist: u64 = if (x < 32) 1 else if (x < 38) 2 else if (x < 47) 3 else if (x < 63) 4 else if (x < 69) 3 else if (x < 75) 2 else if (x < 80) 1 else 0;
                const bonnet: u64 = if (x < 30) 13+(x*2+4)/10 else if (x < 56) 19 else if (x < 84) 19+(x-56)/10 else if (x < 106) 22 else 23;
                var peak: u64 = 19;
                if (x < 17) { peak = 12+(x*7+4)/10; }
                else if (x < 27) { peak = 24; }
                else if (x < 40) { peak = 24-(x-25)*5/14; }
                else if (x < 61) { peak = 19; }
                else if (x < 83) { peak = 19+(x-60)*7/22; }
                else if (x < 95) { peak = 26; }
                else { peak = 26-(x-94)*4/17; }
                const ridge: u64 = if (front) 5 else 4;
                const away: u64 = if (u > ridge) u-ridge else 0;
                var top: u64 = bonnet;
                if (peak > bonnet and away < 10) {
                    top += ((peak-bonnet)*(10-away)+4)/10;
                }
                if (u < ridge) { top -= (ridge-u+1)/2; }
                if (x < 13 and u >= 4 and u <= 15 and top < 15) { top += 1; }
                if (x <= nose+1 and x < 9) { top -= 1; }
                if (x > 6 and x < 30 and u >= 13 and u <= 13+(x-6)/12) { top += 1; }

                // Sill tuck, side scallops and a sharp continuous shoulder.
                var edge: u64 = waist;
                if (y < 8) { edge += (9-y)/2; }
                if (y < 14 and y >= 8) { edge += 1; }
                if (x >= 35 and x < 77 and y > 6 and y < 16) { edge += 1; }
                if (x >= 45 and x <= 74 and y >= 8 and y < 14 and x+2*y >= 70) { edge += 1; }
                if (arch < 730 and y >= 5) { edge = wheel; }
                const shell = x >= nose and x <= tail and u >= edge and y <= top and y >= 4;
                if (shell) {
                    c = blue;
                    if (y < 7) { c = shade; }
                    else if (y < 10) { c = marine; }
                    else if (y < 14) { c = blue; }
                    else if (y <= 16) { c = azure; }
                    if (y+2 >= top) { c = azure; }
                    if (y == top) {
                        c = if (u < ridge+2) sky else azure;
                        if (u == ridge or (x >= 6 and x < 30 and u == 13+(x-6)/12)) { c = glint; }
                        if (u >= 8 and u <= 11 and x > 12 and x < 31) { c = blue; }
                    }
                    if (u < 9 and y == 16+(if (x > 59) (x-59)/10 else 0) and x > 31 and x < 82) { c = sky; }
                    if (stripe and (x < 36 or x > 78) and y+2 >= top) { c = if (y == top) cream else honey; }

                    // Flush bonnet extractors with a recessed graphite centre.
                    if (x >= 13 and x <= 24 and u >= 14 and u <= 16 and u+21 >= x+10 and y+1 >= top) {
                        c = if (x == 13 or u == 14) marine else ink;
                        if (x%3 == 0 and u != 14) { c = steel; }
                    }
                    if (x >= 10 and x <= 30 and u == 12-(x-10)/9 and y == top) { c = marine; }
                }

                // Scowling blade lamps, recessed radiators and a double-deck splitter.
                if (shell and x < 15) {
                    const fnose: u64 = x-nose;
                    if (stripe and y >= 10) { c = if (y == top) light else cream; }
                    if (y == 11 and fnose == 0 and u >= 14) { c = if (stripe) honey else marine; }
                    if (y >= 5 and y <= 10 and u >= 14+(y-5)/2 and fnose < 4) {
                        c = if (fnose < 2) 0 else ink;
                        if (fnose == 2 and (y+u)%3 == 0) { c = 0x25374c; }
                        if (u == 14+(y-5)/2 and fnose == 0) { c = marine; }
                    }
                    if (y >= 5 and y <= 10 and u >= 4 and u <= 12 and u+y > 10 and fnose < 4) {
                        c = if (fnose == 0) 0 else ink;
                        if (fnose == 1 and (y == 6 or y == 9)) { c = steel; }
                        if (u == 5 and fnose == 0) { c = if (y > 6) cream else honey; }
                    }
                    if (u >= 4 and u <= 15 and fnose <= (15-u)/4+3 and y >= 11+(15-u)/5) {
                        c = if (fnose >= 2) 0x164071 else ink;
                        if (y == 12+(15-u)/6 and fnose <= 1) { c = led; }
                        if (y == top) {
                            if (fnose == 1 or (fnose == 3 and u >= 6 and u <= 12)) { c = led; }
                            if (fnose == 2) { c = 0x6ab5e8; }
                        }
                        if (u == 4 and fnose <= 2) { c = honey; }
                    }
                }
                if (x+1 >= nose and x < 12 and y == 3 and u >= 2) {
                    c = if (x+1 == nose and u < 13) cream else carbon;
                }
                if (x+1 == nose and y == 4 and u >= 4 and u <= 12) { c = azure; }

                // Flying rear shoulder, full-width lamp recess and vertical diffuser strakes.
                if (shell and x >= 97) {
                    const aft: u64 = tail-x;
                    if (aft <= 2 and y >= 15 and y <= 19) {
                        c = if (aft == 0 and u >= 6 and u < 19) 0 else ink;
                        if (u >= 3 and u <= 16 and (y == 18 or (y == 16 and u < 13) or u == 3)) {
                            c = if (y == 18) 0xff4c39 else 0xea162c;
                        }
                        if (u >= 17 and y == 18 and aft <= 1) { c = 0xb2142f; }
                        if (u == 15 and y == 16) { c = silver; }
                    }
                    if (aft <= 2 and y >= 20 and stripe) { c = cream; }
                    if (aft <= 3 and y == 14) { c = sky; }
                    if (aft <= 3 and y == 13 and u >= 18 and u <= 22) { c = cream; }
                    if (aft <= 3 and y >= 10 and y <= 12 and u >= 16+(y-10)) {
                        c = if (aft == 0) 0 else if (y == 11 and u%2 == 0) steel else ink;
                    }
                    if (aft <= 7 and (y < 10 or (u < 16 and y == 10))) {
                        const inset: u64 = if (y >= 9) 0 else (10-y)*2/3;
                        c = if (y == 10) marine else carbon;
                        if (y < 9 and u > 13 and u%4 != 2) { c = ink; }
                        if (aft < inset and (u%4 != 2 or u < 16)) { c = 0; }
                        if (u%4 == 2 and u >= 16 and aft == 0 and y < 7) { c = steel; }
                    }
                }
                if (x >= 102 and x <= 106 and y == 3 and u > 3) { c = carbon; }
                if (x >= 106 and x <= 110 and y == 3 and u >= 16 and u%4 == 2) { c = steel; }
                if (x >= 108 and x <= 111 and u >= 4 and (y == 23 or (y == 24 and x >= 110))) {
                    c = if (stripe) cream else if (y == 24) sky else blue;
                }
                if (x >= 105 and x <= 110 and y >= 5 and y <= 9 and u >= 6 and u <= 15) {
                    const eu: u64 = if (u < 11) u-6 else u-11;
                    const ev: u64 = y-5;
                    if (eu == 2 or ev == 2 or (eu != 0 and eu != 4 and ev != 0 and ev != 4)) {
                        c = if (eu == 0 or eu == 4 or ev == 0 or ev == 4) (if (x >= 109) silver else steel) else ink;
                    }
                }

                // Rockers, door perimeter, flush latch and the flared side intake.
                if (x >= 32 and x <= 79 and y >= 3 and y <= 6 and u >= 2) {
                    c = if (y == 3) carbon else if (y == 4) marine else blue;
                    if (u < 5 and y == 5) { c = cream; }
                }
                if (shell and x >= 33 and x <= 78 and u < 9 and y >= 6 and y <= 20) {
                    if ((y <= 18 and x == 37+(19-y)/5) or (x >= 39 and x <= 61 and y == 7) or (x == 58+y/2 and y >= 7)) { c = shade; }
                    if (x >= 60 and x <= 64 and y == 16) { c = ink; }
                    if (x >= 61 and x <= 64 and y == 17) { c = glint; }
                    if (y >= 8 and y <= 17 and x >= 67+(y-8)/2 and x <= 74+(y-8)/3) {
                        c = if (u <= 3) 0 else ink;
                        if (x == 74+(y-8)/3) { c = marine; }
                        if (x == 67+(y-8)/2) { c = sky; }
                    }
                    if (y >= 7 and y <= 13 and x+2*y >= 78 and x+2*y <= 81) { c = marine; }
                }
                if (x >= 55 and x <= 73 and y >= 5 and y <= 13 and x >= 46+2*y and x <= 48+2*y and u >= 2 and u <= 7) {
                    c = if (u > 2 and x == 46+2*y) light else cream;
                }

                // The cabin. A bowed screen meets a narrow arched roof.
                if (x >= 29 and x <= 90 and y >= 18) {
                    const rise: u64 = y-18;
                    const side: u64 = 5+(rise*5+1)/16;
                    var roof: u64 = 35;
                    if (x < 48) { roof = 19+(x-29)*7/10; }
                    else if (x < 53) { roof = 32+(x-47)/2; }
                    else if (x > 66 and x < 75) { roof = 35-(x-65)/2; }
                    else if (x >= 75) { roof = 30-(x-75)*3/5; }
                    if (u < 15) { roof -= (15-u+1)/3; }
                    if (x < 50 and u < 17) { roof -= (17-u)/5; }
                    if (u >= side and y <= roof and y >= top) {
                        c = if (y == roof) azure else blue;
                        if (u < 12 and y+1 >= roof) { c = sky; }
                        if (u >= 13 and stripe) { c = if (y == roof) light else cream; }
                        // Windshield, cool horizon and two bands of reflected sky.
                        if (x >= 30 and x <= 49 and u >= side+2 and y <= 33) {
                            c = 0x152f50;
                            if (y >= 23) { c = 0x214b70; }
                            if (y >= 27) { c = 0x396a90; }
                            if (y >= 31) { c = 0x244360; }
                            if (u+x/2 >= 32 and u+x/2 <= 35 and y >= 22) { c = 0x5696be; }
                            if (u+x/2 == 37 and y >= 24) { c = 0x4c8fbd; }
                            if (x <= 31 or x == 49 or u == side+2) { c = ink; }
                        }
                        // Side apertures taper into a dark triangular quarter light.
                        const sill: u64 = if (x < 61) 19 else 19+(x-60)/4;
                        if (u <= side+2 and x >= 34+rise and x+rise <= 84 and y >= sill and y <= 32) {
                            c = if (y < 24) 0x132943 else 0x204463;
                            if (x+rise >= 55 and x+rise < 61) { c = 0x315d7e; }
                            if (x+rise == 63 or y == 30) { c = 0x417899; }
                            if (x >= 66 and x <= 67) { c = ink; }
                            if (y == sill or y == 32 or x == 34+rise or x+rise >= 83) { c = ink; }
                        }
                        if (x >= 71 and x <= 87 and u >= 12 and y >= 22) {
                            c = if (y >= 28) 0x264769 else 0x152c48;
                            if (x == 71 or u == 12 or x == 87) { c = ink; }
                            if (x%4 == 2 and y == roof) { c = 0x0c1b2a; }
                        }
                    }
                }
                // Cooling slots in the rear deck, behind the sloped glass.
                if (x >= 90 and x <= 102 and u >= 12 and u <= 17 and y == top and shell) {
                    c = if (x%3 == 0) marine else ink;
                }
                // Short stalk and two-tone mirror shell.
                if (x >= 36 and x <= 39 and y >= 19 and y <= 20 and u >= 2 and u <= 7) { c = carbon; }
                if (x >= 35 and x <= 40 and u <= 4 and y >= 20 and y <= 22 and x+u >= 36 and x <= 39+u) {
                    c = if (y == 20) ink else if (y == 21) cream else light;
                    if (x >= 39 and y == 21 and u >= 1 and u < 4) { c = steel; }
                }

                // Rolled arch lips, deep wells and staggered wheels.
                if (u <= 11 and arch < 595) {
                    c = if (u >= 10 and y >= 4) carbon else 0;
                }
                if (arch >= 595 and arch < 700 and u >= wheel and u < 6 and y >= 4) {
                    c = if (arch < 634) shade else if (y >= 15) sky else blue;
                    if (y > 21 and arch >= 670) { c = glint; }
                }
                if (u >= wheel and u <= 10 and rr <= 490) {
                    const dep: u64 = u-wheel;
                    c = if (dep == 0) 0x1d2533 else 0x101621;
                    if (rr >= 435) {
                        c = if (dep == 0) 0 else if (dep == 3 or dep == 7) 0x0b0f16 else if ((x+y+dep/3)%4 == 0) 0x161e2b else 0x232a34;
                    }
                    if (rr >= 382 and rr < 435 and dep == 0) { c = 0x0e131e; }
                    if (rr <= 310) {
                        c = if (rr > 242) steel else 0x0d1622;
                        if (rr <= 222 and dep >= 2) { c = if ((x+y)%3 == 1) 0x1c2632 else 0x354152; }
                        if (rr <= 230 and 2*x+1 > axle+8 and dy <= 7 and dep >= 1) { c = 0xffca50; }
                        if (dep == 0 and rr <= 244) { c = 0; }
                        if (dep <= 1 and rr > 244) { c = if (y > 10) silver else 0x97b2cb; }
                        if (rr <= 244 and dep <= 1) {
                            const ray_a: u64 = if (10*dy >= 3*dx) 10*dy-3*dx else 3*dx-10*dy;
                            const ray_b: u64 = if (8*dx >= 6*dy) 8*dx-6*dy else 6*dy-8*dx;
                            const rib: u64 = if (y < 11) ray_b else if (dx*10 < ray_a) dx*10 else ray_a;
                            // Split each spoke just before it meets the barrel.
                            if ((rr < 98 and rib <= 15) or (rr >= 98 and rr < 150 and rib <= 26) or (rr >= 150 and rib >= 12 and rib <= 35)) {
                                c = if (dep == 0) (if (rib >= 25) 0x97b3cd else led) else steel;
                            } else if (dep == 1 and 2*x+1 <= axle+8) { c = 0; }
                            if (rr <= 24) { c = if (rr <= 4) cream else if (rr <= 12) ink else steel; }
                        }
                    }
                }
                voxels[index] = c;
                index += 1;
            }
        }
    }
    const buf = std.mem.asBytes(&voxels);
    var offset: usize = 0;
    while (offset < buf.len) {
        const written = std.os.linux.write(1,buf[offset..].ptr,buf.len-offset);
        if (written == 0 or written > buf.len-offset) std.os.linux.exit(1);
        offset += written;
    }
}

