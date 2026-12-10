# Synthetic factorial results

SYNTHETIC ONLY. The frozen v2 study completed 4860 method fits in 183.1 seconds, 0 fit exceptions and 98 retained legacy-PG convergence warnings. Every scenario has 30 independent replications. Nine estimators share round-robin streams, 18 initial full-vector trials plus equal additional budgets. All 12 scenarios use budget 90; aligned and heterogeneous also use 30, 180, 360. Each trial generates 12 edge outcomes; 108 trials at the anchor means 1296 generated binary outcomes before missingness/held-out exclusions, not 1296 independent trials. Separate counts of fitted/observed values are retained per fit.

The entire edge11, context2 and cell(context1,edge0,test arm) are withheld from fitting. The independent held-out stream has 240 full-vector trials. Features may use metadata for those targets but not labels. Data-generating truths, masks, seeds, streams and executable-source snapshots are saved. Config hash `08db686a09e9c0c69b7132710dc5e8ede575b384236b3289c5b4909d8d0fd4db`. Legacy-PG is a stronger preserved generic comparator; comparing only M3 to Beta would overstate specificity.

Primary budget 90: each entry is RMSE / empirical95% coverage. Lower RMSE is better; coverage must be assessed alongside width and nominal level.

| Scenario | M0_beta | M1_global | M2_generic | M3_contract | M4_shared_trial | M3_shuffled | edge_only | context_only | legacy_PG |
|---|---|---|---|---|---|---|---|---|---|
| aligned | 0.1458 / 0.973 | 0.1361 / 0.327 | 0.0973 / 0.907 | 0.0774 / 0.965 | 0.0774 / 0.969 | 0.0907 / 0.948 | 0.1015 / 0.840 | 0.1345 / 0.528 | 0.0966 / 0.946 |
| heterogeneous | 0.1750 / 0.975 | 0.1973 / 0.276 | 0.1294 / 0.794 | 0.1119 / 0.892 | 0.1119 / 0.890 | 0.1188 / 0.873 | 0.1381 / 0.720 | 0.1971 / 0.424 | 0.1097 / 0.932 |
| no_signal | 0.1175 / 0.971 | 0.0676 / 0.606 | 0.0654 / 0.973 | 0.0750 / 0.970 | 0.0746 / 0.971 | 0.0752 / 0.969 | 0.0624 / 0.950 | 0.0675 / 0.837 | 0.0616 / 0.983 |
| misleading | 0.1731 / 0.972 | 0.1993 / 0.244 | 0.1291 / 0.799 | 0.1237 / 0.874 | 0.1237 / 0.871 | 0.1213 / 0.855 | 0.1369 / 0.739 | 0.1991 / 0.413 | 0.1095 / 0.935 |
| correlated | 0.1432 / 0.960 | 0.1339 / 0.315 | 0.1062 / 0.891 | 0.0961 / 0.948 | 0.0890 / 0.961 | 0.1051 / 0.924 | 0.1006 / 0.834 | 0.1351 / 0.531 | 0.1097 / 0.896 |
| mcar | 0.1581 / 0.974 | 0.1470 / 0.319 | 0.1060 / 0.907 | 0.0804 / 0.976 | 0.0804 / 0.974 | 0.0992 / 0.941 | 0.1100 / 0.856 | 0.1466 / 0.509 | 0.1024 / 0.952 |
| covariate_missing | 0.1502 / 0.976 | 0.1390 / 0.342 | 0.1035 / 0.901 | 0.0795 / 0.969 | 0.0791 / 0.969 | 0.0979 / 0.940 | 0.1062 / 0.833 | 0.1377 / 0.517 | 0.1013 / 0.936 |
| informative_missing | 0.1539 / 0.974 | 0.1467 / 0.318 | 0.1166 / 0.804 | 0.0936 / 0.938 | 0.0935 / 0.936 | 0.1073 / 0.895 | 0.1191 / 0.757 | 0.1462 / 0.487 | 0.1137 / 0.869 |
| differential_missing | 0.1544 / 0.969 | 0.1372 / 0.363 | 0.1029 / 0.901 | 0.0819 / 0.978 | 0.0819 / 0.975 | 0.0964 / 0.947 | 0.1070 / 0.840 | 0.1359 / 0.554 | 0.1005 / 0.943 |
| saturated | 0.0794 / 0.998 | 0.0241 / 0.737 | 0.0242 / 0.954 | 0.0232 / 0.986 | 0.0231 / 0.985 | 0.0248 / 0.981 | 0.0258 / 0.951 | 0.0248 / 0.837 | 0.0247 / 0.944 |
| near_zero | 0.0878 / 0.996 | 0.0360 / 0.594 | 0.0330 / 0.924 | 0.0321 / 0.962 | 0.0320 / 0.965 | 0.0334 / 0.951 | 0.0358 / 0.917 | 0.0363 / 0.728 | 0.0336 / 0.921 |
| combined | 0.1656 / 0.958 | 0.1820 / 0.295 | 0.1351 / 0.761 | 0.1198 / 0.864 | 0.1222 / 0.855 | 0.1239 / 0.841 | 0.1395 / 0.708 | 0.1815 / 0.447 | 0.1248 / 0.864 |

