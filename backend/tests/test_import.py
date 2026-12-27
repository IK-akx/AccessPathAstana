"""Automated checks for the import part of T13."""
from accesspath.osm_import import kerb_height, missing_report, number, read_osm

OSM = """<osm version="0.6">
<node id="1" lat="51.095" lon="71.410"/><node id="2" lat="51.095" lon="71.411"/>
<node id="3" lat="51.096" lon="71.411"><tag k="kerb" v="raised"/></node>
<way id="10"><nd ref="1"/><nd ref="2"/><tag k="highway" v="footway"/><tag k="incline" v="up"/></way>
<way id="11"><nd ref="2"/><nd ref="3"/><tag k="highway" v="footway"/><tag k="footway" v="crossing"/></way>
<way id="12"><nd ref="1"/><nd ref="99"/><tag k="highway" v="footway"/></way>
<way id="13"><nd ref="1"/><nd ref="3"/><tag k="highway" v="motorway"/></way>
<way id="14"><nd ref="1"/><nd ref="3"/><tag k="highway" v="footway"/><tag k="access" v="private"/></way>
</osm>"""


def test_T13_unknown_stays_unknown_and_bad_ways_are_flagged(tmp_path):
    f = tmp_path / "a.osm"
    f.write_text(OSM)
    g, rejected = read_osm(f)
    edges = {e.id: e for e in g.edges}
    assert set(edges) == {"w10.0f", "w10.0b", "w11.0f", "w11.0b"}
    assert rejected == ["12"]                          # refers to a node that is not in the file
    assert edges["w10.0f"].incline_pct is None         # incline=up gives no number
    assert edges["w10.0f"].width_m is None
    crossing = edges["w11.0f"]                         # one kerb raised, the other not described
    assert crossing.kerb_m == 0.15 and crossing.kerb_unknown


def test_T13_slope_sign_follows_direction(demo):
    edges = {e.id: e for e in demo.edges}
    assert edges["w101.0f"].incline_pct == 1 and edges["w101.0b"].incline_pct == -1


def test_T13_parsers():
    assert number("5%", "%") == 5 and number("up", "%") is None and number(None) is None
    assert kerb_height({"kerb": "raised", "kerb:height": "0.08"}) == 0.08
    assert kerb_height({"kerb": "yes"}) is None


def test_T13_report(demo):
    report = missing_report(demo)
    assert report["edges_with_undescribed_kerb"] == 1
    assert 0 < report["unknown_share_by_length"]["incline_pct"] < 1
