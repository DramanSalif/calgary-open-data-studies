#### Background & objective

A subscription business watches its customer base closely: who is in it, how long they have
been customers, which renewals are coming up and where new customers come from. The same view
applies to any base that renews on a cycle: software seats, memberships, maintenance contracts,
or the City of Calgary's business licences, which every licensed business renews each year.

This demo builds that customer-health view from the City's open business-licence data, and is
equally clear about what the data cannot tell you. A churn rate needs to know who left, and this
dataset only lists who is still here.

*This is a demo project. It was built on public open data to show the method; it is not work
done for the City of Calgary. Every number below comes from the City's published data and can be
reproduced with the script linked under Limitations & reproducibility.*

#### Data

| | |
|---|---|
| **Dataset** | Calgary Business Licenses, City of Calgary Open Data Portal, dataset `vdjc-pybd` |
| **Coverage** | Every active licence on the snapshot date: 23,373 licences across 274 community districts. The dataset lists businesses with premises; it holds no home-based businesses. |
| **Fields used** | Licence status, licence type(s), community, first-issue date, expiry date. Trade names and addresses were not downloaded: the analysis does not need them. |
| **Snapshot** | Downloaded 2026-12-25 and cached with the analysis, so the figures stay fixed |

#### Method

1. **Status.** Each licence is either *current* (licensed, or renewed and licensed), *in the
   renewal cycle* (pending renewal, renewal invoiced, or renewal notice sent), moving, or closing.
   A licence in the renewal cycle whose expiry date has passed is counted as overdue.
2. **Age of the base.** A business's age is the time since its licence was first issued. 1,972
   older businesses all carry the same legacy first-issue date (1 June 2001), because the City's
   records do not go back further. They count as "10 years or more" but are left out of the
   start-year chart.
3. **Renewal workload.** Licences expiring in each of the next 12 months, split by whether the
   renewal cycle has started.
4. **Segments.** By licence type (39% of businesses hold more than one type and count under each)
   and by community, restricted to groups with at least 100 licences: 37 types and 68
   communities. The share of licences first issued in the last two years marks where the base is
   newest.

#### Results

**A healthy, current base.** 80% of licences are current and 19% are in the renewal cycle. Only
50 licences, 0.2%, are past their expiry date without a completed renewal. 183 businesses are
moving premises and 4 are closing.

**A young base.** Half of today's licensed businesses are less than 5.4 years old; a quarter
first got their licence in the last two years. Only 32% have held a licence for ten years or
more. Counted by start year, the base climbs steeply: 707 of today's businesses started in 2016,
959 in 2019, 1,827 in 2023, 2,578 in 2025, and 3,277 in 2026.

That rising shape mixes two effects that one snapshot cannot separate: more businesses opening
each year, and older cohorts thinning out as businesses close. A steep curve can mean a booming
city or a high failure rate, and this data cannot say which.

**A predictable renewal calendar.** About 1,750 to 2,000 licences come up for renewal every month
from April to November 2027, peaking at 2,017 in October. The City starts the renewal cycle
about three months ahead: nearly every licence expiring in January and February is already
invoiced or pending, two thirds of March's are, and none from April on. 4,698 renewals fall due
in the next 90 days. (The first and last months on the chart are partial: the window runs from
25 December 2026 to 24 December 2027.)

**Where the new businesses are.** The share of licences under two years old varies widely by
type, from 44% for contractors that need no provincial licence down to 14% for provincially
licensed contractors.

| Licence type | Active licences | Under 2 years old | Median age |
|---|---|---|---|
| Contractor (no provincial licence required) | 1,676 | 44% | 2.5 years |
| Personal service | 2,140 | 36% | 3.2 years |
| Massage centre (commercial) | 941 | 32% | 3.9 years |
| Food service, premises with seating | 3,583 | 25% | 5.4 years |
| Retail dealer, premises | 7,514 | 22% | 5.9 years |
| Wholesaler | 2,013 | 18% | 7.8 years |
| Manufacturer | 1,636 | 17% | 8.3 years |
| Contractor (provincially licensed) | 1,058 | 14% | 13.3 years |
| All licences | 23,373 | 25% | 5.4 years |

The same split shows up by place. In the fast-growing districts on the city's edge, the base
is new: 53% of the 310 licences in Stoney 3 and 42% of the 436 in Westwinds are under two years
old, as are about 45% in West Springs and Sage Hill. Older established areas such as Eastfield,
East Fairview Industrial and Valleyfield have median business ages near ten years. The largest
business districts sit near the city average: Beltline (1,013 licences, 27% new), the Downtown
Commercial Core (905, 31%) and Foothills (902, 21%).

#### Limitations & reproducibility

- **No churn rate, by design.** Lapsed and closed licences leave the dataset almost at once (only
  50 overdue licences remain visible), and the portal keeps no history. Any "retention rate"
  computed from this snapshot would be invented. A young base is consistent with high turnover,
  but it is not proof of it.
- **Premises only.** Home-based businesses are not in the dataset, so this is a view of
  storefront, office and industrial businesses, not of all Calgary businesses.
- **Licences are not businesses.** One business can hold several licence types and counts under
  each in the type table, so that table's rows add up to more than 23,373.
- **The renewal stages are the City's labels.** "Pending renewal" is read here as "in the
  renewal cycle", because almost all such licences are still before their expiry date.

The analysis is one Python script (pandas, NumPy, matplotlib) that downloads the data, caches the
snapshot, computes every figure quoted here and draws the charts:
`docs/open-data-demos/business-licences/build.py` in the [public repository](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommendations

- **Start keeping snapshots.** Saving the dataset once a month costs nothing and, within a year,
  turns this point-in-time view into true cohort retention: who renewed, who lapsed, and after
  how long. The same advice holds for any business whose systems overwrite customer status
  instead of keeping its history.
- **Focus renewal outreach where the base is newest.** Contractors without a provincial licence,
  personal services and massage centres have the youngest bases. In most subscription businesses
  the first renewal is where customers are most likely to leave, so these segments are where
  reminders and support pay off most.
- **Plan renewal capacity from the calendar.** With 1,750 to 2,000 renewals a month and invoicing
  three months ahead, staffing and reminder campaigns can be scheduled a quarter in advance.
- **Watch the edge-of-city districts.** Stoney 3, Westwinds, West Springs and Sage Hill are where
  new businesses are concentrating; they are where support services for new businesses will
  matter most.

A customer-health view does not need perfect data to be useful. It needs to say clearly what each
number means, and what the data cannot show.
