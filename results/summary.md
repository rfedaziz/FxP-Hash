# FxP-Hash v2 - experimental results (full run)

Python 3.13.2, numpy 2.5.5, scikit-learn 1.10.0, xgboost 3.4.1; seed 20261209; 2026-12-12 01:32:17.


## E1 - Avalanche per round (55-byte single-block messages)

|   Round |   v2 (proposed) 1-bit mean% |   v2 (proposed) 1-bit sd |   v2 (proposed) 1-bit min% |   v2 (proposed) 2-bit mean% |   v2 (proposed) 2-bit sd |   v2 (proposed) 2-bit min% |   v2 without diffusion layer 1-bit mean% |   v2 without diffusion layer 1-bit sd |   v2 without diffusion layer 1-bit min% |   v1 (submitted design) 1-bit mean% |   v1 (submitted design) 1-bit sd |   v1 (submitted design) 1-bit min% |
|--------:|----------------------------:|-------------------------:|---------------------------:|----------------------------:|-------------------------:|---------------------------:|-----------------------------------------:|--------------------------------------:|----------------------------------------:|------------------------------------:|---------------------------------:|-----------------------------------:|
|       1 |                      0.6591 |                   1.0537 |                     0.0000 |                      1.3578 |                   1.4902 |                     0.0000 |                                   0.2297 |                                0.3559 |                                  0.0000 |                              0.6909 |                           1.0686 |                             0.0000 |
|       2 |                      4.5839 |                   6.2171 |                     0.0000 |                      8.7016 |                   8.0837 |                     0.0000 |                                   0.8906 |                                1.0935 |                                  0.0000 |                              4.5097 |                           6.7000 |                             0.0000 |
|       3 |                     14.5092 |                  14.3311 |                     0.0000 |                     25.0063 |                  15.1206 |                     0.0000 |                                   1.7563 |                                1.4049 |                                  0.0000 |                             12.9819 |                          15.7692 |                             0.0000 |
|       4 |                     28.2044 |                  17.6258 |                     2.3438 |                     40.6711 |                  12.7548 |                     3.1250 |                                   3.1159 |                                1.8602 |                                  0.7812 |                             21.7013 |                          20.7129 |                             0.0000 |
|       5 |                     41.0209 |                  12.8422 |                     7.8125 |                     48.2530 |                   6.2992 |                    10.1562 |                                   4.3489 |                                1.9067 |                                  0.7812 |                             29.5362 |                          20.8843 |                             0.0000 |
|       6 |                     47.5022 |                   7.0457 |                    16.4062 |                     49.9483 |                   4.5550 |                    25.7812 |                                   5.9212 |                                2.2221 |                                  0.7812 |                             36.6908 |                          18.1597 |                             2.3438 |
|       7 |                     49.7163 |                   4.5356 |                    28.1250 |                     49.9902 |                   4.4012 |                    34.3750 |                                   7.1223 |                                2.1967 |                                  1.5625 |                             42.9669 |                          13.0469 |                            10.1562 |
|       8 |                     49.9367 |                   4.4595 |                    33.5938 |                     49.9923 |                   4.4749 |                    33.5938 |                                   8.8020 |                                2.5809 |                                  1.5625 |                             47.9639 |                           6.8351 |                            17.1875 |
|       9 |                     50.0914 |                   4.3558 |                    36.7188 |                     49.9691 |                   4.4929 |                    33.5938 |                                   9.9028 |                                2.4641 |                                  3.1250 |                             49.8756 |                           4.5223 |                            35.1562 |
|      10 |                     49.9792 |                   4.3663 |                    35.1562 |                     49.9267 |                   4.3827 |                    34.3750 |                                  10.8753 |                                2.4959 |                                  3.1250 |                             49.8944 |                           4.4003 |                            30.4688 |
|      11 |                     50.0267 |                   4.4065 |                    33.5938 |                     49.9789 |                   4.3810 |                    32.8125 |                                  11.6575 |                                2.2972 |                                  3.9062 |                             49.9903 |                           4.2906 |                            35.1562 |
|      12 |                     49.9914 |                   4.4752 |                    34.3750 |                     49.9466 |                   4.4321 |                    33.5938 |                                  12.0013 |                                2.3587 |                                  3.1250 |                             50.0494 |                           4.4324 |                            35.1562 |

Ideal: mean 50%, sd = 100*sqrt(0.25/128) = 4.42%. 'min%' is the worst case observed.


## E2 - Avalanche by input position and message length (full rounds)

