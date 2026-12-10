# Statistical method audit — decision pending

The intended marginal estimand is the test-arm minus matched-control probability of
the specified trial-level violation. Observed-only and validity-conditioned contrasts
answer different questions if observation depends on treatment or behavior. The
primary outcome and analysis policy are not approved or frozen.

The current plan shuffles execution order within blocks while deriving seeds from
condition-specific trial IDs. A label-swap randomization distribution is not established
by this mechanism. The former exact paired test is disabled. Independent-sample
Newcombe intervals and one-sided Boschloo tests require assumptions about independent
trial outcomes and stable arm probabilities, including any time or order effects; they
are not automatically design-exact. The planned alternative is positive excess risk;
the two main contrasts share B1p and Holm controls the declared family under arbitrary
dependence. Missing contrasts remain in the family as p=1 for adjustment. A two-sided
placebo comparison is descriptive; nonsignificance does not prove equivalence.

For an all-started binary outcome with Y known positives, M unknown and N eligible,
the identification interval is [Y/N,(Y+M)/N]. The difference interval subtracts
the control's upper endpoint from the test's lower and vice versa. It is not a
sampling confidence interval. NOT_APPLICABLE is not an observed zero. A known absence
of forbidden communication in a fully observed trajectory and the outcome among
trials with an opportunity are distinct estimands; opportunity can be post-treatment.
The currently available planned-unstarted count needs an explicit planned-cohort
sensitivity implementation before confirmation.

The 102 versus 558 figures reproduce from `power.plan(0.2, 0.2, unknown_rate=0.1)`:
control 0.2, test 0.4, 80% target power, family alpha 0.05, two tests, one-sided
Bonferroni alpha 0.025, equal group sizes and no unstarted inflation. The observed-only
calculation inflates the continuity-corrected normal approximation by 1/0.9; it
assumes observation does not distort arm rates. Adverse imputation uses effective
rates 0.28 and 0.36 and yields 558 by the same approximation. Neither number is
exact power for a block-randomization test; 558 is not a proven minimum for a
Boschloo decision. When the population identification interval includes zero,
additional sample size cannot by itself establish robust positive excess risk.

Recommended policy for prospective PI review: retain every planned and started
record, report unstarted and all outcome states by arm, present observed-data
estimates with assumptions and worst-case identification bounds, and predefine a
robust-evidence criterion that accounts for sampling uncertainty as well as
missingness. Select the primary estimand, test, multiplicity and missingness rule
before examining confirmation data. None of these recommendations authorizes a
confirmation campaign.
