Among 6,222 Breakthrough Listen targets matched by Hipparcos number, 58 form 29 pairs separated by at most 30 arcseconds on the sky. Moving the search centers 10 arcminutes in any of four directions produced zero matches at that radius. Nearby stars on the sky can share a telescope beam, but these catalog positions alone cannot establish which stars were observed together or whether any emitted radio signals.

## How much does the search radius matter?

Each cell counts positions with at least one other target nearby out of 6,222. Controls show the mean count across four directions, each with the same denominator.

| Radius (arcsec) | Original | Shift 5 arcmin | Shift 10 arcmin | Shift 20 arcmin |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 2 | 0 | 0 | 0 |
| 30 | 58 | 0 | 0 | 0.75 |
| 60 | 78 | 3.5 | 2.5 | 3.75 |

The planned 30 arcsecond comparison gives 0.93% versus zero. The excess persists across offsets, though only one pair remains at 10 arcseconds. The closest pair, HIP 102531 and 102532, lies 9.25 arcseconds apart. No specific receiver beam width is assumed.

## Selection and checks

The December 9, 2026 target shard contains 12,086 labels. We excluded 5,864 outside the exact HIP plus optional underscore and digits format. All 6,222 retained IDs were distinct and each matched one HYG v4.0 record with valid coordinates. No positions coincided. Aliases in excluded labels remain unresolved. We used catalog right ascension in hours and declination in degrees without propagating proper motion to observing dates.

For each position we searched the same list, excluding itself, using unit vectors and chord distances. We moved each center along great circles starting north, east, south and west to check whether local target density could explain the counts. The shifts sample nearby sky but cannot distinguish binaries from deliberate selection of neighboring targets. Pair members and control directions are dependent, so the counts describe this sample without a significance claim.

A separate declination sweep using the haversine formula verifies all three original counts. See pairs.csv for separations through 60 arcseconds and result.json for each control direction. To check whether these pairs affect coverage estimates, match the two members to actual pointing records and compare their offsets with the beam at the observed frequency.