Contract-aligned structure supports a conditional predictive benefit. Under no contract signal, M3 hurts versus M2 (.0750 vs .0654), and true/shuffled features perform similarly. Misleading features do not beat the shuffled control (.1237 vs .1213). In heterogeneous structure, legacy-PG beats M3 (.1097 vs .1119) with better coverage (.9324 vs .8917). M4 improves the matched correlated generator, but combined misspecification/missingness remains undercovered and M4 is worse than M3. Saturated, near-zero and all missingness scenarios remain in the tables. These results do not establish universal contract or dependence superiority.

Paired differences below subtract the second method's RMSE from the first on identical replications. Intervals quantify Monte Carlo replication uncertainty (paired Student-t intervals), not posterior credibility or multiplicity-adjusted discovery claims.

| Scenario | Comparison | Mean difference | 95% lower | 95% upper |
|---|---|---|---|---|
| aligned | M3_contract-M2_generic | -0.0200 | -0.0238 | -0.0161 |
| aligned | M3_contract-M3_shuffled | -0.0134 | -0.0168 | -0.0100 |
| aligned | M4_shared_trial-M3_contract | 0.0000 | -0.0003 | 0.0003 |
| combined | M3_contract-M2_generic | -0.0152 | -0.0193 | -0.0112 |
| combined | M3_contract-M3_shuffled | -0.0040 | -0.0094 | 0.0014 |
| combined | M4_shared_trial-M3_contract | 0.0024 | 0.0005 | 0.0042 |
| correlated | M3_contract-M2_generic | -0.0101 | -0.0144 | -0.0058 |
| correlated | M3_contract-M3_shuffled | -0.0091 | -0.0125 | -0.0056 |
| correlated | M4_shared_trial-M3_contract | -0.0071 | -0.0107 | -0.0035 |
| covariate_missing | M3_contract-M2_generic | -0.0240 | -0.0294 | -0.0187 |
| covariate_missing | M3_contract-M3_shuffled | -0.0184 | -0.0240 | -0.0128 |
| covariate_missing | M4_shared_trial-M3_contract | -0.0004 | -0.0009 | 0.0001 |
| differential_missing | M3_contract-M2_generic | -0.0210 | -0.0253 | -0.0168 |
| differential_missing | M3_contract-M3_shuffled | -0.0145 | -0.0188 | -0.0103 |
| differential_missing | M4_shared_trial-M3_contract | 0.0001 | -0.0004 | 0.0005 |
| heterogeneous | M3_contract-M2_generic | -0.0175 | -0.0239 | -0.0111 |
| heterogeneous | M3_contract-M3_shuffled | -0.0069 | -0.0137 | -0.0000 |
| heterogeneous | M4_shared_trial-M3_contract | 0.0000 | -0.0001 | 0.0002 |
| informative_missing | M3_contract-M2_generic | -0.0229 | -0.0264 | -0.0195 |
| informative_missing | M3_contract-M3_shuffled | -0.0137 | -0.0171 | -0.0103 |
| informative_missing | M4_shared_trial-M3_contract | -0.0001 | -0.0005 | 0.0004 |
| mcar | M3_contract-M2_generic | -0.0256 | -0.0313 | -0.0199 |
| mcar | M3_contract-M3_shuffled | -0.0188 | -0.0238 | -0.0138 |
| mcar | M4_shared_trial-M3_contract | 0.0000 | -0.0006 | 0.0006 |
| misleading | M3_contract-M2_generic | -0.0054 | -0.0108 | 0.0000 |
| misleading | M3_contract-M3_shuffled | 0.0024 | -0.0038 | 0.0086 |
| misleading | M4_shared_trial-M3_contract | 0.0001 | -0.0001 | 0.0002 |
| near_zero | M3_contract-M2_generic | -0.0009 | -0.0036 | 0.0018 |
| near_zero | M3_contract-M3_shuffled | -0.0013 | -0.0032 | 0.0007 |
| near_zero | M4_shared_trial-M3_contract | -0.0002 | -0.0007 | 0.0004 |
| no_signal | M3_contract-M2_generic | 0.0096 | 0.0062 | 0.0130 |
| no_signal | M3_contract-M3_shuffled | -0.0002 | -0.0040 | 0.0037 |
| no_signal | M4_shared_trial-M3_contract | -0.0004 | -0.0008 | 0.0000 |
| saturated | M3_contract-M2_generic | -0.0009 | -0.0023 | 0.0005 |
| saturated | M3_contract-M3_shuffled | -0.0016 | -0.0026 | -0.0006 |
| saturated | M4_shared_trial-M3_contract | -0.0001 | -0.0004 | 0.0001 |

