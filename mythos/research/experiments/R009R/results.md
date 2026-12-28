| condition | role | σ | w | Brier original | Brier recent | Brier dual | Brier global | dual − original (mean) | 95% CI | seeds dual better | H1 | H2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---|
| drift_0.15 | primary | 0.15 | 0.5 | 0.146017 | 0.103232 | 0.112963 | 0.244442 | -0.033054 | [-0.033670, -0.032446] | 1.000 | supported | not supported |
| stationary | control | 0.0 | 0.5 | 0.211353 | 0.229229 | 0.215869 | 0.248169 | +0.004516 | [+0.004410, +0.004622] | 0.000 | not met | supported |
| drift_0.02 | exploratory | 0.02 | 0.5 | 0.205572 | 0.217216 | 0.206205 | 0.247963 | +0.000633 | [+0.000476, +0.000789] | 0.314 | not met | supported |
| drift_0.05 | exploratory | 0.05 | 0.5 | 0.185767 | 0.179435 | 0.175308 | 0.246774 | -0.010459 | [-0.010776, -0.010153] | 1.000 | supported | not supported |
| drift_0.15_w0.25 | exploratory | 0.15 | 0.25 | 0.147629 | 0.104747 | 0.106674 | 0.244006 | -0.040955 | [-0.041757, -0.040128] | 1.000 | supported | not supported |
| drift_0.15_w0.75 | exploratory | 0.15 | 0.75 | 0.147337 | 0.104709 | 0.127932 | 0.244482 | -0.019404 | [-0.019765, -0.019045] | 1.000 | supported | not supported |

Oracle (reference only), mean Brier per condition: drift_0.15 0.079448, stationary 0.206274, drift_0.02 0.194685, drift_0.05 0.157434, drift_0.15_w0.25 0.080463, drift_0.15_w0.75 0.080377

results.json sha256: f3c1e8ae7b07f07370442835521eb432b7dbb40be5fb3a52b09dd5fb8de04144
