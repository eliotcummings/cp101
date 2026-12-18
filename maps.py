import json

import branca.colormap as cm
import folium
import geopandas as gpd
import numpy as np
import pandas as pd
from folium import Element

CENTER = [37.78, -122.15]
TILES = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}"
TILES_ATTR = "Tiles &copy; Esri"
ATTR_NOTE = "Data: LEHD LODES 2023, Census TIGER/Line 2023, ACS, BART GTFS"

# five classes of share of accessible jobs lost, light to dark
LOSS_BREAKS = [10, 25, 50, 75]
LOSS_COLORS = ["#fee8c8", "#fdbb84", "#fc8d59", "#e34a33", "#b30000"]

PANEL_CSS = """
<style>
.panel {position:absolute; z-index:1000; background:rgba(255,255,255,.95); padding:10px 12px;
  border-radius:6px; box-shadow:0 1px 6px rgba(0,0,0,.3); font:13px/1.4 -apple-system,Segoe UI,Arial,sans-serif;
  color:#222; max-width:260px}
.panel h4 {margin:0 0 6px; font-size:14px}
.panel button {border:1px solid #888; background:#fff; padding:3px 9px; margin-right:4px; border-radius:4px; cursor:pointer}
.panel button.on {background:#222; color:#fff; border-color:#222}
.panel input[type=range] {width:100%}
.panel .sw {display:inline-block; width:12px; height:12px; margin-right:5px; vertical-align:-2px; border:1px solid #777}
.panel .small {font-size:11px; color:#555}
</style>
"""


def loss_color(pct):
    if pct is None or pd.isna(pct):
        return "#ffffff"
    for brk, col in zip(LOSS_BREAKS, LOSS_COLORS):
        if pct < brk:
            return col
    return LOSS_COLORS[-1]


def loss_legend_html():
    labels = ["under 10%", "10-25%", "25-50%", "50-75%", "75% or more"]
    rows = "".join('<div><span class="sw" style="background:%s"></span>%s</div>' % (c, l)
                   for c, l in zip(LOSS_COLORS, labels))
    rows += '<div><span class="sw" style="background:#fff;border-style:dashed"></span>no result</div>'
    return rows


def base_map():
    m = folium.Map(location=CENTER, zoom_start=9, tiles=None, control_scale=True)
    folium.TileLayer(TILES, attr=TILES_ATTR, name="Basemap", control=False).add_to(m)
    return m


def add_panel(m, html, position):
    m.get_root().header.add_child(Element(PANEL_CSS))
    m.get_root().html.add_child(Element('<div class="panel" style="%s">%s</div>' % (position, html)))


def add_script(m, js):
    body = js.replace("__MAP__", m.get_name())
    # the map itself is created later in the page, so wait for load
    m.get_root().script.add_child(Element("window.addEventListener('load', function() {\n" + body + "\n});"))


def load_stations_by_radius(path_jobs, path_coords):
    jobs = pd.read_csv(path_jobs)
    coords = pd.read_csv(path_coords)[["stop_id", "stop_lat", "stop_lon"]].drop_duplicates("stop_id")
    return jobs.merge(coords, on="stop_id", how="left")


def simplify_tracts(path, meters=25):
    tracts = gpd.read_file(path)
    tracts["geometry"] = tracts.geometry.simplify(meters)
    tracts["area_km2"] = tracts.geometry.area / 1e6
    tracts["density"] = tracts["C000"] / tracts["area_km2"]
    tracts = tracts.to_crs("EPSG:4326")
    return tracts[["GEOID", "county", "C000", "CE01", "density", "geometry"]]