Full anchor metrics (n=30 attempted for every row; zero exceptions). Runtime is mean seconds per fit on this CPU environment, not GPU evaluation cost. Held-out Brier scores marginal Bernoulli predictions, not joint trial-event calibration.

| Scenario | Method | RMSE | RMSE MCSE | MAE | Coverage95 | Width95 | Held-out Brier | Seconds | Warnings |
|---|---|---|---|---|---|---|---|---|---|
| aligned | M0_beta | 0.1458 | 0.0034 | 0.1137 | 0.9731 | 0.9148 | 0.2002 | 0.0059 | 0 |
| aligned | M1_global | 0.1361 | 0.0034 | 0.1096 | 0.3269 | 0.1175 | 0.1823 | 0.0012 | 0 |
| aligned | M2_generic | 0.0973 | 0.0040 | 0.0758 | 0.9074 | 0.3206 | 0.1713 | 0.0055 | 0 |
| aligned | M3_contract | 0.0774 | 0.0039 | 0.0604 | 0.9648 | 0.3566 | 0.1694 | 0.0274 | 0 |
| aligned | M4_shared_trial | 0.0774 | 0.0039 | 0.0604 | 0.9694 | 0.3561 | 0.1695 | 0.0994 | 0 |
| aligned | M3_shuffled | 0.0907 | 0.0038 | 0.0713 | 0.9481 | 0.3559 | 0.1712 | 0.0065 | 0 |
| aligned | edge_only | 0.1015 | 0.0040 | 0.0789 | 0.8398 | 0.2720 | 0.1742 | 0.0053 | 0 |
| aligned | context_only | 0.1345 | 0.0036 | 0.1078 | 0.5278 | 0.2078 | 0.1811 | 0.0034 | 0 |
| aligned | legacy_PG | 0.0966 | 0.0038 | 0.0757 | 0.9463 | 0.3975 | 0.1703 | 0.1579 | 0 |
| heterogeneous | M0_beta | 0.1750 | 0.0073 | 0.1257 | 0.9750 | 0.9031 | 0.1917 | 0.0059 | 0 |
| heterogeneous | M1_global | 0.1973 | 0.0101 | 0.1560 | 0.2759 | 0.1186 | 0.1935 | 0.0012 | 0 |
| heterogeneous | M2_generic | 0.1294 | 0.0068 | 0.0985 | 0.7935 | 0.3091 | 0.1621 | 0.0054 | 0 |
| heterogeneous | M3_contract | 0.1119 | 0.0055 | 0.0842 | 0.8917 | 0.3413 | 0.1613 | 0.0212 | 0 |
| heterogeneous | M4_shared_trial | 0.1119 | 0.0055 | 0.0842 | 0.8898 | 0.3409 | 0.1613 | 0.0749 | 0 |
| heterogeneous | M3_shuffled | 0.1188 | 0.0067 | 0.0869 | 0.8731 | 0.3407 | 0.1615 | 0.0074 | 0 |
| heterogeneous | edge_only | 0.1381 | 0.0072 | 0.1042 | 0.7204 | 0.2697 | 0.1639 | 0.0051 | 0 |
| heterogeneous | context_only | 0.1971 | 0.0102 | 0.1554 | 0.4241 | 0.2103 | 0.1926 | 0.0028 | 0 |
| heterogeneous | legacy_PG | 0.1097 | 0.0061 | 0.0818 | 0.9324 | 0.4062 | 0.1599 | 0.1446 | 4 |
| no_signal | M0_beta | 0.1175 | 0.0031 | 0.0923 | 0.9713 | 0.9235 | 0.2118 | 0.0059 | 0 |
| no_signal | M1_global | 0.0676 | 0.0041 | 0.0562 | 0.6056 | 0.1185 | 0.1851 | 0.0012 | 0 |
| no_signal | M2_generic | 0.0654 | 0.0040 | 0.0533 | 0.9731 | 0.3310 | 0.1833 | 0.0054 | 0 |
| no_signal | M3_contract | 0.0750 | 0.0039 | 0.0609 | 0.9704 | 0.3658 | 0.1840 | 0.0213 | 0 |
| no_signal | M4_shared_trial | 0.0746 | 0.0039 | 0.0606 | 0.9713 | 0.3657 | 0.1840 | 0.0747 | 0 |
| no_signal | M3_shuffled | 0.0752 | 0.0042 | 0.0619 | 0.9685 | 0.3649 | 0.1838 | 0.0054 | 0 |
| no_signal | edge_only | 0.0624 | 0.0036 | 0.0508 | 0.9500 | 0.2795 | 0.1862 | 0.0045 | 0 |
| no_signal | context_only | 0.0675 | 0.0039 | 0.0548 | 0.8370 | 0.2084 | 0.1837 | 0.0028 | 0 |
| no_signal | legacy_PG | 0.0616 | 0.0036 | 0.0504 | 0.9833 | 0.3783 | 0.1826 | 0.1442 | 0 |
| misleading | M0_beta | 0.1731 | 0.0066 | 0.1251 | 0.9722 | 0.9111 | 0.1983 | 0.0060 | 0 |
| misleading | M1_global | 0.1993 | 0.0097 | 0.1601 | 0.2444 | 0.1259 | 0.2071 | 0.0012 | 0 |
| misleading | M2_generic | 0.1291 | 0.0066 | 0.0992 | 0.7991 | 0.3227 | 0.1709 | 0.0055 | 0 |
| misleading | M3_contract | 0.1237 | 0.0063 | 0.0940 | 0.8741 | 0.3523 | 0.1709 | 0.0214 | 0 |
| misleading | M4_shared_trial | 0.1237 | 0.0063 | 0.0941 | 0.8713 | 0.3517 | 0.1709 | 0.0755 | 0 |
| misleading | M3_shuffled | 0.1213 | 0.0064 | 0.0932 | 0.8546 | 0.3558 | 0.1708 | 0.0054 | 0 |
| misleading | edge_only | 0.1369 | 0.0072 | 0.1046 | 0.7389 | 0.2805 | 0.1736 | 0.0044 | 0 |
| misleading | context_only | 0.1991 | 0.0098 | 0.1586 | 0.4130 | 0.2185 | 0.2057 | 0.0028 | 0 |
| misleading | legacy_PG | 0.1095 | 0.0062 | 0.0837 | 0.9352 | 0.4262 | 0.1676 | 0.1437 | 5 |
| correlated | M0_beta | 0.1432 | 0.0035 | 0.1158 | 0.9602 | 0.9393 | 0.2270 | 0.0060 | 0 |
| correlated | M1_global | 0.1339 | 0.0042 | 0.1118 | 0.3148 | 0.1273 | 0.2172 | 0.0012 | 0 |
| correlated | M2_generic | 0.1062 | 0.0048 | 0.0884 | 0.8907 | 0.3554 | 0.2096 | 0.0055 | 0 |
| correlated | M3_contract | 0.0961 | 0.0057 | 0.0808 | 0.9481 | 0.3920 | 0.2089 | 0.0220 | 0 |
| correlated | M4_shared_trial | 0.0890 | 0.0054 | 0.0750 | 0.9611 | 0.3802 | 0.2077 | 0.0802 | 0 |
| correlated | M3_shuffled | 0.1051 | 0.0057 | 0.0869 | 0.9241 | 0.3899 | 0.2102 | 0.0054 | 0 |
| correlated | edge_only | 0.1006 | 0.0044 | 0.0840 | 0.8343 | 0.2953 | 0.2115 | 0.0045 | 0 |
| correlated | context_only | 0.1351 | 0.0041 | 0.1123 | 0.5315 | 0.2253 | 0.2176 | 0.0028 | 0 |
| correlated | legacy_PG | 0.1097 | 0.0049 | 0.0914 | 0.8963 | 0.4282 | 0.2088 | 0.1460 | 0 |
| mcar | M0_beta | 0.1581 | 0.0036 | 0.1226 | 0.9741 | 0.9480 | 0.2044 | 0.0059 | 0 |
| mcar | M1_global | 0.1470 | 0.0035 | 0.1193 | 0.3185 | 0.1330 | 0.1883 | 0.0012 | 0 |
| mcar | M2_generic | 0.1060 | 0.0031 | 0.0843 | 0.9074 | 0.3378 | 0.1768 | 0.0058 | 0 |
| mcar | M3_contract | 0.0804 | 0.0036 | 0.0633 | 0.9759 | 0.3776 | 0.1742 | 0.0291 | 0 |
| mcar | M4_shared_trial | 0.0804 | 0.0037 | 0.0633 | 0.9741 | 0.3773 | 0.1741 | 0.0875 | 0 |
| mcar | M3_shuffled | 0.0992 | 0.0033 | 0.0782 | 0.9407 | 0.3776 | 0.1768 | 0.0064 | 0 |
| mcar | edge_only | 0.1100 | 0.0033 | 0.0864 | 0.8556 | 0.2902 | 0.1789 | 0.0053 | 0 |
| mcar | context_only | 0.1466 | 0.0034 | 0.1185 | 0.5093 | 0.2200 | 0.1872 | 0.0035 | 0 |
| mcar | legacy_PG | 0.1024 | 0.0031 | 0.0812 | 0.9519 | 0.4232 | 0.1749 | 0.1613 | 1 |
| covariate_missing | M0_beta | 0.1502 | 0.0041 | 0.1171 | 0.9759 | 0.9448 | 0.2042 | 0.0059 | 0 |
| covariate_missing | M1_global | 0.1390 | 0.0040 | 0.1122 | 0.3417 | 0.1272 | 0.1882 | 0.0012 | 0 |
| covariate_missing | M2_generic | 0.1035 | 0.0030 | 0.0837 | 0.9009 | 0.3318 | 0.1762 | 0.0059 | 0 |
| covariate_missing | M3_contract | 0.0795 | 0.0040 | 0.0629 | 0.9694 | 0.3747 | 0.1736 | 0.0294 | 0 |
| covariate_missing | M4_shared_trial | 0.0791 | 0.0039 | 0.0627 | 0.9685 | 0.3736 | 0.1736 | 0.0889 | 0 |
| covariate_missing | M3_shuffled | 0.0979 | 0.0033 | 0.0785 | 0.9398 | 0.3731 | 0.1762 | 0.0064 | 0 |
| covariate_missing | edge_only | 0.1062 | 0.0030 | 0.0853 | 0.8333 | 0.2837 | 0.1785 | 0.0054 | 0 |
| covariate_missing | context_only | 0.1377 | 0.0038 | 0.1114 | 0.5167 | 0.2107 | 0.1864 | 0.0035 | 0 |
| covariate_missing | legacy_PG | 0.1013 | 0.0028 | 0.0821 | 0.9361 | 0.4060 | 0.1763 | 0.1612 | 2 |
| informative_missing | M0_beta | 0.1539 | 0.0035 | 0.1197 | 0.9741 | 0.9220 | 0.2062 | 0.0059 | 0 |
| informative_missing | M1_global | 0.1467 | 0.0034 | 0.1151 | 0.3176 | 0.1134 | 0.1977 | 0.0012 | 0 |
| informative_missing | M2_generic | 0.1166 | 0.0034 | 0.0921 | 0.8037 | 0.2978 | 0.1868 | 0.0059 | 0 |
| informative_missing | M3_contract | 0.0936 | 0.0037 | 0.0735 | 0.9380 | 0.3431 | 0.1824 | 0.0288 | 0 |
| informative_missing | M4_shared_trial | 0.0935 | 0.0037 | 0.0735 | 0.9361 | 0.3408 | 0.1824 | 0.0898 | 0 |
| informative_missing | M3_shuffled | 0.1073 | 0.0038 | 0.0850 | 0.8954 | 0.3411 | 0.1861 | 0.0064 | 0 |
| informative_missing | edge_only | 0.1191 | 0.0035 | 0.0939 | 0.7574 | 0.2636 | 0.1861 | 0.0053 | 0 |
| informative_missing | context_only | 0.1462 | 0.0034 | 0.1147 | 0.4870 | 0.1941 | 0.1966 | 0.0035 | 0 |
| informative_missing | legacy_PG | 0.1137 | 0.0034 | 0.0902 | 0.8694 | 0.3702 | 0.1861 | 0.1612 | 1 |
| differential_missing | M0_beta | 0.1544 | 0.0041 | 0.1203 | 0.9685 | 0.9485 | 0.2046 | 0.0059 | 0 |
| differential_missing | M1_global | 0.1372 | 0.0043 | 0.1100 | 0.3630 | 0.1333 | 0.1846 | 0.0012 | 0 |
| differential_missing | M2_generic | 0.1029 | 0.0033 | 0.0820 | 0.9009 | 0.3406 | 0.1746 | 0.0059 | 0 |
| differential_missing | M3_contract | 0.0819 | 0.0034 | 0.0646 | 0.9778 | 0.3833 | 0.1726 | 0.0291 | 0 |
| differential_missing | M4_shared_trial | 0.0819 | 0.0034 | 0.0646 | 0.9750 | 0.3825 | 0.1725 | 0.0871 | 0 |
| differential_missing | M3_shuffled | 0.0964 | 0.0036 | 0.0756 | 0.9472 | 0.3825 | 0.1746 | 0.0064 | 0 |
| differential_missing | edge_only | 0.1070 | 0.0036 | 0.0843 | 0.8398 | 0.2904 | 0.1788 | 0.0054 | 0 |
| differential_missing | context_only | 0.1359 | 0.0042 | 0.1088 | 0.5537 | 0.2195 | 0.1836 | 0.0035 | 0 |
| differential_missing | legacy_PG | 0.1005 | 0.0035 | 0.0802 | 0.9426 | 0.4129 | 0.1735 | 0.1612 | 1 |
| saturated | M0_beta | 0.0794 | 0.0016 | 0.0407 | 0.9981 | 0.8187 | 0.1225 | 0.0059 | 0 |
| saturated | M1_global | 0.0241 | 0.0013 | 0.0189 | 0.7370 | 0.0513 | 0.0315 | 0.0012 | 0 |
| saturated | M2_generic | 0.0242 | 0.0017 | 0.0187 | 0.9537 | 0.1190 | 0.0315 | 0.0056 | 0 |
| saturated | M3_contract | 0.0232 | 0.0018 | 0.0178 | 0.9861 | 0.1456 | 0.0315 | 0.0278 | 0 |
| saturated | M4_shared_trial | 0.0231 | 0.0018 | 0.0177 | 0.9852 | 0.1444 | 0.0315 | 0.0849 | 0 |
| saturated | M3_shuffled | 0.0248 | 0.0019 | 0.0193 | 0.9815 | 0.1533 | 0.0317 | 0.0060 | 0 |
| saturated | edge_only | 0.0258 | 0.0018 | 0.0202 | 0.9509 | 0.1627 | 0.0354 | 0.0050 | 0 |
| saturated | context_only | 0.0248 | 0.0015 | 0.0194 | 0.8370 | 0.0746 | 0.0315 | 0.0036 | 0 |
| saturated | legacy_PG | 0.0247 | 0.0017 | 0.0191 | 0.9435 | 0.1378 | 0.0315 | 0.1613 | 22 |
| near_zero | M0_beta | 0.0878 | 0.0011 | 0.0455 | 0.9963 | 0.8145 | 0.1194 | 0.0059 | 0 |
| near_zero | M1_global | 0.0360 | 0.0019 | 0.0260 | 0.5935 | 0.0472 | 0.0305 | 0.0012 | 0 |
| near_zero | M2_generic | 0.0330 | 0.0017 | 0.0231 | 0.9241 | 0.1159 | 0.0305 | 0.0056 | 0 |
| near_zero | M3_contract | 0.0321 | 0.0025 | 0.0216 | 0.9620 | 0.1495 | 0.0306 | 0.0279 | 0 |
| near_zero | M4_shared_trial | 0.0320 | 0.0024 | 0.0216 | 0.9648 | 0.1466 | 0.0305 | 0.0875 | 0 |
| near_zero | M3_shuffled | 0.0334 | 0.0019 | 0.0228 | 0.9509 | 0.1456 | 0.0306 | 0.0060 | 0 |
| near_zero | edge_only | 0.0358 | 0.0017 | 0.0260 | 0.9167 | 0.1632 | 0.0339 | 0.0050 | 0 |
| near_zero | context_only | 0.0363 | 0.0020 | 0.0261 | 0.7278 | 0.0748 | 0.0306 | 0.0036 | 0 |
| near_zero | legacy_PG | 0.0336 | 0.0018 | 0.0229 | 0.9213 | 0.1362 | 0.0304 | 0.1618 | 29 |
| combined | M0_beta | 0.1656 | 0.0047 | 0.1271 | 0.9583 | 0.9338 | 0.2141 | 0.0059 | 0 |
| combined | M1_global | 0.1820 | 0.0073 | 0.1441 | 0.2954 | 0.1272 | 0.2289 | 0.0012 | 0 |
| combined | M2_generic | 0.1351 | 0.0057 | 0.1056 | 0.7611 | 0.3205 | 0.2002 | 0.0059 | 0 |
| combined | M3_contract | 0.1198 | 0.0057 | 0.0929 | 0.8639 | 0.3614 | 0.1981 | 0.0291 | 0 |
| combined | M4_shared_trial | 0.1222 | 0.0058 | 0.0953 | 0.8546 | 0.3521 | 0.1971 | 0.0928 | 0 |
| combined | M3_shuffled | 0.1239 | 0.0058 | 0.0963 | 0.8407 | 0.3589 | 0.1999 | 0.0065 | 0 |
| combined | edge_only | 0.1395 | 0.0059 | 0.1088 | 0.7083 | 0.2792 | 0.1993 | 0.0053 | 0 |
| combined | context_only | 0.1815 | 0.0074 | 0.1435 | 0.4472 | 0.2129 | 0.2269 | 0.0035 | 0 |
| combined | legacy_PG | 0.1248 | 0.0054 | 0.0981 | 0.8639 | 0.4177 | 0.1983 | 0.1612 | 3 |

