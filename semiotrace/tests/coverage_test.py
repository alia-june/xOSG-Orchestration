from pathlib import Path
import json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
p=subprocess.run([sys.executable,str(ROOT/"runner"/"analyze_coverage.py")],capture_output=True,text=True)
assert p.returncode==0,p.stdout+p.stderr
r=json.loads((ROOT/"coverage"/"coverage-report.json").read_text(encoding="utf-8"))
fixture_ids={json.loads(path.read_text(encoding="utf-8"))["fixture_id"]
             for path in (ROOT/"fixtures").glob("*.json")}
coverage_ids=set(json.loads((ROOT/"coverage"/"fixture-coverage.json").read_text(encoding="utf-8"))["fixtures"])
original_ids={fid for fid in fixture_ids if not fid.startswith("NFX-")}
new_ids={fid for fid in fixture_ids if fid.startswith("NFX-")}
assert len(original_ids)==82
assert new_ids=={f"NFX-{number:03d}" for number in range(1,13)}
assert fixture_ids==coverage_ids and len(fixture_ids)==94
assert r["fixture_count"]==94,r["fixture_count"]
assert r["dimensions"]["failure_classes"]["total_items"]==12
failures={x["item"]:x for x in r["dimensions"]["failure_classes"]["items"]}
for k in ("AF-007","AF-009"):
    assert failures[k]["minimum_examples"]==4 and failures[k]["status"]=="COVERED",(k,failures[k])
unc={x["item"]:x for x in r["dimensions"]["uncertainty_states"]["items"]}
for k in ("CONFLICTED","NOT_APPLICABLE","CANNOT_INFER","UNRESOLVED","NO_LINEAR_READING_ORDER"):
    assert unc[k]["status"]=="COVERED",(k,unc[k])
assert r["dimensions"]["source_realism"]["items"][0]["item"]=="synthetic_text"
def item(dimension,name):
    return next(value for value in r["dimensions"][dimension]["items"]
                if value["item"]==name)
for dimension,name in (
        ("bearer_families","temporal_display"),
        ("temporal_modes","stateful_display"),
        ("temporal_modes","scrolling"),
        ("provenance_requirements","temporal_frame_lineage"),
        ("provenance_requirements","reading_order_dependency"),
        ("provenance_requirements","reconstruction_marked_generated"),
        ("source_realism","synthetic_temporal"),
        ("symbol_dilation_radii","D6_RELATED_BEARERS")):
    assert item(dimension,name)["status"]=="COVERED",(dimension,name,item(dimension,name))
for dimension,name in (
        ("bearer_families","tactile_bearer"),
        ("bearer_families","multimodal_bearer"),
        ("context_scopes","document"),
        ("source_realism","real_world_photo"),
        ("source_realism","real_world_scan"),
        ("source_realism","real_document_extract"),
        ("modalities","tactile"),
        ("modalities","audio"),
        ("modalities","color"),
        ("modalities","light_or_flash")):
    assert item(dimension,name)["status"]=="GAP",(dimension,name,item(dimension,name))
print("coverage-test: PASS")
