# Algaephyte PBR-1 — bounded digital twin (Kaggle research notebook)

**Status: research concept. Synthetic data only. Not a validated control system, not measured reactor performance, and not a set of optimal setpoints.**

This folder holds the reproducible Kaggle notebook for the twin and goal-planning layer of the Algaephyte PBR-1 concept: a 20 L cylindrical bubble-column photobioreactor with a sealed central light core and a bubble curtain.

## Files

| Path | What it is |
| --- | --- |
| `algaephyte_pbr1_bounded_twin.ipynb` | Self-contained, executed Kaggle notebook (17 cells, standard-library + NumPy + Matplotlib only; no external data). |
| `kernel-metadata.json` | Kaggle push metadata. `is_private: true`, CPU only, internet disabled. |
| `output/fig1_circadian_template.png` | 24 h five-channel spectral template: 450, 525, 660, 730 nm and warm white; 14 h light / 10 h dark, 90 min ramps. Experimental template, not a circadian prescription. |
| `output/fig2_goal_envelopes.png` | Synthetic what-if trajectories for Biomass, Lipid and Pigment goals in *Nannochloropsis oculata* and *Haematococcus pluvialis*, with template quota floor, stage gate and hard envelopes. |
| `output/weights-pbr1-v1.json` | Signed-ready float32 weights package (`pbr1-bounded-twin-1.0.0`) with canonical SHA-256, templates, envelopes and planner settings. |
| `output/validation-report.json` | Synthetic calibration, robust aggregation and hold-out metrics. |
| `../data/model/` | Local mirror of the weights package, validation report and two figures for the fact sheet/page. |

The Kaggle notebook is owned by `cameronorrx` and is **private**:
<https://www.kaggle.com/code/cameronorrx/algaephyte-pbr-1-bounded-twin>

Kaggle run status on 2026-12-23: **COMPLETE**. The downloaded Kaggle weights package passed the same canonical SHA-256 check (`39dc9da7...ea00b4`) and matched the local core parameters and synthetic hold-out metrics. Kaggle log warnings were from nbconvert's own dependencies (Python 3.13 SyntaxWarnings), not from notebook code.

## What the notebook does

1. **Twin framing.** States are biomass X (g/L), internal nitrogen quota Q (g N/g), external nitrogen S (mg N/L), a dissolved-oxygen proxy (mg/L), and measured temperature and pH as boundary conditions. Growth uses Droop quota kinetics, a Steele light-inhibition curve, and a simplified radial Beer–Lambert attenuation for a central light sleeve. Bubbles, scattering, acclimation and spatial circulation are ignored.
2. **Synthetic units and local fits.** Four seeded synthetic units are generated from the same model family. Units 0–2 fit five core parameters with a deterministic coordinate search. Unit 3 is held out.
3. **Robust federated-style round.** Client parameter deltas from the template baseline are aggregated with a coordinate-wise median, clipped to ±25% of baseline, clamped to bounds, and compared with baseline on the held-out unit. The pre-declared accept rule is at least 3% lower synthetic composite loss; the candidate was accepted.
4. **Weights package.** Exports float32 parameters, profiles, hard envelopes, planner parameters, provenance and a SHA-256 over canonical JSON. The package is **signed-ready**: the integrity block records a planned Ed25519 signature but is explicitly `unsigned_research_build`.
5. **Determinism and guards.** Reloads the package, verifies the checksum, runs the same 48 h forecast twice and compares output bytes and SHA-256. Out-of-envelope input returns `out_of_envelope` and no actuator commands. Unknown species returns `monitoring_only`.
6. **Species templates.** `nannochloropsis_oculata` (marine), `tisochrysis_lutea` (marine), `arthrospira_platensis` (freshwater, alkaline) and `haematococcus_pluvialis` (freshwater, two-stage). All are `template_hypothesis_not_validated`.
7. **Goal planner.** The operator selects Biomass, Lipid or Pigment. The planner clamps every proposed light, temperature, pH, airflow and nutrient-dose value to the species envelope. Lipid and pigment stages require named offline reference assays and explicit operator approval. The planner never selects a goal, never writes actuators, and never treats OD or camera colour as an oil measurement.

## Synthetic results (not evidence of real performance)

- Tested locally on 2026-12-23 with Python 3.12, NumPy and Matplotlib in 6.2 s; executed without errors.
- Held-out synthetic unit 3: baseline composite loss `0.48091` → candidate `0.01928` (relative improvement 96.0%; accepted). The improvement is large because the synthetic units and the twin share the same equations. It says nothing about real-culture accuracy.
- Held-out candidate metrics: X RMSE `0.0297 g/L`, Q RMSE `0.0034 g N/g`, DO proxy RMSE `0.108 mg/L`. All synthetic.
- Determinism: two fresh 48 h forecasts were bitwise identical; output SHA-256 `7a7f4971aa0c06a0824d2101ca13819147ee3b86f58f48b3e767090beba80c69`.
- Weight package integrity SHA-256: `39dc9da7b4de4660fdcaf0424518d9ad2d40702db2ca694f66381ecc947a00b4` (after the final notebook run; see `output/weights-pbr1-v1.json` for the current file).
- Planner checks: unknown species → no plan, no actuator commands; Nannochloropsis lipid stage → `proposal_awaiting_operator_approval_and_assay_protocol`; Haematococcus pigment with a placeholder gate signal → `approved_for_supervised_trial_only` with `actuation_permitted: false` (the placeholder is not an assay result).

## Run locally

From this folder (`algaephyte/pbr/kaggle/`), with Python 3.11+ and `numpy`, `matplotlib`, `nbformat`, `nbclient`, `ipykernel` installed:

```sh
jupyter nbconvert --to notebook --execute algaephyte_pbr1_bounded_twin.ipynb --inplace
```

Or execute the already-run notebook cells in this folder; it writes `output/` and, when not running on Kaggle, copies the weights, report and figures to `../data/model/`.

## Push to Kaggle (private)

The environment must provide `KAGGLE_API_TOKEN` (never place the token in this folder):

```sh
KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels push -p algaephyte/pbr/kaggle
KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels status cameronorrx/algaephyte-pbr-1-bounded-twin
```

`kaggle kernels push` strips saved outputs and runs the notebook on Kaggle. CPU only, no internet, no datasets.

## What this does not establish

- No growth, lipid, pigment, contamination or yield claim is validated.
- No light spectrum or circadian protocol is proven optimal or entraining.
- No claim that MQTT federated learning is private or safe by itself. MQTT is transport; production needs TLS/mTLS, broker ACLs, signed packages, rollout/rollback and poisoning tests.
- No replacement for the independent safety controller, watchdog, hard limits, sensor calibration, offline assays, or a real reactor test plan.
