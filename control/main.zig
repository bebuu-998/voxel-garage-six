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
                var u: u64 = z;
                if (z > 25) { u = 51 - z; }
                var dx: u64 = x + 0;
                if (x < 55 and x <= 22) { dx = 22 - x; }
                if (x < 55 and x > 22) { dx = x - 22; }
                if (x >= 55 and x < 88) { dx = 88 - x; }
                if (x >= 88) { dx = x - 88; }
                var dy: u64 = y + 0;
                if (y < 10) { dy = 10 - y; }
                if (y >= 10) { dy = y - 10; }
                const rad: u64 = dx * dx + dy * dy;
                var edge: u64 = 3;
                if (x < 12) { edge = 3 + (12 - x) / 3; }
                if (x > 101) { edge = 3 + (x - 101) / 4; }
                if (dx > 15) { edge = edge + 1; }
                var deck: u64 = 18;
                if (x < 30) { deck = 13 + x / 5; }
                if (x >= 68) { deck = 20; }
                if (dx <= 13 and u < 10) { deck = 23 - dx * dx / 25; }
                if (x > 1 and x < 110 and u >= edge and y >= 4 and y <= deck) { c = 0x115aca; }
                if (c > 0 and y == deck) { c = 0x237dfa; }
                if (c > 0 and y >= 13 and y <= 14) { c = 0x539aff; }
                if (c > 0 and y <= 6) { c = 0x0e1826; }
                if (c > 0 and y == 7) { c = 0xffe293; }
                if (c > 0 and y == deck and u >= 20 and u <= 23) { c = 0xffe494; }
                if (c > 0 and x < 6 and y <= 11 and u >= 14) { c = 0x0c1623; }
                if (c > 0 and x < 7 and u < 14 and y >= 12) { c = 0xfff5cb; }
                if (c > 0 and x > 107 and u <= 22 and y >= 14 and y <= 16) { c = 0xe73947; }
                if (c > 0 and x > 107 and y == 9 and u < 14) { c = 0xa8b4ba; }
                if (c > 0 and u == edge and x >= 41 and x <= 69 and y == 16) { c = 0x112a52; }
                if (c > 0 and u == edge and x >= 62 and x <= 67 and y == 16) { c = 0xf4d69a; }
                if (y > 18 and y <= 32 and x >= 32 and x <= 92) { c = 0; }
                if (y > 18 and y <= 32 and x >= 32 + (y - 18) * 3 / 2 and x + (y - 18) * 11 / 7 <= 92 and u >= 5 + (y - 18) / 3) { c = 0x142a43; }
                if (c > 0 and y > 19 and x >= 33 and x <= 92 and u >= 8 and y % 5 == 2) { c = 0x355677; }
                if (c > 0 and y > 18 and x >= 33 and x < 92 and u >= 5 and x >= 63 and x <= 65) { c = 0x0a1624; }
                if (c > 0 and y >= 31) { c = 0x1769ea; }
                if (c > 0 and y == 32 and u >= 20 and u <= 23) { c = 0xffe494; }
                if (x >= 38 and x <= 43 and y >= 20 and y <= 22 and u >= 1 and u <= 6) { c = 0xffe494; }
                if (x >= 101 and x <= 102 and y >= 21 and y <= 24 and u >= 11 and u <= 12) { c = 0x162839; }
                if (x >= 100 and x <= 105 and y >= 24 and y <= 25 and u >= 4) { c = 0x183a74; }
                if (u <= 10 and rad < 145) { c = 0; }
                if (u >= 1 and u <= 10 and rad <= 110) { c = 0x101521; }
                if (u == 1 and rad >= 80 and rad < 100) { c = 0x28333f; }
                if (u >= 1 and u <= 3 and rad < 54) { c = 0xc0cbd1; }
                if (u == 1 and rad < 39) { c = 0x273441; }
                if (u == 1 and rad < 44 and (dx == 0 or dy == 0 or dx == dy)) { c = 0xb0bacd; }
                if (u == 1 and rad <= 5) { c = 0xffd77a; }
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