|   Message bytes | Design   | Flipped bytes   |   Mean % |   SD % |   Min bits |
|----------------:|:---------|:----------------|---------:|-------:|-----------:|
|              16 | v2 R=12  | 0-1             |  50.0723 | 4.3937 |         44 |
|              16 | v2 R=12  | 2-3             |  50.1039 | 4.3836 |         45 |
|              16 | v2 R=12  | 4-5             |  50.1094 | 4.3733 |         47 |
|              16 | v2 R=12  | 6-7             |  50.0340 | 4.3628 |         43 |
|              16 | v2 R=12  | 8-9             |  49.9094 | 4.4810 |         44 |
|              16 | v2 R=12  | 10-11           |  49.9348 | 4.3718 |         48 |
|              16 | v2 R=12  | 12-13           |  49.9863 | 4.4016 |         44 |
|              16 | v2 R=12  | 14-15           |  49.9324 | 4.3391 |         45 |
|              16 | v1 R=8   | 0-1             |  50.0582 | 4.4207 |         46 |
|              16 | v1 R=8   | 2-3             |  50.0973 | 4.2769 |         46 |
|              16 | v1 R=8   | 4-5             |  50.0750 | 4.4470 |         45 |
|              16 | v1 R=8   | 6-7             |  49.9551 | 4.4915 |         45 |
|              16 | v1 R=8   | 8-9             |  49.9414 | 4.4129 |         45 |
|              16 | v1 R=8   | 10-11           |  50.0484 | 4.4708 |         44 |
|              16 | v1 R=8   | 12-13           |  50.0461 | 4.4377 |         43 |
|              16 | v1 R=8   | 14-15           |  50.0324 | 4.4736 |         40 |
|              55 | v2 R=12  | 0-5             |  50.0457 | 4.3454 |         46 |
|              55 | v2 R=12  | 6-12            |  50.0309 | 4.3640 |         45 |
|              55 | v2 R=12  | 13-19           |  49.9664 | 4.3660 |         47 |
|              55 | v2 R=12  | 20-26           |  49.8621 | 4.4228 |         46 |
|              55 | v2 R=12  | 27-33           |  49.8863 | 4.5009 |         43 |
|              55 | v2 R=12  | 34-40           |  49.9793 | 4.3894 |         44 |
|              55 | v2 R=12  | 41-47           |  50.1340 | 4.4661 |         46 |
|              55 | v2 R=12  | 48-54           |  50.0570 | 4.4830 |         45 |
|              55 | v1 R=8   | 0-5             |  49.9301 | 4.4969 |         46 |
|              55 | v1 R=8   | 6-12            |  50.0285 | 4.4303 |         46 |
|              55 | v1 R=8   | 13-19           |  49.9648 | 4.3084 |         44 |
|              55 | v1 R=8   | 20-26           |  50.0117 | 4.2714 |         45 |
|              55 | v1 R=8   | 27-33           |  50.0766 | 4.4352 |         44 |
|              55 | v1 R=8   | 34-40           |  49.8645 | 4.4695 |         42 |
|              55 | v1 R=8   | 41-47           |  48.5348 | 4.6807 |         40 |
|              55 | v1 R=8   | 48-54           |  35.1437 | 7.0292 |         23 |
|              64 | v2 R=12  | 0-7             |  50.0035 | 4.5219 |         43 |
|              64 | v2 R=12  | 8-15            |  49.9398 | 4.4481 |         46 |
|              64 | v2 R=12  | 16-23           |  49.8500 | 4.3731 |         46 |
|              64 | v2 R=12  | 24-31           |  49.9855 | 4.2692 |         47 |
|              64 | v2 R=12  | 32-39           |  49.8867 | 4.5027 |         44 |
|              64 | v2 R=12  | 40-47           |  50.0434 | 4.4033 |         48 |
|              64 | v2 R=12  | 48-55           |  50.1039 | 4.4671 |         46 |
|              64 | v2 R=12  | 56-63           |  50.0500 | 4.4725 |         47 |
|              64 | v1 R=8   | 0-7             |  50.0129 | 4.4324 |         47 |
|              64 | v1 R=8   | 8-15            |  50.0414 | 4.4870 |         47 |
|              64 | v1 R=8   | 16-23           |  50.0113 | 4.3845 |         45 |
|              64 | v1 R=8   | 24-31           |  49.9344 | 4.4527 |         38 |
|              64 | v1 R=8   | 32-39           |  50.0809 | 4.3871 |         47 |
|              64 | v1 R=8   | 40-47           |  50.0348 | 4.3871 |         46 |
|              64 | v1 R=8   | 48-55           |  50.0219 | 4.4575 |         46 |
|              64 | v1 R=8   | 56-63           |  49.9883 | 4.4304 |         42 |
|             200 | v2 R=12  | 0-24            |  49.9246 | 4.5097 |         40 |
|             200 | v2 R=12  | 25-49           |  50.0840 | 4.4433 |         46 |
|             200 | v2 R=12  | 50-74           |  49.9254 | 4.4668 |         45 |
|             200 | v2 R=12  | 75-99           |  49.9645 | 4.3530 |         46 |
|             200 | v2 R=12  | 100-124         |  49.9117 | 4.5491 |         39 |
|             200 | v2 R=12  | 125-149         |  50.1062 | 4.3817 |         44 |
|             200 | v2 R=12  | 150-174         |  49.9172 | 4.2721 |         43 |
|             200 | v2 R=12  | 175-199         |  50.1055 | 4.3713 |         47 |
|             200 | v1 R=8   | 0-24            |  50.0535 | 4.3160 |         49 |
|             200 | v1 R=8   | 25-49           |  50.0324 | 4.3898 |         46 |
|             200 | v1 R=8   | 50-74           |  49.8395 | 4.4956 |         43 |
|             200 | v1 R=8   | 75-99           |  49.9883 | 4.4893 |         42 |
|             200 | v1 R=8   | 100-124         |  49.8738 | 4.5544 |         43 |
|             200 | v1 R=8   | 125-149         |  49.9715 | 4.4336 |         43 |
|             200 | v1 R=8   | 150-174         |  49.9645 | 4.4359 |         46 |
|             200 | v1 R=8   | 175-199         |  49.8320 | 4.4826 |         44 |

