import numpy as np

LOCATIONS = np.array(["Saddar", "Commercial Market", "Murree Road", "Satellite Town"])
TRAFFIC = np.array([
    [1200, 1350, 1280, 1500, 1420, 1600, 1550],
    [950, 1020, 1100, 980, 1250, 1180, 1300],
    [1800, 1950, 2100, 2050, 2200, 2300, 2250],
    [700, 760, 820, 790, 850, 900, 880]
], dtype=float)
AQI = np.array([
    [95, 105, 110, 125, 118, 130, 120],
    [80, 85, 90, 88, 92, 98, 100],
    [130, 145, 155, 160, 170, 180, 175],
    [65, 70, 72, 75, 78, 80, 76]
], dtype=float)

def analyze(locations=None, traffic=None, aqi=None, traffic_threshold=1500, aqi_threshold=150):
    locations = np.asarray(locations if locations is not None else LOCATIONS)
    traffic = np.asarray(traffic if traffic is not None else TRAFFIC, dtype=float)
    aqi = np.asarray(aqi if aqi is not None else AQI, dtype=float)
    if traffic.ndim != 2 or aqi.ndim != 2 or traffic.shape != aqi.shape or traffic.shape[0] != len(locations):
        raise ValueError("Traffic and AQI must be matching 2D arrays with one row per location.")
    if traffic.shape[1] < 2 or not np.isfinite(traffic).all() or not np.isfinite(aqi).all():
        raise ValueError("Dataset needs at least two days and cannot contain missing or invalid numbers.")

    traffic_avg = traffic.mean(axis=1)
    aqi_avg = aqi.mean(axis=1)
    daily_traffic = traffic.mean(axis=0)
    daily_aqi = aqi.mean(axis=0)
    traffic_total = traffic.sum(axis=1)
    traffic_pct = ((traffic[:, -1] - traffic[:, 0]) / traffic[:, 0]) * 100
    # Broadcasting: a different illustrative adjustment is applied per location.
    adjusted_scenario = traffic * (1 + np.array([.02, .04, .06, .03])[:len(locations), None])
    x = np.arange(1, traffic.shape[1] + 1)
    predictions, slopes = [], []
    for row in traffic:
        slope, intercept = np.polyfit(x, row, 1)
        predictions.append(float(slope * (len(x) + 1) + intercept))
        slopes.append(float(slope))
    aqi_flags = []
    for i, j in np.argwhere(aqi > aqi_threshold):
        aqi_flags.append({"location": str(locations[i]), "day": int(j+1), "value": float(aqi[i,j]), "reason": f"AQI above {aqi_threshold}"})
    traffic_flags = []
    for i, j in np.argwhere(traffic > traffic_threshold):
        traffic_flags.append({"location": str(locations[i]), "day": int(j+1), "value": float(traffic[i,j]), "reason": f"Traffic above {traffic_threshold} vehicles"})
    z = (traffic - traffic.mean()) / (traffic.std() or 1)
    for i, j in np.argwhere(np.abs(z) > 1.5):
        traffic_flags.append({"location": str(locations[i]), "day": int(j+1), "value": float(traffic[i,j]), "reason": "Unusually far from overall mean (z-score > 1.5)"})
    traffic_rank = np.argsort(traffic_avg)[::-1]
    aqi_rank = np.argsort(aqi_avg)[::-1]
    return {
        "locations": locations.tolist(), "traffic": traffic.tolist(), "aqi": aqi.tolist(),
        "days": [f"Day {i+1}" for i in range(traffic.shape[1])],
        "traffic_avg": traffic_avg.tolist(), "aqi_avg": aqi_avg.tolist(),
        "daily_traffic": daily_traffic.tolist(), "daily_aqi": daily_aqi.tolist(),
        "traffic_total": traffic_total.tolist(), "traffic_pct_change": traffic_pct.tolist(),
        "predicted_traffic": [max(0, round(v, 1)) for v in predictions], "traffic_slopes": slopes,
        "traffic_rank": [str(locations[i]) for i in traffic_rank],
        "aqi_rank": [str(locations[i]) for i in aqi_rank],
        "traffic_flags": traffic_flags, "aqi_flags": aqi_flags,
        "overall_traffic_mean": float(traffic.mean()), "overall_aqi_mean": float(aqi.mean()),
        "traffic_median": float(np.median(traffic)), "traffic_min": float(traffic.min()),
        "traffic_max": float(traffic.max()), "traffic_std": float(traffic.std()),
        "traffic_p75": float(np.percentile(traffic, 75)),
        "aqi_median": float(np.median(aqi)), "aqi_min": float(aqi.min()),
        "aqi_max": float(aqi.max()), "aqi_std": float(aqi.std()),
        "aqi_p75": float(np.percentile(aqi, 75)),
        "array_info": {"traffic_ndim": int(traffic.ndim), "traffic_shape": list(traffic.shape),
                       "traffic_size": int(traffic.size), "aqi_ndim": int(aqi.ndim),
                       "aqi_shape": list(aqi.shape), "aqi_size": int(aqi.size)},
        "scenario_10_percent": (traffic * 1.10).round(1).tolist(),
        "broadcast_adjusted": adjusted_scenario.round(1).tolist(),
        "high_traffic_count": int((traffic > traffic_threshold).sum()),
        "high_aqi_count": int((aqi > aqi_threshold).sum()),
        "traffic_threshold": traffic_threshold, "aqi_threshold": aqi_threshold,
        "data_note": "Fictional educational sample data; not live sensor readings."
    }