def build_density_map(tracts, stations, out_path, radii=(250, 500, 1000)):
    """Job density by tract with BART catchment circles. One layer per catchment radius."""
    m = base_map()
    cmap = cm.LinearColormap(["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"],
                             vmin=0, vmax=4.5,
                             caption="Jobs per sq km, log10 scale (tract level, 2023)")

    def style(f):
        d = f["properties"]["density"]
        v = np.log10(d + 1) if d is not None else 0
        return {"fillColor": cmap(min(v, 4.5)), "color": "#ffffff", "weight": 0.3, "fillOpacity": 0.8}

    tracts = tracts.copy()
    tracts["density"] = tracts["density"].round(0)
    folium.GeoJson(tracts.to_json(), name="Job density by tract", style_function=style,
                   tooltip=folium.GeoJsonTooltip(fields=["county", "C000", "CE01", "density"],
                                                 aliases=["County", "Jobs", "Low-wage jobs", "Jobs per sq km"],
                                                 localize=True)).add_to(m)

    top = stations["jobs_total"].max()
    for r in radii:
        group = folium.FeatureGroup(name="Catchment %d m" % r, show=(r == 500))
        sub = stations[stations["radius"] == r]
        for _, s in sub.iterrows():
            tip = ("<b>%s</b> (%s)<br>Jobs within %d m: %s<br>Low-wage jobs: %s (%.1f%%)"
                   % (s["stop_name"], s["county"], r, format(round(s["jobs_total"]), ","),
                      format(round(s["jobs_low"]), ","), s["lowwage_pct"]))
            folium.Circle([s["stop_lat"], s["stop_lon"]], radius=r, color="#c0392b", weight=1,
                          fill=True, fill_opacity=0.1).add_to(group)
            folium.CircleMarker([s["stop_lat"], s["stop_lon"]],
                                radius=3 + 14 * np.sqrt(s["jobs_total"] / top),
                                color="#ffffff", weight=1.2, fill=True, fill_color="#c0392b",
                                fill_opacity=0.95, tooltip=tip).add_to(group)
        group.add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    add_panel(m, "<h4>Jobs near BART stations</h4>Circles are the walking catchment drawn to scale; "
                 "dots are sized by jobs inside it. Switch the radius in the layer list.<br>"
                 '<div style="margin-top:6px"><b>Jobs per sq km (log scale)</b></div>'
                 '<div style="height:10px;background:linear-gradient(to right,#eff3ff,#bdd7e7,#6baed6,#3182bd,#08519c)"></div>'
                 '<div class="small" style="display:flex;justify-content:space-between"><span>0</span><span>100</span><span>1,000</span><span>10,000+</span></div>'
                 '<span class="small">' + ATTR_NOTE + "</span>", "bottom:50px; left:10px")
    m.save(out_path)
    return out_path


