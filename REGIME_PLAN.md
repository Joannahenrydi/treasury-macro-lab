# Conditional performance protocol

Fixed before computing conditional returns. This is exploratory analysis of previously reviewed history.
Use the SPF release calendar and the same two-observation lag as the portfolio. Compare CPI6 with CPI3 and RGDP6/RGDP5 with RGDP3/RGDP2 within each vintage. Strict increases count as up, ties join the non-rising group.
Primary outcome is C daily net return less the static mean KRD portfolio fitted once per window (2005–21 and 2022–25), annualized arithmetically. Summarize all five portfolios.
Test six two-sided pairwise differences per window. Sum demeaned daily influence scores by dated release and use a Bartlett HAC variance with one release lag and a normal approximation conditional on the fitted comparator. Skip contrasts with fewer than five observed releases on either side. Apply Holm at 5% over all twelve slots with skipped tests assigned p=1. No strategy changes.
