import json
from pathlib import Path
import pytest
from pydantic import ValidationError
from brain import checks, cli, schema as S
ROOT = Path(__file__).resolve().parents[1]; PROF = S.Profile.model_validate_json((ROOT / "profiles/destination.json").read_bytes()); DOC = S.Profile.model_validate_json((ROOT / "profiles/documentary.json").read_bytes())
SC = S.Script(project_id="t", title="T", lines=[dict(line_id="1", text="This is the harbor.", part="A"), dict(line_id="2", text="A boat carries barrels.", part="B")])
def th(k, **o): return S.Thought(**{**dict(line_id=k, subject="boat", action="sails", location="Porto", meaning="The river feeds the whole city.", must_see=["the boat"]), **o})
def sh(i, k, **o): return S.Shot(**{**dict(shot_id=i, line_id=k, shows=1, subject="boat", action="sails", shot_type="WIDE", side="LEFT", height="AERIAL", motion="STATIC", coverage="SUBJECT", purpose="SHOW_SUBJECT", why="shows how it moves on the river", search_terms=["boat"]), **o})
OKR = dict(owner="a", license="Pexels License", commercial_use=True, edit_rights=True, evidence="page read")
def cl(i, k, clip, **o): return S.Clip(**{**dict(clip_id=clip, shot_id=i, line_id=k, url="u", subject="boat", action="sails", shot_type="WIDE", side="LEFT", height="AERIAL", motion="STATIC", coverage="SUBJECT", in_s=0, out_s=3, screen_s=3, location_status="CONFIRMED", watermark=False, rights=OKR), **o})
codes = lambda r, sev=None: {x["code"] for x in r if sev in (None, x["severity"])}
T2 = [th("1"), th("2")]; D2 = [sh("s1", "1"), sh("s2", "2", side="LOW", shot_type="CLOSE", height="EYE")]

def test_every_line_needs_a_thought(): assert "LINE_NOT_THOUGHT" in codes(checks.thinking(SC, [th("1")]), "ERROR")
def test_meaning_may_not_copy_the_line(): assert "MEANING_IS_COPY" in codes(checks.thinking(SC, [th("1", meaning="This is the harbor"), th("2")]), "ERROR")
def test_unknown_is_reported(): assert "UNKNOWN_FACT" in codes(checks.thinking(SC, [th("1", location="UNKNOWN"), th("2")]))
def test_need_without_shot_blocks(): assert "NEED_NOT_SHOWN" in codes(checks.design(SC, [th("1", must_see=["a", "b"]), th("2")], D2, PROF), "ERROR")
def test_detail_needs_close(): assert "DETAIL_NOT_CLOSE" in codes(checks.design(SC, [th("1", names_detail=True), th("2")], D2, PROF), "ERROR")
def test_same_subject_same_angle_blocks_unless_reasoned():
    a = [sh("s1", "1"), sh("s2", "2")]; assert "SAME_SUBJECT_SAME_ANGLE" in codes(checks.neighbours(a, lambda s: s.shot_id), "ERROR")
    a[1] = sh("s2", "2", repeat_reason="deliberate echo"); assert not codes(checks.neighbours(a, lambda s: s.shot_id), "ERROR")
def test_same_subject_other_action_is_allowed(): assert not codes(checks.neighbours([sh("s1", "1"), sh("s2", "2", action="is unloaded", motion="TILT")], lambda s: s.shot_id), "ERROR")
def test_three_boats_from_the_side(): assert "THREE_SAME" in codes(checks.neighbours([cl("a", "1", "x", shot_type="MEDIUM"), cl("b", "1", "y"), cl("c", "2", "z", shot_type="MEDIUM")], lambda c: c.shot_id), "ERROR")
def test_different_subject_same_camera_is_still_flagged(): assert "SAME_CAMERA" in codes(checks.neighbours([sh("s1", "1", motion="PAN_LEFT"), sh("s2", "2", subject="tower", motion="PAN_LEFT")], lambda s: s.shot_id))
def test_time_going_back(): assert "TIME_BACK" in codes(checks.neighbours([sh("s1", "1", time_of_day="NIGHT"), sh("s2", "2", time_of_day="DAY", side="TOP")], lambda s: s.shot_id))
def test_3d_only_where_allowed_and_labelled():
    with pytest.raises(ValidationError): sh("s", "1", material="RECONSTRUCTION_3D")
    d = [sh("s1", "1", material="RECONSTRUCTION_3D", label="Reconstruction"), D2[1]]; assert "3D_NOT_ALLOWED" in codes(checks.design(SC, T2, d, PROF)); assert "3D_NOT_ALLOWED" not in codes(checks.design(SC, T2, d, DOC))
def test_opening_must_be_aerial(): assert "OPENING_NOT_AERIAL" in codes(checks.design(SC, T2, [sh("s1", "1", height="EYE"), D2[1]], PROF), "ERROR")
@pytest.mark.parametrize("bad,code", [(dict(rights={}), "RIGHTS_HOLD"), (dict(rights={**OKR, "commercial_use": False}), "RIGHTS_REJECTED"), (dict(rights={**OKR, "evidence": ""}), "RIGHTS_HOLD"), (dict(watermark=True), "WATERMARK")])
def test_clip_blocked(bad, code): assert code in codes(checks.sequence(SC, T2, D2, [cl("s1", "1", "x", **bad)], PROF), "ERROR")
def test_same_picture_twice(): assert "SAME_PICTURE_TWICE" in codes(checks.sequence(SC, T2, D2, [cl("s1", "1", "x"), cl("s2", "2", "x")], PROF), "ERROR")
def test_tag_only_place_and_unfilled_shot(): r = codes(checks.sequence(SC, T2, D2, [cl("s1", "1", "x", location_status="TAG_ONLY")], PROF)); assert {"PLACE_TAG_ONLY", "SHOT_NOT_FILLED"} <= r
def test_extra_field_and_bad_value_refused():
    with pytest.raises(ValidationError): th("1", guess="x")
    with pytest.raises(ValidationError): sh("s", "1", shot_type="PRETTY")

def put(p, n, v): (p / f"{n}.json").write_text(v.model_dump_json() if hasattr(v, "model_dump_json") else json.dumps([x.model_dump(mode="json") for x in v]), encoding="utf-8")
def test_order_is_locked_and_reopens_after_an_edit(tmp_path):
    put(tmp_path, "script", SC); put(tmp_path, "design", D2); put(tmp_path, "thinking", T2); assert codes(cli.run(tmp_path, "design", PROF)) == {"LOCKED"}
    assert not codes(cli.run(tmp_path, "thinking", PROF), "ERROR"); assert "LOCKED" not in codes(cli.run(tmp_path, "design", PROF)); assert cli.passed(tmp_path, "design", PROF)
    put(tmp_path, "thinking", [th("1", meaning="Another idea about this place entirely."), th("2")]); assert codes(cli.run(tmp_path, "design", PROF)) == {"LOCKED"}
def test_missing_file_is_reported(tmp_path): put(tmp_path, "script", SC); assert codes(cli.run(tmp_path, "thinking", PROF)) == {"FILE_MISSING"}
