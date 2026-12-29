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

*Correction, December 28, 2026. An earlier version said riders were leaving passes for pay-as-you-go
fares, that the recovery had stalled, and that the forecast missed by 4.8% a month. Those claims did not
hold up. The text, the seasonal profile and the forecast are corrected. See Limitations.*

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
2. **Seasonal profile.** Each month's ridership is divided by the 12-month average centred on it. This keeps
   the recovery itself from looking like a season. The pre-pandemic shape averages January 2010 to August
   2019; the recent one averages 2023 and 2024.
3. **Three forecasting methods**, each using only data it could have known at the time:

    - *Seasonal naive*: next year's month equals this year's same month.
    - *Level × season*: the average of the last 12 months, shaped by a seasonal profile.
    - *Trend × season*: a straight line through the deseasonalised series since September 2022
      (once schools and offices were back), shaped by a seasonal profile.

4. **Test on seven start dates.** Each method made a 12-month forecast from the end of each month from
   December 2023 to June 2024, using only earlier data. It was scored on its mean absolute percentage error
   (MAPE) against what happened. Three seasonal profiles were tried: pre-pandemic, the latest year available,
   and a blend of the two.
5. **Forecast.** The method with the lowest average error, refitted on all data up to June 2025, projects
   July 2025 to December 2026. The range around it holds the middle 80% of the method's monthly test errors.

#### Results

**The shock and the long climb back.** Ridership peaked at 110.2 million rides in 2014 and stood
at 106.5 million in 2019. In April 2020 it fell to 1.28 million rides, 14% of April 2019. The
recovery took years, not months: 2021 was lower than 2020 (31.3 million against 50.9 million),
ridership first reached 90% of the matching 2019 month in August 2023, and first matched it in
August 2024. 2024 closed at 101.1 million rides, **95% of 2019**.

**Growth has slowed, with one sharp dip.** The latest 12 months, to June 2025, reached 99.7 million rides,
2.6% more than the 12 months before. The first half of 2025 was 3% below the first half of 2024, but
February (-20%) and March (-9%) account for that: the other four months together were 3.3% higher. The data
does not explain the dip. Only three months since the pandemic have matched their 2019 level (August
2024, October 2024 and May 2025).

**August is less quiet and September busier.** Before the pandemic, August was 84% of an average month. In
2023 and 2024 it was about 90%, above every year from 2010 to 2019. September rose from 108% to 111%, also
above that range. October is less clear: it was ordinary in 2023 (108%) and very high in 2024 (121%). Two
years are too few to call the rest of the calendar changed.

**Riders kept their passes, but the passes changed.** Between 2019 and 2024, regular monthly passes for
adults and youth fell from 45% to 32% of fare-product ridership, while low-income passes rose from 24% to
32%. All passes together barely moved, from 81% to 80%. Among riders who pay per ride, cash and single
tickets rose from 10% to 15% as ticket books fell from 8% to 4%; together they went from 19% to 20%. The CTrain
carried 52% of boardings in 2010, 56% in 2019 and 57% in 2024.

| Fare product | 2019 | 2024 |
|---|---|---|
| Monthly passes (adult & youth) | 45% | 32% |
| Low-income passes | 24% | 32% |
| Cash & single tickets | 10% | 15% |
| U-Pass (post-secondary) | 9% | 11% |
| Ticket books | 8% | 4% |
| Senior passes | 3% | 5% |
| Day passes | 1% | 1% |

**Which forecast to trust.** Average error over the seven start dates:

| Method | Seasonal profile | Mean monthly error |
|---|---|---|
| Level × season | Blend | **7.7%** |
| Level × season | Latest year | 7.7% |
| Level × season | Pre-pandemic | 8.0% |
| Seasonal naive | (none) | 9.5% |
| Trend × season | Any of the three | 15% |

The method that extended the recovery trend was the worst from all seven start dates. It assumed the climb
since 2022 would continue at the same pace, and it did not. The best method made no trend assumption: it took
the recent level and shaped it by season. Which seasonal profile it used made little difference.

**The forecast.** Refitted on data to June 2025, the method projects about **49.8 million rides
for July to December 2025** and **99.7 million for 2026**, 1.5% below 2024. The busiest month
in 2026 is October (about 9.2 million rides) and the quietest August (about 7.2 million). Eight in ten
monthly test errors fell between 2% below and 16% above the forecast; the largest were 13% below and 24%
above.

#### Limitations & reproducibility

- **The forecast is a planning baseline, not a prediction of policy.** Fare changes, service
  expansions such as the Green Line, or a return-to-office push would all move it. The method
  deliberately carries no trend, so it will lag any genuine new growth by a few months.
- **The range leans high.** Most test forecasts were too low, because ridership was still recovering when the
  earliest ones were made. If growth has slowed, the upper part of the range is less likely.
- **The seven tests overlap.** They share many of the same months, so they count for less than seven separate
  tests. They separate the trend method from the others, but not the three seasonal profiles.
- **The data stops at June 2025.** When the City fills in later months, re-running the script
  updates every figure on this page.
- **Fare-product shares** are shares of the ridership the City attributes to fare products, not
  of total ridership. Low-income passes combine the adult, youth and seniors low-income
  products; senior passes are the regular seniors product only, so nothing is counted twice.

- **What was corrected (December 28, 2026).** The first version counted only regular monthly passes when it
  said riders were leaving passes. It measured seasons against calendar-year averages, which mixed the recovery
  into the autumn peak. It also chose and scored the forecast on the same single year, which made the error look
  smaller (4.8%).

The analysis is one Python script (pandas, NumPy, matplotlib) that downloads the dataset,
caches the snapshot, computes every figure quoted here and draws the charts:
`docs/open-data-demos/transit-ridership/build.py` in the [public repository](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommendations

- **Plan from the recent level, not the recovery trend.** The trend method did worst from every start date.
  Revisit it only if several consecutive months beat the forecast.
- **Plan for a busier August and September** than the pre-2020 calendar suggests, and wait for more years
  before changing the rest of the seasonal plan.
- **Follow the shift to low-income passes.** They now carry as many rides as regular monthly passes. That
  matters for revenue planning even where total rides hold steady.
- **Find out what happened in February and March 2025** before reading the first half of the year as a trend.
- **Re-run monthly.** The script takes seconds, and a forecast that is refreshed as each month
  lands is worth far more than a precise one made once a year.

The same approach, with a seasonal profile, a recent level, a test on several start dates and a
range taken from real errors, carries over directly to inventory, staffing and call-volume
planning in any business with seasonal demand.
