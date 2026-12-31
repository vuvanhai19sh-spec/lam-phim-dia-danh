"""Every fault that once reached the owner, as a case the gate must catch.  python test_gate.py"""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
import cv2, numpy as np
import blend as BL, check as C, colour as K, content as CO, frame as W, gate as g, opening as O, rewind as RW, speech as SP, timing as T

LINE = [dict(id="01", text="a", t0=0, t1=9)]
def film(n=4):
    S = [dict(n=i, line="01", clip=f"S{i:02d}", file=f"c{i}", src=f"c{i}.mp4", source_in=1.0, speed=1, crop=None, frames=147, t0=(i - 1) * 4.9, stab=None) for i in range(1, n + 1)]
    N = [dict(no=i, group=f"g{i}", size=("Toàn", "Trung", "Cận")[i % 3], drone=False, info=f"{'abcdefgh'[i] * 9} {i}") for i in range(1, n + 1)]
    F = dict(clips={f"c{i}": dict(place="porto", time="day", proof="landmark: x", view=f"spot {i}") for i in range(1, n + 1)}, need={"*": ["porto"]}, limits={"bridge": 1}, scenes={})
    R = {f"S{i:02d}": dict(url=f"https://x/video/{10000 + i}/", license_url="y", license="Pexels License") for i in range(1, n + 1)}
    C = {g.sig(s): dict(have=99, need=90, cuts=[], motion=[[0, 0]] * 8, px=1920, light=90) for s in S}
    P = {(a, b): .5 for a in range(1, n + 1) for b in range(a + 1, n + 1)}
    return S, N, F, R, P, {}, C
def codes(x):
    S, N, F, R, P, V, C = x; return {c for c, _, _ in g.story(S, N, F, R, P, V, {g.sig(s): C.get(g.sig(s)) or next(iter(C.values())) for s in S}, LINE)}

