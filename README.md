# NMEA 0183 Log Trimmer

A Python tool to trim NMEA 0183 log files from B&G Zeus 3S (or similar devices) by date and time range, with full timezone support.

## Features

- Trims NMEA 0183 logs based on date/time range
- Full timezone support for both input times and log file times
- Supports both GPZDA and GPRMC sentences for time extraction
- Flexible date formats (YYYY-MM-DD or DD/MM/YYYY)
- Flexible time formats:
  - 24-hour: `14:40:00` or `14:40`
  - 12-hour: `2:40 PM` or `6:40 AM`
- Handles timezone conversion automatically

## Timezone Handling

NMEA 0183 logs can be in UTC (standard) or local time depending on your device configuration. This tool lets you specify:
- The timezone of your input times (e.g., PST for Pacific Standard Time)
- The timezone of the log file (typically UTC, but may be local time)

All times are converted to UTC internally for accurate comparison.

## Usage

```bash
python nmea_trimmer.py -i INPUT_FILE -o OUTPUT_FILE \
  --start-date START_DATE --start-time START_TIME \
  --end-date END_DATE --end-time END_TIME \
  --input-tz TIMEZONE --log-tz TIMEZONE
```

### Examples

#### Example 1: Input times in PST using 12-hour format, log file in UTC (most common)

If you want to trim from 6:40 AM to 7:00 AM PST, and your log is in UTC:

```bash
python nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time "6:40 AM" \
  --end-date 2026-02-01 --end-time "7:00 AM" \
  --input-tz PST --log-tz UTC
```

#### Example 2: Using 24-hour format

```bash
python nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time 06:40:00 \
  --end-date 2026-02-01 --end-time 07:00:00 \
  --input-tz PST --log-tz UTC
```

#### Example 3: Afternoon times with 12-hour format

If your device logs in local time (PST) and you want to use PST times:

```bash
python nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time "2:40 PM" \
  --end-date 2026-02-01 --end-time "3:00 PM" \
  --input-tz PST --log-tz PST
```

#### Example 4: Using custom timezone offsets

```bash
python nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 01/02/2026 --start-time 14:40 \
  --end-date 01/02/2026 --end-time 15:00 \
  --input-tz-offset -8 --log-tz-offset 0
```

#### Example 5: No timezone specified (assumes UTC for both)

```bash
python nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time 14:40:00 \
  --end-date 2026-02-01 --end-time 15:00:00
```

## Time Format Options

The script accepts both 24-hour and 12-hour time formats:

**24-hour format:**
- `14:40:00` (with seconds)
- `14:40` (without seconds)
- `06:40` (leading zero optional for hours < 10)

**12-hour format:**
- `"2:40 PM"` (use quotes because of the space)
- `"6:40 AM"`
- `"2:40:30 PM"` (with seconds)

**Important:** When using 12-hour format with AM/PM, wrap the time in quotes on the command line because of the space.

## Supported Timezones

Common timezone abbreviations:
- `UTC` / `GMT`: Coordinated Universal Time (offset: 0)
- `PST`: Pacific Standard Time (offset: -8)
- `PDT`: Pacific Daylight Time (offset: -7)
- `MST`: Mountain Standard Time (offset: -7)
- `MDT`: Mountain Daylight Time (offset: -6)
- `CST`: Central Standard Time (offset: -6)
- `CDT`: Central Daylight Time (offset: -5)
- `EST`: Eastern Standard Time (offset: -5)
- `EDT`: Eastern Daylight Time (offset: -4)

You can also use `--input-tz-offset` and `--log-tz-offset` to specify custom offsets in hours.

## How It Works

1. The tool reads through the NMEA log file and extracts timestamps from `$GPZDA` and `$GPRMC` sentences
2. Log file timestamps are converted from the log timezone to UTC
3. Your input start/end times are converted from the input timezone to UTC
4. All sentences between the start and end times (inclusive) are written to the output file

## Determining Your Log File Timezone

To check if your log is in UTC or local time:
1. Look at a `$GPZDA` sentence in your log, e.g., `$GPZDA,144007,01,02,2026,08,00*43`
2. The time shown is `14:40:07`
3. Compare this to the actual local time when the log was recorded
4. If they match, use `--log-tz PST` (or your local timezone)
5. If the log time is 8 hours ahead, it's in UTC, so use `--log-tz UTC`

## Requirements

- Python 3.6 or higher
- No external dependencies required