ANIMATION_JS = """
var DATA = __DATA__;
var map = __MAP__;
var mode = 'walk', t = 0, playing = false, timer = null;
var maxJobs = Math.max.apply(null, DATA.map(function(d){return d.pre;}));
var markers = [];

function radiusFor(jobs) { return 3 + 26 * Math.sqrt(jobs / maxJobs); }
function jobsAt(d) {
  if (d.post === null) { return d.pre; }
  return d.pre + (d.post - d.pre) * t;
}
function fmt(x) { return Math.round(x).toLocaleString(); }

DATA.forEach(function(d) {
  var mk = L.circleMarker([d.lat, d.lon], {weight: 1.2, color: '#444', fillOpacity: 0.85});
  var lines = '<b>' + d.station + '</b><br>' + (d.mode === 'walk' ? 'Walking' : 'Driving') + ' to BART<br>' +
    'Before cuts: ' + fmt(d.pre) + ' jobs<br>';
  if (d.post === null) { lines += 'After cuts: no result in source data'; }
  else { lines += 'After cuts: ' + fmt(d.post) + ' jobs<br>Lost: ' + fmt(d.lost) +
    (d.pct === null ? '' : ' (' + d.pct.toFixed(1) + '%)'); }
  if (d.note && d.post !== null) { lines += '<br><i>' + d.note + '</i>'; }
  mk.bindTooltip(lines, {sticky: true});
  d.marker = mk;
  markers.push(mk);
});

function refresh() {
  var totalPre = 0, totalNow = 0;
  DATA.forEach(function(d) {
    var mk = d.marker;
    if (d.mode !== mode) { if (map.hasLayer(mk)) { map.removeLayer(mk); } return; }
    if (!map.hasLayer(mk)) { mk.addTo(map); }
    var j = jobsAt(d);
    mk.setRadius(radiusFor(j));
    var missing = (d.post === null || d.pre === 0);
    mk.setStyle({fillColor: missing ? '#ffffff' : d.color, dashArray: missing ? '3' : null});
    totalPre += d.pre;
    if (d.post !== null) { totalNow += jobsAt(d); } else { totalPre -= d.pre; }
  });
  document.getElementById('tlabel').textContent = t < 0.02 ? 'Before cuts' : (t > 0.98 ? 'After cuts' : 'Transition');
  document.getElementById('tslider').value = Math.round(t * 100);
  document.getElementById('ttotal').textContent = fmt(totalNow) + ' of ' + fmt(totalPre) + ' jobs';
  document.getElementById('tpct').textContent = totalPre > 0 ? (100 * (totalPre - totalNow) / totalPre).toFixed(1) + '% lost' : '';
}

function setMode(m2) {
  mode = m2;
  document.getElementById('bwalk').className = m2 === 'walk' ? 'on' : '';
  document.getElementById('bdrive').className = m2 === 'drive' ? 'on' : '';
  refresh();
}

function play() {
  if (playing) { playing = false; clearInterval(timer); document.getElementById('bplay').textContent = 'Play'; return; }
  playing = true;
  document.getElementById('bplay').textContent = 'Pause';
  if (t >= 1) { t = 0; }
  timer = setInterval(function() {
    t = Math.min(1, t + 0.02);
    refresh();
    if (t >= 1) { playing = false; clearInterval(timer); document.getElementById('bplay').textContent = 'Replay'; }
  }, 40);
}

document.getElementById('bwalk').onclick = function() { setMode('walk'); };
document.getElementById('bdrive').onclick = function() { setMode('drive'); };
document.getElementById('bplay').onclick = play;
document.getElementById('tslider').oninput = function() { t = this.value / 100; refresh(); };
refresh();
"""


def build_job_loss_map(scenarios, out_path):
    """Animated map: accessible jobs per station before and after the service cuts."""
    m = base_map()
    rows = []
    for _, r in scenarios.iterrows():
        post = None if pd.isna(r["jobs_post_cut"]) else float(r["jobs_post_cut"])
        pct = None if pd.isna(r["pct_jobs_lost"]) else float(r["pct_jobs_lost"])
        lost = None if pd.isna(r["jobs_lost"]) else float(r["jobs_lost"])
        note = "" if pd.isna(r["note"]) else r["note"]
        rows.append({"station": r["station"], "mode": r["mode"], "lat": r["lat"], "lon": r["lon"],
                     "pre": float(r["jobs_pre_cut"]), "post": post, "lost": lost, "pct": pct,
                     "note": note, "color": loss_color(pct)})
    panel = (
        "<h4>Jobs reachable in 45 minutes</h4>"
        '<div style="margin-bottom:6px"><button id="bwalk" class="on">Walk to BART</button>'
        '<button id="bdrive">Drive to BART</button></div>'
        '<div style="margin-bottom:4px"><button id="bplay">Play</button> <b id="tlabel">Before cuts</b></div>'
        '<input id="tslider" type="range" min="0" max="100" value="0">'
        '<div><b id="ttotal"></b> <span id="tpct"></span></div>'
        '<div style="margin:6px 0 2px"><b>Share of jobs lost</b></div>' + loss_legend_html() +
        '<div class="small" style="margin-top:6px">Dot size shows jobs reachable from the station catchment.</div>')
    add_panel(m, panel, "top:10px; right:10px")
    add_script(m, ANIMATION_JS.replace("__DATA__", json.dumps(rows)))
    m.save(out_path)
    return out_path