class Gate(unittest.TestCase):
    def hit(self, code, change):
        x = film(); self.assertEqual(codes(x), set()); change(*x); self.assertIn(code, codes(x))
    def motion(self, C, S, n, v): C[g.sig(S[n - 1])]["motion"] = [v] * 8
    def test_film8_roofs_and_film9_ending_on_the_wrong_bank(self): self.hit("WRONG_PLACE", lambda S, N, F, *_: F["clips"]["c4"].update(place="gaia"))
    def test_film9_christmas_lights_after_june_festival(self): self.hit("SEASON", lambda S, N, F, *_: (F["clips"]["c3"].update(season="winter"), F["scenes"].update(night=dict(lines=["01", "01"], season="summer"))))
    def test_film8_market_scene_left_the_market(self): self.hit("SCENE_BROKEN", lambda S, N, F, *_: (F["clips"]["c3"].update(spot="station"), F["scenes"].update(market=dict(lines=["01", "01"], spot="market"))))
    def walk(self, *z, route=("far", "gate", "street", "sea")):
        S = [dict(n=i, file=f"c{i}") for i in range(1, len(z) + 1)]; F = dict(opening=0, route=list(route), clips={f"c{i}": dict(zone=a, light=b) for i, (a, b) in enumerate(z, 1)}); return {c for c, _, _ in g.route(S, [], F)}
    def test_film16_the_walk_jumped_about(self):      # bridge, far away, roofs, spire, far away again, gate; gold, blue and grey light by turns
        ok = [("far", "gold"), ("far", "gold"), ("gate", "blue"), ("gate", "none"), ("street", "blue"), ("street", "inside"), ("sea", "grey"), ("sea", "grey")]
        self.assertEqual(self.walk(*ok), set())
        self.assertIn("ROUTE", self.walk(*ok[2:4], *ok[:2])); self.assertIn("HOP", self.walk(*ok[:3], *ok[4:]))
        self.assertIn("LIGHT", self.walk(("far", "gold"), ("far", "blue"))); self.assertIn("LIGHT", self.walk(*ok[:6], ("sea", "gold"), ("sea", "gold")))
        self.assertEqual(self.walk(*ok, route=()), {"NO_ROUTE"}); self.assertEqual(self.walk(("far", ""), ("far", "gold")), {"NO_ROUTE"})
        self.assertLessEqual({"NO_ROUTE", "ROUTE", "HOP", "LIGHT"}, g.HARD)
    def cover(self, *z, hold=6, opening=0):      # set, size, side, height, whole
        S = [dict(n=i, file=f"c{i}", t0=(i - 1) * 4.9, frames=147) for i in range(1, len(z) + 1)]; N = [dict(no=i, size=b[1]) for i, b in enumerate(z, 1)]
        F = dict(opening=opening, clips={f"c{i}": dict(set=a, side=c, height=d, whole=e) for i, (a, _, c, d, e) in enumerate(z, 1)}); return {c for c, _, _ in g.coverage(S, N, F, [dict(id="1", t0=0, t1=len(z) * 4.9 - hold)])}
    def test_film17_one_picture_per_sentence(self):      # the owner's plan: a subject is used up, wide to close, angles change, the whole film is one frame
        ok = [(f"s{k}", a, b, c, 0) for k in range(5) for a, b, c in (("Toàn", "top", "aerial"), ("Trung", ("front", "left", "right", "back", "low")[k], "eye"), ("Cận", "low", "ground"))]; ok = ok + [("s4", "Toàn", "back", "aerial", 1)]
        self.assertEqual(self.cover(*ok), set())
        self.assertIn("SET_SPLIT", self.cover(*ok, *ok[:3])); self.assertIn("SET_THIN", self.cover(*ok[:4], *ok[6:])); self.assertIn("SET_THIN", self.cover(*ok[:2], ("s0", "Trung", "back", "eye", 0), *ok[3:]))
        self.assertIn("SET_ORDER", self.cover(ok[0], ok[2], ("s0", "Toàn", "left", "eye", 0), ("s0", "Cận", "left", "eye", 0), *ok[3:])); self.assertIn("SAME_ANGLE", self.cover(ok[0], ok[0], *ok[1:]))
        self.assertIn("WHOLE", self.cover(*[(*x[:4], 1) for x in ok[:6]], *ok[6:])); self.assertIn("FEW_CLOSE", self.cover(*[(a, "Trung" if b == "Cận" else b, c, d, e) for a, b, c, d, e in ok]))
        self.assertIn("MANY_AERIAL", self.cover(*[(a, b, c, "aerial", e) for a, b, c, _, e in ok])); self.assertIn("NO_SET", self.cover(("", *ok[0][1:]), *ok[1:]))
        self.assertIn("FRAME", self.cover(*[(a, "Trung" if b == "Toàn" and i > 8 else b, c, d, e) for i, (a, b, c, d, e) in enumerate(ok)])); self.assertIn("FRAME", self.cover(*ok[:-1]))
        self.assertIn("END_HOLD", self.cover(*ok, hold=1.2)); self.assertIn("END_HOLD", self.cover(*ok, hold=11))
        self.assertLessEqual({"NO_SET", "SET_SPLIT", "SET_THIN", "SET_ORDER", "SAME_ANGLE", "WHOLE", "FEW_CLOSE", "MANY_AERIAL", "FRAME", "END_HOLD"}, g.HARD)
    def test_shaking_is_measured_in_slow_motion_too(self):      # below speed .39 the window was longer than the clip and every clip passed with 0.00
        import steady; r = np.random.default_rng(1); T = r.normal(0, .6, (53, 3)); T[0] = 0; self.assertGreater(steady.sway(T, 30 * .36), .2)
        with self.assertRaises(ValueError): steady.sway(T, 30 / .36)
    def test_far_from_the_air_is_not_wide_from_the_ground(self):      # JUMP_OUT counts four distances, so SET_THIN has to count the same four
        two = lambda h, w: self.cover(("s0", "Toàn", "front", "eye", 0), ("s0", "Toàn", "back", h, w)); self.assertNotIn("SET_THIN", two("aerial", 1)); self.assertIn("SET_THIN", two("ground", 1)); self.assertIn("SET_THIN", two("aerial", 0))
    def test_film2_night_back_to_day(self): self.hit("TIME_BACK", lambda S, N, F, *_: F["clips"]["c2"].update(time="night"))
    def test_film8_last_shot_played_backwards(self): self.hit("BACKWARDS", lambda S, N, F, *_: F["clips"]["c4"].update(backwards=True))
    def test_film8_pans_against_each_other(self): self.hit("PAN_REVERSED", lambda S, N, F, R, P, V, C: (self.motion(C, S, 2, [9, 0]), self.motion(C, S, 3, [-4, 0])))
    def test_film8_zoom_in_then_out(self): self.hit("ZOOM_REVERSED", lambda S, N, F, R, P, V, C: (self.motion(C, S, 2, [0, 14]), self.motion(C, S, 3, [0, -5])))
    def test_film11_sunlit_vines_into_a_dark_cellar(self):
        S, N, F, R, P, V, C = film(); q = lambda last: [c for c, n, _ in g.story(S, N, F, R, P, V, C, LINE, {i: ("day", [], None, (last if i == 2 else 40, last if i == 2 else 40)) for i in range(1, 5)}) if c == "BRIGHT_JUMP"]
        self.assertEqual(q(110), []); self.assertEqual(q(139), ["BRIGHT_JUMP"] * 2)
    def test_film9_camera_jerk(self): self.hit("WHIP", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(motion=[[1, 0]] * 7 + [[55, 0]]))
    def test_film9_source_two_frames_short(self): self.hit("SHORT_SOURCE", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(have=88))
    def test_tower_bridge_logo_in_the_first_shot(self):      # published with two marks that I had excused
        self.hit("LOGO", lambda S, N, F, *_: F["clips"]["c2"].update(logo="name in the sky")); self.assertIn("LOGO", g.HARD - g.SOFT["pre"])
        r = np.random.default_rng(5); big = cv2.normalize(cv2.GaussianBlur(r.integers(0, 255, (700, 1200, 3), np.uint8), (0, 0), 6), None, 30, 220, 32); go = [big[k * 9:k * 9 + 540, k * 14:k * 14 + 960].copy() for k in range(9)]
        self.assertEqual(g.mark.found(go), ""); self.assertEqual(g.mark.found([big[:540, :960]] * 9), "")      # moving without a mark; a tripod shot is left to the eye
        for p in go: cv2.putText(p, "SkySquid", (440, 40), 0, .7, (255, 255, 255), 2, cv2.LINE_AA)
        self.assertEqual(g.mark.found(go), "upper centre")
    def test_the_inner_part_of_a_clip_with_a_mark(self):      # owner 2026-12-28: "cut the inside, throw away the shell with the logo"
        m = g.mark; mk = dict(name="SkySquid", boxes=[[.46, .01, .54, .09], [.92, .88, 1, 1]]); cc = dict(license="Creative Commons Attribution", creator="SkySquid"); inner = [0, .11, .89]
        self.assertEqual(m.why_not(mk, inner, cc), "")
        for bad in ((mk, None, cc), (mk, [0, .05, .89], cc), (mk, [.1, .11, .89], cc), (mk, inner, dict(cc, license="All rights reserved")), (mk, inner, dict(cc, license="CC BY-ND 4.0")), (mk, inner, dict(cc, creator="")), ("name in the sky", inner, cc)): self.assertTrue(m.why_not(*bad), bad)
        self.assertEqual(m.window([0, .11, .89], 3840, 2160), (0, 237, 3417, 1922))
    def test_film8_grape_shot_hidden_cut(self): self.hit("SOURCE_CUT", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(cuts=[1]))
    def test_film9_same_hillside_twice(self): self.hit("LOOKALIKE", lambda S, N, F, R, P, *_: P.update({(1, 4): .896}))
    def test_film18_a_fade_to_black_is_no_shaking_camera(self):      # a tripod shot of the night wall "shook" by 6.5 % because of its fade
        r = np.random.default_rng(3); big = cv2.GaussianBlur(r.integers(0, 255, (460, 760), np.uint8), (0, 0), 3); big = cv2.normalize(big, None, 40, 250, 32); cut = lambda x, y: big[y:y + 360, x:x + 640]
        fade = lambda F: [np.clip(f * min(1, (147 - i) / 45) + r.normal(0, 1, f.shape), 0, 255).astype(np.uint8) for i, f in enumerate(F)]
        still = fade([cut(50, 50)] * 147); self.assertLess(g.wobble(g.lit(still), 30), .2); self.assertLess(len(g.lit(still)), 147)
        shaky = fade([cut(50 + int(q[0]), 50 + int(q[1])) for q in r.normal(0, 8, (147, 2)).clip(-49, 49)]); self.assertGreater(g.wobble(g.lit(shaky), 30), .2)
        self.assertEqual(len(g.lit([cut(50, 50)] * 147)), 147)
    def test_film21_many_points_on_one_spot_are_no_repeat(self):      # upper row: patched column and roof triangle; lower row: one wall filmed twice
        w = cv2.imdecode(np.fromfile(Path(__file__).with_name("samples") / "film21_false_and_true_repeat.png", np.uint8), 0); z = cv2.SIFT_create(900); P = [z.detectAndCompute(w[a:a + 360, b:b + 640], None) for a in (0, 360) for b in (0, 640)]
        self.assertLess(g.same_view(P[0], P[1]), 8); self.assertGreater(g.same_view(P[2], P[3]), 20)
    def test_film18_one_landmark_is_not_one_picture(self):      # 57 pairs of the Colosseum were called alike; true repeats of films 9 and 15 must still be found
        p = lambda x: [str(Path(__file__).with_name("samples") / f"{x}.png")]; same = lambda x: g.likeness(.9, g.layout(p(x + "_a"), p(x + "_b"))) >= .88
        self.assertTrue(same("film15_cable")); self.assertTrue(same("film9_night")); self.assertFalse(same("film15_arch"))
        self.assertGreater(g.layout(p("film15_cable_a"), p("film15_cable_a")), .99); self.assertEqual(g.likeness(.95, g.layout(p("film9_night_a"), p("missing"))), .95)
    def test_same_spot(self): self.hit("SAME_VIEW", lambda S, N, F, R, P, V, C: V.update({(1, 4): 80}))
    def test_film15_repeats_that_passed(self):      # points measured on the pairs the owner saw as repeats, and on two pairs that are different
        for v in (23, 24, 30, 38): self.hit("SAME_VIEW", lambda S, N, F, R, P, V, C: V.update({(1, 4): v}))
        x = film(); x[5].update({(1, 4): 17}); self.assertEqual(codes(x), set())
    def test_film15_one_camera_position_day_and_dusk(self): self.hit("SAME_SPOT", lambda S, N, F, *_: F["clips"]["c4"].update(view="Spot 1"))
    def test_film15_view_not_written(self): self.hit("NO_VIEW", lambda S, N, F, *_: F["clips"]["c2"].pop("view"))
    def test_film15_a_repeat_can_not_be_excused(self): self.assertTrue({"SAME_VIEW", "SAME_SPOT"} <= g.HARD - g.SOFT["pre"])
    def test_film2_bridge_again_and_again(self): self.hit("SUBJECT_BACK", lambda S, N, F, *_: [F["clips"][c].update(shows=["bridge"]) for c in ("c1", "c4")])
    def test_same_information(self): self.hit("SAME_INFO", lambda S, N, *_: N[3].update(info=N[0]["info"]))
    def test_neighbours_from_one_video(self): self.hit("SAME_VIDEO", lambda S, N, F, R, *_: R["S02"].update(url=R["S01"]["url"]))
    def test_film15_jump_cut_inside_one_scene(self):      # same sky and deck on both sides of the cut: the pictures stay alike
        r = np.random.default_rng(3); base = np.repeat(np.linspace(240, 60, 360)[:, None], 640, 1); d = np.kron(r.integers(-40, 40, (9, 16)), np.ones((40, 40))); a, b = (np.clip(base + k * d, 0, 255).astype(np.uint8) for k in (1, -.6))
        self.assertGreater(np.corrcoef(a.ravel(), b.ravel())[0, 1], .7); self.assertEqual(g.cuts(np.array([a] * 8 + [b] * 8)), [7])
    def test_burj_racing_clouds_are_no_cut_tip(self):      # the spire stands 30 of 1080 lines below the edge, the camera never moved
        x = cv2.imdecode(np.fromfile(Path(__file__).parent / "samples/burj_clouds.jpg", np.uint8), 0); F = [x[360 * (i // 3):360 * (i // 3 + 1), 640 * (i % 3):640 * (i % 3 + 1)] for i in range(9)]; s, w = dict(frames=147), dict(whole=True)
        self.assertTrue(any(g.tip_cut(y) for y in F)); self.assertEqual(g.top_cut(s, w, g.tips(F)), [])
        self.assertEqual(len(g.top_cut(s, w, g.tips([cv2.resize(y[24:, 21:619], (640, 360)) for y in F]))), 9)      # the same pictures without their upper edge: the tip is really gone
    def test_burj_a_cannon_shot_is_no_cut(self):      # the flash of the shot fills two pictures, then smoke hides half of the drawing; the camera never stopped
        x = cv2.imdecode(np.fromfile(Path(__file__).parent / "samples/burj_cannon.jpg", np.uint8), 0); F = np.array([x[108 * (i // 8):108 * (i // 8 + 1), 192 * (i % 8):192 * (i % 8 + 1)] for i in range(48)]); self.assertEqual(g.jumps(F), ([], [24, 25]))
        self.assertEqual([len(y) for y in g.around(F)], [25, 20]); other = np.array([y[:, ::-1] for y in F[27:]]); self.assertTrue(g.cuts(np.concatenate([F[:27], other])))      # another picture behind the same flash is a cut
        r = np.random.default_rng(1); a, b = (np.kron(r.integers(0, 200, (18, 32), np.uint8), np.ones((20, 20), np.uint8)) for _ in "ab"); w = np.full_like(a, 250); self.assertTrue(g.cuts(np.array([a] * 9 + [w] * 2 + [b] * 9))); self.assertEqual(g.cuts(np.array([a] * 9 + [w] * 2 + [a] * 9)), [])
    def test_same_seconds_twice(self): self.hit("REUSED_FRAMES", lambda S, *_: S[3].update(src="c1.mp4", source_in=2.0))
    def two(self, a, b):
        def f(S, N, F, R, *_): R["S01"].update(url="https://www.youtube.com/watch?v=abcdefghijk"); R["S04"].update(url="https://www.youtube.com/watch?v=abcdefghijk"); F["clips"]["c1"].update(a); F["clips"]["c4"].update(b)
        return f
    def test_film10_pieces_of_one_video_too_close(self): self.hit("NO_GAP", self.two(dict(origin=100), dict(origin=109)))
    def test_same_seconds_in_two_files(self): self.hit("REUSED_FRAMES", self.two(dict(origin=100), dict(origin=102)))
    def test_origin_unknown(self): self.hit("NO_ORIGIN", self.two({}, {}))
    def test_pieces_far_apart(self): x = film(); self.two(dict(origin=100), dict(origin=120))(*x); self.assertEqual(codes(x), set())
    def test_too_long(self): self.hit("LONG", lambda S, *_: S[1].update(frames=148))
    def test_shot_cut_short_to_fit_the_sentence(self): self.hit("BRIEF", lambda S, *_: S[1].update(frames=146)); self.assertIn("BRIEF", g.HARD)
    def test_sentence_runs_into_the_pictures_of_the_next(self): self.hit("LINE_SPILLS", lambda S, *_: [s.update(line="02") for s in S[1:]])
    def test_clock_every_shot_full_and_the_rest_a_pause(self):
        D = T.lay([dict(id=i, text="a") for i in ("01", "02", "03")], {"01": 3.2, "02": 9.2, "03": 4.6}, {"03": 1}); S, L = D["shots"], D["lines"]
        self.assertEqual([s["line"] for s in S], ["01", "02", "02", "03", "03", "03"]); self.assertEqual({s["frames"] for s in S}, {147}); self.assertEqual([round(s["t0"] * 30) for s in S], [147 * k for k in range(6)]); self.assertEqual(D["total"], 29.4)
        g_ = [b["t0"] - a["t1"] for a, b in zip(L, L[1:])]; self.assertTrue(all(x >= .49 for x in g_))
        self.assertTrue(all(q[0]["t0"] <= l["t0"] and l["t1"] <= q[-1]["t0"] + 4.9 for l in L for q in [[s for s in S if s["line"] == l["id"]]]))
    def test_clock_second_picture_comes_on_its_word(self):
        V = {"01": 1.5, "02": 3.6, "03": 1.5}; D = T.lay([dict(id=i, text="a") for i in V], V, {"02": 1}, {"02": 2.4}); self.assertAlmostEqual(D["lines"][1]["t0"] + 2.4, D["shots"][2]["t0"], 2)
        with self.assertRaisesRegex(ValueError, "line 02"): T.lay([dict(id=i, text="a") for i in V], V, {"02": 1}, {"02": -3})
    def test_clock_pauses_are_even_and_a_pair_stays_close(self):
        V = {k: 1.5 for k in "abcd"}; L = [dict(id=k, text="a") for k in V]; gap = lambda D: [b["t0"] - a["t1"] for a, b in zip(D["lines"], D["lines"][1:])]; q = gap(T.lay(L, V)); self.assertLess(max(q) - min(q), .9); r = gap(T.lay(L, V, tight=("c",))); self.assertLess(r[1], q[1] - .3)
    def test_flow_shares_a_shot_and_spreads_the_pauses(self):
        V = {"01": 3.2, "02": 1.2, "03": 1.4, "04": 9.0}; L = [dict(id=i, text="a") for i in V]; D = T.flow(L, V, [["01"], ["02", "03"], ["04"], ["04"], ["04"]], {"04": 3.0}, {"01": 1}); S, X = D["shots"], D["lines"]
        self.assertEqual([(s["line"], s["also"]) for s in S], [("01", []), ("02", ["03"]), ("04", []), ("04", []), ("04", [])]); self.assertAlmostEqual(X[3]["t0"] + 3, S[3]["t0"], 2); self.assertEqual(D["total"], 24.5)
        for l in X: q = [s for s in S if g.on(s, l["id"])]; self.assertTrue(q[0]["t0"] <= l["t0"] and l["t1"] <= q[-1]["t0"] + 4.9)
        self.assertTrue(all(b["t0"] - a["t1"] >= .54 for a, b in zip(X, X[1:])))
        with self.assertRaisesRegex(ValueError, "line 02"): T.flow(L, {**V, "02": 4.6}, [["01"], ["02", "03"], ["04"], ["04"], ["04"]])
        with self.assertRaisesRegex(ValueError, "narration"): T.flow(L, V, [["01"], ["03", "02"], ["04"], ["04"], ["04"]])
    def test_budapest_the_number_two_tram_showed_23(self):
        self.assertEqual(g.numbered("The number two tram stops right outside."), [("tram", "2")]); self.assertEqual(g.numbered("Take tram 14."), [("tram", "14")]); self.assertEqual(g.numbered("Two trams wait."), [])
        x = film(); L = [{**l, "text": "The number two tram stops here."} if l["id"] == "01" else l for l in LINE]; c = lambda: {k for k, _, _ in g.story(*x[:6], {g.sig(s): next(iter(x[6].values())) for s in x[0]}, L)}
        x[2]["must"] = {"01": ["tram"]}
        for f in x[2]["clips"].values(): f.update(shows=["tram"], reads="23")
        self.assertIn("WRONG_NUMBER", c())
        for f in x[2]["clips"].values(): f.update(reads="2")
        self.assertNotIn("WRONG_NUMBER", c())
    def test_one_shot_for_two_sentences(self):
        x = film(); x[0][3].update(also=["02"]); x[2]["must"] = {"02": ["tripe"]}; self.assertIn("PROMISE", codes(x)); x[2]["clips"]["c4"].update(shows=["tripe"]); self.assertEqual(codes(x), set())
    def talk(self, *gaps):
        t, L = .3, []
        for k, d in enumerate((*gaps, 0)): L.append(dict(id=f"{k:02d}", text="a", t0=t, t1=t + 1)); t += 1 + d
        return L
    def pace(self, L, **f):
        S, N, F, R, P, V, C = film(); F.update(f); return {c for c, _, _ in g.story(S, N, F, R, P, V, C, L)} & {"DEAD_AIR", "SLOW"}
    def test_film11_pauses_became_dead_air(self):
        self.assertEqual(self.pace(self.talk(2.4, 2.4, 2.4)), set()); self.assertEqual(self.pace(self.talk(1, 3.0, 1)), {"DEAD_AIR"}); self.assertEqual(self.pace(self.talk(1, 4.2, 1), rest={"01": "gold church"}), set())
        self.assertEqual(self.pace(self.talk(*[2.5] * 9, 3.1)), set()); self.assertEqual(self.pace(self.talk(*[2.5] * 9, *[3.1] * 9)), {"SLOW"}); self.assertEqual(self.pace(self.talk(1, 5.2, 1), rest={"01": "gold church"}), {"DEAD_AIR"})
    def test_film11_group_of_tourists_filmed_by_phone(self): self.hit("SHAKY", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(shake=.38))
    def test_film17_v4_stabiliser_was_an_excuse(self):      # eight shaking walks passed because `stab` was written in the plan
        def f(v, stab):
            S, N, F, R, P, V, C = film(); C[g.sig(S[1])].update(shake=v); S[1]["stab"] = stab; return codes((S, N, F, R, P, V, C))
        self.assertIn("SHAKY", f(1.09, [.6, 1.05])); self.assertIn("SHAKY", f(.28, None)); self.assertEqual(f(.35, [.6, 1.05]), set()); self.assertLessEqual({"SHAKY", "SMEARED", "BURNT", "MOOD_JUMP", "MIXED_LIGHT"}, g.HARD)
    def test_film17_v4_smeared_and_burnt_source(self):
        self.hit("SMEARED", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(smear=.4)); self.hit("BURNT", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(blown=17))
    def test_film17_v4_colours_do_not_belong_together(self):      # mean a, b of the delivered pictures
        S = [dict(n=n, file=f"c{n}") for n in (1, 2, 3)]; q = lambda M, t=("day",) * 3, o=0, i=0: [c for c, *_ in g.mood_faults(S, dict(opening=o, clips={f"c{n}": dict(time=t[n - 1], inside=n == i) for n in (1, 2, 3)}), dict(zip((1, 2, 3), M)))]
        self.assertEqual(q(((0, 3), (1, 12), (0, 4))), []); self.assertEqual(q(((0, 13), (0, -9), (0, -5))), ["MOOD_JUMP"]); self.assertEqual(q(((0, 0), (8, 16), (8, 20)), ("day", "sunset", "sunset")), []); self.assertEqual(q(((0, 0), (20, 27), (18, 24)), ("day", "sunset", "sunset")), ["MOOD_JUMP"])
        self.assertEqual(q(((0, 19), (0, 7), (0, -5)), o=3), ["MIXED_LIGHT"]); self.assertEqual(q(((0, 19), (0, -9), (0, 15)), i=2), [])
    def test_white_sky_becomes_light_grey(self):
        a = np.full((90, 160, 3), 254, np.uint8); a[45:] = (70, 90, 100); a[45:, ::7] = 30; p = K.solve([a], "day"); self.assertEqual(p["roof"], 92); self.assertLess(K.burnt(K.grade([a], p)), 1); self.assertGreater(K.burnt(K.grade([a], {**p, "roof": 100, "wb": [1, 1, 1]})), 40)
    def test_shake_is_measured_in_pixels(self):
        r = np.random.default_rng(4); a = cv2.GaussianBlur(np.kron(r.integers(0, 255, (60, 90), np.uint8), np.ones((9, 9), np.uint8)), (0, 0), 2); w = np.cumsum(r.normal(0, 1.4, (90, 2)), 0); w -= np.linspace(0, 1, 90)[:, None] * w[-1]
        v = lambda j: [a[80 + int(j * w[i][1]):, 60 + i // 2 + int(j * w[i][0]):][:360, :640].copy() for i in range(90)]; self.assertLess(g.wobble(v(0), 30), .1); self.assertGreater(g.wobble(v(1), 30), g.SHAKE)
    def test_a_rendered_piece_is_judged_before_the_film_is_put_together(self):
        """Niagara: three exports to learn that shot 31 shook by .28 and shot 25 jerked in 24 % of its steps; pieces.py asks this for every rendered shot before the sound is mixed"""
        r = np.random.default_rng(4); a = cv2.GaussianBlur(np.kron(r.integers(0, 255, (60, 90), np.uint8), np.ones((9, 9), np.uint8)), (0, 0), 2); w = r.normal(0, 1.2, (147, 2)).cumsum(0); w -= np.linspace(0, 1, 147)[:, None] * w[-1]; w = w.clip(-25, 25)
        v = lambda j, p: [a[60 + int(j * w[i][1]):, 40 + p(i) + int(j * w[i][0]):][:216, :384].copy() for i in range(147)]; codes = lambda F: {c for c, _ in g.moves(F)}
        self.assertEqual(codes(v(0, lambda i: i)), set()); self.assertIn("SHAKY", codes(v(1, lambda i: i))); self.assertIn("UNEVEN", codes(v(0, lambda i: i + i // 3)))      # every third step twice as long
    def test_lantern_in_a_black_sky_is_not_a_shaking_camera(self):
        r = np.random.default_rng(5); b = r.integers(90, 255, (44, 40), np.uint8); b = np.kron(b[:22, :20], np.ones((4, 4), np.uint8)); F = []
        for i in range(90): f = np.zeros((360, 640), np.uint8); x, y = 200 + i + int(9 * np.sin(i)), 150 + int(9 * np.cos(1.7 * i)); f[y:y + 88, x:x + 80] = b; F.append(f)
        self.assertLess(g.wobble(F, 30), g.SHAKE)
    def test_held_shot_still_moves_at_its_ends(self):
        # film 12, shot 15: held still by a zoom of 1.12, but the camera's path was longer than the margin; gate 1 saw +1.8 %/s, the film had +3
        m = [[x, 0.] for x in (2.2, 1.9, 3.9, 6.2, 6.6, 8.2, 12.7, 12.3)]; s = dict(frames=147, stab=[0, 1.12], push=0); self.assertGreater(g.join(m, 0, s)[0], 2.3)
        self.assertLess(abs(g.join([[1., 0.]] * 8, 0, s)[0]), .1); self.assertAlmostEqual(g.join(m, 0, dict(s, stab=None))[0], 2.667, 2)
    def test_file_made_anew_is_measured_again(self):
        with tempfile.TemporaryDirectory() as d: f = Path(d) / "a.mp4"; f.write_bytes(b"1"); a = g.sig({"src": str(f)}); f.write_bytes(b"22"); self.assertNotEqual(a, g.sig({"src": str(f)}))
    def test_morning_after_the_night_is_forward(self):
        x = film(); [x[2]["clips"][f"c{n}"].update(time=t) for n, t in ((2, "night"), (3, "dawn"), (4, "morning"))]; self.assertEqual(codes(x), set()); x[2]["clips"]["c4"].update(time="day"); self.assertIn("TIME_BACK", codes(x))
    def test_three_maps(self): self.hit("MAPS", lambda S, N, F, *_: [F["clips"][f"c{n}"].update(map=True) for n in (1, 2, 3)])
    def test_a_map_keeps_its_colours(self):
        import colour as K; f = [np.full((90, 160, 3), (70, 110, 140), np.uint8)] * 2; self.assertEqual(g.light({"map": True, "time": "any"}), "drawn"); self.assertLess(np.abs(K.grade(f, K.solve(f, "drawn"))[0].astype(int) - f[0]).max(), 2)
    def test_three_alike(self): self.hit("THREE_ALIKE", lambda S, N, *_: [x.update(group="same") for x in N[:3]])
    def test_no_rights(self): self.hit("NO_RIGHTS", lambda S, N, F, R, *_: R["S02"].update(license_url=""))
    def test_licence_that_is_not_free(self): self.hit("NOT_FREE", lambda S, N, F, R, *_: R["S02"].update(license="Standard YouTube License"))
    def test_which_licences_are_free(self): self.assertEqual([g.free(x) for x in ("CC BY (YouTube label)", "Pexels License", "CC0", "CC BY-NC 4.0", "CC BY-ND", "CC BY-SA 3.0", "All rights reserved", "Own work", "")], [True, True, True, False, False, False, False, True, False])
    def test_unseen_clip(self): self.hit("NO_FACTS", lambda S, N, F, *_: F["clips"].pop("c2"))
    def test_hidden_cut_is_seen_in_pixels(self):
        r = np.random.default_rng(1); a, b = (np.kron(r.integers(0, 255, (9, 16), np.uint8), np.ones((40, 40), np.uint8)) for _ in "ab"); self.assertEqual(g.cuts(np.array([a] * 5 + [b] * 5)), [4]); self.assertEqual(g.cuts(np.array([a] * 9)), [])

    def test_bridge_film_black_edge_of_the_source(self):
        self.hit("BORDER", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(border=["left"])); x = np.random.default_rng(1).integers(60, 220, (10, 360, 640)).astype(np.uint8); self.assertEqual(g.border(x), []); x[:, :, :1] = 12; self.assertEqual(g.border(x), ["left"])
        x[:, :, :200] = 12; self.assertEqual(g.border(x), [])      # a dark wall at the edge is not a border
    def test_film12_four_places_in_one_film(self):
        self.hit("OFF_SUBJECT", lambda S, N, F, *_: F.update(landmark="Dom Luis bridge")); x = film(); x[2]["landmark"] = "bridge"; [c.update(shows=["bridge"]) for c in x[2]["clips"].values()]; self.assertEqual(codes(x), set())
    def test_the_narration_itself_leaves_the_landmark(self):      # Charles Bridge: "here he is a few streets away", the lamplighter was never filmed on the bridge
        L = [dict(id=f"{i:02d}", text=x) for i, x in enumerate(("On the bridge.", "Here he is a few streets away.", "He reaches up.", "Back at the bridge."), 1)]; S = [dict(n=i, line=f"{min(4, (i + 4) // 5):02d}") for i in range(1, 21)]
        E = lambda w, *q: g.elsewhere(dict(words=w, lines=list(q)), L, S); self.assertEqual(E("a few streets away", "02", "03"), (set(range(6, 16)), None)); self.assertEqual(g.elsewhere(None, L, S), (set(), None))
        for bad in (E("in the next town", "02"), E("a few streets away", "04"), E("a few streets away", "02", "04"), E("a few streets away", "01")): self.assertEqual(bad[0], set()); self.assertTrue(bad[1])
        x = film(); x[2].update(landmark="bridge"); [c.update(shows=["bridge"]) for c in x[2]["clips"].values()]; x[2]["clips"]["c2"]["shows"] = ["street"]; self.assertIn("OFF_SUBJECT", codes(x)); x[2]["elsewhere"] = dict(words=LINE[0]["text"][:6], lines=["01"]); self.assertIn("OFF_SUBJECT", codes(x))      # one of four is more than a fifth
        y = film(6); y[2].update(landmark="bridge"); [c.update(shows=["bridge"]) for c in y[2]["clips"].values()]; y[2]["clips"]["c2"]["shows"] = ["street"]; self.assertIn("OFF_SUBJECT", codes(y)); y[2]["elsewhere"] = dict(words=LINE[0]["text"][:6], lines=["01"]); self.assertNotIn("OFF_SUBJECT", codes(y))
    def begin(self, *L, title=dict(name="Dom Luís I Bridge", country="Portugal", t0=0., t1=14.7), drone=True):
        S, N, *_ = film(); [x.update(drone=d) for x, d in zip(N, drone if isinstance(drone, tuple) else (drone,) * 3)]; return O.faults(dict(shots=S, lines=[dict(id=str(i), text=t, t0=a, t1=b) for i, (t, a, b) in enumerate(L)], title=title), N)
    def test_every_film_opens_in_the_same_form(self):
        a, b, c, d = ("This is the Dom Luís I Bridge, in Porto, Portugal.", .8, 4.4), ("It looks like two.", 5.2, 8), ("So which way do you cross?", 10, 12.5), ("Start at the bottom.", 14.9, 17)
        self.assertEqual(self.begin(a, b, c, d), []); self.assertIn("OPENING", g.HARD)
        self.assertEqual(len(self.begin(a, b, c, d, title=None)), 1); self.assertEqual(len(self.begin(a, b, c, d, drone=False)), 1); self.assertEqual(len(self.begin(a, b, c, (d[0], 13, 15))), 1)
        self.assertEqual(len(self.begin(a, b, c, d, drone=(True, False, True))), 1)      # film 17: second shot from the sand
        porto = [("The first time you see this bridge, you might think you are looking at two.", .38, 4.54), ("But it is all one bridge: the Dom Luís I, in Porto, Portugal.", 14.28, 19.99), ("So which way do you cross, the bottom or the top? And why are there two?", 22.19, 27.44)]
        self.assertEqual(len(self.begin(*porto)), 2)      # the published Porto film: name after 14 s, question after 22 s
    def test_film18_drone_clip_played_forward_and_then_backwards(self):      # shot 2 of the Colosseum film, delivered; the uploader had mirrored his clip in time
        self.hit("TURNS_BACK", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(back=["in/out", 5.5, -5.5])); self.assertIn("TURNS_BACK", g.HARD)
        x = g.cv2.imdecode(np.fromfile(Path(__file__).parent / "samples/film18_there_and_back.jpg", np.uint8), 0); P = [x[a:a + 180, b:b + 320] for a in range(0, 1260, 180) for b in range(0, 2240, 320)]
        z = RW.turn(RW.travel(P, 10)); self.assertEqual(z[0], "in/out"); self.assertGreater(z[1], 0); self.assertLess(z[2], 0); self.assertIsNone(RW.turn(RW.travel(P[:36], 10)))      # the first part alone only flies in
        self.assertIsNone(RW.turn(np.tile([20., 0, 3], (48, 1)))); self.assertIsNone(RW.turn(np.array([[3., 1, 1], [-3, -1, -1]] * 24)))      # one direction; a small sway to and fro
        sway, swing = (np.array([[v * np.sin(np.pi * i / n), 0, 0] for i in range(48)]) for v, n in ((8., 9), (14., 24)))      # film 20: rivets seen by a hand that sways .9 s each way; a camera that swings out for 2.4 s and back
        self.assertIsNotNone(RW.turn(sway)); self.assertIsNone(RW.turn(RW.held(sway, [1.2, 1.12]))); self.assertIsNotNone(RW.turn(RW.held(swing, [1.2, 1.12]))); self.assertIs(RW.held(sway, None), sway)
    def test_the_opening_is_locked(self):      # owner, 2026-12-27: one form for every video
        self.assertEqual((O.SHOTS, O.SHOT, O.END, O.T0, O.T1, O.FADE, O.FONT[-11:]), (3, 4.9, 14.7, 0., 14.7, .5, "georgia.ttf"))
        a = np.asarray(O.overlay("The Colosseum", "Italy", 1280, 720))[..., 3]; y, x = np.where(a > 250); self.assertEqual([round(v / 4) for v in (x.min(), y.min(), y.max())], [56, 132, 166])
        q = [("This is the Dom Luís I Bridge, in Porto, Portugal.", .8, 4.4), ("It looks like two.", 5.2, 8), ("So which way do you cross?", 10, 12.5), ("Start at the bottom.", 14.9, 17)]
        self.assertEqual(self.begin(("This is the Dom Luís I Bridge, in the north of Portugal.", .8, 4.4), *q[1:]), [])      # Porto film 2: the owner approved these words; name, region and country are all there
        for i, new in ((0, ("Welcome to the Dom Luís I Bridge, in Porto, Portugal.", .8, 4.4)), (0, ("This is the Dom Luís I Bridge, Portugal.", .8, 4.4)), (0, (q[0][0], 1.8, 4.8)), (1, (q[1][0], 4.5, 8)), (2, (q[2][0], 9, 12.5))): self.assertEqual(len(self.begin(*q[:i], new, *q[i + 1:])), 1, new)
        self.assertEqual(len(self.begin(*q, title=dict(name="Dom Luís I Bridge", country="Portugal", t0=.6, t1=4.6))), 1)      # the small title of the first shot only is the old form (owner, 2026-12-29)
        self.assertEqual([O.strength(t) for t in (0, .5, 4.9, 9.8, 14.2, 14.7, 20)], [0, 1, 1, 1, 1, 0, 0])
        for n, c in (("Porto", "Portugal"), ("Mont-Saint-Michel", "France"), ("Dom Luís I Bridge", "Portugal")): z = np.where(np.asarray(O.overlay(n, c, 1280, 720))[..., 3] > 250)[1]; self.assertLess(abs(z.min() + z.max() - 1280), 24, n); self.assertGreater(z.min(), 60, n)
        p = np.full((720, 1280), 90, np.uint8); self.assertLess(O.stands(p + np.random.default_rng(1).integers(0, 30, p.shape, np.uint8), "Porto", "Portugal"), .1)
        o = O.Image.alpha_composite(O.Image.new("RGBA", (1280, 720), (90, 90, 90, 255)), O.overlay("Porto", "Portugal", 1280, 720)).convert("L"); self.assertGreater(O.stands(np.asarray(o), "Porto", "Portugal"), O.STANDS); self.assertLess(O.stands(np.roll(np.asarray(o), 40, 0), "Porto", "Portugal"), O.STANDS)      # another place on the picture is another form
    def test_film_liberty_paving_seen_from_above_is_no_sky(self):      # lavender stone of the star fort, hue 287, lens straight down
        j = ([("SKY_COLOUR", "x"), ("CAST", "y")], dict(sky=287., L=40)); self.assertEqual(g.no_sky(dict(down=True), *j), ([("CAST", "y")], dict(sky=None, L=40))); self.assertEqual(g.no_sky({}, *j), j)
        self.assertEqual(g.no_sky(dict(no_white=True), [("CAST", "a -8"), ("GAUDY", "z")], dict(wa=-8, wb=-1, L=50)), ([("GAUDY", "z")], dict(wa=None, wb=None, L=50)))      # the statue against plain sky: her copper is pale green, not a white wall
    def test_film_liberty_no_old_films(self):      # films of 1898, 1903 and 1906 stood in the plan; the owner took them out
        x = np.random.default_rng(3).integers(20, 230, (216, 384, 1), np.uint8).repeat(3, 2); self.assertEqual([c for c, _ in g.old_film([x])], ["OLD_FILM"]); self.assertIn("OLD_FILM", g.HARD)
        y = x.copy(); y[:, :60, 0] = np.minimum(y[:, :60, 0].astype(int) + 25, 255); self.assertEqual(g.old_film([y]), [])      # a hazy sea with one coloured corner is today
    def test_film_liberty_country_said_in_full(self):      # the title says USA, the approved sentence says "in the United States"
        q = [("It looks alone.", 5.2, 8), ("So who wanted her?", 10, 12.5), ("Start here.", 14.9, 17)]; f = lambda s: len(self.begin((s, .8, 4.4), *q, title=dict(name="Statue of Liberty", country="USA", t0=0., t1=14.7)))
        self.assertEqual([f(f"This is the Statue of Liberty, in New York, {x}.") for x in ("in the United States", "the USA", "United States", "in France", "in the States")], [0, 0, 0, 1, 1])
    def test_film_niagara_a_landmark_on_a_border(self):      # approved words: "between Canada and the United States"; there is no region to name
        q = [("It gets turned down.", 5.2, 8), ("Who decides?", 10, 12.5), ("Start here.", 14.9, 17)]; f = lambda s, c="Canada and the United States": len(self.begin((s, .4, 4.4), *q, title=dict(name="Niagara Falls", country=c, t0=0., t1=14.7)))
        self.assertEqual([f("This is Niagara Falls, between Canada and the United States."), f("This is Niagara Falls, between Canada and France."), f("This is Niagara Falls, between Canada and the United States.", "Canada"), f("This is Niagara Falls.")], [0, 1, 1, 1])
        z = np.where(np.asarray(O.overlay("Niagara Falls", "Canada and the United States", 1280, 720))[..., 3] > 250)[1]; self.assertGreater(z.min(), 60); self.assertLess(z.max(), 1220)
    def test_film9_leeks_named_but_never_shown(self): self.hit("PROMISE", lambda S, N, F, *_: F.update(must={"01": ["leek"]}))
    def test_film9_clip_softer_than_all_others(self):
        r = np.random.default_rng(2); a = np.kron(r.integers(0, 255, (180, 320), np.uint8), np.ones((4, 4), np.uint8)); b = cv2.GaussianBlur(a, (0, 0), 9)
        with tempfile.TemporaryDirectory() as d:
            for n, x in (("a", a), ("b", b)):
                v = cv2.VideoWriter(f"{d}/{n}.avi", cv2.VideoWriter_fourcc(*"MJPG"), 30, (1280, 720)); [v.write(cv2.cvtColor(x, 8)) for _ in range(3)]; v.release()
            self.assertGreater(g.sharp((f"{d}/a.avi", [1])), .28); self.assertLess(g.sharp((f"{d}/b.avi", [1])), .28)
    def test_film9_file_did_not_say_its_colours(self):
        with tempfile.TemporaryDirectory() as d: subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1", "-c:v", "libx264", f"{d}/x.mp4"], check=True); self.assertNotEqual(g.tags(f"{d}/x.mp4"), ["tv", "bt709", "bt709", "bt709"])
    def test_film19_dissolve_of_the_uploader_in_the_shot(self):
        d = Path(__file__).parent / "samples"; A, B = (cv2.resize(cv2.imdecode(np.fromfile(d / f, np.uint8), 0), (640, 360)) for f in ("film17_top_cut.png", "film15_arch_a.png")); A, B = (cv2.resize(x, (400, 225)) for x in (A, B))
        pan = [B[20:200, 10 + i // 2:330 + i // 2] for i in range(100)]; mix = [cv2.addWeighted(A[20:200, 20:340], max(0, .6 - i / 25), p, 1 - max(0, .6 - i / 25), 0) for i, p in enumerate(pan)]
        pan, mix = BL.small(pan), BL.small(mix); self.assertEqual(BL.blended(pan), []); self.assertEqual(BL.blended(mix), ["start"]); self.assertEqual(BL.blended(mix[::-1]), ["end"])
        self.hit("BLENDED", lambda S, N, F, R, P, V, C: C[g.sig(S[1])].update(blended=["start"]))
    def test_film22_dissolve_that_begins_in_the_last_frame(self):
        d = Path(__file__).parent / "samples"; A, B = (cv2.resize(cv2.resize(cv2.imdecode(np.fromfile(d / f, np.uint8), 0), (640, 360)), (400, 225)) for f in ("film17_top_cut.png", "film15_arch_a.png"))
        F = [B[20:200, 10 + i // 2:330 + i // 2] for i in range(120)]; F = BL.small([cv2.addWeighted(A[20:200, 20:340], min(1., max(0, i - 98) / 12), x, 1 - min(1., max(0, i - 98) / 12), 0) for i, x in enumerate(F)])
        self.assertEqual(BL.blended(F[:100]), []); self.assertEqual(BL.blended(BL.with_next(F, 0, 100, [])), ["end"])      # the walk on the Brooklyn Bridge
        cut = F[:90] + BL.small([A[20:200, 20:340]] * 30); self.assertEqual(len(BL.with_next(cut, 0, 88, [89])), 90); self.assertEqual(BL.blended(BL.with_next(cut, 0, 88, [89])), [])      # a hard cut behind the shot is no fault of the shot
    def test_film22_large_pictures_of_every_shot(self):      # a sticker and lettering on a van, not seen on the small sheets
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); (d / "03_STORY").mkdir(); (d / "03_STORY/plan.json").write_text(json.dumps(dict(shots=[dict(n=i + 1, t0=i * 1.0, frames=30) for i in range(5)])), encoding="utf-8")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=30:d=5", str(d / "f.mp4")], check=True); (d / "big_9.jpg").write_bytes(b"old")
            subprocess.run([sys.executable, str(Path(__file__).parent / "ends.py"), str(d), str(d / "f.mp4"), str(d)], check=True, capture_output=True)
            self.assertEqual([p.name for p in sorted(d.glob("big_*.jpg"))], ["big_1.jpg", "big_2.jpg"]); self.assertEqual(cv2.imdecode(np.fromfile(d / "big_1.jpg", np.uint8), 1).shape, (2160, 2880, 3)); self.assertTrue((d / "ends_1.jpg").exists())
    def test_too_many_excuses(self):
        with tempfile.TemporaryDirectory() as d:
            f = [("SOFT", (n,), "x") for n in range(1, 6)]; Path(d, "p.jpg").write_bytes(b"x"); Path(d, "accept.json").write_text(json.dumps({f"SOFT {n}": dict(false_alarm="a lamp post crosses the picture", proof="p.jpg") for n in range(1, 6)}))
            self.assertFalse(g.settle(Path(d), f, "pre")[0]); self.assertTrue(g.settle(Path(d), f[:3], "pre")[0])
    def test_a_reason_does_not_replace_the_repair(self):      # owner 2026-12-29: Golden Gate and Porto new were handed over with 3 and 2 explained faults
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.jpg").write_bytes(b"x")
            for x, ok in (("three different views, no other clip was found", False), (dict(false_alarm="a lamp post crosses the picture"), False), (dict(false_alarm="a lamp post crosses the picture", proof="gone.jpg"), False), (dict(false_alarm="", proof="p.jpg"), False), (dict(false_alarm="a lamp post crosses the picture", proof="p.jpg"), True)):
                Path(d, "accept.json").write_text(json.dumps({"SOFT 1": x})); self.assertEqual(g.settle(Path(d), [("SOFT", (1,), "x")], "pre")[0], ok, x)


class Speech(unittest.TestCase):
    L = [dict(id="01", text="A country took its name.", t0=1, t1=3), dict(id="02", text="Porto kept the harbor.", t0=5, t1=7)]
    def say(self, *t): return [(w, a + i * .3, a + i * .3 + .25) for a, x in t for i, w in enumerate(x.split())]
    def faults(self, *t): return [c for c, _, _ in SP.compare(self.L, self.say(*t))[1]]
    def test_all_heard(self): self.assertEqual(self.faults((1, "A country took its name."), (5, "Porto kept the harbour.")), [])
    def test_line_cut_off(self): self.assertIn("NOT_HEARD", self.faults((1, "A country took its name."), (5, "Porto")))
    def test_line_at_the_wrong_time(self): self.assertIn("OUT_OF_PLACE", self.faults((1, "A country took its name."), (9, "Porto kept the harbor.")))
    def test_film10_first_word_stretched_into_the_pause(self): h = self.say((1, "A country took its name."), (5, "Porto kept the harbor.")); h[5] = ("Porto", 4.1, 5.25); self.assertEqual(SP.compare(self.L, h)[1], [])
    def test_line_one_second_early(self): self.assertIn("OUT_OF_PLACE", self.faults((1, "A country took its name."), (3.9, "Porto kept the harbor.")))
    def test_film11_recording_judges_the_time(self):
        r = np.random.default_rng(3); v = r.normal(0, .2, 3 * 16000).astype(np.float32); film = lambda t, y: (lambda x: (x.__setitem__(slice(int(t * 16000), int(t * 16000) + len(y)), x[int(t * 16000):int(t * 16000) + len(y)] + y), x)[1])(r.normal(0, .05, 12 * 16000).astype(np.float32))
        self.assertTrue(SP.really_there(film(5, v), v, 5)); self.assertFalse(SP.really_there(film(5.6, v), v, 5)); self.assertFalse(SP.really_there(film(5, v[:2 * 16000]), v, 5)); self.assertFalse(SP.really_there(film(5, v * 0), v, 5))      # at its place, late, last word cut off, missing
        w = np.r_[v, np.zeros(2 * 16000, np.float32)]; self.assertTrue(SP.really_there(film(5, w), w, 5))      # recording that ends in silence
        q = v.copy(); q[2 * 16000:] *= .25; self.assertTrue(SP.really_there(film(5, q), q, 5)); k = q.copy(); k[2 * 16000:] = 0; self.assertFalse(SP.really_there(film(5, k), q, 5))      # quiet last syllable: heard, and cut off
    def test_delivery_without_speech_check(self):
        with tempfile.TemporaryDirectory() as d:
            D = Path(d); (D / "03_STORY").mkdir(); (D / "_gate").mkdir(); f = D / "f.mp4"; f.write_bytes(b"x"); w = lambda n, v: (D / n).write_text(json.dumps(v)); w("03_STORY/plan.json", dict(shots=[dict(n=1)])); st = g.stamp(D, *g.PRE)
            w("_gate/pre.json", dict(ok=True, stamp=st, accepted=[])); w("_gate/post.json", dict(ok=True, stamp=st, film_md5=g.md5(f), accepted=[])); w("review.json", dict(film_md5=g.md5(f), shots={"1": "ok: seen"}))
            with self.assertRaisesRegex(SystemExit, "speech"): g.deliver(D, f, D / "out.mp4")
            w("_gate/speech.json", dict(ok=True, film_md5=g.md5(f), share=1))
            with self.assertRaisesRegex(SystemExit, "pack.py"): g.deliver(D, f, D / "out.mp4")
            w("packaging.json", dict(title="x")); w("_gate/pack.json", dict(ok=True, film_md5=g.md5(f), packaging_md5=g.md5(D / "packaging.json")))
            with self.assertRaisesRegex(SystemExit, "check.py"): g.deliver(D, f, D / "out.mp4")
            w("_gate/check.json", dict(ok=True, film_md5=g.md5(f))); g.deliver(D, f, D / "out.mp4"); self.assertTrue((D / "out.mp4").exists())


class Frame(unittest.TestCase):      # the road of every film: air, down, enter, through, inside, out, night
    L = [dict(id=str(i), text=t, part=p, place=w) for i, (p, w, t) in enumerate((("air", "all", "This is it."), ("air", "all", "Which is it?"), ("down", "bridge", "a"), ("enter", "gate", "a"), ("inside", "church", "a"), ("out", "bay", "a"), ("night", "all", "a")), 1)]
    def words(self, *a): return {c for c, _, _ in W.script([dict(id=str(i), text=t, part=p, place=w) for i, (p, w, t) in enumerate(a, 1)])}
    def road(self, change=lambda x, Q: None, C=1.0):      # line, group, size, drone, height, time, whole
        x = [["1", "all", "Toàn", 1, "aerial", "day", 1], ["1", "sea", "Toàn", 1, "aerial", "day", 1], ["2", "roofs", "Toàn", 1, "aerial", "day", 0], ["3", "bridge", "Toàn", 1, "aerial", "day", 1], ["3", "bridge", "Trung", 0, "eye", "day", 0], ["4", "gate", "Trung", 0, "eye", "day", 0], ["5", "church", "Trung", 0, "eye", "day", 0], ["6", "bay", "Toàn", 0, "elevated", "sunset", 0], ["7", "windows", "Toàn", 0, "ground", "dusk", 0], ["7", "all", "Toàn", 1, "aerial", "night", 1]]
        Q = {8: (43, .05), 9: (30, .1), 10: (13, .1)}; change(x, Q); S = [dict(n=i, line=a[0]) for i, a in enumerate(x, 1)]; N = [dict(no=i, group=a[1], size=a[2], drone=bool(a[3])) for i, a in enumerate(x, 1)]
        return {c for c, _, _ in W.shots(S, N, {i: dict(height=a[4], time=a[5], whole=bool(a[6])) for i, a in enumerate(x, 1)}, self.L, {i: [[0, C]] * 8 for i in range(1, len(x) + 1)}, Q)}
    def test_the_right_road(self): self.assertEqual(W.script(self.L), []); self.assertEqual(self.road(), set()); self.assertLessEqual({"PARTS", "AIR", "DOWN", "AWAY", "THING_BACK", "NOT_EVENING", "NIGHT_END"}, g.HARD)
    def test_film17_the_sentences_themselves_went_back(self):      # bridge, horizon, spire, bridge again: approved like that, no order of pictures could repair it
        ok = [(l["part"], l["place"], l["text"]) for l in self.L]; self.assertEqual(self.words(*ok), set())
        self.assertIn("PARTS", self.words(*ok[:3], ("down", "horizon", "a"), ("down", "bridge", "a"), *ok[3:])); self.assertIn("PARTS", self.words(*ok[:4], ("air", "all", "a"), *ok[4:]))
        self.assertIn("PARTS", self.words(*ok[:-1])); self.assertIn("PARTS", self.words(ok[0], *ok[2:])); self.assertIn("PARTS", self.words(("", "", "a")))
    def test_film17_ground_shot_in_the_introduction(self): self.assertIn("AIR", self.road(lambda x, Q: x[1].__setitem__(3, 0)))
    def test_film18_v2_ugly_drone_in_the_introduction(self):      # delivered: shot 2 was 62 % of the source, colourfulness 14, it looked like a satellite map
        q = lambda k, v, n=2: {c for c, *_ in g.air_faults([dict(n=n, crop=[.2, .22, k])], dict(opening=8), {n: v})}
        self.assertEqual(q(.62, 13.7), {"CUT_AIR", "DULL_AIR"}); self.assertEqual(q(.62, 25.9), {"CUT_AIR"}); self.assertEqual(q(.86, 31), set()); self.assertEqual(q(.62, 13.7, 9), set())
        self.assertEqual(g.air_faults([dict(n=1, crop=None)], dict(opening=8), {1: 30.8}), []); self.assertLessEqual({"CUT_AIR", "DULL_AIR"}, g.HARD - g.SOFT["pre"])
        a = np.full((216, 384, 3), 120, np.uint8); b = a.copy(); b[:, ::2] = (60, 140, 90); self.assertLess(K.lively([a]), 1); self.assertGreater(K.lively([b]), g.LIVELY)
    def test_film18_v3_road_turns_cyan_on_the_film(self):      # forecast 241 and 244, the finished film 230 and 239: found only after rendering
        q = lambda h, c: bool(g.near_cyan(dict(sky=h, skyC=c))); self.assertTrue(q(241.1, 11.7)); self.assertTrue(q(243.9, 14.2)); self.assertFalse(q(258.3, 14)); self.assertFalse(q(253.2, 23)); self.assertFalse(q(250.5, 21)); self.assertFalse(q(None, None))
    def test_film17_v4_suddenly_far_away(self):      # a close shot, then the whole rock from the sky: the owner saw it at once
        self.assertIn("JUMP_OUT", self.road(lambda x, Q: x[6].__setitem__(2, "Cận"))); self.assertIn("JUMP_OUT", self.road(lambda x, Q: x[2].__setitem__(2, "Trung"))); self.assertNotIn("JUMP_OUT", self.road(lambda x, Q: x[5].__setitem__(2, "Toàn")))
        self.assertIn("JUMP_OUT", g.HARD); self.assertEqual([W.level(*x) for x in (("Cận", {}), ("Trung", dict(whole=1, height="aerial")), ("Toàn", dict(whole=1, height="eye")), ("Toàn", dict(whole=1, height="aerial")))], [0, 1, 2, 3])
    def test_coming_down(self):
        self.assertIn("DOWN", self.road(lambda x, Q: x[4].__setitem__(4, "aerial"))); self.assertIn("DOWN", self.road(C=0)); self.assertIn("DOWN", self.road(lambda x, Q: x[4].__setitem__(2, "Toàn"))); self.assertIn("DOWN", self.road(lambda x, Q: x.pop(3)))
    def test_film17_introduction_does_not_count_as_a_drone_row(self):      # the introduction is all drone and the way down may start in the air
        D = {n: dict(drone=n < 9 or n in (12, 13, 14)) for n in range(1, 16)}; self.assertFalse(g.three_drone([6, 7, 8], D, 7)); self.assertFalse(g.three_drone([7, 8, 9], D, 7)); self.assertTrue(g.three_drone([12, 13, 14], D, 7))
    def test_film17_back_into_the_air_after_the_gate(self): self.assertIn("AWAY", self.road(lambda x, Q: x[6].__setitem__(4, "aerial"))); self.assertIn("AWAY", self.road(lambda x, Q: x[5].__setitem__(6, 1)))
    def test_film17_bridge_under_a_second_name(self): self.assertIn("THING_BACK", self.road(lambda x, Q: x[6].__setitem__(1, "bridge")))
    def test_film17_daylight_called_sunset(self):
        for v in ((62, 0), (54, .01), (57, .01)): self.assertIn("NOT_EVENING", self.road(lambda x, Q: Q.update({8: v})))
        for v in ((45, .02), (31, .01), (60, .24), (57, .18)): self.assertNotIn("NOT_EVENING", self.road(lambda x, Q: Q.update({8: v})))      # true sunsets of the bridge films and film 12
    def test_light_is_measured(self): a = np.full((90, 160, 3), (225, 225, 220), np.uint8); b = np.full((90, 160, 3), (40, 110, 200), np.uint8); self.assertGreater(W.light([a])[0], 80); self.assertLess(W.light([a])[1], .01); self.assertGreater(W.light([b])[1], .9)
    def test_film17_ended_in_the_next_morning(self):
        self.assertIn("NIGHT_END", self.road(lambda x, Q: x[9].__setitem__(5, "morning"))); self.assertIn("NIGHT_END", self.road(lambda x, Q: x[9].__setitem__(6, 0))); self.assertIn("NIGHT_END", self.road(lambda x, Q: Q.update({10: (39, 0)}))); self.assertIn("NIGHT_END", self.road(lambda x, Q: x.pop(8)))


class Pack(unittest.TestCase):
    L = [dict(id=f"{i:02d}", text="a", t0=i * 10., t1=i * 10. + 8) for i in range(12)]
    P = dict(title="The Porto Bridge Eiffel Lost to His Former Partner", thumb="ONE IRON ARCH", description="Dom Luis I Bridge in Porto, Portugal, and its history.\nThree crossings.",
             queries=["dom luis bridge porto", "porto bridge history", "eiffel bridge porto"], tags=["porto"], chapters=[["0:00", "Above"], ["0:30", "The river"], ["1:00", "The arch"]],
             shorts=[{"from": "00", "to": "02", "first_line": "x"}, {"from": "03", "to": "05", "first_line": "x"}, {"from": "06", "to": "09", "first_line": "x"}])
    def faults(self, **k): import pack; return [c for c, _ in pack.check({**self.P, **k}, self.L, 120)]
    def test_good(self): self.assertEqual(self.faults(), [])
    def test_title(self): self.assertIn("TITLE_LENGTH", self.faults(title="x" * 61)); self.assertIn("TITLE_SHOUTS", self.faults(title="THE PORTO BRIDGE EIFFEL LOST"))
    def test_thumbnail(self): self.assertIn("THUMB_REPEATS", self.faults(thumb="EIFFEL LOST")); self.assertIn("THUMB_WORDS", self.faults(thumb="one two three four"))
    def test_search(self): self.assertIn("QUERY_MISSED", self.faults(queries=["porto bridge", "porto", "lisbon tram"]))
    def test_chapters(self): self.assertIn("CHAPTERS", self.faults(chapters=[["0:05", "a"], ["0:30", "b"], ["1:00", "c"]])); self.assertIn("CHAPTERS", self.faults(chapters=[["0:00", "a"], ["0:30", "b"], ["1:55", "c"]]))
    def test_shorts(self): self.assertIn("SHORT_LENGTH", self.faults(shorts=[{"from": "00", "to": "00", "first_line": "x"}] * 3)); self.assertIn("SHORTS", self.faults(shorts=[]))
    def test_nothing_written(self): import pack; self.assertTrue(pack.check({}, self.L, 120))


class Road(unittest.TestCase):
    def test_film10_second_gate_crashed_halfway(self):
        """a small film of two moving pictures goes through plan, colour, render and the whole second gate"""
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            D = Path(d); (D / "03_STORY").mkdir(); (D / "_gate").mkdir(); S = []; ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
            for n, name in enumerate(("cyan_sky", "pink_clouds"), 1):
                x = cv2.resize(np.split(cv2.imdecode(np.fromfile(next(Path(__file__).parent.glob(f"samples/film9_{name}_*_source.png")), np.uint8), 1), 3)[1], (1408, 792), interpolation=cv2.INTER_CUBIC); cv2.imwrite(f"{d}/{n}.png", x)
                ff("-loop", "1", "-framerate", "30", "-t", "3", "-i", f"{d}/{n}.png", "-vf", f"crop=1280:720:n:20,scale=out_color_matrix=bt709:out_range=tv,{K.TAG}", "-c:v", "libx264", "-pix_fmt", "yuv420p", f"{d}/c{n}.mp4")
                S.append(dict(n=n, line="01", clip=f"S{n}", file=f"c{n}", src=f"{d}/c{n}.mp4", source_in=.2, speed=1, crop=None, frames=60, t0=(n - 1) * 2., stab=None))
            (D / "facts.json").write_text(json.dumps(dict(clips={f"c{n}": dict(place="x", time="day") for n in (1, 2)}, need={"*": ["x"]}))); g.grades(D, S); (D / "03_STORY/plan.json").write_text(json.dumps(dict(shots=S, lines=[dict(id="01", text="a", t0=0, t1=4)])))
            for s in S: ff("-ss", str(s["source_in"]), "-i", s["src"], "-frames:v", "60", "-vf", f"null{K.cube_filter(s, D / 'cube')},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{K.TAG}", "-c:v", "libx264", "-crf", "14", f"{d}/s{s['n']}.mp4")
            ff("-i", f"{d}/s1.mp4", "-i", f"{d}/s2.mp4", "-f", "lavfi", "-t", "4", "-i", "sine=440", "-filter_complex", "[0:v][1:v]concat=n=2[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "14", f"{d}/film.mp4"); out = io.StringIO()
            with contextlib.redirect_stdout(out): g.post(D, D / "film.mp4")
            self.assertTrue((D / "_gate/post.json").exists()); self.assertTrue((D / "_gate/view_1.jpg").exists()); [self.assertNotIn(c, out.getvalue()) for c in ("COLOUR_DRIFT", "NOT_THE_PLAN", "LENGTH", "STRAY", "FROZEN", "COLOUR_TAGS")]; self.assertIn("LOUDNESS", out.getvalue())
            ff("-i", f"{d}/film.mp4", "-vf", "colorchannelmixer=rr=1.12:bb=.88," + K.TAG, "-c:v", "libx264", "-crf", "14", "-c:a", "copy", f"{d}/tinted.mp4"); out = io.StringIO()
            with contextlib.redirect_stdout(out): g.post(D, D / "tinted.mp4")
            self.assertIn("COLOUR_DRIFT 1", out.getvalue()); self.assertIn("COLOUR_DRIFT 2", out.getvalue())      # a film that left the planned colour is always stopped


class Motion(unittest.TestCase):
    """film 15: delivered with 53 copied pictures in one shot; gate 2 only counted copies without any compression noise"""
    def clip(self, order):
        r = np.random.default_rng(5); a = cv2.GaussianBlur(r.integers(0, 255, (180, 520), np.uint8), (9, 9), 0) * 1.0; return np.array([a[:, 2 * k:2 * k + 320] + r.normal(0, .3, (180, 320)) for k in order])
    def test_copies_with_noise(self): self.assertEqual(int(g.repeated(self.clip([k - k // 4 for k in range(60)])).sum()), 14)
    def test_even_motion(self): self.assertEqual(int(g.repeated(self.clip(range(60))).sum()), 0)
    def test_calm_after_movement_is_no_copy(self): self.assertEqual(int(g.repeated(self.clip([min(k, 20) for k in range(50)])).sum()), 0)
    def test_held_at_the_ends(self):
        c = self.clip(range(60)); c = np.concatenate([c[:1]] * 4 + [c] + [c[-1:]] * 30); w = g.repeated(c); self.assertEqual((int(w[:4].sum()), int(w[-30:].sum()), int(w.sum())), (4, 30, 34))
    def test_uneven_steps(self):
        self.assertGreater(g.uneven(self.clip([int(k * 1.3 + .5) for k in range(60)])), .2); self.assertLess(g.uneven(self.clip(range(60))), .05)
    def test_grain_is_no_jerk_and_a_boat_is(self):
        """film 20: still camera; only grain changes, or a boat jumps twice as far in one step of five"""
        r = np.random.default_rng(5); a = cv2.GaussianBlur(r.integers(0, 255, (216, 384), np.uint8), (9, 9), 0); boat = cv2.GaussianBlur(r.integers(0, 255, (70, 150), np.uint8), (5, 5), 0)
        still = [np.clip(a + r.normal(0, 1, a.shape), 0, 255).astype(np.uint8) for _ in range(60)]; self.assertLess(g.moving(still), .00013); B = []
        for k in range(60): c = a.copy(); x = k + k // 5; c[100:170, 40 + x:190 + x] = boat; B.append(c)
        self.assertGreater(g.moving(B), .00013); self.assertGreater(g.uneven(B), .15)
    def test_log_errors_and_other_sizes(self):
        """film 15: the sound step had died with `Access is denied`, the film was joined with the old sound and all gates were green"""
        with tempfile.TemporaryDirectory() as d:
            D = Path(d); (D / "03_STORY").mkdir(); (D / "03_STORY/plan.json").write_text("{}"); (D / "a.log").write_text("PRE: PASS, 1 accepted"); self.assertEqual(C.logs(D), [])
            (D / "a.log").write_text("x\nPermissionError: [WinError 5] Access is denied"); self.assertEqual(C.logs(D)[0][0], "LOG_ERROR")
            make = lambda n, v, a: subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s=160x90:r=30:d={v}", "-f", "lavfi", "-i", f"sine=d={a}", "-c:v", "libx264", "-c:a", "aac", str(D / n)], check=True)
            make("f.mp4", 2, 2); make("s.mp4", 2, 2); make("t.mp4", 1, 1); make("u.mp4", 2, 1); f = D / "f.mp4"
            self.assertEqual(C.files(f, [D / "s.mp4"]), []); self.assertEqual(C.files(f, [D / "t.mp4"])[0][0], "OTHER_FILM"); self.assertEqual(C.files(D / "u.mp4", [])[0][0], "STREAMS")
    def test_damaged_file(self):
        """film 15: one finished shot had broken data in the file; every other check passed"""
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:d=2", "-c:v", "libx264", str(f)], check=True); self.assertEqual(g.damaged(f), "")
            b = bytearray(f.read_bytes()); m = b.index(b"mdat") + len(b) // 2
            for k in range(m, m + 400): b[k] ^= 0x5A
            f.write_bytes(b); self.assertTrue(g.damaged(f))
    def test_photograph(self): self.assertLess(g.alive(self.clip([0] * 60), 30), .05); self.assertGreater(g.alive(self.clip(range(60)), 30), .9)
    def test_gate_stops_both(self):
        for k, v in (("copies", .13), ("alive", .11)):
            x = film(); x[6][g.sig(x[0][1])].update({k: v}); self.assertIn({"copies": "STUTTER", "alive": "LIFELESS"}[k], codes(x))
        self.assertTrue({"STUTTER", "LIFELESS"} <= g.HARD - g.SOFT["pre"] - g.SOFT["post"])


class Skips(unittest.TestCase):
    """film 16: stock drone clips saved as 25 a second out of 30 or 60 by leaving pictures out; no copies, but the movement ticks five times a second"""
    def clip(self, u):
        import pace
        T = np.cumsum(np.r_[0, np.resize(u, 110)]) * .8 / np.mean(u); wall = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (180, 440)).astype(np.float32), (0, 0), 2); wall = 128 + 45 * wall / wall.std()
        return pace, [cv2.warpAffine(wall, np.float32([[1, 0, -t], [0, 1, 0]]), (320, 180), flags=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8) for t in T]

    def test_rhythm_is_found(self):
        for u in ((1, 1, 1, 1, 2), (2, 3, 2, 3, 2), (1, 1, 1, 2)):      # the last one: film 17, night flight over the choir, 30 saved as 24
            pace, G = self.clip(u); self.assertGreater(pace.skips(G), .15); w = pace.lengths(G)[1]; self.assertAlmostEqual(float(w.max() / w.min()), max(u) / min(u), places=2)

    def test_even_movement_is_left_alone(self):
        pace, G = self.clip((1, 1, 1, 1, 1)); self.assertLess(pace.skips(G), .05)

    def test_gate_stops_it(self):
        x = film(); x[6][g.sig(x[0][1])]["skips"] = .3; self.assertIn("SKIPS", codes(x)); self.assertTrue("SKIPS" in g.HARD - g.SOFT["pre"])


class Top(unittest.TestCase):      # film 17 v4: the line named the golden statue on the spire and the spire left the picture at the top
    pic = staticmethod(lambda n: cv2.imdecode(np.fromfile(Path(__file__).parent / f"samples/film17_{n}.png", np.uint8), 0))

    def test_real_case(self):
        self.assertGreater(g.tip_cut(self.pic("top_cut")), .97); self.assertEqual(g.tip_cut(self.pic("top_inside")), 0)

    def test_zoom_of_the_renderer_counts(self):
        x = self.pic("top_inside"); x = np.vstack([x[92:], x[-92:]])      # the tip a few lines under the edge: fine as it is, cut by a slow zoom
        cut = g.tips([x] * 9); s = dict(frames=147); self.assertEqual(g.top_cut(s, {}, cut), []); self.assertTrue(g.top_cut(dict(s, push=3), {}, cut))

    def test_label_is_not_needed_against_plain_sky(self):
        self.assertTrue(g.top_cut(dict(frames=147), {}, [[1, .99]] * 9)); self.assertEqual(g.top_cut(dict(frames=147), {}, [[1, .5]] * 9), []); self.assertTrue(g.top_cut(dict(frames=147), dict(whole=True), [[1, .5]] * 9))
        for f, n in ((dict(shows=["statue"]), 9), (dict(shows=["statue"], inside=True), 0), (dict(shows=["statue"], inside=True, whole=True), 9)): self.assertEqual(len(g.top_cut(dict(frames=147), f, [[1, .5]] * 9)), n, f)      # Porto new: statue whole in its niche, carved wall at the edge


class Content(unittest.TestCase):      # Porto new: a wrong year, an order of the king without a source, a siege "shared to the end"
    ENDS = dict(air=[dict(url=f"https://x/{i}", at=3, license="CC BY", seen="tower from the air") for i in "ab"], night=[dict(url="https://x/c", at=9, license="CC BY", seen="whole tower, lit")])
    def film(self, **k):
        L = [dict(id=f"{i:02d}", text=" ".join(["word"] * 22), facts=[], board=dict(purpose=f"job {i}", picture="a door", role=["human"], can="HIGH"), when="now") for i in range(1, 20)]
        for i in (1, 9, 18): L[i]["text"] += " three days"
        L[0]["text"] = "This is Clerigos Tower " + "word " * 18; L[5].update(k); return dict(subject=dict(name="Clerigos Tower", kind="tower", town="Porto"), question="Why do people still climb it?", angles=[dict(title=t, score=s, chosen=s == 90, why="people of today") for t, s in (("the bells", 90), ("the stairs", 80), ("the builder", 70))], thread="three days", lines=L, ends=self.ENDS)
    def codes(self, d): return [x[2] for x in CO.script(d)]
    def test_good_one(self): self.assertEqual(self.codes(self.film()), [])
    def test_claims(self):
        f = lambda s, u="https://x.pt": [dict(claim="the king had the house repaired", status=s, source=u)]
        self.assertIn("UNSUPPORTED", self.codes(self.film(facts=f("UNSUPPORTED")))[0]); self.assertIn("no source", self.codes(self.film(facts=f("VERIFIED", "a book")))[0]); self.assertIn("missing", self.codes(self.film(facts=None))[0])
        w = " ".join(["word"] * 20); self.assertIn("spoken as a fact", self.codes(self.film(text="The neighbours burned it. " + w, facts=f("UNCERTAIN")))[0]); self.assertEqual(self.codes(self.film(text="He said they burned it. " + w, facts=f("UNCERTAIN"))), [])
    def test_one_landmark(self):      # owner 2026-12-29: the Porto film was about a whole city; from now on one landmark
        for s, w in ((None, "needs name"), (dict(name="Porto", kind="city", town="Porto"), "not one landmark"), (dict(name="Porto", kind="tower", town="Porto"), "town itself"), (dict(name="Lapa Church", kind="church", town="Porto"), "does not name")):
            d = self.film(); d["subject"] = s; self.assertIn(w, " ".join(self.codes(d)), s)
        d = self.film(); d["subject"] = dict(owner_city="PORTO - THE CITY THAT WOULD NOT BOW"); self.assertEqual(self.codes(d), [])
    def test_both_ends_are_filmed(self):      # Havana Capitol 2026-12-30: no free night view, found after the owner had approved the text
        d = self.film(); d["ends"] = None; self.assertEqual([t[:12] for t in self.codes(d)], ["`ends.air`: ", "`ends.night`"])
        d["ends"] = dict(self.ENDS, air=self.ENDS["air"][:1] * 2); self.assertIn("1 of 2", self.codes(d)[0]); d["ends"] = dict(self.ENDS, night=[dict(url="https://x/c", at=9, license="CC BY")]); self.assertIn("0 of 1", self.codes(d)[0])
    def test_place_of_today(self):      # owner 2026-12-30: the Havana narration was almost all history; content frame 2.0
        d = self.film(); self.assertEqual(self.codes(d), [])
        for l in d["lines"][3:12]: l.update(when="past", explains="the empty star")
        self.assertIn("at most a third", " ".join(self.codes(d))); self.assertIn("without `explains`", self.codes(self.film(when="past"))[0]); self.assertEqual(self.codes(self.film(when="past", explains="the star")), []); self.assertIn("now or past", self.codes(self.film(when=None))[0])
        d = self.film(); [l["board"].update(role=["detail"]) for l in d["lines"]]; d["lines"][2].update(when="past", explains="x"); d["lines"][2]["board"]["role"] = ["human"]; self.assertIn("nobody uses", " ".join(self.codes(d)))
    def test_question_and_angles(self):
        for k, v, w in (("question", "", "question"), ("angles", [], "three different"), ("angles", [dict(title=t, score=80) for t in "abc"], "exactly one")): self.assertIn(w, self.codes(dict(self.film(), **{k: v}))[0])
        d = self.film(); d["subject"] = dict(name="Clerigos Tower", kind="village", town="Clerigos Tower"); self.assertEqual(self.codes(d), [])
    def test_lecture(self): self.assertIn("explains", self.codes(self.film(text="This was not simply a quarrel over a place to sleep. " + "word " * 12))[0])
    def test_end_and_board(self):
        d = self.film(); d["lines"][-1]["text"] = "word " * 24; self.assertIn("come back", self.codes(d)[0])
        self.assertIn("replacement", self.codes(self.film(board=dict(purpose="the tomb", picture="tomb", role=["detail"], can="LOW")))[0]); self.assertIn("adds nothing", self.codes(self.film(board=dict(purpose="job 3", picture="river", role=["detail"], can="HIGH")))[0])


class Names(unittest.TestCase):
    """film 16: "the Mont" sounded like "the moat" in one line, 98 % of all words were heard and the check passed"""
    def test_name_of_the_place(self):
        L = [dict(id="01", text="This is Mont-Saint-Michel."), dict(id="05", text="At first, the Mont is one point.")]; say = lambda t: [(w, 0, 0) for w in t.split()]
        self.assertEqual([x[:2] for x in SP.names(L, say("This is Mont Saint -Michel. At first, the moat is one point."), "Mont-Saint-Michel France")], [("NAME", "05")])
        self.assertEqual(SP.names(L, say("This is Mont Saint -Michel. At first, the Mon is one point."), "Mont-Saint-Michel France"), [])


class Dusk(unittest.TestCase):
    """film 15: an orange sky (91) came after a dark blue one (61); both were labelled dusk"""
    def order(self, *v):
        out = []; g.dusk_faults([dict(n=i) for i in range(1, len(v) + 1)], {i: ("warm", [], None, None, x) for i, x in enumerate(v, 1)}, lambda c, n, t: out.append((c, n))); return out
    def test_orange_after_dark_blue(self): self.assertEqual(self.order(91, 61, 91), [("DUSK_BACK", [2, 3])])
    def test_evening_gets_darker(self): self.assertEqual(self.order(91, None, 61, 58, 62), [])
    def test_glow_of_a_picture(self):
        a = np.full((90, 160, 3), 20, np.uint8); b = a.copy(); b[:30] = 230; self.assertGreater(g.glow([a, b]), g.glow([a]) + 60)


class CropFits(unittest.TestCase):
    """Golden Gate film: crops taller than the picture stopped the gate with NoneType instead of a sentence"""
    def test_crop_must_lie_inside_the_picture(self):
        f = lambda c, z: g.crop_fits(dict(crop=c, source_size=z))
        self.assertFalse(f([.105, 0, .79], [3840, 1620])); self.assertTrue(f([.125, 0, .75], [3840, 1620])); self.assertFalse(f([.03, .03, .98], [4096, 2160]))
        self.assertFalse(f([0, 0, .94], [4096, 2160])); self.assertTrue(f([.03, 0, .93], [4096, 2160])); self.assertTrue(f(None, [1920, 1080]))


class Sync(unittest.TestCase):
    """film 15: the bus was named while the picture still showed walkers"""
    def test_words_fall_on_their_picture(self):
        import sync
        p = dict(total=9.8, shots=[dict(n=1, t0=0), dict(n=2, t0=4.9)], lines=[dict(id="1", text="Walking costs nothing. Then a bus comes.", t0=2.0, t1=6.0)])
        a, b = sync.words(p); self.assertEqual(a[1], 2.0); self.assertIn("nothing.", a[2]); self.assertEqual(b[2][-2:], ["bus", "comes."]); self.assertEqual(len(a[2]) + len(b[2]), 7)


class Source(unittest.TestCase):
    """film 23: the night walk came down as HDR, all grey (seen on the first sheet, not delivered)"""
    def test_hdr_source_is_refused(self):
        import tempfile, subprocess
        with tempfile.TemporaryDirectory() as d:
            mk = lambda n, t: subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=64x64:d=0.2", "-vf", f"setparams=color_trc={t}", "-c:v", "libx264", f"{d}/{n}.mp4"], check=True)
            mk("a", "smpte2084"); mk("b", "bt709"); mk("c", "arib-std-b67")
            self.assertTrue(g.hdr(f"{d}/a.mp4")); self.assertFalse(g.hdr(f"{d}/b.mp4")); self.assertTrue(g.hdr(f"{d}/c.mp4")); self.assertIn("HDR", g.HARD)


class Colour(unittest.TestCase):
    """real pictures of film 9: source and what the owner was sent"""
    def pair(self, name):
        q = [next(Path(__file__).parent.glob(f"samples/{name}_*_{t}.png")) for t in ("source", "film")]; a, b = ([*np.split(cv2.imdecode(np.fromfile(x, np.uint8), 1), 3)] for x in q); return a, b, q[0].stem.split("_")[-2]
    def check(self, name, code, auto=True):
        a, b, c = self.pair(name); self.assertIn(code, [x for x, _ in K.judge(a, b, c)[0]])
        if auto: self.assertEqual(K.judge(a, K.grade(a, K.solve(a, c)), c)[0], [])      # today's correction of the same source is clean
    def test_white_sky_became_cream(self): self.check("film9_cream_sky", "SKY_LOST")
    def test_clouds_became_cyan(self): self.check("film9_cyan_sky", "SKY_LOST")
    def test_clouds_became_pink(self): self.check("film9_pink_clouds", "TINTED")
    def test_sunset_became_purple(self): self.check("film9_purple_sunset", "TINTED")
    def test_blue_sky_became_grey(self): self.check("film9_lost_blue", "SKY_LOST", False)
    def test_deep_blue_sky_became_slate(self): self.check("film21_slate_sky", "SKY_LOST", False)      # darker than the older rule could see
    def test_cellar_shadows_became_coloured(self): self.check("film9_purple_cellar", "TINTED", False)
    def test_two_days_side_by_side(self): self.assertTrue(K.jump(dict(sky=255, L=50, wb=1, wa=0, C=12), dict(sky=230, L=50, wb=1, wa=0, C=12))); self.assertFalse(K.jump(dict(sky=255, L=50, wb=1, wa=0, C=12), dict(sky=260, L=55, wb=2, wa=0, C=14)))


if __name__ == "__main__": unittest.main()