## E3 - Strict Avalanche Criterion (440 input bits x 128 output bits)  +  E4 - BIC

| Quantity                                   |       Value |
|:-------------------------------------------|------------:|
| Messages                                   |   1000.0000 |
| Perturbations                              | 440000.0000 |
| Mean flip probability                      |      0.5000 |
| SD of matrix                               |      0.0159 |
| Ideal SD (sampling)                        |      0.0158 |
| Entries outside 95% band (%)               |      5.5309 |
| Max abs(P-0.5)                             |      0.0740 |
| Expected max abs(P-0.5) (ideal, simulated) |      0.0712 |
| Chi-square                                 |  56836.2200 |
| dof                                        |  56320.0000 |
| p-value                                    |      0.0623 |
| Avalanche stability [45%,55%] (%)          |     75.0018 |
| Ideal stability, 128-bit (%)               |     74.9560 |

Ideal: ~5% of entries outside the 95% band; chi-square p-value not small; stability close to the binomial ideal.

| Algorithm         |   Measured (%) |   Ideal (%) |
|:------------------|---------------:|------------:|
| FxP-Hash v2 (128) |        75.0018 |     74.9560 |
| MD5 (128)         |        75.1550 |     74.9560 |
| SHA-1 (160)       |        81.8700 |     82.1223 |
| SHA-256 (256)     |        88.2250 |     88.2002 |

The stability rate depends on digest length; ~98% is impossible for an ideal 128/160/256-bit hash.


### E4 - Bit Independence Criterion

|   Output-bit pairs |   Samples |   Mean abs(r) |   Max abs(r) |   Approx. expected max abs(r) (independent bits) |   Pairs with abs(r) > 3/sqrt(N) (%) |
|-------------------:|----------:|--------------:|-------------:|-------------------------------------------------:|------------------------------------:|
|               8128 |    440000 |        0.0012 |       0.0061 |                                           0.0066 |                              0.2707 |

Note: samples from the same base message are not fully independent; treat the expected maximum as approximate.


## E5 - ML regression benchmark (target: output-difference bits; features: input-difference bits)

Dataset per hash: 10000 base messages x 10 perturbations = 100000 samples (half 1-bit, half 2-bit flips). Split by base message: 80% train / 20% test; 5-fold GroupKFold CV inside the training set. R^2 on a 0/1 target equals the Brier skill score.

