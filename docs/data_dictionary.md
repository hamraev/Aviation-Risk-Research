# Data dictionary

## BTS Reporting Carrier On-Time Performance

Definitions are transcribed from the local [BTS source readme](../data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/readme.html). All 109 fields appear in source order. This is source metadata, not a validated CSV schema. Confirm actual headers, types, null encoding, date formats and cancellation code mappings before analysis.

| Variable | Source definition |
| --- | --- |
| `Year` | Year |
| `Quarter` | Quarter (1-4) |
| `Month` | Month |
| `DayofMonth` | Day of Month |
| `DayOfWeek` | Day of Week |
| `FlightDate` | Flight Date (yyyymmdd) |
| `Reporting_Airline` | Unique Carrier Code. When the same code has been used by multiple carriers, a numeric suffix is used for earlier users, for example, PA, PA(1), PA(2). Use this field for analysis across a range of years. |
| `DOT_ID_Reporting_Airline` | An identification number assigned by US DOT to identify a unique airline (carrier). A unique airline (carrier) is defined as one holding and reporting under the same DOT certificate regardless of its Code, Name, or holding company/corporation. |
| `IATA_CODE_Reporting_Airline` | Code assigned by IATA and commonly used to identify a carrier. As the same code may have been assigned to different carriers over time, the code is not always unique. For analysis, use the Unique Carrier Code. |
| `Tail_Number` | Tail Number |
| `Flight_Number_Reporting_Airline` | Flight Number |
| `OriginAirportID` | Origin Airport, Airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused. |
| `OriginAirportSeqID` | Origin Airport, Airport Sequence ID. An identification number assigned by US DOT to identify a unique airport at a given point of time. Airport attributes, such as airport name or coordinates, may change over time. |
| `OriginCityMarketID` | Origin Airport, City Market ID. City Market ID is an identification number assigned by US DOT to identify a city market. Use this field to consolidate airports serving the same city market. |
| `Origin` | Origin Airport |
| `OriginCityName` | Origin Airport, City Name |
| `OriginState` | Origin Airport, State Code |
| `OriginStateFips` | Origin Airport, State Fips |
| `OriginStateName` | Origin Airport, State Name |
| `OriginWac` | Origin Airport, World Area Code |
| `DestAirportID` | Destination Airport, Airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused. |
| `DestAirportSeqID` | Destination Airport, Airport Sequence ID. An identification number assigned by US DOT to identify a unique airport at a given point of time. Airport attributes, such as airport name or coordinates, may change over time. |
| `DestCityMarketID` | Destination Airport, City Market ID. City Market ID is an identification number assigned by US DOT to identify a city market. Use this field to consolidate airports serving the same city market. |
| `Dest` | Destination Airport |
| `DestCityName` | Destination Airport, City Name |
| `DestState` | Destination Airport, State Code |
| `DestStateFips` | Destination Airport, State Fips |
| `DestStateName` | Destination Airport, State Name |
| `DestWac` | Destination Airport, World Area Code |
| `CRSDepTime` | CRS Departure Time (local time: hhmm) |
| `DepTime` | Actual Departure Time (local time: hhmm) |
| `DepDelay` | Difference in minutes between scheduled and actual departure time. Early departures show negative numbers. |
| `DepDelayMinutes` | Difference in minutes between scheduled and actual departure time. Early departures set to 0. |
| `DepDel15` | Departure Delay Indicator, 15 Minutes or More (1=Yes) |
| `DepartureDelayGroups` | Departure Delay intervals, every (15 minutes from 180) |
| `DepTimeBlk` | CRS Departure Time Block, Hourly Intervals |
| `TaxiOut` | Taxi Out Time, in Minutes |
| `WheelsOff` | Wheels Off Time (local time: hhmm) |
| `WheelsOn` | Wheels On Time (local time: hhmm) |
| `TaxiIn` | Taxi In Time, in Minutes |
| `CRSArrTime` | CRS Arrival Time (local time: hhmm) |
| `ArrTime` | Actual Arrival Time (local time: hhmm) |
| `ArrDelay` | Difference in minutes between scheduled and actual arrival time. Early arrivals show negative numbers. |
| `ArrDelayMinutes` | Difference in minutes between scheduled and actual arrival time. Early arrivals set to 0. |
| `ArrDel15` | Arrival Delay Indicator, 15 Minutes or More (1=Yes) |
| `ArrivalDelayGroups` | Arrival Delay intervals, every (15-minutes from 180) |
| `ArrTimeBlk` | CRS Arrival Time Block, Hourly Intervals |
| `Cancelled` | Cancelled Flight Indicator (1=Yes) |
| `CancellationCode` | Specifies The Reason For Cancellation |
| `Diverted` | Diverted Flight Indicator (1=Yes) |
| `CRSElapsedTime` | CRS Elapsed Time of Flight, in Minutes |
| `ActualElapsedTime` | Elapsed Time of Flight, in Minutes |
| `AirTime` | Flight Time, in Minutes |
| `Flights` | Number of Flights |
| `Distance` | Distance between airports (miles) |
| `DistanceGroup` | Distance Intervals, every 250 Miles, for Flight Segment |
| `CarrierDelay` | Carrier Delay, in Minutes |
| `WeatherDelay` | Weather Delay, in Minutes |
| `NASDelay` | National Air System Delay, in Minutes |
| `SecurityDelay` | Security Delay, in Minutes |
| `LateAircraftDelay` | Late Aircraft Delay, in Minutes |
| `FirstDepTime` | First Gate Departure Time at Origin Airport |
| `TotalAddGTime` | Total Ground Time Away from Gate for Gate Return or Cancelled Flight |
| `LongestAddGTime` | Longest Time Away from Gate for Gate Return or Cancelled Flight |
| `DivAirportLandings` | Number of Diverted Airport Landings |
| `DivReachedDest` | Diverted Flight Reaching Scheduled Destination Indicator (1=Yes) |
| `DivActualElapsedTime` | Elapsed Time of Diverted Flight Reaching Scheduled Destination, in Minutes. The ActualElapsedTime column remains NULL for all diverted flights. |
| `DivArrDelay` | Difference in minutes between scheduled and actual arrival time for a diverted flight reaching scheduled destination. The ArrDelay column remains NULL for all diverted flights. |
| `DivDistance` | Distance between scheduled destination and final diverted airport (miles). Value will be 0 for diverted flight reaching scheduled destination. |
| `Div1Airport` | Diverted Airport Code1 |
| `Div1AirportID` | Airport ID of Diverted Airport 1. Airport ID is a Unique Key for an Airport |
| `Div1AirportSeqID` | Airport Sequence ID of Diverted Airport 1. Unique Key for Time Specific Information for an Airport |
| `Div1WheelsOn` | Wheels On Time (local time: hhmm) at Diverted Airport Code1 |
| `Div1TotalGTime` | Total Ground Time Away from Gate at Diverted Airport Code1 |
| `Div1LongestGTime` | Longest Ground Time Away from Gate at Diverted Airport Code1 |
| `Div1WheelsOff` | Wheels Off Time (local time: hhmm) at Diverted Airport Code1 |
| `Div1TailNum` | Aircraft Tail Number for Diverted Airport Code1 |
| `Div2Airport` | Diverted Airport Code2 |
| `Div2AirportID` | Airport ID of Diverted Airport 2. Airport ID is a Unique Key for an Airport |
| `Div2AirportSeqID` | Airport Sequence ID of Diverted Airport 2. Unique Key for Time Specific Information for an Airport |
| `Div2WheelsOn` | Wheels On Time (local time: hhmm) at Diverted Airport Code2 |
| `Div2TotalGTime` | Total Ground Time Away from Gate at Diverted Airport Code2 |
| `Div2LongestGTime` | Longest Ground Time Away from Gate at Diverted Airport Code2 |
| `Div2WheelsOff` | Wheels Off Time (local time: hhmm) at Diverted Airport Code2 |
| `Div2TailNum` | Aircraft Tail Number for Diverted Airport Code2 |
| `Div3Airport` | Diverted Airport Code3 |
| `Div3AirportID` | Airport ID of Diverted Airport 3. Airport ID is a Unique Key for an Airport |
| `Div3AirportSeqID` | Airport Sequence ID of Diverted Airport 3. Unique Key for Time Specific Information for an Airport |
| `Div3WheelsOn` | Wheels On Time (local time: hhmm) at Diverted Airport Code3 |
| `Div3TotalGTime` | Total Ground Time Away from Gate at Diverted Airport Code3 |
| `Div3LongestGTime` | Longest Ground Time Away from Gate at Diverted Airport Code3 |
| `Div3WheelsOff` | Wheels Off Time (local time: hhmm) at Diverted Airport Code3 |
| `Div3TailNum` | Aircraft Tail Number for Diverted Airport Code3 |
| `Div4Airport` | Diverted Airport Code4 |
| `Div4AirportID` | Airport ID of Diverted Airport 4. Airport ID is a Unique Key for an Airport |
| `Div4AirportSeqID` | Airport Sequence ID of Diverted Airport 4. Unique Key for Time Specific Information for an Airport |
| `Div4WheelsOn` | Wheels On Time (local time: hhmm) at Diverted Airport Code4 |
| `Div4TotalGTime` | Total Ground Time Away from Gate at Diverted Airport Code4 |
| `Div4LongestGTime` | Longest Ground Time Away from Gate at Diverted Airport Code4 |
| `Div4WheelsOff` | Wheels Off Time (local time: hhmm) at Diverted Airport Code4 |
| `Div4TailNum` | Aircraft Tail Number for Diverted Airport Code4 |
| `Div5Airport` | Diverted Airport Code5 |
| `Div5AirportID` | Airport ID of Diverted Airport 5. Airport ID is a Unique Key for an Airport |
| `Div5AirportSeqID` | Airport Sequence ID of Diverted Airport 5. Unique Key for Time Specific Information for an Airport |
| `Div5WheelsOn` | Wheels On Time (local time: hhmm) at Diverted Airport Code5 |
| `Div5TotalGTime` | Total Ground Time Away from Gate at Diverted Airport Code5 |
| `Div5LongestGTime` | Longest Ground Time Away from Gate at Diverted Airport Code5 |
| `Div5WheelsOff` | Wheels Off Time (local time: hhmm) at Diverted Airport Code5 |
| `Div5TailNum` | Aircraft Tail Number for Diverted Airport Code5 |