EQUITY_JS = """
var BG = __BG__;
var ST = __ST__;
var map = __MAP__;
var mode = 'walk', variable = 'B19013_001E';
var VARS = __VARS__;
var RAMP = ['#f2f0f7', '#cbc9e2', '#9e9ac8', '#756bb1', '#54278f'];
var layer = null;

function pc(v) { return (v === null || v === undefined) ? 'n/a' : v.toFixed(1) + '%'; }
function clean(v) { return (v === null || v === undefined || v < 0) ? null : v; }

function breaksFor(feats) {
  var vals = feats.map(function(f) { return clean(f.properties[variable]); })
                  .filter(function(v) { return v !== null; }).sort(function(a, b) { return a - b; });
  var out = [];
  for (var i = 1; i < 5; i++) { out.push(vals[Math.floor(vals.length * i / 5)]); }
  return out;
}

function colorFor(v, br) {
  if (v === null) { return '#dddddd'; }
  for (var i = 0; i < br.length; i++) { if (v < br[i]) { return RAMP[i]; } }
  return RAMP[4];
}

function fmtVal(v) {
  if (clean(v) === null) { return 'n/a'; }
  return variable === 'B19013_001E' || variable === 'B01003_001E' ? Math.round(v).toLocaleString() : v.toFixed(1) + '%';
}

function draw() {
  if (layer) { map.removeLayer(layer); }
  var feats = BG.features.filter(function(f) { return f.properties.mode === mode; });
  var br = breaksFor(feats);
  layer = L.geoJSON({type: 'FeatureCollection', features: feats}, {
    style: function(f) {
      return {fillColor: colorFor(clean(f.properties[variable]), br), fillOpacity: 0.75, color: '#fff', weight: 0.4};
    },
    onEachFeature: function(f, l) {
      var p = f.properties;
      l.bindTooltip('Assigned to <b>' + p.station_name + '</b><br>Population: ' + (p.B01003_001E === null ? 'n/a' : Math.round(p.B01003_001E).toLocaleString()) +
        '<br>Median household income: ' + (clean(p.B19013_001E) === null ? 'n/a' : '$' + Math.round(p.B19013_001E).toLocaleString()) +
        '<br>Black: ' + pc(p.pct_black) + '<br>Hispanic: ' + pc(p.pct_hispanic) + '<br>Asian: ' +
        pc(p.pct_asian) + '<br>White: ' + pc(p.pct_white), {sticky: true});
    }
  }).addTo(map);
  layer.bringToBack();
  var lab = ['lowest fifth', '', 'middle', '', 'highest fifth'];
  var html = '';
  for (var i = 0; i < 5; i++) {
    html += '<div><span class="sw" style="background:' + RAMP[i] + '"></span>' +
      (i === 0 ? 'under ' + fmtVal(br[0]) : (i === 4 ? fmtVal(br[3]) + ' or more' : fmtVal(br[i - 1]) + ' to ' + fmtVal(br[i]))) + '</div>';
  }
  document.getElementById('bglegend').innerHTML = html;
  stationLayer.eachLayer(function(l) { l.setStyle({opacity: l.options.mode === mode ? 1 : 0, fillOpacity: l.options.mode === mode ? 0.95 : 0}); });
}

var stationLayer = L.layerGroup().addTo(map);
ST.forEach(function(d) {
  var tip = '<b>' + d.station + '</b><br>' + (d.mode === 'walk' ? 'Walking' : 'Driving') + '<br>' +
    (d.pct === null ? 'Jobs lost: no result' : 'Jobs lost: ' + d.pct.toFixed(1) + '% (' + Math.round(d.lost).toLocaleString() + ')');
  var mk = L.circleMarker([d.lat, d.lon], {radius: 7, weight: 2, color: '#111', fillColor: d.color, fillOpacity: 0.95, mode: d.mode});
  mk.bindTooltip(tip, {sticky: true});
  mk.addTo(stationLayer);
  mk.bringToFront();
});

document.getElementById('bwalk').onclick = function() { mode = 'walk'; this.className = 'on'; document.getElementById('bdrive').className = ''; draw(); };
document.getElementById('bdrive').onclick = function() { mode = 'drive'; this.className = 'on'; document.getElementById('bwalk').className = ''; draw(); };
document.getElementById('vsel').onchange = function() { variable = this.value; draw(); };
draw();
"""


