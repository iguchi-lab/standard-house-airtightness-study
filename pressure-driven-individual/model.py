"""②P/③P. Use vtsimNX commit 4e957e94f0c13f000b986178b49dee4d200942c8."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd
import vtsimnx as vt

H = vt.standard_house
WEATHER_SHA = 'de98ac5d090e2f42ef004e8effbe70cc13ba9f29985a356bd4927252abfa4af6'
WIND_SHA = '96e29e25061b390874c9ddb52ab869118b3b5aa0f79c32539bba8ee764451ad3'

def weather_inputs(weather_file, wind_file):
    for path, expected in ((weather_file, WEATHER_SHA), (wind_file, WIND_SHA)):
        if sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Published-study input SHA-256 differs: {path}')
    w = vt.read_hasp(weather_file)
    cp = pd.read_csv(wind_file, index_col=0)
    cp.index = pd.to_numeric(cp.index, errors='raise')
    assert cp.index.is_unique and np.isfinite(cp.loc[list(range(1,17))].to_numpy(dtype=float)).all()
    return w, H.facade_pressures(w, cp)

def ventilation(case, gap=1):
    if case not in ('02P','03P'):
        raise ValueError(case)
    branches = H.gap_network(gap, central_air=False)
    if case == '02P':
        crawl = [b for b in H.ventilation['24h'] if b['key'] == '外部->床下->外部']
        assert len(crawl) == 1
        branches.extend(deepcopy(crawl))
    return branches

def build(case, w, pressure, grade=6, gap=1):
    """Complete annual input for the coupled engine, without network calls."""
    if grade not in (4,5,6,7):
        raise ValueError(grade)
    branches = ventilation(case, gap)
    model = f'foundation{grade}' if case == '03P' else ('default' if grade == 4 else f'grade{grade}')
    solar = H.compute_solar(w['直達日射量'], w['水平面拡散日射量'])
    nocturnal = H.compute_nocturnal(w['夜間放射量'])
    ground = vt.ground_temperature_by_depth(
        depth_m=1.0, t_out=w['外気温'], solar_horizontal=solar['日射熱取得量（水平上向き）'],
        nocturnal_horizontal=w['夜間放射量'], deep_layer_depth_m=10.0, deep_layer_temp_c=10.0,
        thermal_conductivity_w_mk=1.5, volumetric_heat_capacity_j_m3k=2.2e6,
        solar_to_surface_temp_coeff=.003, nocturnal_to_surface_temp_coeff=.003, spinup=True,
    )
    surface = H.bind_surface_types(H.surface_types[model], H.layers[model], solar=solar, nocturnal=nocturnal)
    return {
        'simulation': {'index': w.index, 'warmup': {'start': H.WARMUP_START},
                       'tolerance': {'ventilation': 1e-6, 'thermal': 1e-6, 'convergence': 1e-6}},
        'nodes': [*H.gap_nodes(w['外気温'], w['外気絶対湿度']/1000, pressure, central_air=False),
                  {'key': '地下1m', 't': ground}],
        'ventilation_branches': branches,
        'surfaces': H.compose_surfaces(H.surface_rows[model], surface),
        'heat_source': H.heat_source['default'], 'humidity_source': H.humidity_source['default'],
        'aircon': H.aircon['ac4'],
    }