## Interpretation and validation limits

- Local hhmm fields are not UTC timestamps. Resolve time zones and overnight transitions before joining sources. The source date-format description has not been reconciled against actual CSV values.
- Signed delays can be negative; zero-clipped delay fields are distinct variables. Do not convert missing values to zero without justification.
- Broad delay categories and cancellation reasons do not establish technology-failure attribution.
- The source documents nulls in standard arrival-delay and elapsed-time fields for diverted flights; missingness analysis must account for this structure.
- Select carrier and airport identifiers consistently across time; the source distinguishes codes, stable IDs and time-specific sequence IDs.

## Other sources and derived variables

FAA advisory text and SEC disclosures are unstructured source documents; no normalized schema has been implemented. NOAA data has not been collected here. An incident register, weather joins, financial-impact table and derived variables remain to be designed. Document provenance, units, timestamps and uncertainty before use. Proposed fields are not observed data.


## Observed schema — technical validation, 19 December 2026

The earlier definitions and pre-validation caveats above are retained as a historical snapshot. The full-file January profile now provides the observed logical types and blank counts below. The [machine-readable dictionary](data_dictionary.json) records dataset name, original column name, inferred type, supplied official definition, units, flight-record granularity, candidate identifiers and missing-value representation for every column. Null metadata means not established; it is not an invented definition.

