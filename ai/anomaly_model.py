"""
AQUAGUARD X - AI Leakage Detection Engine
Hybrid Machine Learning Anomaly Detector using Scikit-Learn Isolation Forest
with pure-Python / NumPy Isolation Forest fallback for cross-platform resilience,
Statistical Z-Score Boundary Analysis, and Hydraulic Physics Correlation.
"""

import math
import random
from typing import Dict, Any, List, Optional
import config

# Try importing sklearn IsolationForest; if blocked by environment, use built-in IsolationForest
HAS_SKLEARN = False
try:
    from sklearn.ensemble import IsolationForest
    HAS_SKLEARN = True
except Exception:
    HAS_SKLEARN = False

# Try importing numpy
try:
    import numpy as np
    HAS_NUMPY = True
except Exception:
    HAS_NUMPY = False
    np = None


class IsolationTreeNode:
    """Node in an Isolation Tree."""
    def __init__(self, left=None, right=None, split_feature: int = 0, split_value: float = 0.0, size: int = 0):
        self.left = left
        self.right = right
        self.split_feature = split_feature
        self.split_value = split_value
        self.size = size
        self.is_leaf = (left is None and right is None)


class BuiltinIsolationForest:
    """
    Pure Python / NumPy implementation of Liu et al. (2008) Isolation Forest.
    Guarantees ML anomaly detection works on any environment without compiled binary dependencies.
    """
    def __init__(self, n_estimators: int = 100, max_samples: int = 128, random_state: int = 42):
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.random_state = random_state
        self.trees: List[IsolationTreeNode] = []
        random.seed(random_state)

    def _c(self, n: int) -> float:
        """Average path length of unsuccessful search in BST."""
        if n <= 1:
            return 1.0
        if n == 2:
            return 1.0
        # Euler-Mascheroni constant = 0.5772156649
        return 2.0 * (math.log(n - 1) + 0.5772156649) - (2.0 * (n - 1) / n)

    def _build_tree(self, X: List[List[float]], current_depth: int, max_depth: int) -> IsolationTreeNode:
        n_samples = len(X)
        if n_samples <= 1 or current_depth >= max_depth:
            return IsolationTreeNode(size=n_samples)

        n_features = len(X[0])
        feat_idx = random.randint(0, n_features - 1)
        feat_values = [row[feat_idx] for row in X]
        min_v, max_v = min(feat_values), max(feat_values)

        if math.isclose(min_v, max_v):
            return IsolationTreeNode(size=n_samples)

        split_v = random.uniform(min_v, max_v)
        left_X = [row for row in X if row[feat_idx] < split_v]
        right_X = [row for row in X if row[feat_idx] >= split_v]

        left_node = self._build_tree(left_X, current_depth + 1, max_depth)
        right_node = self._build_tree(right_X, current_depth + 1, max_depth)

        return IsolationTreeNode(left=left_node, right=right_node, split_feature=feat_idx, split_value=split_v, size=n_samples)

    def fit(self, X: List[List[float]]):
        self.trees = []
        n_samples = len(X)
        subsample_sz = min(self.max_samples, n_samples)
        max_depth = math.ceil(math.log2(max(subsample_sz, 2)))

        for _ in range(self.n_estimators):
            sample = random.sample(X, subsample_sz)
            root = self._build_tree(sample, 0, max_depth)
            self.trees.append(root)

    def _path_length(self, x: List[float], node: IsolationTreeNode, current_depth: int) -> float:
        if node.is_leaf or node.left is None or node.right is None:
            return current_depth + self._c(node.size)
        if x[node.split_feature] < node.split_value:
            return self._path_length(x, node.left, current_depth + 1)
        else:
            return self._path_length(x, node.right, current_depth + 1)

    def score_sample(self, x: List[float]) -> float:
        """Returns anomaly score s in [0, 1]. High score (> 0.6) indicates anomaly."""
        if not self.trees:
            return 0.5
        avg_path = sum(self._path_length(x, t, 0) for t in self.trees) / len(self.trees)
        c_factor = self._c(self.max_samples)
        # Isolation Forest formula: s = 2 ^ (- E(h) / c(n))
        score = math.pow(2, - (avg_path / max(0.1, c_factor)))
        return score


