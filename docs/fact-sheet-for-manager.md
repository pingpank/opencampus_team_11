# Data fact sheet: what the baking forecast is built on

**For:** branch manager · **From:** Team 11 · **Date:** 2026-11-24

**In short:** we have five years of daily sales from your branch (July 2013 – July 2018), split into six product groups, plus Kiel weather and Kiel Week dates. That is enough to forecast tomorrow's turnover per group. The data shows turnover in euros, not how many pieces to bake, and it cannot show what customers would have bought after something sold out.

## We use three kinds of data

| Data | What it tells us | Source |
|---|---|---|
| Daily turnover per product group | € sold per day for bread, rolls, croissants, confectionery, cake and seasonal bread | Your branch, via meteolytix GmbH / opencampus.sh course |
| Daily weather in Kiel | Temperature, cloud cover, wind (measured) | Course weather file |
| Kiel Week dates | Which days were Kiel Week (9 days each year) | Course Kiel Week file |

## It covers five years: 1 July 2013 – 31 July 2018

That is 1,819 days with sales, with every weekday about equally represented. The following year (August 2018 – July 2019) is held back by the course, so that we can later test the forecast on days it has never seen.

## Some things are missing, and this is what they mean for you

- **Euros, not pieces.** The data has no prices or quantities, so the forecast gives € per product group. Turning that into baking quantities stays your judgement.
- **Sold-out days.** If something sold out, the turnover shows what was sold, not what customers wanted. On those days the forecast will tend to be too low.
- **Closed days.** On 38 days there were no sales at all, mostly public holidays. We do not forecast closed days.
- **Confectionery gaps.** On 53 days between 2013 and 2016 there is no confectionery entry. We treat these as unknown, not as zero sales.
- **Seasonal bread.** It is only sold from late October to early January, so we have 5 seasons. Its forecast will be less certain than the others.
- **Weather.** We use the measured weather as a stand-in for the forecast you would have the evening before, so the forecast will be slightly less accurate in practice. One detailed weather field (the "weather code", which would show rain) is missing on 669 days, so we do not use it.
- **New Year's Eve.** Cake sales on 31 December are 5–7 times higher than on a normal day, every year. We keep these days and treat New Year's Eve as a special day.

## First answer: rolls sell about a fifth more during Kiel Week

In each of the 5 Kiel Weeks (2014–2018), roll turnover was higher than in the weeks before and after, **on average by about 20 %** (between +14 % and +28 % depending on the year). The extra demand shows mainly from Wednesday to Saturday; on the Monday of Kiel Week there was hardly any difference.

**How sure we are:** the increase appears in every year, so it is unlikely to be chance. But it rests on only 5 Kiel Weeks. The comparison is also with the weeks just before and after Kiel Week; later in July, during the summer holidays, rolls sell more anyway. This shows that the two go together; it does not prove that Kiel Week causes the increase.

**What it means:** it supports planning for more rolls during Kiel Week, especially Wednesday to Saturday. The forecast model will include Kiel Week as a factor. This is a first result, not yet the team's recommendation.

## Next steps

We will first build a simple reference forecast ("same weekday last week"), then a model that has to beat it in every product group. You will get a table with the expected turnover per group for tomorrow, plus how accurate it typically is.

---
*For technical readers:* full data profile in [`data-fact-sheet.md`](data-fact-sheet.md), project decisions in [`../CANVAS.md`](../CANVAS.md) (block 5) and [`../DECISIONS.md`](../DECISIONS.md), Kiel Week analysis in [`../1_DatasetCharacteristics/exploratory_analyses/Lennard-KielWeek-more-rolls.ipynb`](../1_DatasetCharacteristics/exploratory_analyses/Lennard-KielWeek-more-rolls.ipynb).