| Hash                     | Model                 |   CV R2 mean |   CV R2 sd |   Test R2 |   95% CI low |   95% CI high |   Test MSE |   Test MAE |
|:-------------------------|:----------------------|-------------:|-----------:|----------:|-------------:|--------------:|-----------:|-----------:|
| FxP-Hash v2 (R=12)       | Mean baseline (Dummy) |      -0.0000 |     0.0001 |   -0.0002 |      -0.0007 |       -0.0000 |     0.2500 |     0.5000 |
| FxP-Hash v2 (R=12)       | Random Forest         |      -0.0002 |     0.0002 |   -0.0003 |      -0.0011 |        0.0002 |     0.2501 |     0.5000 |
| FxP-Hash v2 (R=12)       | XGBoost               |      -0.0012 |     0.0006 |   -0.0014 |      -0.0024 |       -0.0004 |     0.2503 |     0.5000 |
| FxP-Hash v2 (R=12)       | MLP                   |      -0.0047 |     0.0008 |   -0.0029 |      -0.0044 |       -0.0014 |     0.2507 |     0.5000 |
| MD5 (first 128 bits)     | Mean baseline (Dummy) |      -0.0000 |     0.0000 |   -0.0000 |      -0.0003 |       -0.0000 |     0.2500 |     0.5000 |
| MD5 (first 128 bits)     | Random Forest         |      -0.0005 |     0.0002 |   -0.0004 |      -0.0009 |       -0.0000 |     0.2501 |     0.5000 |
| MD5 (first 128 bits)     | XGBoost               |      -0.0018 |     0.0004 |   -0.0015 |      -0.0024 |       -0.0006 |     0.2504 |     0.5001 |
| MD5 (first 128 bits)     | MLP                   |      -0.0040 |     0.0012 |   -0.0036 |      -0.0052 |       -0.0022 |     0.2509 |     0.5002 |
| SHA-256 (first 128 bits) | Mean baseline (Dummy) |      -0.0001 |     0.0001 |   -0.0000 |      -0.0004 |       -0.0000 |     0.2500 |     0.5000 |
| SHA-256 (first 128 bits) | Random Forest         |      -0.0004 |     0.0004 |   -0.0004 |      -0.0011 |        0.0001 |     0.2501 |     0.5000 |
| SHA-256 (first 128 bits) | XGBoost               |      -0.0017 |     0.0009 |   -0.0014 |      -0.0026 |       -0.0003 |     0.2503 |     0.5000 |
| SHA-256 (first 128 bits) | MLP                   |      -0.0068 |     0.0012 |   -0.0032 |      -0.0047 |       -0.0017 |     0.2508 |     0.5000 |

A hash is ML-distinguishable only if Test R2 is significantly > 0 (CI low > 0, permutation p small).


### E5a - permutation test (XGBoost, output bit 0)

| Hash                     |   XGBoost test R2 |   Null mean |   Null max |   Permutations |   p-value |
|:-------------------------|------------------:|------------:|-----------:|---------------:|----------:|
| FxP-Hash v2 (R=12)       |           -0.0014 |     -0.0013 |    -0.0003 |             30 |    0.5806 |
| MD5 (first 128 bits)     |           -0.0015 |     -0.0013 |    -0.0003 |             30 |    0.6129 |
| SHA-256 (first 128 bits) |           -0.0014 |     -0.0014 |    -0.0003 |             30 |    0.5161 |

### E5b - FxP-Hash v2, all output bits

| Model                          |   Mean R2 |   Max R2 |   Min R2 |
|:-------------------------------|----------:|---------:|---------:|
| XGBoost, 16 output bits        |   -0.0007 |  -0.0000 |  -0.0013 |
| MLP multi-output, all 128 bits |   -0.0030 |  -0.0003 |  -0.0103 |

### E5c - Sensitivity of the benchmark: positive controls and reduced rounds

