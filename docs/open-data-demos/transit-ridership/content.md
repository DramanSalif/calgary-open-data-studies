#### Background & objective

Any operation that has to have capacity in place before demand arrives faces the same planning
question. A retailer stocks shelves, a call centre rosters staff, a transit agency schedules
buses and trains. All of them need to know how much demand to plan for next month, and the
month after, and how sure that number is.

This demo answers that question for Calgary Transit, using the City's own monthly ridership
figures. It is a hard case: the pandemic broke the series in 2020, so an honest forecast has to
decide which part of the past still describes the future.

*This is a demo project. It was built on public open data to show the method; it is not work
done for the City of Calgary or for Calgary Transit. Every number below comes from the City's
published data and can be reproduced with the script linked under Limitations & reproducibility.*

#### Data

| | |
|---|---|
| **Dataset** | Calgary Transit Ridership (2007 - 2025), City of Calgary Open Data Portal, dataset `iema-jbc4` |
| **Coverage** | Monthly, January 2007 to June 2025: 222 months. The rows for July to September 2025 exist but are still empty. |
| **Measures used** | Total ridership; CTrain and bus boardings (from 2010); ridership by fare product |
| **Snapshot** | Downloaded 2026-12-25 and cached with the analysis, so the figures stay fixed |

Ridership counts trips paid for by fare product, while boardings count every time someone steps
onto a vehicle, so a trip with a transfer is one ride and two boardings. The two are used for
different questions below and are never mixed.

#### Method

1. **Shock and recovery.** Each month since January 2020 is compared with the same calendar
   month of 2019, the last normal year, so the comparison is not distorted by seasons.
2. **Seasonal profile.** For each calendar month, ridership is divided by that year's monthly
   average. Averaging that ratio over 2010 to 2019 gives the pre-pandemic shape of the year.
   Averaging it over 2023 and 2024 gives the post-recovery shape.
3. **Three forecasting methods**, each using only data it could have known at the time:
   - *Seasonal naive*: next year's month equals this year's same month.
   - *Level × season*: the average of the last 12 months, shaped by a seasonal profile.
   - *Trend × season*: a straight line through the deseasonalised series since September 2022
     (once schools and offices were back), shaped by a seasonal profile.
4. **Hold-out test.** Each method forecast July 2024 to June 2025 from data up to June 2024,
   and was scored on its mean absolute percentage error (MAPE) against what actually happened.
   The seasonal profile was also tested three ways: pre-pandemic, 2023 only, and a blend of the two.
5. **Forecast.** The winning method, refitted on all data up to June 2025, projects July 2025 to
   December 2026. The range around it is the hold-out year's own spread of monthly errors, so it
   reflects what this method has actually got wrong, not an assumed distribution.

#### Results

**The shock and the long climb back.** Ridership peaked at 110.2 million rides in 2014 and stood
at 106.5 million in 2019. In April 2020 it fell to 1.28 million rides, 14% of April 2019. The
recovery took years, not months: 2021 was lower than 2020 (31.3 million against 50.9 million),
ridership first reached 90% of the matching 2019 month in August 2023, and first matched it in
August 2024. 2024 closed at 101.1 million rides, **95% of 2019**.

**The recovery has stalled.** The first half of 2025 ran **3% below the first half of 2024**
and 8% below 2019. Only three months since the pandemic have matched their 2019 level (August
2024, October 2024 and May 2025). For planning, that changes the question from "when do we get
back to normal?" to "what is the new normal?"

**The shape of the year has changed.** Before the pandemic, August was the quiet month at 84% of
an average month and October the busiest at 109%. In 2023 and 2024 the August dip was far
shallower (92%) and the autumn peak sharper: September 114%, October 117%. April has become a
low month (93%). Overall the swing from the busiest to the quietest month narrowed slightly,
from 1.30 to 1.26. A forecast that reuses the old seasonal shape will under-plan September and
October and over-plan the summer.

**Who rides has changed too.** Between 2019 and 2024, adult and youth monthly passes fell from
45% to 32% of fare-product ridership, while low-income passes rose from 24% to 32% and cash and
single tickets from 10% to 15%. Fewer riders commit to a monthly pass; more pay as they go. The
CTrain carried 52% of boardings in 2010, 56% in 2019 and 57% in 2024.

| Fare product | 2019 | 2024 |
|---|---|---|
| Monthly passes (adult & youth) | 45% | 32% |
| Low-income passes | 24% | 32% |
| Cash & single tickets | 10% | 15% |
| U-Pass (post-secondary) | 9% | 11% |
| Ticket books | 8% | 4% |
| Senior passes | 3% | 5% |
| Day passes | 1% | 1% |

**Which forecast to trust.** On the hold-out year:

| Method | Seasonal profile | Mean monthly error |
|---|---|---|
| Level × season | 2023 only | **4.8%** |
| Level × season | Blend | 5.6% |
| Level × season | Pre-pandemic | 6.6% |
| Seasonal naive | (none) | 7.8% |
| Trend × season | 2023 only | 19.8% |
| Trend × season | Pre-pandemic | 16.9% |

The method that extrapolated the recovery trend was by far the worst, missing by 17% to 20% a
month. It assumed the 2022–2023 climb would continue, and it did not. The best method made no
trend assumption at all: it took the recent level and shaped it with the most recent seasonal
profile. Its monthly misses ranged from 5.4% too high (November 2024) to 10.8% too low (April
2025).

**The forecast.** Refitted on data to June 2025, the method projects about **51.3 million rides
for July to December 2025** and **99.7 million for 2026**, 1.5% below 2024. The busiest month
in 2026 is October (about 9.7 million rides) and the quietest August (about 7.7 million). On
the hold-out evidence, any single month could land from about 5% below to 11% above its
forecast.

#### Limitations & reproducibility

- **The forecast is a planning baseline, not a prediction of policy.** Fare changes, service
  expansions such as the Green Line, or a return-to-office push would all move it. The method
  deliberately carries no trend, so it will lag any genuine new growth by a few months.
- **One hold-out year is a small test.** Twelve monthly errors are enough to rank methods that
  differ as much as these do, not to fine-tune between the close ones.
- **The data stops at June 2025.** When the City fills in later months, re-running the script
  updates every figure on this page.
- **Fare-product shares** are shares of the ridership the City attributes to fare products, not
  of total ridership. Low-income passes combine the adult, youth and seniors low-income
  products; senior passes are the regular seniors product only, so nothing is counted twice.

The analysis is one Python script (pandas, NumPy, matplotlib) that downloads the dataset,
caches the snapshot, computes every figure quoted here and draws the charts:
`docs/open-data-demos/transit-ridership/build.py` in the [public repository](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommendations

- **Plan from the recent level, not the recovery trend.** The trend method failed badly on the
  hold-out year. Revisit it only if several consecutive months beat the forecast.
- **Use the post-pandemic seasonal shape.** Staff and schedule for a sharper September–October
  peak and a milder August than the pre-2020 calendar suggests.
- **Watch the fare mix as a leading indicator.** The shift from monthly passes to pay-as-you-go
  and low-income passes says riders are travelling less regularly. That matters for revenue
  planning even where total rides hold steady.
- **Re-run monthly.** The script takes seconds, and a forecast that is refreshed as each month
  lands is worth far more than a precise one made once a year.

The same approach, with a seasonal profile, a recent level, an honest hold-out test and a
range taken from real errors, carries over directly to inventory, staffing and call-volume
planning in any business with seasonal demand.