Inferred types describe values, not a cleaning instruction: identifiers and local HHMM fields remain original strings in validation storage, preserving leading zeros. Empty parsed fields, whether quoted or unquoted, count as missing. Other tokens and whitespace are not normalized. The source readme describes FlightDate as yyyymmdd, while observed January values parse as ISO dates (YYYY-MM-DD); keep that discrepancy visible.

| Position | Original column | Inferred logical type | Units from supplied definition | Missing count | Missing % |
| ---: | --- | --- | --- | ---: | ---: |
| 1 | `Year` | BIGINT | Not supplied | 0 | 0.000000 |
| 2 | `Quarter` | BIGINT | Not supplied | 0 | 0.000000 |
| 3 | `Month` | BIGINT | Not supplied | 0 | 0.000000 |
| 4 | `DayofMonth` | BIGINT | Not supplied | 0 | 0.000000 |
| 5 | `DayOfWeek` | BIGINT | Not supplied | 0 | 0.000000 |
| 6 | `FlightDate` | DATE | Not supplied | 0 | 0.000000 |
| 7 | `Reporting_Airline` | VARCHAR | Not supplied | 0 | 0.000000 |
| 8 | `DOT_ID_Reporting_Airline` | BIGINT | Not supplied | 0 | 0.000000 |
| 9 | `IATA_CODE_Reporting_Airline` | VARCHAR | Not supplied | 0 | 0.000000 |
| 10 | `Tail_Number` | VARCHAR | Not supplied | 1006 | 0.186698 |
| 11 | `Flight_Number_Reporting_Airline` | BIGINT | Not supplied | 0 | 0.000000 |
| 12 | `OriginAirportID` | BIGINT | Not supplied | 0 | 0.000000 |
| 13 | `OriginAirportSeqID` | BIGINT | Not supplied | 0 | 0.000000 |
| 14 | `OriginCityMarketID` | BIGINT | Not supplied | 0 | 0.000000 |
| 15 | `Origin` | VARCHAR | Not supplied | 0 | 0.000000 |
| 16 | `OriginCityName` | VARCHAR | Not supplied | 0 | 0.000000 |
| 17 | `OriginState` | VARCHAR | Not supplied | 0 | 0.000000 |
| 18 | `OriginStateFips` | BIGINT | Not supplied | 0 | 0.000000 |
| 19 | `OriginStateName` | VARCHAR | Not supplied | 0 | 0.000000 |
| 20 | `OriginWac` | BIGINT | Not supplied | 0 | 0.000000 |
| 21 | `DestAirportID` | BIGINT | Not supplied | 0 | 0.000000 |
| 22 | `DestAirportSeqID` | BIGINT | Not supplied | 0 | 0.000000 |
| 23 | `DestCityMarketID` | BIGINT | Not supplied | 0 | 0.000000 |
| 24 | `Dest` | VARCHAR | Not supplied | 0 | 0.000000 |
| 25 | `DestCityName` | VARCHAR | Not supplied | 0 | 0.000000 |
| 26 | `DestState` | VARCHAR | Not supplied | 0 | 0.000000 |
| 27 | `DestStateFips` | BIGINT | Not supplied | 0 | 0.000000 |
| 28 | `DestStateName` | VARCHAR | Not supplied | 0 | 0.000000 |
| 29 | `DestWac` | BIGINT | Not supplied | 0 | 0.000000 |
| 30 | `CRSDepTime` | BIGINT | local clock HHMM | 0 | 0.000000 |
| 31 | `DepTime` | BIGINT | local clock HHMM | 9978 | 1.851766 |
| 32 | `DepDelay` | BIGINT | minutes | 9982 | 1.852508 |
| 33 | `DepDelayMinutes` | BIGINT | minutes | 9982 | 1.852508 |
| 34 | `DepDel15` | BIGINT | minutes | 9982 | 1.852508 |
| 35 | `DepartureDelayGroups` | BIGINT | minutes | 9982 | 1.852508 |
| 36 | `DepTimeBlk` | VARCHAR | Not supplied | 0 | 0.000000 |
| 37 | `TaxiOut` | BIGINT | minutes | 10197 | 1.892409 |
| 38 | `WheelsOff` | BIGINT | local clock HHMM | 10197 | 1.892409 |
| 39 | `WheelsOn` | BIGINT | local clock HHMM | 10519 | 1.952167 |
| 40 | `TaxiIn` | BIGINT | minutes | 10519 | 1.952167 |
| 41 | `CRSArrTime` | BIGINT | local clock HHMM | 0 | 0.000000 |
| 42 | `ArrTime` | BIGINT | local clock HHMM | 10519 | 1.952167 |
| 43 | `ArrDelay` | BIGINT | minutes | 11640 | 2.160208 |
| 44 | `ArrDelayMinutes` | BIGINT | minutes | 11640 | 2.160208 |
| 45 | `ArrDel15` | BIGINT | minutes | 11640 | 2.160208 |
| 46 | `ArrivalDelayGroups` | BIGINT | minutes | 11640 | 2.160208 |
| 47 | `ArrTimeBlk` | VARCHAR | Not supplied | 0 | 0.000000 |
| 48 | `Cancelled` | BIGINT | indicator; 1=Yes in supplied readme | 0 | 0.000000 |
| 49 | `CancellationCode` | VARCHAR | Not supplied | 528542 | 98.089404 |
| 50 | `Diverted` | BIGINT | indicator; 1=Yes in supplied readme | 0 | 0.000000 |
| 51 | `CRSElapsedTime` | BIGINT | minutes | 1 | 0.000186 |
| 52 | `ActualElapsedTime` | BIGINT | minutes | 11640 | 2.160208 |
| 53 | `AirTime` | BIGINT | minutes | 11640 | 2.160208 |
| 54 | `Flights` | BIGINT | count | 0 | 0.000000 |
| 55 | `Distance` | BIGINT | miles | 0 | 0.000000 |
| 56 | `DistanceGroup` | BIGINT | miles | 0 | 0.000000 |
| 57 | `CarrierDelay` | BIGINT | minutes | 422124 | 78.339832 |
| 58 | `WeatherDelay` | BIGINT | minutes | 422124 | 78.339832 |
| 59 | `NASDelay` | BIGINT | minutes | 422124 | 78.339832 |
| 60 | `SecurityDelay` | BIGINT | minutes | 422124 | 78.339832 |
| 61 | `LateAircraftDelay` | BIGINT | minutes | 422124 | 78.339832 |
| 62 | `FirstDepTime` | BIGINT | Not supplied | 535314 | 99.346184 |
| 63 | `TotalAddGTime` | BIGINT | Not supplied | 535314 | 99.346184 |
| 64 | `LongestAddGTime` | BIGINT | Not supplied | 535314 | 99.346184 |
| 65 | `DivAirportLandings` | BIGINT | count | 0 | 0.000000 |
| 66 | `DivReachedDest` | BIGINT | indicator; 1=Yes in supplied readme | 537492 | 99.750388 |
| 67 | `DivActualElapsedTime` | BIGINT | minutes | 537716 | 99.791959 |
| 68 | `DivArrDelay` | BIGINT | minutes | 537716 | 99.791959 |
| 69 | `DivDistance` | BIGINT | miles | 537492 | 99.750388 |
| 70 | `Div1Airport` | VARCHAR | Not supplied | 537394 | 99.732201 |
| 71 | `Div1AirportID` | BIGINT | Not supplied | 537394 | 99.732201 |
| 72 | `Div1AirportSeqID` | BIGINT | Not supplied | 537394 | 99.732201 |
| 73 | `Div1WheelsOn` | BIGINT | local clock HHMM | 537394 | 99.732201 |
| 74 | `Div1TotalGTime` | BIGINT | Not supplied | 537394 | 99.732201 |
| 75 | `Div1LongestGTime` | BIGINT | Not supplied | 537394 | 99.732201 |
| 76 | `Div1WheelsOff` | BIGINT | local clock HHMM | 537702 | 99.789361 |
| 77 | `Div1TailNum` | VARCHAR | Not supplied | 537702 | 99.789361 |
| 78 | `Div2Airport` | VARCHAR | Not supplied | 538815 | 99.995917 |
| 79 | `Div2AirportID` | BIGINT | Not supplied | 538815 | 99.995917 |
| 80 | `Div2AirportSeqID` | BIGINT | Not supplied | 538815 | 99.995917 |
| 81 | `Div2WheelsOn` | BIGINT | local clock HHMM | 538815 | 99.995917 |
| 82 | `Div2TotalGTime` | BIGINT | Not supplied | 538815 | 99.995917 |
| 83 | `Div2LongestGTime` | BIGINT | Not supplied | 538815 | 99.995917 |
| 84 | `Div2WheelsOff` | BIGINT | local clock HHMM | 538829 | 99.998515 |
| 85 | `Div2TailNum` | VARCHAR | Not supplied | 538829 | 99.998515 |
| 86 | `Div3Airport` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 87 | `Div3AirportID` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 88 | `Div3AirportSeqID` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 89 | `Div3WheelsOn` | UNKNOWN_ALL_MISSING | local clock HHMM | 538837 | 100.000000 |
| 90 | `Div3TotalGTime` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 91 | `Div3LongestGTime` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 92 | `Div3WheelsOff` | UNKNOWN_ALL_MISSING | local clock HHMM | 538837 | 100.000000 |
| 93 | `Div3TailNum` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 94 | `Div4Airport` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 95 | `Div4AirportID` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 96 | `Div4AirportSeqID` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 97 | `Div4WheelsOn` | UNKNOWN_ALL_MISSING | local clock HHMM | 538837 | 100.000000 |
| 98 | `Div4TotalGTime` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 99 | `Div4LongestGTime` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 100 | `Div4WheelsOff` | UNKNOWN_ALL_MISSING | local clock HHMM | 538837 | 100.000000 |
| 101 | `Div4TailNum` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 102 | `Div5Airport` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 103 | `Div5AirportID` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 104 | `Div5AirportSeqID` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 105 | `Div5WheelsOn` | UNKNOWN_ALL_MISSING | local clock HHMM | 538837 | 100.000000 |
| 106 | `Div5TotalGTime` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 107 | `Div5LongestGTime` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 108 | `Div5WheelsOff` | UNKNOWN_ALL_MISSING | local clock HHMM | 538837 | 100.000000 |
| 109 | `Div5TailNum` | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |
| 110 | (unnamed trailing column) | UNKNOWN_ALL_MISSING | Not supplied | 538837 | 100.000000 |