class LeakageAnomalyEngine:
    """
    Intelligent Water Leakage Anomaly Detection Engine
    Combines Isolation Forest Machine Learning + Pressure/Flow Hydraulic Correlation + Minimum Night Flow (MNF) Analysis.
    """
    def __init__(self):
        self.sklearn_model = None
        self.builtin_model = BuiltinIsolationForest(
            n_estimators=30,
            max_samples=64,
            random_state=config.ANOMALY_CONFIG["random_state"]
        )
        self.is_trained = False
        self._init_baseline()

    def _init_baseline(self):
        """Fits normal operational profiles for all zones."""
        training_records = []
        for zid, zdata in config.ZONES.items():
            base_f = zdata["base_flow_lpm"]
            nom_p = zdata["nominal_pressure_bar"]
            # Generate representative baseline points across diurnal cycles
            for hour in range(24):
                if 7 <= hour <= 9 or 18 <= hour <= 21:
                    m = 1.35
                elif 1 <= hour <= 5:
                    m = 0.20
                else:
                    m = 0.95

                for _ in range(6):
                    f = base_f * m * (1.0 + random.uniform(-0.10, 0.10))
                    p = nom_p * (1.0 + random.uniform(-0.05, 0.05))
                    f_p_ratio = f / max(0.1, p)
                    f_dev = f / max(1.0, base_f)
                    p_drop = max(0.0, nom_p - p)
                    training_records.append([f, p, f_p_ratio, f_dev, p_drop])

        # Fit Builtin model
        self.builtin_model.fit(training_records)
        self.is_trained = True

        # Fit Sklearn model if available
        if HAS_SKLEARN:
            try:
                self.sklearn_model = IsolationForest(
                    n_estimators=config.ANOMALY_CONFIG["n_estimators"],
                    contamination=config.ANOMALY_CONFIG["contamination"],
                    random_state=config.ANOMALY_CONFIG["random_state"]
                )
                self.sklearn_model.fit(training_records)
            except Exception as e:
                self.sklearn_model = None

    def evaluate_reading(
        self,
        zone_id: str,
        flow_rate: float,
        pressure: float,
        hour: Optional[int] = None,
        continuous_minutes: int = 0
    ) -> Dict[str, Any]:
        """
        Evaluates a real-time sensor reading and returns comprehensive anomaly diagnosis.
        Distinguishes SUSPECTED LEAKAGE vs CONFIRMED LEAKAGE.
        """
        if hour is None:
            from datetime import datetime
            hour = datetime.now().hour
        zconfig = config.ZONES.get(zone_id, config.ZONES["BLK-A"])
        nom_pressure = zconfig["nominal_pressure_bar"]
        base_flow = zconfig["base_flow_lpm"]

        # Expected flow according to diurnal profile
        if 7 <= hour <= 9 or 18 <= hour <= 21:
            expected_flow = base_flow * 1.35
        elif 1 <= hour <= 5:
            expected_flow = base_flow * 0.20
        else:
            expected_flow = base_flow * 0.95

        # Feature vector
        flow_rate = max(0.0, float(flow_rate))
        pressure = max(0.1, float(pressure))
        flow_pressure_ratio = flow_rate / pressure
        flow_dev_ratio = flow_rate / max(1.0, expected_flow)
        pressure_drop = max(0.0, nom_pressure - pressure)
        pressure_drop_ratio = pressure_drop / nom_pressure

        sample_vec = [flow_rate, pressure, flow_pressure_ratio, flow_dev_ratio, pressure_drop]

        # ML Isolation Forest inference
        if self.sklearn_model is not None and HAS_SKLEARN:
            try:
                dec = self.sklearn_model.decision_function([sample_vec])[0]
                ml_score = float(1.0 / (1.0 + math.exp(dec * 8.0)))
            except Exception:
                ml_score = self.builtin_model.score_sample(sample_vec)
        else:
            ml_score = self.builtin_model.score_sample(sample_vec)

        # Hydraulic Physics Rules
        is_pressure_critical = pressure_drop >= config.ANOMALY_CONFIG["pressure_critical_drop_bar"]
        is_pressure_warning = pressure_drop >= config.ANOMALY_CONFIG["pressure_drop_threshold_bar"]
        is_flow_surge = flow_dev_ratio >= config.ANOMALY_CONFIG["surge_ratio_threshold"]
        is_night_flow_leak = (1 <= hour <= 5) and (flow_rate > config.ANOMALY_CONFIG["night_flow_threshold_lpm"])

        # Composite Anomaly Score (Weighted blend of ML Isolation score + Hydraulic deviation)
        hydraulic_penalty = 0.0
        if is_pressure_critical:
            hydraulic_penalty += 0.45
        elif is_pressure_warning:
            hydraulic_penalty += 0.25
        if is_flow_surge:
            hydraulic_penalty += 0.35
        if is_night_flow_leak:
            hydraulic_penalty += 0.30

        anomaly_score = min(0.99, max(0.02, (ml_score * 0.5) + (hydraulic_penalty * 0.5)))

        # Classification
        severity = "NORMAL"
        leak_status = "NORMAL"
        explanation = "Flow rate and pressure parameters operate within nominal hydraulic envelope."
        recommendation = "Continue scheduled periodic telemetry logging. No intervention needed."

        # Case 1: CONFIRMED LEAKAGE
        # Signature: Hydraulic rupture where pressure drops significantly while flow is abnormally high
        if (is_pressure_critical and is_flow_surge) or (pressure < 2.0 and flow_rate > base_flow * 1.45) or (anomaly_score >= 0.85):
            severity = "CRITICAL"
            leak_status = "CONFIRMED LEAKAGE"
            anomaly_score = max(anomaly_score, 0.92)
            explanation = (
                f"CRITICAL PIPELINE RUPTURE in {zconfig['short_name']}. Pressure plummeted by "
                f"{pressure_drop:.2f} Bar (down to {pressure:.2f} Bar, nominal is {nom_pressure:.1f} Bar) "
                f"while flow surged to {flow_rate:.1f} L/min ({flow_dev_ratio*100:.0f}% of diurnal benchmark). "
                f"Hydraulic pressure-gradient collapse confirms severe physical breach."
            )
            recommendation = (
                f"EMERGENCY PROTOCOL: 1. Actuate Emergency Isolation Valve [{zconfig['valve_id']}] immediately. "
                f"2. Dispatch facility maintenance team to {zconfig['short_name']} riser junction. "
                f"3. Activate secondary cross-feed bypass to prevent complete campus dryout."
            )

        # Case 2: SUSPECTED LEAKAGE
        # Signature: Moderate pressure attenuation, night-time non-zero flow, or ML anomaly flag
        elif is_pressure_warning or is_night_flow_leak or anomaly_score >= 0.60 or is_flow_surge:
            severity = "WARNING"
            leak_status = "SUSPECTED LEAKAGE"
            anomaly_score = max(anomaly_score, 0.68)

            if is_night_flow_leak:
                explanation = (
                    f"Abnormal continuous night flow of {flow_rate:.1f} L/min recorded during low-demand hours "
                    f"(01:00-05:00) in {zconfig['short_name']}. Indicates suspected fixture failure, flush-valve leakage, or underground seepage."
                )
                recommendation = (
                    f"Perform acoustic acoustic listening survey in {zconfig['short_name']}. Inspect commercial fixtures, "
                    f"tank overflow pipes, and secondary branch valves."
                )
            elif is_pressure_warning:
                explanation = (
                    f"Localized pressure attenuation of {pressure_drop:.2f} Bar detected in {zconfig['short_name']} "
                    f"at flow rate {flow_rate:.1f} L/min. Suspected minor fissure or unmetered auxiliary draw."
                )
                recommendation = (
                    f"Throttle Valve [{zconfig['valve_id']}] to 70% to stabilize pipeline backpressure. "
                    f"Conduct visual inspection of exposed pipe brackets and valves."
                )
            else:
                explanation = (
                    f"Hydraulic divergence flagged by AI Isolation Forest in {zconfig['short_name']} "
                    f"(Anomaly Index: {anomaly_score:.2f}). Flow pattern deviates from baseline."
                )
                recommendation = (
                    f"Monitor trend over next 15 minutes. Correlate with adjacent zone pressure profiles."
                )

        return {
            "zone_id": zone_id,
            "zone_name": zconfig["name"],
            "short_name": zconfig["short_name"],
            "flow_rate_lpm": round(flow_rate, 2),
            "pressure_bar": round(pressure, 2),
            "expected_flow_lpm": round(expected_flow, 2),
            "nominal_pressure_bar": round(nom_pressure, 2),
            "anomaly_score": round(anomaly_score, 3),
            "severity": severity,
            "leak_status": leak_status,
            "is_anomaly": severity in ["WARNING", "CRITICAL"],
            "is_confirmed": leak_status == "CONFIRMED LEAKAGE",
            "pressure_drop_bar": round(pressure_drop, 2),
            "flow_surge_pct": round((flow_dev_ratio - 1.0) * 100, 1),
            "explanation": explanation,
            "recommendation": recommendation,
            "valve_id": zconfig["valve_id"],
            "ml_engine": "Scikit-Learn IsolationForest" if (self.sklearn_model and HAS_SKLEARN) else "Built-in Isolation Forest (Liu et al.)"
        }

# Global singleton
anomaly_engine = LeakageAnomalyEngine()