| Construction                              |   Mean test R2 |   Max test R2 | Bits with significant R2 > 0   | Distinguishable   |
|:------------------------------------------|---------------:|--------------:|:-------------------------------|:------------------|
| Linear control (4x CRC-32)                |         0.0324 |        0.0343 | 8/8                            | YES               |
| FxP-Hash v2, R=1                          |         1.0000 |        1.0000 | 8/8                            | YES               |
| FxP-Hash v2, R=2                          |         0.6757 |        0.7750 | 8/8                            | YES               |
| FxP-Hash v2, R=3                          |         0.2708 |        0.3014 | 8/8                            | YES               |
| FxP-Hash v2, R=4                          |         0.0777 |        0.0861 | 8/8                            | YES               |
| FxP-Hash v2, R=5                          |         0.0244 |        0.0276 | 8/8                            | YES               |
| FxP-Hash v2, R=6                          |         0.0078 |        0.0098 | 8/8                            | YES               |
| FxP-Hash v2, R=7                          |        -0.0002 |        0.0004 | 0/8                            | no                |
| FxP-Hash v2, R=8                          |        -0.0008 |       -0.0001 | 0/8                            | no                |
| FxP-Hash v2, R=10                         |        -0.0007 |       -0.0001 | 0/8                            | no                |
| FxP-Hash v2, R=12                         |        -0.0008 |       -0.0002 | 0/8                            | no                |
| FxP-Hash v2 without diffusion layer, R=12 |         0.1449 |        0.1806 | 8/8                            | YES               |
| v1 submitted design (R=8), all bytes      |         0.0070 |        0.0092 | 8/8                            | YES               |
| v1 submitted design (R=8), bytes 48-54    |         0.1606 |        0.2243 | 8/8                            | YES               |
| FxP-Hash v2 (R=12), bytes 48-54           |        -0.0016 |       -0.0009 | 0/8                            | no                |

Significance: bootstrap lower bound with Bonferroni correction over the tested output bits. Note: tree regressors fit sparse dependencies well but dense GF(2)-linear (parity) dependencies poorly, which is why the linear control has a small R2 here; E6 detects it fully.


## E6 - Real-vs-random distinguisher (Gohr-style), XGBoost classifier

| Construction               | Input difference   |   Test accuracy |   95% CI half-width |    AUC |   p-value (acc > 0.5) | Distinguishable   |
|:---------------------------|:-------------------|----------------:|--------------------:|-------:|----------------------:|:------------------|
| Linear control (4x CRC-32) | bit 0 (byte 0)     |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| Linear control (4x CRC-32) | bit 432 (byte 54)  |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=1           | bit 0 (byte 0)     |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=2           | bit 0 (byte 0)     |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=3           | bit 0 (byte 0)     |          0.9999 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=4           | bit 0 (byte 0)     |          0.9513 |              0.0069 | 0.9863 |                0.0000 | YES               |
| FxP-Hash v2, R=5           | bit 0 (byte 0)     |          0.5163 |              0.0069 | 0.5237 |                0.0000 | YES               |
| FxP-Hash v2, R=6           | bit 0 (byte 0)     |          0.4999 |              0.0069 | 0.4997 |                0.5197 | no                |
| FxP-Hash v2, R=7           | bit 0 (byte 0)     |          0.5007 |              0.0069 | 0.5015 |                0.4298 | no                |
| FxP-Hash v2, R=8           | bit 0 (byte 0)     |          0.5018 |              0.0069 | 0.5004 |                0.3078 | no                |
| FxP-Hash v2, R=10          | bit 0 (byte 0)     |          0.5011 |              0.0069 | 0.5025 |                0.3752 | no                |
| FxP-Hash v2, R=12          | bit 0 (byte 0)     |          0.5067 |              0.0069 | 0.5065 |                0.0305 | no                |
| FxP-Hash v2, R=1           | bit 432 (byte 54)  |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=2           | bit 432 (byte 54)  |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=3           | bit 432 (byte 54)  |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=4           | bit 432 (byte 54)  |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=5           | bit 432 (byte 54)  |          1.0000 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=6           | bit 432 (byte 54)  |          0.9997 |              0.0069 | 1.0000 |                0.0000 | YES               |
| FxP-Hash v2, R=7           | bit 432 (byte 54)  |          0.9605 |              0.0069 | 0.9899 |                0.0000 | YES               |
| FxP-Hash v2, R=8           | bit 432 (byte 54)  |          0.5612 |              0.0069 | 0.5874 |                0.0000 | YES               |
| FxP-Hash v2, R=10          | bit 432 (byte 54)  |          0.4998 |              0.0069 | 0.4982 |                0.5254 | no                |
| FxP-Hash v2, R=12          | bit 432 (byte 54)  |          0.5028 |              0.0069 | 0.5026 |                0.2163 | no                |

Pairs (H(m), H(m xor delta)) vs (H(m), random). Accuracy 0.5 = no distinguisher; 'YES' = binomial p < 0.001. Words W24-W31 are first injected in round 3, so a difference in byte 54 passes through R-3 rounds.


## E7 - NIST SP 800-22 input + built-in sanity tests

| Test                |   Sequences |   Pass rate (p >= 0.01) |   Uniformity p-value |
|:--------------------|------------:|------------------------:|---------------------:|
| Frequency (monobit) |         100 |                  1.0000 |               0.8352 |
| Runs                |         100 |                  1.0000 |               0.3819 |

