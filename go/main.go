package main

import ("os"; "unsafe")

var voxels [112*38*52]uint64
func main() {
    index := 0
    for y := uint64(0); y<38; y++ {
        for z := uint64(0); z<52; z++ {
            for x := uint64(0); x<112; x++ {
                var c uint64
                // Distance from the outer side and the center line.
                var u uint64 = z
                if z > 25 { u = 51 - z }
                var h uint64 = 25 - u
                var axle uint64 = 22
                if x >= 55 { axle = 87 }
                var dx uint64
                if x < axle { dx = axle - x } else { dx = x - axle }
                var dy uint64
                if y < 10 { dy = 10 - y } else { dy = y - 10 }
                var rr uint64 = dx*dx + dy*dy

                // Pearl paint, enamel and exposed composite.
                var ink uint64 = 0x091326
                var weave uint64 = 0x17233b
                var edge uint64 = 0x344967
                var cobalt uint64 = 0x114cbd
                var blue uint64 = 0x0d70ed
                var sky uint64 = 0x329bff
                var glint uint64 = 0x7dceff
                var deep uint64 = 0x103e9a
                var indigo uint64 = 0x102e73
                var butter uint64 = 0xffe98b
                var cream uint64 = 0xfff6b5
                var ochre uint64 = 0xeeb448

                // Curved ends of the chassis. Nose and tail distances follow the
                // contour of the bumper so the lamp housings wrap around the corners.
                var nf uint64
                var nt uint64
                if h >= 13 {
                    nf = ((h-13)*(h-13)+7)/18
                    nt = ((h-13)*(h-13)+7)/25
                }
                if h >= 23 { nf += h-22 }
                if h >= 24 { nt += h-23 }
                var nose uint64
                if x >= nf { nose = x - nf }
                var tail uint64
                if x+nt <= 111 { tail = 111 - x - nt }
                var side uint64 = 1
                if x < 13 || x >= 99 { side = 2 }
                if x >= 31 && x < 75 { side = 2 }
                if x >= 36 && x < 69 { side = 3 }
                if x >= 44 && x < 62 { side = 4 }

                // High wheel crowns descend toward a recessed hood, then sweep up
                // to the broad haunches on either side of the engine deck.
                var spine uint64 = 13
                if x < 11 { spine += x/3
                } else if x < 32 { spine = 16+(x-10)/7
                } else if x < 47 { spine = 19+(x-32)/10
                } else if x < 79 { spine = 20
                } else if x < 103 { spine = 21
                } else { spine = 20 }
                var crest uint64
                if x <= 12 { crest = 12 + x*3/4
                } else if x <= 31 { crest = 24 - (dx*dx+8)/32
                } else if x < 40 { crest = 21 - (x-32)/4
                } else if x < 62 { crest = 19+(x-40)/11
                } else if x < 77 { crest = 21+(x-62)/6
                } else if x < 101 { crest = 24 - (dx*dx+15)/42
                } else { crest = 21-(x-101)/6 }
                var deck uint64 = spine
                var weight uint64
                if u < 15 { weight = 15-u }
                if weight > 9 { weight = 9 }
                if crest >= spine { deck += ((crest-spine)*weight+4)/9
                } else { deck -= ((spine-crest)*weight+4)/9 }
                if x < 18 && deck > 12+nose { deck = 12+nose }
                if u == side { deck -= 2 }
                if u == side+1 { deck -= 1 }
                if u >= 16 && u <= 20 && x >= 9 && x <= 30 && x+u >= 27 { deck += 1 }

                // Flat floor, diffuser tray and perimeter lip.
                if y >= 3 && y <= 5 && x >= nf && x+nt <= 111 && u >= 2 {
                    c = ink
                    if y == 3 { c = weave }
                    if y == 4 && (nose <= 3 || (x <= 13 && u <= 3)) { c = butter }
                    if y == 4 && tail <= 4 { c = edge }
                    if y == 4 && x >= 33 && x <= 76 && u <= 4 { c = edge }
                    if y == 5 && x >= 33 && x <= 76 && u <= 3 {
                        c = deep
                        if x >= 35 && x <= 64 { c = butter }
                    }
                }

                // A recessed waist between the two fenders.
                var belt uint64 = 15
                if x >= 34 && x <= 76 { belt += (x-34)/12 }
                var wall uint64 = side
                if x >= 33 && x <= 76 && y >= 7 && y+1 < belt {
                    wall += 1
                    if y > 8 && y+3 < belt { wall += 1 }
                }
                if u >= wall && nose >= 2 && tail >= 2 && y >= 5 && y <= deck {
                    c = blue
                    if y <= 8 { c = cobalt }
                    if y == 5 { c = deep }
                    if u <= wall+2 && y < belt {
                        c = cobalt
                        if y+1 == belt { c = deep }
                        if y <= 6 { c = blue }
                    }
                    if y == belt && u <= side+1 { c = sky }
                    if y == belt+1 && u <= side+1 && x > 39 && x < 59 { c = sky }
                    if y == deck {
                        if u <= side+2 { c = sky }
                        if u == side+1 && dx <= 13 { c = glint }
                        if u >= 5 && u <= 6 && dx <= 12 { c = sky }
                        if u == 14 && x < 34 { c = cobalt }
                        if u == 16 && x < 30 { c = sky }
                    }

                    // Twin painted ribbons running over the nose and engine cover.
                    if h >= 1 && h <= 3 && (x <= 40 || x >= 75) && y >= 12 {
                        c = butter
                        if y == deck && h == 1 { c = cream }
                        if y <= 13 { c = ochre }
                    }

                    // Snout. Wide central duct with a sloped cheek and twin brake ducts.
                    if nose <= 6 {
                        if y >= 5 && y <= 11 && h <= 10+(y-5)/2 {
                            c = ink
                            if h == 10+(y-5)/2 { c = weave }
                            if (h+y)%3 == 0 { c = 0x243653 }
                            if nose <= 4 { c = 0 }
                            if nose == 4 && (y == 7 || y == 9) { c = weave }
                            if y == 5 { c = edge }
                            if y == 5 && h <= 7 { c = ink }
                            if y >= 6 && y <= 10 && h == 10+(y-5)/2 && nose == 2 { c = deep }
                        }
                        if y >= 6 && y <= 11 && h >= 14+(y-6)/3 && u >= 4 {
                            c = ink
                            if nose < 5 { c = 0 }
                            if (y == 7 || y == 9) && nose >= 3 { c = edge }
                            if u == 4 { c = weave }
                        }
                        if y >= 6 && y <= 11 && h == 13+(y-6)/3 { c = butter }
                        if y == 5 && h >= 12 && h <= 18 { c = butter }
                        if y == 12 && h >= 6 && h <= 12 { c = sky }
                        if y >= 5 && y <= 11 && u == 3 { c = cobalt }
                    }

                    // Black crystal light wells and two swept-back running lights.
                    if x <= 16 && u >= 3 && u <= 13 && y >= 12 {
                        var sweep uint64 = 13-u
                        var start uint64 = 2 + sweep/4
                        var end uint64 = 5+sweep
                        if nose >= start && nose <= end && x+u <= 21 && y+2 >= deck {
                            c = ink
                            if y == deck && nose > start && u > 3 && u < 13 { c = 0x254773 }
                            if (nose == start && u >= 4 && u < 13) || (u == 4 && nose <= 10) {
                                c = 0xf7ffff
                                if y+1 < deck { c = 0x85c9fc }
                            }
                            if nose == start+1 && u >= 5 && u <= 11 && y == deck { c = 0x85c9fc }
                            if (nose == start+3 || nose == start+4) && u >= 6 && u <= 10 && y == deck { c = 0xfffee5 }
                            if nose == start+1 && u == 3 { c = 0xffb442 }
                        }
                    }
                    // Sunk hood extractor with three aluminum-edged transverse blades.
                    if y == deck && x >= 17 && x <= 28 && u >= 16 && u <= 19 && x+u >= 34 && x+u <= 46 {
                        c = deep
                        if u <= 18 && x >= 18 && x < 28 {
                            c = ink
                            if x%3 == 2 { c = edge }
                        }
                    }
                    if y == deck && x >= 20 && x <= 26 && u >= 5 && u <= 6 {
                        c = indigo
                        if x%2 == 0 { c = 0x2462a3 }
                    }

                    // Door cut lines, reflected sill and an inlet behind the front wheel.
                    if x >= 34 && x <= 76 && u <= 9 {
                        if y >= 7 && y <= 18 && (x == 38+(18-y)/5 || x == 69-(18-y)/3) { c = indigo }
                        if y == 7 && x >= 40 && x <= 65 { c = indigo }
                        if x >= 60 && x <= 64 && y == 16 {
                            c = indigo
                            if x == 64 { c = sky }
                        }
                        if x <= 39 && y >= 10 && y <= 17 && x <= 35+(y-10)/2 {
                            c = ink
                            if y == 12 || y == 15 { c = edge }
                        }
                        // A continuous paint stroke follows the rising crease of the rear duct.
                        if y >= 5 && y <= 16 {
                            var leading uint64 = 34
                            if y == 6 { leading = 42 }
                            if y == 7 { leading = 50 }
                            if y == 8 { leading = 55 }
                            if y == 9 { leading = 59 }
                            if y >= 10 { leading = 62+(y-10) }
                            if x+2 >= leading && x < leading { c = sky }
                            if x >= leading && x <= 61+y/2 { c = butter }
                            if x == leading && y >= 7 { c = cream }
                        }
                        if y >= 8 && y <= 18 && x >= 64+(y-8)/2 && x <= 74+(y-8)/5 {
                            c = ink
                            if x == 64+(y-8)/2 { c = deep }
                            if y == 11 || y == 14 || y == 17 { c = edge }
                        }
                    }
                    // Narrow tail panel and wraparound triple claw lamps.
                    if tail <= 5 && y >= 12 && y <= 18 {
                        c = ink
                        if y == 12 || y == 18 { c = weave }
                        if y == 15 && u >= 13 { c = 0xb61936 }
                        if y >= 13 && y <= 17 && u >= 4 && u <= 13 {
                            var claw uint64 = u+(y-13)/3
                            if claw%3 != 1 || y == 15 {
                                c = 0xf1253c
                                if claw%3 == 0 && y >= 14 && y <= 16 { c = 0xff7653 }
                            }
                        }
                        if u <= 3 && y >= 15 && y <= 16 { c = 0xeb2435 }
                    }
                    if tail <= 5 && y < 10 {
                        c = weave
                        if y < 8 { c = ink }
                        if h == 5 || h == 11 || h == 17 { c = edge }
                        if y == 8 && h <= 2 { c = 0xe23142 }
                    }
                    if y == deck && x >= 92 && x <= 99 && u >= 10 && u <= 19 {
                        c = ink
                        if x%2 == 0 { c = edge }
                    }
                }

                // The sill breaks outward into small carbon aero fences.
                if x >= 69 && x <= 75 && y >= 4 && y <= 8 && x >= 65+y && u >= 1 && u <= 5 {
                    c = weave
                    if x == 65+y { c = edge }
                }

                // Raked greenhouse with radiused windshield corners and a crowned roof.
                if y >= 19 && y <= 33 {
                    var v uint64 = y - 19
                    var sill uint64 = 6 + (v*5+2)/13
                    if v == 14 { sill = 13 }
                    var curve uint64 = (h*h+22)/51
                    var front uint64 = 30+(v*3)/2 + curve
                    var back uint64 = 92-(v*5)/3 - curve
                    if v >= 13 { front += 1 }
                    if v == 14 {
                        front += 1
                        back -= 1
                    }
                    if x >= front && x <= back && u >= sill && y >= deck {
                        c = blue
                        if u == sill { c = sky }
                        if v <= 12 && v >= 1 {
                            if u >= sill+2 && (x <= front+4 || x+5 >= back) {
                                c = 0x112642
                                if v >= 3 { c = 0x1a3b5b }
                                if v >= 7 { c = 0x285477 }
                                if v >= 10 { c = 0x35688a }
                                if v == 1 || v == 12 || u == sill+2 { c = ink }
                                if x <= front+4 && v >= 3 && v <= 11 && u > sill+2 {
                                    if z+v >= 25 && z+v <= 28 { c = 0x447c9e }
                                    if z+v == 30 { c = 0x396e96 }
                                    if z >= 29+v && z <= 31+v { c = 0x3b76a0 }
                                }
                                if x+5 >= back && u > sill+2 && v >= 4 && v <= 10 {
                                    if (v+z)/5 == 7 { c = 0x447d9c }
                                    if v%3 == 0 { c = 0x1d405f }
                                }
                            }
                            if u < sill+2 && x >= 38 && x >= front+2 && x+3 <= back && v <= 11 && y >= 20+(x-38)/18 {
                                c = 0x0b192e
                                if v >= 5 { c = 0x132c4c }
                                if v >= 8 { c = 0x234969 }
                                if x+v >= 56 && x+v <= 59 { c = 0x32618a }
                                if x+v == 61 { c = 0x234d74 }
                                if x == front+2 || x+3 == back || v == 11 || y == 20+(x-38)/18 { c = ink }
                                if x == 66 || x == 67 { c = ink }
                            }
                        }
                        if v >= 13 {
                            c = blue
                            if h >= 1 && h <= 3 { c = butter }
                            if h == 1 { c = cream }
                            if u == sill || u == sill+1 { c = sky }
                            if u == sill+2 && v == 14 { c = glint }
                        }
                    }
                }

                // Mirrors with yellow shells, a dark stalk and a silvered back.
                if x >= 41 && x <= 44 && y >= 20 && y <= 21 && u >= 2 && u <= 7 { c = weave }
                if x >= 40 && x <= 44 && y >= 21 && y <= 23 && u <= 4 && x+u >= 41 && y+u >= 22 {
                    c = butter
                    if y == 21 { c = ink }
                    if y == 23 { c = cream }
                    if x == 44 { c = weave }
                    if x == 44 && y == 22 && u >= 1 && u <= 3 { c = 0x8cbfda }
                }

                // Rear aerofoil with paired brackets and a pair of sculpted end plates.
                if x >= 102 && x <= 106 && u >= 12 && u <= 13 && y >= 20 && y <= 24 && x >= 81+y { c = weave }
                if x >= 104 && x <= 109 && y >= 24 && y <= 25 && u >= 3 {
                    c = weave
                    if y == 25 { c = 0x233759 }
                    if x == 109 { c = butter }
                }
                if x >= 103 && x <= 110 && y >= 23 && y <= 26 && u == 3 && x+y >= 128 {
                    c = cobalt
                    if y == 26 { c = sky }
                }

                // Twin titanium exhaust surrounds.
                if tail <= 5 && u >= 5 && u <= 11 && y >= 4 && y <= 10 {
                    var ex uint64
                    if u >= 8 { ex = u-8 } else { ex = 8-u }
                    var ey uint64
                    if y >= 7 { ey = y-7 } else { ey = 7-y }
                    var pipe uint64 = ex*ex + ey*ey
                    if pipe <= 8 && x+nt <= 111 {
                        c = 0x75839d
                        if y >= 7 { c = 0xc3d3e5 }
                        if pipe <= 4 { c = 0x060c16 }
                    }
                }

                // Rolled arches in the flared wings, deep dark wheel wells.
                if dx <= 13 && u <= 12 {
                    if (rr <= 157 && y >= 10 || dx == 12 && y >= 5 && y < 10) && rr >= 130 && u >= 1 {
                        c = blue
                        if rr >= 148 { c = sky }
                        if rr <= 137 { c = deep }
                    }
                    if rr < 130 || (y <= 10 && dx <= 11) {
                        c = 0
                        if u >= 10 && y >= 4 { c = ink }
                    }
                }

                // Rounded performance tires, alternating shoulder tread and inset rims.
                if rr <= 110 && u >= 2 && u <= 10 {
                    c = 0x101727
                    if rr >= 91 {
                        c = 0x1b2538
                        if rr >= 100 && (x+y+u/2)%4 == 0 { c = 0x080f20 }
                        if rr >= 102 && (u == 2 || u == 10) { c = 0 }
                    }
                    if rr >= 66 && rr <= 75 && u == 2 { c = 0x253248 }
                    if rr <= 63 && u <= 5 {
                        c = 0
                        if u >= 4 {
                            c = 0x31425e
                            if (x+y)%3 == 0 { c = weave }
                            if x >= axle+4 && x <= axle+5 && dy <= 3 { c = ochre }
                            if rr >= 36 { c = ink }
                        }
                        if rr >= 48 {
                            c = 0x738ba9
                            if y >= 10 { c = 0xc4d8ef }
                        }
                        if rr >= 41 && rr < 48 { c = weave }
                    }
                }

                // Five forked spokes, machined faces and a butter-yellow center lock.
                if rr <= 53 && u >= 1 && u <= 3 {
                    var spoke uint64
                    if y >= 10 {
                        if (dx == 0 && dy <= 5) || (dx == 1 && dy >= 5) { spoke = 1 }
                        if dy == 1 && dx >= 2 { spoke = 1 }
                        if dy == 2 && dx >= 4 && dx <= 5 { spoke = 1 }
                        if dy == 3 && dx >= 5 { spoke = 1 }
                    } else {
                        if dy == 2 && dx >= 1 && dx <= 2 { spoke = 1 }
                        if dy == 3 && dx >= 2 && dx <= 3 { spoke = 1 }
                        if dy == 4 && dx >= 3 && dx <= 5 { spoke = 1 }
                        if dy >= 5 && (dx == 3 || dx == 5) { spoke = 1 }
                    }
                    if spoke == 1 {
                        c = 0x859eba
                        if u == 1 { c = 0xdce8f2 }
                        if u == 1 && x > axle && dy >= 2 { c = 0xb6c9e4 }
                    }
                    if rr <= 5 { c = edge }
                    if rr <= 2 { c = butter }
                    if rr == 0 { c = ink }
                }
                voxels[index] = c
                index++
            }
        }
    }
    buf := unsafe.Slice((*byte)(unsafe.Pointer(&voxels[0])),len(voxels)*8)
    if n,err:=os.Stdout.Write(buf); err!=nil || n!=len(buf) { os.Exit(1) }
}

