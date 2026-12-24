# Job Sources

This is the complete list of websites Job Radar may contact. **Nothing outside this list is
ever contacted.** A test checks that every URL in the source code appears in the allow-list
at the bottom of this file.

Every source is **off until you enable it** in your config, and every request is a public job
search: no login, no account, no cookies kept between runs.

## Supported

| Source | Region | How we access it | Official API? | Notes |
|---|---|---|---|---|
| **Naukri** | India | Public job search | No | India's largest job board. Keyword matching is loose, so Job Radar's own filters matter here. Light use only |
| **Indeed** | India and 50+ countries | Public job search | No | Often includes salary. Country is set per search (`india`, `usa`, `uk`, …). Light use only |
| **Remotive** | Remote, worldwide | Public JSON API | Yes | Remote jobs only, listed 24 hours after posting. Remotive advises **at most 4 requests a day** and requires a link back plus a "Source: Remotive" mention; Job Radar does both and caches results |
| **RemoteOK** | Remote, worldwide | Public JSON API | Yes | Terms require a link back to the job on Remote OK and mentioning Remote OK as the source; Job Radar shows both |
| **Arbeitnow** | Europe and remote | Public JSON API | Yes | Many Germany/EU roles, plus remote |
| **We Work Remotely** | Remote, worldwide | Public RSS feeds | Yes (RSS) | One feed per category |

### What is sent to each source

- **Remotive, Remote OK, Arbeitnow, We Work Remotely:** nothing about you. Job Radar downloads
  the public feed (one request, cached for 6 hours) and filters it on your computer.
- **Naukri, Indeed:** only your `search.queries`, plus the optional `location` and Indeed
  `country`. Every report lists exactly what was sent.

Naukri and Indeed results can include recruiters' email addresses and company addresses. Job Radar never
reads those fields, so they are never stored or shown.

### Planned

| Source | Region | How | Notes |
|---|---|---|---|
| **Company career boards** on Greenhouse, Lever and Ashby | Any | Official public job-board APIs | You list the companies you want; very good for product companies |

## Not supported, by design

| Source | Why not |
|---|---|
| **LinkedIn** | Its terms prohibit automated access, and it blocked our first test request (HTTP 429). Use LinkedIn's own job-alert emails instead |
| **Google Jobs** | No usable public interface; returned no results in testing |
| **Glassdoor** | Requires session tokens that imitate a logged-in browser |
| **Any site that needs a login** | Job Radar never logs in anywhere (see [PRINCIPLES.md](../PRINCIPLES.md)) |

## Your responsibility

Job Radar keeps request volumes small and stops when a site pushes back, but **each website
has its own terms of use**. Please read them and use Job Radar for your own personal job
search only.

## Adding a source

Open a pull request that:

1. adds the source to the tables above, with region, access method and a link to its terms;
2. adds its domains to the allow-list below;
3. includes saved sample responses so tests run without network access;
4. handles HTTP 429/403 by stopping, not retrying.

Sources that need a login, a scraped session token, a proxy, or that forbid automated access
will not be accepted.

## Allow-list

<!-- allow-list:start -->
- naukri.com
- indeed.com
- remotive.com
- remoteok.com
- arbeitnow.com
- weworkremotely.com
<!-- allow-list:end -->