Full suite: run the official NIST STS (assess 1000000) on results_local\nist_fxp_v2_counter_mode.bin (100 sequences x 10^6 bits, binary format). Input i is the 8-byte big-endian counter i.


## E8 - Throughput (same language: pure Python; C/OpenSSL shown for reference only)

|   Message size (bytes) | Group       | Algorithm                    |   Median time (ms) |   Throughput (Mbit/s) |
|-----------------------:|:------------|:-----------------------------|-------------------:|----------------------:|
|                     64 | Pure Python | FxP-Hash v2 (R=12)           |             0.2112 |                2.4238 |
|                     64 | Pure Python | FxP-Hash v1 (R=8, submitted) |             0.1076 |                4.7587 |
|                     64 | Pure Python | SHA-256 (pure Python)        |             0.6024 |                0.8500 |
|                     64 | Pure Python | MD5 (pure Python)            |             0.1159 |                4.4186 |
|                     64 | C reference | SHA-256 (hashlib/C)          |             0.0011 |              449.9811 |
|                     64 | C reference | MD5 (hashlib/C)              |             0.0010 |              501.0804 |
|                     64 | C reference | BLAKE2s (hashlib/C)          |             0.0006 |              797.1252 |
|                   1024 | Pure Python | FxP-Hash v2 (R=12)           |             1.9212 |                4.2639 |
|                   1024 | Pure Python | FxP-Hash v1 (R=8, submitted) |             0.9933 |                8.2473 |
|                   1024 | Pure Python | SHA-256 (pure Python)        |             4.1481 |                1.9749 |
|                   1024 | Pure Python | MD5 (pure Python)            |             0.8979 |                9.1237 |
|                   1024 | C reference | SHA-256 (hashlib/C)          |             0.0058 |             1406.0251 |
|                   1024 | C reference | MD5 (hashlib/C)              |             0.0035 |             2369.0997 |
|                   1024 | C reference | BLAKE2s (hashlib/C)          |             0.0080 |             1027.3788 |
|                  65536 | Pure Python | FxP-Hash v2 (R=12)           |            89.3839 |                5.8656 |
|                  65536 | Pure Python | FxP-Hash v1 (R=8, submitted) |            53.1346 |                9.8672 |
|                  65536 | Pure Python | SHA-256 (pure Python)        |           273.7889 |                1.9149 |
|                  65536 | Pure Python | MD5 (pure Python)            |            49.9096 |               10.5048 |
|                  65536 | C reference | SHA-256 (hashlib/C)          |             0.1344 |             3900.9767 |
|                  65536 | C reference | MD5 (hashlib/C)              |             0.1221 |             4293.9190 |
|                  65536 | C reference | BLAKE2s (hashlib/C)          |             0.2918 |             1796.7367 |
|                1048576 | Pure Python | FxP-Hash v2 (R=12)           |          1465.1229 |                5.7255 |
|                1048576 | Pure Python | FxP-Hash v1 (R=8, submitted) |           875.8741 |                9.5774 |
|                1048576 | Pure Python | SHA-256 (pure Python)        |          4278.2651 |                1.9607 |
|                1048576 | Pure Python | MD5 (pure Python)            |           941.7182 |                8.9078 |
|                1048576 | C reference | SHA-256 (hashlib/C)          |             2.8223 |             2972.2591 |
|                1048576 | C reference | MD5 (hashlib/C)              |             1.4594 |             5747.9871 |
|                1048576 | C reference | BLAKE2s (hashlib/C)          |             4.4036 |             1904.9430 |

Operation count, FxP-Hash v2: 12 rounds x (8 additions + 8 rotations + 16 XOR + 16 XOR diffusion) + 8 feed-forward XOR = 584 word operations per 64-byte block (9.1 16-bit operations per byte).


## E9 - Before/after: submitted v1 design vs v2 on the weak input positions (bytes 48-54)

| Design              | Flipped bytes   |   Mean avalanche % |   Min bits changed |
|:--------------------|:----------------|-------------------:|-------------------:|
| v1 (R=8, submitted) | 0-7             |            50.0367 |                 47 |
| v1 (R=8, submitted) | 48-54           |            35.3531 |                 20 |
| v2 (R=12, proposed) | 0-7             |            49.9262 |                 44 |
| v2 (R=12, proposed) | 48-54           |            50.0828 |                 41 |

ML distinguishability for the same comparison is reported in E5c.
