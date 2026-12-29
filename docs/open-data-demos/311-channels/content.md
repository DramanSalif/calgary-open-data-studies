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

1. **Clean the year.** Duplicates and records marked for deletion are removed (496,549 requests
   remain). Days to close are counted from the request date to the close date for the 493,118
   closed requests. Dates are recorded to the day, so a request closed the same day counts as
   0 days; a third of all requests close that way.
2. **The raw comparison.** The median days to close for each channel, across everything that
   channel received.
3. **The like-for-like comparison.** Within each service type (a pothole, a missed cart, a
   property tax question), compare each channel's median days to close with that service's
   median across all channels. Then average those differences over the channel's requests.
   Service types with fewer than 30 closed requests in a channel are left out; what remains
   still covers more than 97% of every channel's requests.
4. **What each channel carries.** The mix of services per channel, and the app's share of the
   most-reported services.

Medians are used throughout because days to close are heavily skewed: most requests close
within days, a few stay open for years.

#### Results

**The channel mix shifted steadily, until the tracking broke.** In 2012, 83% of requests came
in by phone, 9% by web and 8% by other routes; the app did not exist yet. By 2019 phone was
down to 63%, web up to 15%, the app at 10% and "other" at 12%. The shift continued into 2020
(phone 55%, web 19%, app 11%).

Then the record changes character. In 2021, web falls from 19% to 3% while "other" doubles to
30%. By 2024 phone is 9% and "other" 69%; in 2025 phone and web are effectively zero and "other"
is 81%. Residents did not stop calling 311. Total volume barely moved (between about 480,000
and 550,000 requests every year from 2013 to 2025). The most likely explanation is a change in
how the intake channel is recorded, and from 2021 on the data can no longer say how people
reach the City, except through the app.

**Raw numbers: the app looks twice as slow.** In 2019 the median request closed in 2 days by
phone, 3 days by web and 4 days by app. Mean days to close tell the same story more loudly:
22 by phone against 43 by app.

**Like for like: the app is slightly faster.** Comparing each channel with other channels on
the same service, app requests closed 0.6 days *faster* than the service median, while phone
requests took 0.2 days longer and web requests 0.3 days longer. The gap in the raw numbers
comes from the work, not the channel.

| Channel | Requests (2019) | Median days to close | Like for like, vs same service | Services compared |
|---|---|---|---|---|
| Phone | 313,653 | 2 | +0.2 days | 307 |
| Web | 76,154 | 3 | +0.3 days | 178 |
| App | 45,791 | 4 | −0.6 days | 55 |
| Other | 60,951 | 3 | −0.4 days | 199 |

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

- **Days to close is not the same as quality of service.** A request can be closed as
  "referred" or "no action needed"; the data does not say how well a problem was solved.
- **One year, before the pandemic.** The like-for-like method can be run on any year, but after
  2021 most requests are labelled "Other", so a channel comparison would only isolate the app.
- **"Other" is not broken down.** The data does not say which intake routes it covers, before
  or after 2021.
- **The adjusted figure is an average of median differences** across service types, weighted by
  each channel's volume. With dates recorded to the day, differences under one day are small
  and should be read as "about the same speed", not as precise gaps.

The analysis is one Python script (pandas, NumPy, matplotlib) that downloads the data,
caches the snapshot, computes every figure quoted here and draws the charts:
`docs/open-data-demos/311-channels/build.py` in the [public repository](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommendations

- **Never compare channels on raw averages.** Match on the type of work first. Here the raw
  comparison would have argued against the app; the like-for-like one supports it.
- **Fix the channel tagging.** Recording most requests as "Other" since 2021 means the City
  cannot measure the channel shift it is investing in. Restoring separate phone, web, email and
  walk-in codes is a small change with a large analytical payoff.
- **Grow the app where it fits.** Graffiti, streetlights and sidewalk snow already arrive
  mostly by app; similar "see it, photograph it, report it" services are the natural next ones.
  Administrative questions like property tax will stay on the phone.
- **Track time to close per service, not per channel**, so performance targets reflect the work
  and not the route it came in by.

The same discipline applies to marketing attribution: before crediting or blaming a channel,
compare it on the same customers, products and intent, and make sure the tracking that labels
each conversion still works.
