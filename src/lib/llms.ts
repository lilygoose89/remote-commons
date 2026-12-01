import { SITE_ORIGIN } from "./site";

export function llmsTxt(): string {
  return `# Remote Commons

> DRAFT: copy pending approval

Research site. Not legal or immigration advice.

## Pages

- Home: ${SITE_ORIGIN}/
- Countries index: ${SITE_ORIGIN}/index
- Library: ${SITE_ORIGIN}/library
- Whitepaper: ${SITE_ORIGIN}/whitepaper
- Methodology: ${SITE_ORIGIN}/methodology
- About: ${SITE_ORIGIN}/about
- Contribute: ${SITE_ORIGIN}/contribute

## API

- OpenAPI: ${SITE_ORIGIN}/api/openapi.json
- GET ${SITE_ORIGIN}/api/v1/countries
- GET ${SITE_ORIGIN}/api/v1/countries/{iso2}
- GET ${SITE_ORIGIN}/api/v1/visas
- GET ${SITE_ORIGIN}/api/v1/sources
- GET ${SITE_ORIGIN}/api/v1/library
- GET ${SITE_ORIGIN}/api/v1/library/{id}
- CSV: the same paths with a .csv suffix (countries, visas, sources, library)
- Library filters: topic, year, access. Default order is free first, then year descending.
- POST ${SITE_ORIGIN}/api/v1/contributions writes a pending row. It is never auto-published.
- contributions.contact_email is write-only and is not returned.

## Data rules

- The repository ships no country, visa, fee, or date records.
- The library seed is the public catalogue only: id, title, authors, organization, year, pub_date, official_url, free_url, access, topics, last_checked.
- access is whether a reader can open the work without paying, from an official source.
- official_url is the publisher or DOI record. It is empty only when access is not_found.
- free_url, when set, is the copy the title opens. Pages link out and do not host the file.
- Every published figure has source_id and last_checked.
- dataset_version 2023 is historical until re-verified, and verified cannot be set while it is 2023.
- Scores are derived from a method version. They are not a separate sourced figure.
`;
}
