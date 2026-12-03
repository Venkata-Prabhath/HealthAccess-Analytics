# Phase 5 — Machine learning assessment

## Experiment

The only model experiment is unsupervised state/UT clustering on nine facility-capability percentages from the Rural Health Statistics 2018 table family. Features describe Sub Centre utilities/approach, PHC service capability, and CHC specialist/bed/IPHS availability. They are proportions, not raw state counts, and the cluster profiles do not measure quality, population need, or causal effects.

Feature matrix: 31 complete state/UT profiles from 36 state/UT source rows and 9 features. The separate All India aggregate was excluded. State/UT rows excluded for a missing or undefined essential feature: Bihar, Gujarat, Jammu & Kashmir, Chandigarh, Delhi. All four source tables have unique state keys and the same row order before the aggregate was removed. All are in the RHS 2018 table family; precise observation dates are not repeated in the CSVs, so temporal alignment is a documented limitation.

## Evaluation

Best silhouette among tested K-Means and Ward hierarchical configurations: KMeans, k=5, silhouette=0.269. Silhouette measures separation/compactness for this selected feature space; it is not model accuracy, predictive validity, or proof of substantively meaningful classes. Compare every tested configuration in cluster_evaluation.csv.

Selected cluster sizes (arbitrary IDs): 0=8, 1=13, 2=2, 3=5, 4=3. Tamil Nadu is assigned ID 3; IDs are not an ordered score. The best silhouette is modest, and two selected clusters contain only two and three states, so the partition should be treated as exploratory and potentially unstable.

PCA first two components explain 60.7% of standardized feature variance (40.1% and 20.6%). The PCA chart is a projection for viewing the assigned clusters, not a prediction.

## Cluster interpretation

Cluster IDs are arbitrary. Use cluster_profiles.csv to compare the actual source percentages and state_cluster_assignments.csv to see membership. Do not label clusters as underserved/served or as healthcare quality tiers. This is a small, exploratory state-level pattern analysis that requires external validation and should not be transferred to district conclusions.

## Prediction feasibility

No supervised model was trained. There is no defensible district gap label or aligned district infrastructure/population feature set; using HMIS raw utilization counts as a target or features would mainly reflect population and reporting volume. One historical cross-section also cannot support forecasting future conditions. No model was saved.

## Limitations

- 31 complete state/UT observations for nine features is a small sample for unsupervised grouping; incomplete/undefined profiles are dropped rather than imputed.
- The feature set uses proportions and covers three levels of rural facility capability; no population denominator or district-level facility data is available.
- RHS 2018 table-family membership is the best available period clue; exact within-table reference dates are not embedded in the CSVs.
- K-Means and Ward clusters are algorithm-dependent; silhouette is sensitive to feature selection and does not establish stability.
- The tested silhouette range is modest, and the best 5-cluster partition contains small clusters; substantive separation is not established.
- No cross-validation is applicable to this descriptive unsupervised experiment; no prediction metric such as MAE/RMSE/R² is claimed.
