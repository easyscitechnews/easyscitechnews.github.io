"""Original drawings for the stories. Each story gets a picture that matches its words."""
import re, zlib
N, B, T, R, O, Y, W = "#0b2c43", "#1b5e80", "#46b3ae", "#c43d1c", "#f7a12b", "#ffe27a", "#ffffff"
G = "#d8e8ef"
def c(x, y, r, f, e=""): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {e}/>'
def r(x, y, w, h, f, q=0, e=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{q}" fill="{f}" {e}/>'
def p(d, f, e=""): return f'<path d="{d}" fill="{f}" {e}/>'
def l(d, s, w=6, e=""): return f'<path d="{d}" fill="none" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {e}/>'
def el(x, y, a, b, f, e=""): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" {e}/>'
def ring(x, y, a, b, s, w, e=""): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="none" stroke="{s}" stroke-width="{w}" {e}/>'
def star(x, y, s, f): return p(f"M{x} {y-s}Q{x+s*.18} {y-s*.18} {x+s} {y}Q{x+s*.18} {y+s*.18} {x} {y+s}Q{x-s*.18} {y+s*.18} {x-s} {y}Q{x-s*.18} {y-s*.18} {x} {y-s}z", f)
def rot(a, x, y): return f'transform="rotate({a} {x} {y})"'
STARS = "".join(c(x, y, s, W) for x, y, s in [(28,30,2),(70,62,1.5),(112,22,2),(210,26,1.5),(262,52,2),(300,24,2.5),(292,108,1.5),(24,112,2),(56,150,1.5),(246,152,2)])

ART = {   # name: (background colours, drawing)
"planet": ([N,B,R], STARS + c(160,92,50,O) + p("M112 80q48 16 96 0l2 14q-50 16-100 0z",Y) + p("M118 118q42 12 84 0l-9 12q-33 8-66 0z",R) + ring(160,92,92,20,W,7,rot(-16,160,92)) + p("M110.500 86a50 50 0 0 1 99 0l-1 8q-48-16-97 0z",O,rot(-16,160,92))),
"moon": ([N,B], STARS + c(236,54,24,T) + p("M218 46q14-14 26 0t12 14q-8 18-24 16-2-14-14-14z",Y) + p("M0 142q80-34 160-22t160 12v48H0z",G) + el(66,154,22,7,"#a9bcc6") + el(196,146,30,8,"#a9bcc6") + el(270,162,16,5,"#a9bcc6") + r(112,64,4,66,W) + p("M116 64h44v28h-44z",R)),
"mars": ([O,Y], c(258,46,20,W) + p("M0 128q70-26 150-10t170-8v70H0z",R) + p("M20 122l44-46 40 46z",R) + l("M116 134h88M130 134v-20h60v20",N,7) + r(118,96,86,20,W,4) + l("M184 96V66",N,6) + r(168,50,34,18,N,4) + c(178,59,5,T) + c(192,59,5,T) + "".join(c(x,146,14,N)+c(x,146,5,G) for x in (124,160,196))),
"telescope": ([N,B], STARS + '<g transform="rotate(-24 160 90)">' + r(92,64,120,52,G,6) + r(204,58,18,64,T,4) + r(76,72,20,36,O,4) + r(128,24,44,34,Y) + r(128,122,44,34,Y) + l("M150 24v34M150 122v34M128 41h44M128 139h44",N,3) + "</g>"),
"observatory": ([B,N], STARS + p("M40 180q120-60 240 0z",T) + r(108,102,104,50,W) + p("M108 102a52 52 0 0 1 104 0z",G) + p("M150 51l24 0 14 51h-24z",N) + l("M176 66l34-40",Y,10) + r(148,122,24,30,N)),
"blackhole": ([N,R], STARS + el(160,92,124,26,O) + el(160,92,98,18,Y) + c(160,90,46,"#04121c") + ring(160,90,49,49,Y,6) + p("M62 92a98 18 0 0 0 196 0l26 0a124 28 0 0 1-248 0z",O)),
"galaxy": ([N,B], STARS + '<g transform="rotate(-20 160 90)">' + l("M160 90c30-30 80-10 76 16s-70 46-130 24",T,14) + l("M160 90c-30 30-80 10-76-16s70-46 130-24",O,14) + el(160,90,34,24,Y) + c(160,90,11,W) + "</g>"),
"rocket": ([B,T,N], '<g transform="rotate(28 160 90)">' + p("M160 14c30 26 32 62 26 104h-52c-6-42-4-78 26-104z",W) + p("M160 14c12 10 19 22 23 34h-46c4-12 11-24 23-34z",R) + c(160,74,13,B) + c(160,74,7,Y) + p("M134 90l-24 34 26-4zM186 90l24 34-26-4z",R) + p("M144 122h32q-2 28-16 44-14-16-16-44z",O) + p("M152 122h16q-1 16-8 26-7-10-8-26z",Y) + "</g>" + c(40,160,26,G) + c(74,170,20,W) + c(14,172,20,W)),
"eclipse": ([N,R], "".join(l(f"M160 90L{160+x} {90+y}",O,5) for x,y in ((90,0),(-90,0),(0,78),(0,-78),(68,58),(-68,58),(68,-58),(-68,-58))) + c(160,90,60,O) + c(160,90,53,Y) + c(163,88,47,"#04121c")),
"comet": ([N,B], STARS + p("M210 112L30 20l150 116z",T) + p("M212 116L78 34l112 98z",Y) + c(204,122,27,W) + c(196,116,6,G) + c(212,130,8,G)),
"satellite": ([B,N], STARS + p("M0 180a240 110 0 0 1 320 0z",T) + '<g transform="rotate(-18 160 74)">' + r(136,50,48,48,O,5) + r(56,58,70,32,Y) + r(194,58,70,32,Y) + l("M126 74h10M184 74h10M79 58v32M102 58v32M217 58v32M240 58v32M160 50V30",N,3) + c(160,26,8,W) + "</g>"),
"chat": ([T,O,Y], p("M44 34h136q12 0 12 12v52q0 12-12 12H92l-26 24v-24H44q-12 0-12-12V46q0-12 12-12z",N) + r(54,54,104,8,W,4) + r(54,72,78,8,T,4) + p("M160 84h112q12 0 12 12v38q0 12-12 12h-10v22l-26-22h-76q-12 0-12-12V96q0-12 12-12z",W) + star(198,115,17,R) + star(230,115,11,O) + star(254,115,8,B)),
"network": ([N,B], l("M60 48L130 34M60 48L130 90M60 48L130 146M60 132L130 34M60 132L130 90M60 132L130 146M130 34L200 60M130 90L200 60M130 146L200 60M130 34L200 122M130 90L200 122M130 146L200 122M200 60L268 90M200 122L268 90","#5b8ba3",3) + c(60,48,14,Y)+c(60,132,14,Y)+c(130,34,14,T)+c(130,90,14,T)+c(130,146,14,T)+c(200,60,14,O)+c(200,122,14,O)+c(268,90,20,W)+star(268,90,13,R)),
"robot": ([O,T,Y], l("M160 46V24",N,6) + c(160,20,9,R) + r(98,44,124,88,W,20) + r(114,62,92,40,N,16) + c(140,82,9,Y) + c(180,82,9,Y) + l("M142 116q18 10 36 0",N,5) + r(82,72,16,32,R,6) + r(222,72,16,32,R,6) + p("M112 180q0-38 48-38t48 38z",B)),
"checklist": ([B,R], r(86,22,148,140,W,10) + r(128,12,64,22,Y,8) + "".join(l(f"M106 {y}l8 8 14-16",T,6)+r(142,y-3,f_,8,G,4) for y,f_ in ((58,70),(88,56))) + star(118,130,15,O) + r(142,126,64,8,N,4)),
"heart": ([Y,T,W], p("M160 158C96 112 74 86 84 54c10-30 52-34 76 0 24-34 66-30 76 0 10 32-12 58-76 104z",R) + l("M40 94h72l14-30 20 58 18-42 10 14h106",N if 0 else W,7) + l("M40 94h50M234 94h46",N,7)),
"dna": ([N,B,T], l("M70 50q22 40 0 80M100 50h0",N,0) + "".join(l(f"M{x} {90-h}V{90+h}",Y if i%2 else O,6) for i,(x,h) in enumerate(((52,24),(72,38),(92,38),(112,24),(152,24),(172,38),(192,38),(212,24),(252,24),(272,38)))) + l("M32 90C52 30 112 30 132 90S212 150 232 90 280 44 300 60",W,9) + l("M32 90C52 150 112 150 132 90S212 30 232 90 280 136 300 120",R,9)),
"pill": ([Y,T,O], '<g transform="rotate(-30 150 90)">' + r(74,62,152,56,W,28) + p("M150 62h48a28 28 0 0 1 0 56h-48z",R) + r(96,72,40,8,G,4) + "</g>" + c(246,132,24,N) + l("M232 132h28",W,5) + c(66,42,16,B) + l("M57 42h18",W,4)),
"brain": ([Y,O,T], p("M108 180v-30q-34-20-34-64 0-66 74-66 72 0 76 62l18 30q2 6-6 7h-12v22q0 14-16 14h-20v25z",N) + p("M118 62q8-22 30-18 20-10 32 8 18 6 14 24 4 20-18 24-14 14-30 4-24 4-28-14-12-14 0-28z","#ff9a78") + l("M148 46v56M130 66q12 2 12 12M176 64q-14 0-16 12M126 86h12M182 86h-14",R,4)),
"microscope": ([T,Y,O], r(84,152,152,14,N,6) + l("M190 152q34-30 14-72",N,14) + '<g transform="rotate(-24 160 70)">' + r(146,18,30,76,W,6) + r(150,8,22,14,R,4) + r(152,92,18,16,B,3) + "</g>" + r(110,122,78,9,N,4) + el(154,120,16,4,R)),
"cells": ([B,N,R], c(112,84,52,"#ff9a78") + c(112,84,44,Y) + c(120,80,18,R) + c(90,104,6,O) + c(94,66,5,O) + c(214,106,42,"#8ad3cf") + c(214,106,34,W) + c(208,110,14,T) + c(244,34,18,O) + c(244,34,7,N) + c(38,146,14,T) + c(38,146,5,N)),
"syringe": ([T,Y,B], '<g transform="rotate(-32 160 90)">' + r(92,70,112,40,W,5) + r(92,70,64,40,R,5) + r(204,80,18,20,N) + l("M222 90h54",N,4) + l("M92 90H58M58 72v36",N,8) + l("M120 70v12M140 70v12M160 70v12M180 70v12",N,3) + "</g>"),
"food": ([Y,T,O], p("M66 86h188q-4 62-66 62h-56q-62 0-66-62z",W) + p("M128 148h64l6 14h-76z",G) + c(108,72,24,R) + c(150,62,28,"#5a9e4b") + c(194,70,25,O) + c(228,76,15,R) + p("M150 34q2-20 20-22 0 18-20 22z","#2f6b34") + r(58,82,204,10,N,5)),
"wind": ([T,Y,B], c(262,40,22,W) + p("M0 142q90-34 180-10t140-4v52H0z","#2f6b34") + "".join(l(f"M{x} {y}V{b_}",W,7) + "".join(p(f"M{x} {y}q{s*.12} {-s*.6} 0 {-s}q{-s*.14} {s*.5} 0 {s}z",W,rot(a,x,y)+f' stroke="{W}" stroke-width="5"') for a in (10,130,250)) + c(x,y,6,R) for x,y,b_,s in ((108,62,148,50),(204,82,144,38)))),
"solar": ([Y,O,T], c(250,44,26,R) + "".join(l(f"M250 44L{250+x} {44+y}",R,5) for x,y in ((-40,0),(40,0),(0,40),(28,28),(-28,28),(0,-38))) + p("M66 78h132l26 62H40z",N) + l("M56 99h154M48 119h168M99 78l-14 62M132 78v62M165 78l16 62",T,4) + r(124,140,16,40,N)),
"battery": ([N,B,T], r(70,50,166,84,W,12) + r(236,74,16,36,W,4) + r(82,62,142,60,N,6) + r(88,68,40,48,O,3) + r(134,68,40,48,Y,3) + p("M170 34l-46 66h30l-14 52 52-70h-32z",R,f'stroke="{W}" stroke-width="5"')),
"fusion": ([N,R], ring(160,90,96,58,T,20) + ring(160,90,96,58,B,6) + c(160,90,30,O) + c(160,90,19,Y) + "".join(l(f"M{160+x*.42} {90+y*.42}L{160+x*.62} {90+y*.62}",Y,5) for x,y in ((96,0),(-96,0),(0,86),(0,-86),(66,58),(-66,58),(66,-58),(-66,-58)))),
"power": ([O,Y,T], r(30,96,92,64,N) + r(44,56,18,42,N) + r(84,44,18,54,N) + c(56,40,12,W) + c(70,30,14,W) + c(98,26,12,W) + "".join(r(x,112,14,14,Y) for x in (44,70,96)) + l("M196 160l22-120 22 120M182 66h72M190 90h56M205 112l28 24M231 112l-28 24",N,6) + l("M122 84q36 14 60-18M254 66q30 20 66 4",N,3) + r(0,158,320,22,B)),
"ice": ([B,T,N], p("M96 104l34-60 24 22 24-40 48 78z",W) + p("M178 26l48 78h-38z",G) + p("M130 44l-12 60H96z",G) + r(0,104,320,76,B) + p("M88 108h146l-34 46-40 14-46-20z","#5fa9c4") + l("M10 118q14-10 28 0t28 0M250 122q14-10 28 0t28 0",W,4)),
"waves": ([Y,O,W], c(238,54,30,R) + p("M0 96q40-34 80 0t80 0 80 0 80 0v84H0z",T) + p("M0 122q40-30 80 0t80 0 80 0 80 0v58H0z",B) + p("M0 148q40-26 80 0t80 0 80 0 80 0v32H0z",N) + r(56,42,50,40,W) + p("M46 46l35-28 35 28z",R) + r(74,58,14,24,N)),
"earth": ([N,B,O], STARS + c(160,90,66,B if 0 else "#2f8fb5") + p("M116 52q24-22 44-14l-4 22-22 10 4 18-20 12-20-6q0-26 18-42z","#7cc04b") + p("M172 74l32-14q20 14 20 40l-22 32-18-4-4-26-14-10z","#7cc04b") + p("M130 118l20 6-4 24-14-4z","#7cc04b") + ring(160,90,74,74,G,3)),
"lock": ([T,O,R,B], p("M160 16l70 24v48q0 52-70 78-70-26-70-78V40z",N) + l("M140 84V68a20 20 0 0 1 40 0v16",W,9) + r(126,82,68,48,Y,8) + c(160,102,8,N) + r(157,104,6,14,N,2)),
"card": ([Y,T,O], '<g transform="rotate(-10 160 90)">' + r(66,40,176,104,N,12) + r(66,60,176,20,R) + r(82,98,36,24,Y,4) + r(130,104,76,9,G,4) + "</g>" + l("M206 126V108a16 16 0 0 1 28 0" if 0 else "M214 122v-12a15 15 0 0 1 30 0v12",W,0) + c(240,130,30,R) + l("M240 114v18",W,8) + c(240,146,5,W)),
"phone": ([O,Y,B], r(112,10,96,162,N,14) + r(120,24,80,130,W,4) + p("M160 46l34 58h-68z",R) + l("M160 66v18",W,7) + c(160,95,4,W) + r(132,116,56,8,G,4) + r(140,132,40,12,T,6)),
"bug": ([R,N,T], r(56,30,208,120,W,10) + r(56,30,208,22,G,10) + "".join(c(x,41,5,f) for x,f in ((72,R),(88,O),(104,T))) + l("M126 82l-22-12M122 102h-26M126 120l-20 14M194 82l22-12M198 102h26M194 120l20 14",N,6) + el(160,104,34,36,N) + c(160,70,15,N) + l("M160 76v62",O,4) + c(148,98,5,O) + c(172,98,5,O) + c(148,118,5,O) + c(172,118,5,O)),
"money": ([T,B,Y], r(54,52,180,92,"#2f6b34",8) + r(64,62,160,72,"#7cc04b",4) + c(144,98,25,W) + l("M156 87q-24-9-24 3 0 7 12 8t12 9q0 11-24 3M144 80v36","#2f6b34",5) + c(244,128,26,O) + c(244,128,18,Y) + c(232,140,0,Y)),
"court": ([B,O,R], l("M160 30v116M116 150h88M92 48h136",W,8) + c(160,28,9,Y) + l("M92 48l-28 54h56zM228 48l-28 54h56z",W,4) + p("M58 102h68q-4 24-34 24t-34-24zM194 102h68q-4 24-34 24t-34-24z",Y)),
"glasses": ([Y,O,T], r(54,62,92,60,N,22) + r(174,62,92,60,N,22) + l("M146 82q14-14 28 0M54 80L24 66M266 80l30-14",N,9) + r(66,74,68,36,T,14) + r(186,74,68,36,T,14) + c(136,72,7,R) + l("M80 84l14 0M200 84h14",W,5)),
"chip": ([T,O,B], "".join(l(f"M{x} 26v128",N,7) for x in (124,148,172,196)) + "".join(l(f"M96 {y}h128",N,7) for y in (54,78,102,126)) + r(108,38,104,104,N,8) + r(124,54,72,72,Y,4) + r(140,70,40,40,R,3) + l("M20 78h50l20 0M20 126h30l20-0h20M300 54h-50l-26 0M300 102h-76",W,4)),
"server": ([B,T,O], "".join(r(x,28,62,128,N,6) + "".join(r(x+9,y,44,14,"#2a5570",2)+c(x+17,y+7,3,f) + c(x+27,y+7,3,Y) for y,f in ((40,T),(62,O),(84,T),(106,T),(128,R))) for x in (54,130,206)) + r(0,156,320,24,"#0a2233")),
"laptop": ([O,T,R], r(78,30,164,104,N,10) + r(88,40,144,84,W,3) + l("M118 66l-16 16 16 16M202 66l16 16-16 16M172 58l-24 48",B,7) + p("M56 134h208l14 18q0 6-8 6H50q-8 0-8-6z",G) + r(136,134,48,7,N,3)),
"hologram": ([N,B], p("M104 146L60 26h200l-44 120z","#1f6f86") + r(92,146,136,16,O,8) + c(160,66,22,Y) + p("M118 130q0-36 42-36t42 36z",Y) + l("M74 50h172M84 78h152M94 106h132",T,2)),
"startup": ([T,Y,N], "".join(r(x,150-h,32,h,f,3) for x,h,f in ((60,34,B),(104,56,O),(148,80,R),(192,108,W))) + l("M58 98l52-26 44-24 74-30M200 14l30 3-8 28",O if 0 else "#5fa9c4",8) + r(40,150,240,8,G,4)),
"dog": ([Y,T,O], p("M118 62q-34-6-38 36 0 20 18 22l20-26zM202 62q34-6 38 36 0 20-18 22l-20-26z","#7a4a2a") + p("M160 36q52 0 52 62 0 48-52 54-52-6-52-54 0-62 52-62z","#c98a4e") + c(138,88,7,N) + c(182,88,7,N) + el(160,118,26,21,W) + el(160,108,12,8,N) + l("M160 116v10q-10 8-16 0M160 126q10 8 16 0",N,4) + r(118,144,84,12,R,6) + c(160,160,9,Y)),
"atom": ([N,R,B], ring(160,90,104,34,T,6) + ring(160,90,104,34,O,6,rot(60,160,90)) + ring(160,90,104,34,W,6,rot(120,160,90)) + c(160,90,17,Y) + c(264,90,9,W) + c(108,0,0,W) + c(212,180,0,W) + c(110,14,0,W)),
"flask": ([Y,O,T], p("M136 24h48v44l44 82q6 14-10 14H102q-16 0-10-14l44-82z",W) + p("M116 110h88l24 42q4 12-10 12H102q-14 0-10-12z",R) + r(128,18,64,12,N,5) + c(140,136,8,Y) + c(166,126,5,Y) + c(182,146,7,O) + c(156,96,5,R) + c(168,80,4,R)),
"whale": ([T,Y,O], p("M50 98q24-54 104-46 58 6 78 44 18 2 20-26l-18-22q24-4 32 10 14-14 32-6-6 24-28 26-6 60-58 64H122q-60 0-72-44z",B) + p("M54 110q40 22 130 12 0 24-62 20-50 0-68-32z",W) + c(94,88,5,W) + l("M116 40V24q-2-10-14-8M116 24q2-10 14-8",W,6) + p("M0 142q40-18 80 0t80 0 80 0 80 0v38H0z",N)),
"elephant": ([Y,T,O], p("M110 62q6-32 60-32 72 0 80 60v66h-32v-36h-46v36h-32v-40q-20 4-34-6 0 26-10 38-14 12-30 4l2-12q12 4 16-6 6-16 6-42 0-20 20-30z","#6d8896") + p("M128 58q38-10 42 24-6 34-34 26-20-22-8-50z","#8ea6b2") + c(112,78,5,N) + l("M104 100q-14 12-24 6",W,7) + r(0,154,320,26,"#5a9e4b")),
"bee": ([T,"#8fd6ee",W], el(142,54,34,24,W,rot(30,142,54)+f' stroke="{N}" stroke-width="3"') + el(190,50,34,24,W,rot(-24,190,50)+f' stroke="{N}" stroke-width="3"') + el(166,102,64,38,O) + p("M136 68h16v68h-16zM170 64h16v75h-16zM202 72l14 8v44l-14 8z",N) + c(100,94,24,N) + c(92,90,5,W) + l("M92 72q-6-20-20-20M106 70q2-18 16-24",N,4)),
"feather": ([B,R,Y], l("M70 164Q150 110 240 24",W,6) + p("M92 146q-8-66 52-100 42-22 104-28-4 58-34 88-40 44-122 40z",T) + l("M92 148Q160 100 236 28M130 118l-6-36M152 100l-4-42M176 80l0-40M134 116l44 12M158 96l48 8M182 74l42 0",N,4)),
"leaf": ([Y,O,W], p("M70 140Q50 40 250 24 260 150 130 152 96 152 70 140z","#5a9e4b") + l("M46 166Q120 110 222 48M108 122l-6-40M140 100l-4-44M118 118l58 14M152 92l62 8","#2f6b34",6)),
"tree": (["#8fd6ee",Y,O], r(0,146,320,34,"#5a9e4b") + r(148,96,24,62,"#7a4a2a") + c(160,66,42,"#2f6b34") + c(122,84,30,"#3f8641") + c(200,82,32,"#3f8641") + p("M40 146l26-66 26 66zM238 146l24-58 24 58z","#2f6b34")),
"reef": ([B,"#2f8fb5"], p("M0 148q80-24 160 0t160-4v36H0z",Y) + l("M60 150V96M60 124l-20-18M60 112l20-18M260 150V88M260 122l-22-18M260 108l20-16",R,11) + l("M110 150q-14-24 0-44t0-40M214 148q12-20 0-38t0-34","#7cc04b",7) + p("M132 82q30-30 64 0l22-16v36l-22-14q-34 26-64-6z",O) + p("M156 66h12v36h-12z",W) + c(146,80,4,N) + c(118,42,6,W) + c(128,24,4,W)),
"ear": ([O,T,Y], p("M130 150q-22-6-20-46-16-78 50-78 54 2 50 52-4 26-26 36-6 40-32 40-12 0-22-4z","#e9b48c") + l("M134 86q-2-36 26-36 26 2 22 28-4 14-18 18-12 6-10 22",R,7) + l("M232 60q16 30 0 60M254 44q26 46 0 92",N,7) + l("M84 60q-16 30 0 60M62 44q-26 46 0 92",N,7)),
"worm": ([Y,T,"#7cc04b"], r(0,128,320,52,"#7a4a2a") + l("M60 112q30-60 62-6t60-2 56-20","#ff9a78",24) + l("M84 84l12 14M108 86l-10 12M148 108l6-18M184 88l14 14M214 82l10 14",R,4) + c(242,80,4,N) + c(250,86,0,N)),
"tv": ([O,T,Y], r(76,46,168,106,"#7a4a2a",14) + r(90,58,112,80,G,14) + c(222,78,8,Y) + c(222,104,8,Y) + l("M160 46L122 14M160 46l42-34",N,5) + star(146,98,24,N) + r(96,152,14,18,N) + r(210,152,14,18,N)),
"building": (["#8fd6ee",O,Y], p("M70 70l90-46 90 46z",R) + r(70,70,180,14,W) + "".join(r(x,84,20,58,W) for x in (82,122,178,218)) + r(150,92,20,50,N) + r(58,142,204,12,W) + r(46,154,228,12,G) + r(0,166,320,14,"#5a9e4b")),
"calendar": ([T,O,B], r(82,32,156,128,W,10) + p("M82 62V42q0-10 10-10h136q10 0 10 10v20z",R) + l("M118 22v20M202 22v20",N,8) + "".join(r(x,y,20,16,(Y if (x,y)==(170,102) else G),3) for y in (76,102,128) for x in (98,134,170,206)) + star(180,110,17,O)),
"motor": ([T,Y,O], r(70,58,112,76,N,12) + "".join(r(x,64,6,64,"#2a5570") for x in (88,104,120,136,152)) + r(104,40,44,20,R,4) + r(82,134,24,14,N) + r(146,134,24,14,N) + r(182,88,26,16,G) + c(236,96,34,W) + "".join(r(230,54,12,16,W,2,rot(a,236,96)) for a in range(0,360,45)) + c(236,96,13,N) + l("M54 70q-14 26 0 52M38 60q-20 36 0 72",R,7) + r(40,148,240,10,N,3)),
"medal": ([B,T,R], p("M118 10h30l24 66-24 10zM202 10h-30l-24 66 24 10z",R if 0 else W) + c(160,114,46,O) + c(160,114,36,Y) + star(160,114,24,R)),
}

RULES = [(re.compile(k, re.I), v.split()) for k, v in [
 (r"black hole|gravitational", "blackhole"), (r"eclipse", "eclipse"), (r"\bcomet|asteroid|apophis|tianwen", "comet"), (r"\bmars\b|curiosity|rover\b", "mars"),
 (r"galax|milky way|dark energy|universe|red dot", "galaxy telescope"), (r"star form|star cluster|nebula|million stars|\bstar\b", "telescope observatory galaxy"),
 (r"south pole telescope|observatory|rubin", "observatory"), (r"telescope|hubble|webb\b", "telescope observatory"), (r"\bmoon\b|lunar|artemis", "moon rocket"), (r"sputnik|satellite|orbital", "satellite"),
 (r"rocket|launch|astronaut|human in space|gagarin", "rocket"), (r"planet|jupiter|titan\b|saturn|exoplanet", "planet"),
 (r"credit card|card-skim|\bcard\b|skimmer", "card"), (r"\bcourt\b|lawsuit|\bsettle|\blaw\b|regulat|states secure", "court"), (r"glasses", "glasses"),
 (r"coinbase|fraud|crypto|\$\d|funds|loan", "money"), (r"iphone|ipad|\bios\b|airdrop|handheld|mobile", "phone"), (r"backdoor|malware|\bbug\b|flaw|worm that|virus\b", "bug"),
 (r"hack|security|breach|encrypt|secret codes|privacy|cyber", "lock server"),
 (r"dog\b|pet\b|sheep", "dog"), (r"robot", "robot"), (r"data center|cloud|cooling", "server"), (r"to-do|errand|agent", "checklist robot"), (r"coding|computer clock|linux", "laptop"),
 (r"neural|network|old idea|transformer|singularity", "network"), (r"\bGo\b.*champion|alphago", "network"), (r"chatgpt|chatbot|poet|consciousness|minds", "chat"), (r"chip|transistor|memory|gadget", "chip"),
 (r"fusion|nuclear|atom\b", "fusion atom"), (r"geothermal|power plant|energy", "power"), (r"batter|lithium", "battery"), (r"solar", "solar"), (r"net.zero|\bCOP\d+|carbon", "wind building"),
 (r"ozone|climate|population", "earth"), (r"whale", "whale"), (r"greenland|\bice\b|antarctic|arctic\b", "ice"), (r"tsunami|rising seas|higher seas|swallowing", "waves"), (r"reef|\bfish\b|ocean|seafood", "reef"), (r"hydrogen|suitcase", "battery"),
 (r"heart|blood pressure|statin", "heart"), (r"synaps|brain|alzheimer|dementia|memory loss", "brain"), (r"genome|\bdna\b|crispr|gene\b", "dna"), (r"vaccin|smallpox", "syringe"),
 (r"ozempic|medicine|drug|penicillin", "pill"), (r"fiber|diet|food|sugar|\bfat\b", "food"), (r"cancer|cell|bacteria|protein", "cells microscope"),
 (r"\bbees?\b", "bee"), (r"elephant", "elephant"), (r"dinosaur|feather|owl", "feather"), (r"\bhear\b|\bears\b|cochlear", "ear"), (r"worm", "worm"), (r"wood|forest", "tree"), (r"chemical|glow", "flask"),
 (r"hologram|virtual reality|vision", "hologram"), (r"\btv\b|video", "tv"), (r"unicorn|startup|partners|maker", "startup"), (r"nobel|prize", "medal"), (r"web\b|internet", "laptop"), (r"\byear\b|look back", "calendar"), (r"higgs|particle", "atom")]]
FALL = {"AI": "chat network robot checklist laptop", "Space": "planet telescope rocket satellite galaxy observatory", "Health": "heart cells pill microscope dna",
        "Climate and energy": "wind solar earth battery power leaf", "Internet and security": "lock laptop server phone bug", "Technology": "chip laptop robot phone hologram startup", "Science": "flask atom microscope leaf earth"}

class Pictures:
    """Chooses pictures for one page and remembers them, so neighbours do not look the same."""
    def __init__(self): self.last, self.used = [], {}
    def pick(self, title, topic):
        opts = next((v for rx, v in RULES if rx.search(title)), [])
        fresh = [o for o in opts if o not in self.last[-4:]]
        fall = [o for o in FALL.get(topic, FALL["Science"]).split() if o not in self.last[-4:]]
        name = fresh[0] if fresh else min(fall or opts, key=lambda o: self.used.get(o, 0))
        self.last.append(name); self.used[name] = self.used.get(name, 0) + 1
        return name
    def svg(self, title, topic, avoid=""):
        n = self.pick(title, topic); bgs = [b for b in ART[n][0] if b != avoid]
        bg = bgs[(zlib.crc32(title.encode()) + self.used[n]) % len(bgs)]
        return f'<svg class="pic" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="background:{bg}"><use href="#art-{n}"/></svg>'
    def named(self, n):
        self.used[n] = 1
        return f'<svg class="pic" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="background:{ART[n][0][0]}"><use href="#art-{n}"/></svg>'
    def whole(self, n):
        return f'<svg class="pic" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="background:{ART[n][0][-1]}">{ART[n][1]}</svg>'
    def sheet(self, prefix=""):
        return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + "".join(f'<symbol id="art-{n}" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice">{ART[n][1]}</symbol>' for n in sorted(self.used)) + "</defs></svg>") if self.used else ""
