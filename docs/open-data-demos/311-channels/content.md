#### Background & objective

Every organisation that serves people through several channels wants to know which channel
works best. A retailer compares web, app and store; a marketing team compares paid search,
social and email. The usual first answer is a straight comparison of averages by channel, and
it is often wrong. Channels do not receive the same kind of work, so a channel can look slow,
expensive or ineffective simply because of what arrives through it.

This demo works through that trap with Calgary's 311 service requests, about half a million a
year, each tagged with the channel it came in by: phone, web, the 311 app, or "other". The
question: is the app slower to get problems fixed, as the raw numbers suggest, or does it just
carry harder problems?

*This is a demo project. It was built on public open data to show the method; it is not work
done for the City of Calgary. Every number below comes from the City's published data and can be
reproduced with the script linked under Limitations & reproducibility.*

*Correction, December 28, 2026. An earlier version said app requests closed 0.6 days faster than
others on the same service. That figure was not solid, and a better comparison replaces it. The main
conclusion stands: the app was not slower. See Limitations.*

#### Data

| | |
|---|---|
| **Dataset** | 311 Service Requests, City of Calgary Open Data Portal, dataset `iahh-g8bj` (7.6 million requests) |
| **Channel trend** | Request counts by year and intake channel, 2012 to 2025, aggregated on the portal |
| **Detailed analysis** | Every request made in 2019: 506,220 rows with request date, close date, status, channel and service |
| **Snapshot** | Downloaded 2026-12-25 and cached with the analysis, so the figures stay fixed |

**Why 2019.** It is the last full year before the pandemic changed what people reported. It is
also before the channel coding changed: from 2021 almost all web requests, and then phone
requests, appear as "Other" (see Results). In 2019 the four channels are still recorded
separately.

#### Method

1. **Clean the year.** Duplicates are removed (496,549 requests remain). Days to close are counted from
   the request to its closing for the 493,118 closed requests; a third close within 24 hours.
2. **Set messages aside.** "311 Contact Us" is closer to a message box than a service job. More than a
   third of the app's 5,141 messages were never closed, and only 87 came in by phone. They are left out
   of the timing.
3. **Compare twice.** First, the median days to close for each channel, as reported. Then like for like:
   what would the phone's median be if it had received the app's mix of requests? Each phone request is
   weighted so that every service type counts as much as it does in the app. This uses the 52 service
   types with at least 30 closed requests in both channels, which cover more than 99% of the app's.
4. **What each channel carries.** The mix of services per channel, and the app's share of the
   most-reported services.

Medians are used throughout because days to close are heavily skewed: most requests close
within days, a few stay open for years.

#### Results

**The channel mix shifted steadily, until the tracking broke.** In 2012, 83% of requests came
in by phone, 9% by web and 8% by other routes; the app did not exist yet. By 2019 phone was
down to 63%, web up to 15%, the app at 9% and "other" at 12%. The shift continued into 2020
(phone 55%, web 19%, app 11%).

Then the record changes character. In 2021, web falls from 19% to 3% while "other" doubles to
30%. By 2024 phone is 9% and "other" 69%; in 2025 phone and web are effectively zero and "other"
is 81%. Residents did not stop calling 311. Total volume barely moved (between about 480,000
and 550,000 requests every year from 2013 to 2025). The most likely explanation is a change in
how the intake channel is recorded, and from 2021 on the data can no longer say how people
reach the City, except through the app.

**Raw numbers: the app looks more than twice as slow.** In 2019 the median request closed in 2 days by
phone and 5 by app. Mean days to close tell the same story: 22 by phone against 47 by app.

| Channel | Requests (2019) | Median days to close | Share in slow services* |
|---|---|---|---|
| Phone | 313,653 | 2.0 | 19% |
| Web | 76,154 | 3.7 | 30% |
| App | 45,791 | 5.0 | 50% |

*\*Service types with a median of a week or more. Medians and shares leave out "Contact Us" messages.*

**Like for like: the app was not slower.** With the app's mix of requests, the phone's median rises from
2.1 days to **5.8**, against **5.0** for the app. The gap in the raw numbers comes from the work, not the
channel. Single services tell the same story:

| Service (2019) | Median days, app | Median days, phone |
|---|---|---|
| Snow and ice on sidewalk | 11 | 11 |
| Graffiti concerns | 13 | 15 |
| Pothole maintenance | 35 | 42 |
| Streetlight maintenance | 0.1 | 0.1 |

The app was quicker in 29 of the 52 services and slower in 21, so this does not show that using the app
makes the City faster.

**Why: the app carries outdoor field work.** The app handled only 73 kinds of request in 2019,
against 460 by phone, and five of them made up 38% of its volume: general "Contact Us" messages,
graffiti, snow and ice on sidewalks, long grass and weeds, and streetlights. Residents report
what they can see and photograph from the street. That work needs a crew on site and often
waits for the season: potholes had a median of 40 days to close, and almost a third of them
came in through the app. Phone, meanwhile, carries the quick administrative questions that never
reach the app at all: 95% of property-tax inquiries and 91% of cart requests came by phone.

| Service (2019) | Share submitted by app |
|---|---|
| 311 Contact Us | 61% |
| Graffiti concerns | 55% |
| Snow and ice on sidewalk | 29% |
| Streetlight maintenance | 20% |
| Tree concern | 16% |
| Property tax account inquiry | 0% |
| Cart management | 0% |
| All requests | 9% |

#### Limitations & reproducibility

- **Days to close is not the same as quality of service.** The data says that a request was closed, not
  how well the problem was solved.
- **One year, before the pandemic.** The like-for-like method can be run on any year, but after
  2021 most requests are labelled "Other", so a channel comparison would only isolate the app.
- **"Other" is not broken down.** The data does not say which intake routes it covers, before
  or after 2021.
- **The result depends on leaving messages out.** The app also comes out ahead when dates are counted as
  calendar days, when the minimum is 10 or 100 requests, or when only January to October is used. With
  "Contact Us" messages included, the two are close (4.4 days by phone, 4.2 by app). If messages that were
  never closed also count as still open, the app falls behind (4.0 against 5.0).
- **Times are uneven.** Most requests carry a time of day, but from November 2019 most carry only a date.
- **What was corrected (December 28, 2026).** The first version averaged the gaps between each channel's
  median and the service's median. Three services (road signs, back lanes and potholes) made most of the
  app's 0.6-day lead. It also said, wrongly, that dates are recorded only to the day and that streetlight
  and sidewalk-snow requests come mostly by app.

The analysis is one Python script (pandas, NumPy, matplotlib) that downloads the data,
caches the snapshot, computes every figure quoted here and draws the charts:
`docs/open-data-demos/311-channels/build.py` in the [public repository](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommendations

- **Never compare channels on raw averages.** Match on the type of work first. Here the raw
  comparison would have argued against the app; the like-for-like one does not.
- **Fix the channel tagging.** Recording most requests as "Other" since 2021 means the City
  cannot measure the channel shift it is investing in. Restoring separate phone, web, email and
  walk-in codes is a small change with a large analytical payoff.
- **Grow the app where it fits.** More than half of graffiti reports already arrive by app, but only 29% of
  sidewalk snow and 20% of streetlight requests do. These "see it, photograph it, report it" services have
  the most room to grow. Property tax and cart requests did not come through the app at all.
- **Track time to close per service, not per channel**, so performance targets reflect the work
  and not the route it came in by.

The same discipline applies to marketing attribution: before crediting or blaming a channel,
compare it on the same customers, products and intent, and make sure the tracking that labels
each conversion still works.