def build_equity_map(block_groups_path, scenarios, out_path):
    """Block-group demographics for the area each station serves, with stations colored by jobs lost."""
    m = base_map()
    with open(block_groups_path) as f:
        bg = json.load(f)
    variables = {"B19013_001E": "Median household income", "B01003_001E": "Total population",
                 "pct_black": "Black population (%)", "pct_hispanic": "Hispanic population (%)",
                 "pct_asian": "Asian population (%)", "pct_white": "White population (%)"}
    for feat in bg["features"]:
        p = feat["properties"]
        p["B19013_001E"] = None if (p["B19013_001E"] is None or p["B19013_001E"] < 0) else p["B19013_001E"]
    st = []
    for _, r in scenarios.iterrows():
        pct = None if pd.isna(r["pct_jobs_lost"]) else float(r["pct_jobs_lost"])
        lost = None if pd.isna(r["jobs_lost"]) else float(r["jobs_lost"])
        st.append({"station": r["station"], "mode": r["mode"], "lat": r["lat"], "lon": r["lon"],
                   "pct": pct, "lost": lost, "color": loss_color(pct)})
    options = "".join('<option value="%s">%s</option>' % (k, v) for k, v in variables.items())
    panel = (
        "<h4>Who lives where service is cut</h4>"
        '<div style="margin-bottom:6px"><button id="bwalk" class="on">Walk catchments</button>'
        '<button id="bdrive">Drive catchments</button></div>'
        '<div style="margin-bottom:6px">Shade block groups by<br><select id="vsel">' + options + "</select></div>"
        '<div id="bglegend"></div><div style="margin:6px 0 2px"><b>Station: share of jobs lost</b></div>'
        + loss_legend_html() +
        '<div class="small" style="margin-top:6px">Block groups are shaded in fifths. Only block groups assigned to a '
        "station catchment are shown.</div>")
    add_panel(m, panel, "top:10px; right:10px")
    js = (EQUITY_JS.replace("__BG__", json.dumps(bg, separators=(",", ":")))
          .replace("__ST__", json.dumps(st)).replace("__VARS__", json.dumps(variables)))
    add_script(m, js)
    m.save(out_path)
    return out_path


def catchment_demographics(block_groups_path):
    """Population-weighted catchment demographics for each station and mode."""
    with open(block_groups_path) as f:
        feats = json.load(f)["features"]
    df = pd.DataFrame([x["properties"] for x in feats])
    df.loc[df["B19013_001E"] < 0, "B19013_001E"] = np.nan
    rows = []
    for (name, mode), g in df.groupby(["station_name", "mode"]):
        pop = g["B01003_001E"].sum()
        inc = g.dropna(subset=["B19013_001E"])
        rows.append({"station": name, "mode": mode, "population": pop, "block_groups": len(g),
                     "pct_black": np.average(g["pct_black"], weights=g["B01003_001E"]) if pop else np.nan,
                     "pct_hispanic": np.average(g["pct_hispanic"], weights=g["B01003_001E"]) if pop else np.nan,
                     "median_income_wtd": (np.average(inc["B19013_001E"], weights=inc["B01003_001E"])
                                           if inc["B01003_001E"].sum() else np.nan)})
    return pd.DataFrame(rows)
