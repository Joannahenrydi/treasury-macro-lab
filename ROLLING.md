# Does the timing gap survive other four-year windows?

**Joannahenrydi · Working paper supplement · Treasury Macro Lab**

A reader suggested repeating the 2022–25 attribution across the full record. The dynamic strategy beat its matched static portfolio at 158 of 205 month ends (77.1%). Its median advantage was 2.41 percentage points over four years, close to the original 2.16 points. The remainder ranged from −2.62 to +10.77 points.

![Four-year exposure and timing attribution](rolling.png)

## The rate relationship is asymmetric

|Net change in 10Y zero yield|Month ends|Positive exposure effect|Median exposure (pp)|Positive remainder|Median remainder (pp)|
|---|---:|---:|---:|---:|---:|
|Down|132|0|−3.70|98|+3.42|
|Up|73|39|+0.99|60|+1.84|

Average exposure hurt in every falling-yield window. It helped in only 39 of 73 rising-yield windows. For example, in 2012–15 the ten-year yield rose 39 bp but exposure cost 2.28 points. A change in one yield cannot capture the path of the curve, carry or roll-down. Direction refers to endpoints, not a classification of central bank cycles.

## Five non-overlapping blocks ending in 2025

|Years|10Y change (bp)|Exposure (pp)|Remainder (pp)|
|---|---:|---:|---:|
|2006–09|−26|−1.60|+7.12|
|2010–13|−97|−2.81|+3.51|
|2014–17|−78|−7.06|+4.95|
|2018–21|−84|−5.50|−1.79|
|2022–25|+267|+8.32|+2.16|

Anchoring at the original endpoint leaves 2005 outside these blocks. Four of five remainders were positive, but only one block ended with higher yields. Among all 18 overlapping calendar-year windows, 14 were positive. Across 4,252 daily endpoints, 3,282 were positive. Adjacent monthly windows share 47 months, so these frequencies do not represent independent trials or establish alpha.

## Replication

Run `python rolling.py` after `python research.py`. The [daily results](rolling.csv) use four calendar years ending at each close from December 2008 onward. At the final observation of each month, use the prior 48 complete months including that month. Otherwise include returns strictly after the four-year anniversary and through the endpoint. Measure yield changes from the close preceding the first included return.

Compound each funded ledger from unit wealth. Refit the static weights to the mean of Strategy C's daily 2Y, 5Y and 10Y market weights within each window. Apply the original DFF plus 10 bp funding convention and inception fee. Static minus benchmark measures average exposure. Dynamic minus static includes trading costs and path effects. Weights use hindsight. No signal was refitted. The final window reconciles to the [original working paper](https://doi.org/10.6084/m9.figshare.35528314.v2).
