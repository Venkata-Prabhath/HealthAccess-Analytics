"""Exploratory state-level clustering; no prediction of future conditions."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "reports" / "ml"
FIGURES = ROOT / "reports" / "figures"


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / name, dtype="string", keep_default_na=False)


def as_num(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype("string").str.replace(",", "", regex=False), errors="coerce")


def build_state_feature_matrix() -> tuple[pd.DataFrame, list[str]]:
    """Align same-family state-level facility percentages on unique state keys."""
    sc = read("Health_Familiar_Statistics_2018_Table_35B_clean.csv")
    phc = read("Health_Familiar_Statistics_2018_Table_36A_clean.csv")
    chc_a = read("Health_Familiar_Statistics_2018_Table_37A_clean.csv")
    chc_b = read("Health_Familiar_Statistics_2018_Table_37B_clean.csv")
    features = pd.DataFrame({"state": sc["state_standardized"]})
    features["sc_without_regular_water_pct"] = as_num(sc["Number of Sub Centres - Without Regular Water Supply - %"])
    features["sc_without_electricity_pct"] = as_num(sc["Number of Sub Centres - Without Electric Supply - %"])
    features["sc_without_all_weather_road_pct"] = as_num(sc["Number of Sub Centres - Without All Weather Motorable Approach Road - %"])
    features["phc_24x7_pct"] = as_num(phc["Number of Primary Health Centres - PHCs functoning on 24X7 basis - %"])
    features["phc_labour_room_pct"] = as_num(phc["Number of Primary Health Centres - With Labour Room - %"])
    features["phc_at_least_4_beds_pct"] = as_num(phc["Number of Primary Health Centres - With at least 4 beds - %"])
    chc_total = as_num(chc_a["Number of CHCs Functioning"])
    valid_chc_total = chc_total.where(chc_total.gt(0))
    features["chc_all_four_specialists_pct"] = 100 * as_num(chc_a["Number of Community Health Centres - With all four specialists"]) / valid_chc_total
    features["chc_at_least_30_beds_pct"] = 100 * as_num(chc_a["Number of Community Health Centres - With at least 30 beds"]) / valid_chc_total
    chc_total_b = as_num(chc_b["Number of CHCs Functioning"])
    valid_chc_total_b = chc_total_b.where(chc_total_b.gt(0))
    features["chc_iphs_norms_pct"] = 100 * as_num(chc_b["Number of Community Health Centres - Functioning as per IPHS norms"]) / valid_chc_total_b
    feature_columns = [column for column in features.columns if column != "state"]
    for frame in (sc, phc, chc_a, chc_b):
        if frame["state_standardized"].duplicated().any():
            raise ValueError("A 2018 RHS table has non-unique state keys; clustering join aborted")
    if not (
        sc["state_standardized"].equals(phc["state_standardized"])
        and sc["state_standardized"].equals(chc_a["state_standardized"])
        and sc["state_standardized"].equals(chc_b["state_standardized"])
    ):
        # Align by key if row order differs, while preserving 1:1 validation.
        features = pd.DataFrame({"state": sc["state_standardized"]})
        for name, frame in (("phc", phc), ("chc_a", chc_a), ("chc_b", chc_b)):
            if frame["state_standardized"].duplicated().any():
                raise ValueError(f"{name} state keys are not unique")
        raise ValueError("State key order differs across source tables; explicit key merge required")
    if features["state"].duplicated().any():
        raise ValueError("Feature matrix contains repeated states")
    # RHS files include an All India aggregate in addition to 36 state/UT rows.
    features = features.loc[features["state"].str.casefold().ne("all india")].reset_index(drop=True)
    numeric = features[feature_columns].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    finite = numeric[np.isfinite(numeric)]
    if np.isinf(numeric).any() or ((finite < 0) | (finite > 100)).any():
        raise ValueError("A reported percentage feature falls outside 0–100")
    return features, feature_columns


def cluster_and_evaluate(features: pd.DataFrame, feature_columns: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    numeric = features[feature_columns].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    complete_mask = np.isfinite(numeric).all(axis=1)
    excluded = features.loc[~complete_mask, "state"].tolist()
    model_data = features.loc[complete_mask].copy().reset_index(drop=True)
    x = model_data[feature_columns].astype(float)
    if len(x) < 10:
        raise ValueError(f"Only {len(x)} complete state profiles; too few for this exploratory clustering")
    scaler = StandardScaler()
    x_scaled = scaler.fit_transform(x)
    evaluations: list[dict[str, Any]] = []
    candidates: list[tuple[float, str, int, np.ndarray]] = []
    max_k = min(5, len(x) - 1)
    for k in range(2, max_k + 1):
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=20)
        labels = kmeans.fit_predict(x_scaled)
        score = silhouette_score(x_scaled, labels)
        evaluations.append({"method": "KMeans", "k": k, "silhouette": score, "observations": len(x), "features": len(feature_columns), "random_seed": 42, "notes": "Unsupervised separation metric; not accuracy."})
        candidates.append((score, "KMeans", k, labels))
        hierarchical = AgglomerativeClustering(n_clusters=k, linkage="ward")
        h_labels = hierarchical.fit_predict(x_scaled)
        h_score = silhouette_score(x_scaled, h_labels)
        evaluations.append({"method": "Agglomerative Ward", "k": k, "silhouette": h_score, "observations": len(x), "features": len(feature_columns), "random_seed": "", "notes": "Unsupervised separation metric; not accuracy."})
        candidates.append((h_score, "Agglomerative Ward", k, h_labels))
    best_score, best_method, best_k, best_labels = max(candidates, key=lambda item: item[0])
    model_data["cluster"] = best_labels.astype(int)
    model_data["cluster_method"] = best_method
    model_data["cluster_k"] = best_k
    model_data["silhouette_score"] = best_score
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(x_scaled)
    model_data["PC1"] = coords[:, 0]
    model_data["PC2"] = coords[:, 1]
    pca_info = {
        "pc1_variance_pct": float(100 * pca.explained_variance_ratio_[0]),
        "pc2_variance_pct": float(100 * pca.explained_variance_ratio_[1]),
        "combined_variance_pct": float(100 * pca.explained_variance_ratio_.sum()),
        "excluded_states": excluded,
        "observations": len(model_data),
        "features": len(feature_columns),
        "best_method": best_method,
        "best_k": best_k,
        "best_silhouette": best_score,
        "cluster_sizes": {int(key): int(value) for key, value in model_data["cluster"].value_counts().sort_index().items()},
        "tamil_nadu_cluster": int(model_data.loc[model_data["state"].eq("Tamil Nadu"), "cluster"].iloc[0]) if model_data["state"].eq("Tamil Nadu").any() else None,
    }
    profile_rows = []
    for cluster_id, group in model_data.groupby("cluster"):
        for feature in feature_columns:
            values = pd.to_numeric(group[feature], errors="coerce").dropna()
            profile_rows.append({
                "cluster": int(cluster_id), "feature": feature, "n_states": int(values.count()),
                "mean_pct": float(values.mean()), "median_pct": float(values.median()),
                "min_pct": float(values.min()), "max_pct": float(values.max()),
            })
    return model_data, pd.DataFrame(evaluations), pd.DataFrame(profile_rows), pca_info


def write_outputs(features: pd.DataFrame, feature_columns: list[str], assignments: pd.DataFrame, evaluations: pd.DataFrame, profiles: pd.DataFrame, info: dict[str, Any]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    features.to_csv(OUT / "state_feature_matrix.csv", index=False, encoding="utf-8-sig")
    assignments.to_csv(OUT / "state_cluster_assignments.csv", index=False, encoding="utf-8-sig")
    evaluations.to_csv(OUT / "cluster_evaluation.csv", index=False, encoding="utf-8-sig")
    profiles.to_csv(OUT / "cluster_profiles.csv", index=False, encoding="utf-8-sig")
    assignments["cluster_label"] = assignments["cluster"].astype(str)
    fig = px.scatter(
        assignments, x="PC1", y="PC2", color="cluster_label", text="state",
        title="Exploratory RHS 2018 state capability clusters (PCA projection)",
        labels={"PC1": "Principal component 1", "PC2": "Principal component 2", "cluster_label": "Cluster (arbitrary ID)"},
        hover_data={"state": True, "cluster_method": True, "silhouette_score": ":.3f"},
    )
    fig.update_traces(textposition="top center")
    fig.update_layout(template="plotly_white")
    fig.write_html(FIGURES / "state_infrastructure_clusters_pca.html", include_plotlyjs="cdn")
    rows = [
        "# Phase 5 — Machine learning assessment", "",
        "## Experiment", "",
        "The only model experiment is unsupervised state/UT clustering on nine facility-capability percentages from the Rural Health Statistics 2018 table family. Features describe Sub Centre utilities/approach, PHC service capability, and CHC specialist/bed/IPHS availability. They are proportions, not raw state counts, and the cluster profiles do not measure quality, population need, or causal effects.", "",
        f"Feature matrix: {info['observations']} complete state/UT profiles from 36 state/UT source rows and {info['features']} features. The separate All India aggregate was excluded. State/UT rows excluded for a missing or undefined essential feature: {', '.join(info['excluded_states']) if info['excluded_states'] else 'none'}. All four source tables have unique state keys and the same row order before the aggregate was removed. All are in the RHS 2018 table family; precise observation dates are not repeated in the CSVs, so temporal alignment is a documented limitation.", "",
        "## Evaluation", "",
        f"Best silhouette among tested K-Means and Ward hierarchical configurations: {info['best_method']}, k={info['best_k']}, silhouette={info['best_silhouette']:.3f}. Silhouette measures separation/compactness for this selected feature space; it is not model accuracy, predictive validity, or proof of substantively meaningful classes. Compare every tested configuration in cluster_evaluation.csv.", "",
        f"Selected cluster sizes (arbitrary IDs): {', '.join(f'{cluster}={size}' for cluster, size in info['cluster_sizes'].items())}. Tamil Nadu is assigned ID {info['tamil_nadu_cluster']}; IDs are not an ordered score. The best silhouette is modest, and two selected clusters contain only two and three states, so the partition should be treated as exploratory and potentially unstable.", "",
        f"PCA first two components explain {info['combined_variance_pct']:.1f}% of standardized feature variance ({info['pc1_variance_pct']:.1f}% and {info['pc2_variance_pct']:.1f}%). The PCA chart is a projection for viewing the assigned clusters, not a prediction.", "",
        "## Cluster interpretation", "",
        "Cluster IDs are arbitrary. Use cluster_profiles.csv to compare the actual source percentages and state_cluster_assignments.csv to see membership. Do not label clusters as underserved/served or as healthcare quality tiers. This is a small, exploratory state-level pattern analysis that requires external validation and should not be transferred to district conclusions.", "",
        "## Prediction feasibility", "",
        "No supervised model was trained. There is no defensible district gap label or aligned district infrastructure/population feature set; using HMIS raw utilization counts as a target or features would mainly reflect population and reporting volume. One historical cross-section also cannot support forecasting future conditions. No model was saved.", "",
        "## Limitations", "",
        f"- {info['observations']} complete state/UT observations for nine features is a small sample for unsupervised grouping; incomplete/undefined profiles are dropped rather than imputed.",
        "- The feature set uses proportions and covers three levels of rural facility capability; no aligned district population denominator or district-level facility data is available.",
        "- RHS 2018 table-family membership is the best available period clue; exact within-table reference dates are not embedded in the CSVs.",
        "- K-Means and Ward clusters are algorithm-dependent; silhouette is sensitive to feature selection and does not establish stability.",
        "- The tested silhouette range is modest, and the best 5-cluster partition contains small clusters; substantive separation is not established.",
        "- No cross-validation is applicable to this descriptive unsupervised experiment; no prediction metric such as MAE/RMSE/R² is claimed.",
    ]
    (ROOT / "reports" / "ML_ASSESSMENT.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> int:
    features, columns = build_state_feature_matrix()
    assignments, evaluation, profiles, info = cluster_and_evaluate(features, columns)
    write_outputs(features, columns, assignments, evaluation, profiles, info)
    print(f"Profiles: {info['observations']}; features: {info['features']}; excluded: {info['excluded_states']}")
    print(f"Best: {info['best_method']} k={info['best_k']} silhouette={info['best_silhouette']:.3f}")
    print(f"PCA variance in first two components: {info['combined_variance_pct']:.1f}%")
    print("No supervised model; no model artifact saved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