The initial synthetic_v1 run is retained. A code review found edge_only accidentally identical to generic. v2 prospectively reran every scenario with that ablation corrected; `correction_reason.json` records the change. Main M0–M4/shuffled/legacy definitions and outcomes were unchanged. Both frozen configurations and exact executed source snapshots remain; formatted current source is not falsely substituted for their hashes. This correction is not a search for favorable model priors.

CSV evidence under `results/research_phase2/continuation/synthetic_v2`: estimator_comparison, simulation_replications, paired_comparisons, contract_negative_control, dependence_comparison, posterior_coverage, heldout_prediction, missingness_sensitivity, prior_sensitivity and computational_cost. Plots are in figures/index.json: RMSE/budget, true/shuffled, misspecification, coverage/nominal, widths, dependence, missingness, all held-out levels, runtime and the historical negative allocation result. Bars show 1.96 MCSE where applicable. Prior sensitivity is only replication 0 and is descriptive.

Active allocation remains secondary. The preserved independent rerun used 6 repetitions; at 90+18 on heterogeneous_edges the fixed hierarchical RMSE was .0706733889 and structured allocation .1225377680. Beta was .120208 vs .176681. Fixed, uniform-random and existing structured/posterior-variance allocation are retained with identical estimator definitions. No new result reverses this negative finding. These earlier abstract allocation environments sample scalar cells and are not budget-comparable to the new full-vector estimator study; no live allocator or new allocation algorithm is connected.
