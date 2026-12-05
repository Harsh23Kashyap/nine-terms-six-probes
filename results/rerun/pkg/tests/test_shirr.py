import json
import os

import numpy as np
import pytest

import common
import run_extension
import shirr
from prt import integrity


def point_light_map(w=64):
    img = np.zeros((w, w, 1))
    img[w // 2, w // 2, 0] = 1.0
    return img


def test_point_light_reaches_the_order2_bound():
    img = point_light_map()
    n, _ = shirr.normals_grid(128)
    e9 = shirr.irradiance9(shirr.prefilter(img), n)
    eref = shirr.reference_irradiance(*shirr.aggregate(img, 1), n)
    err = np.abs(e9 - eref) / shirr.total_intensity(img)
    assert err.max() == pytest.approx(0.09375, abs=0.002)


def test_uniform_light_gives_pi():
    img = np.ones((200, 200, 1))
    n, _ = shirr.normals_grid(32)
    assert np.allclose(shirr.irradiance9(shirr.prefilter(img), n), np.pi, atol=2e-3)
    assert np.allclose(shirr.reference_irradiance(*shirr.aggregate(img, 4), n), np.pi, atol=2e-2)


def test_read_pfm_flips_rows(tmp_path):
    data = np.arange(2 * 3 * 3, dtype="<f4").reshape(2, 3, 3)
    p = tmp_path / "x.pfm"
    p.write_bytes(b"PF\n3 2\n-1.0\n" + data.tobytes())
    assert np.array_equal(shirr.read_pfm(p), data[::-1])


def test_concentration_and_removal():
    img = point_light_map() * 1000 + 0.01
    assert shirr.concentration(img) > 0.9
    flat = shirr.remove_brightest(img)
    assert shirr.concentration(flat) < 0.05


def test_spearman_exact():
    assert shirr.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert shirr.spearman_exact_p(1.0, 5) == pytest.approx(1 / 120)
    assert shirr.critical_rho(6) == pytest.approx(0.8286, abs=1e-4)
    assert shirr.critical_rho(3) is None


def test_runner_refuses_without_seal(tmp_path):
    assert run_extension.main(pkg=str(tmp_path), cache=str(tmp_path)) == 2
    assert not (tmp_path / "results" / "extension").exists()


def test_runner_refuses_on_changed_file(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("a")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    (tmp_path / "PROTOCOL.md").write_text("b")
    assert run_extension.preflight(str(tmp_path)) == ["changed: PROTOCOL.md"]
    assert run_extension.main(pkg=str(tmp_path), cache=str(tmp_path)) == 2


def test_runner_refuses_to_overwrite(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("a")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    (tmp_path / "results" / "extension").mkdir(parents=True)
    assert run_extension.main(pkg=str(tmp_path), cache=str(tmp_path)) == 2


def test_open_new_refuses_existing(tmp_path):
    p = tmp_path / "r.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))


def test_decision_rule():
    rows = {f"p{i}": {"concentration_1pct": c, "peak_to_mean": c, "maximum": 0.01 + c / 10, "average": 0.005,
                      "drop_fraction": 0.6, "removal_shift_pp": 1.0} for i, c in enumerate([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])}
    assert run_extension.decide(rows)["verdict"] == "supported"
    for i, r in enumerate(rows.values()):
        r["maximum"] = [0.03, 0.01, 0.05, 0.02, 0.04, 0.015][i]
        r["removal_shift_pp"] = 0.1
        r["drop_fraction"] = 0.05
    assert run_extension.decide(rows)["verdict"] == "not supported"
    for r in rows.values():
        r["concentration_1pct"] = min(r["concentration_1pct"], 0.29)
    assert run_extension.decide(rows)["verdict"] == "inconclusive"


def test_heldout_lock_lists_six_probes():
    lock = json.load(open(os.path.join(common.PKG, "environment", "inputs.lock.json")))
    assert sorted(lock["heldout"]) == sorted(f"{n}_probe.pfm" for n in run_extension.HELDOUT)
