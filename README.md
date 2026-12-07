# killed-by-google-stats

Scripts that collect the products listed on [killedbygoogle.com](https://killedbygoogle.com/) and chart how long each one lived before Google shut it down.

![Histogram of Google product lifespans by type](lifespan_histogram.png)

## Requirements

- Python 3.8+
- `pandas` and `matplotlib` (needed only for the chart)

```sh
pip install pandas matplotlib
```

The scraper uses only Python's standard library.

## Usage

### 1. Scrape the site into a CSV

```sh
python3 scrape_killedbygoogle.py [output.csv]
```

The default output file is `killedbygoogle.csv`. It has one row per product and these columns:

| Column     | Example        |
|------------|----------------|
| Name       | Google Reader  |
| Start date | 2005-10-07     |
| End date   | 2013-07-01     |
| Type       | Service        |

- **Type** is `App`, `Service` or `Hardware`.
- **Dates** are full ISO dates taken from the page's date tags, even though the page itself shows only years.
- **Skipped products:** the scraper leaves out any product that doesn't show both a start and an end date. These are usually products that are only scheduled to be killed, such as ChromeOS. It prints their names when it runs.

### 2. Plot the lifespan histogram

```sh
python3 plot_lifespan_histogram.py [input.csv] [output.png] [--bin-days N]
```

| Argument     | Default                  | Meaning                    |
|--------------|--------------------------|----------------------------|
| `input.csv`  | `killedbygoogle.csv`     | CSV made by the scraper    |
| `output.png` | `lifespan_histogram.png` | Where to save the chart    |
| `--bin-days` | `180`                    | Width of each bar, in days |

The chart is a stacked histogram of lifespan (end date minus start date, in days), with one color per type. The legend shows each type's count and median lifespan. A dashed line marks the median across all products.

## Files

| File                          | Description                         |
|-------------------------------|-------------------------------------|
| `scrape_killedbygoogle.py`    | Scrapes killedbygoogle.com into CSV |
| `plot_lifespan_histogram.py`  | Draws the lifespan histogram        |
| `killedbygoogle.csv`          | Last scraped data                   |
| `lifespan_histogram.png`      | Last generated chart                |

## Notes

- The scraper parses the page's rendered HTML. If the site's layout changes, it may need updating.
- All data comes from [killedbygoogle.com](https://killedbygoogle.com/) by Cody Ogden. Please be considerate and don't scrape it more often than you need to.