The 110th column is unnamed and entirely empty; the supplied readme documents 109 fields. It has not been dropped. Candidate keys are not certified unique. CancellationCode mappings and conditional delay-cause missingness rules are not established by the supplied readme.


## Newly acquired table schemas — 19 December 2026

[acquired_schemas.json](acquired_schemas.json) records observed columns/types for both T-100 extracts, both P-5.2 extracts and both NOAA station-years. BTS official definitions are transcribed from each downloaded archive’s unmodified Documentation.csv; Term.csv is retained alongside it. T-100 has 45 original columns and P-5.2 has 63. No financial variables were estimated or reclassified.

NOAA has 329 native Parquet columns including STATION, Station_name, DATE, calendar/time components, measurements and original measurement/quality/report/source flags. Units, sentinel meanings and timezone semantics are not inferred from names or converted here. Derived month files retain every original field and null.

The FAA public operations Standard Report displays source_date, facility, itinerant_air_carrier, itinerant_air_taxi, itinerant_general_aviation, itinerant_military, itinerant_total, local_civil, local_military, local_total and total_operations. These are technical aliases for the observed table headers; every displayed string, including comma-formatted counts, is preserved in the derived Parquet. They are not asserted equivalent to BTS exposures or to all fields in the authenticated FAA download dictionary. No equipment-delay schema was verified against actual rows.
