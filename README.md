# NMEA 0183 Log Trimmer

A Python tool to trim NMEA 0183 log files from B&G Zeus 3S (or similar devices) by date and time range, with full timezone support.

## Features

- **Interactive mode** — just run the script and follow the prompts
- Trims NMEA 0183 logs based on date/time range
- Full timezone support for both input times and log file times
- Supports both GPZDA and GPRMC sentences for time extraction
- Flexible date formats (YYYY-MM-DD or DD/MM/YYYY)
- Flexible time formats:
  - 24-hour: `14:40:00` or `14:40`
  - 12-hour: `2:40 PM` or `6:40 AM`
- Input validation at every step
- Handles timezone conversion automatically

## Quick Start (Interactive Mode)

Just run the script with no arguments:

```bash
python3 nmea_trimmer.py
```

The tool will walk you through each step:

1. **Select a log file** — auto-discovers `.txt` and `.log` files in `Logs/` and the current directory, shown with file sizes. Pick by number or type a path.
2. **Output file** — suggests a default (e.g. `Logs/LogRR21526_trimmed.txt`). Press Enter to accept or type a different name.
3. **Date/time range** — enter start date, start time, end date (defaults to same as start), and end time. Invalid input is caught immediately and re-prompted.
4. **Timezones** — choose your input timezone and the log file timezone. Defaults to UTC if you press Enter.
5. **Confirm** — review a summary of all settings, then press Enter to run.

Example session:

```
==================================================
  NMEA 0183 Log Trimmer — Interactive Mode
==================================================

Found log files:
  1. Logs/LogRR21526.txt  (48.3 MB)
  2. Logs/LogRR32826.txt  (48.9 MB)
Select a file [1-2] or type a path: 1
  → Logs/LogRR21526.txt

Output file (default: Logs/LogRR21526_trimmed.txt):
  → Logs/LogRR21526_trimmed.txt

Enter the time range to extract.
  Date formats: YYYY-MM-DD or DD/MM/YYYY
  Time formats: 14:40, 14:40:00, "2:40 PM"

  Start date: 2026-02-01
  Start time: 6:40 AM
  End date (Enter = same as start):
  End time: 7:00 AM

Timezone settings:
  Your times are in [UTC, GMT, PST, ...] (default: UTC): PST
  Log file is in [UTC, GMT, PST, ...] (default: UTC): UTC

--------------------------------------------------
  Input:      Logs/LogRR21526.txt
  Output:     Logs/LogRR21526_trimmed.txt
  Start:      2026-02-01 6:40 AM
  End:        2026-02-01 7:00 AM
  Input TZ:   UTC-8.0
  Log TZ:     UTC+0.0
--------------------------------------------------
Proceed? [Y/n]:
```

## Command-Line Mode

You can also pass all parameters as arguments (useful for scripting):

```bash
python3 nmea_trimmer.py -i INPUT_FILE -o OUTPUT_FILE \
  --start-date START_DATE --start-time START_TIME \
  --end-date END_DATE --end-time END_TIME \
  --input-tz TIMEZONE --log-tz TIMEZONE
```

### Examples

```bash
# 12-hour format, PST input times, UTC log
python3 nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time "6:40 AM" \
  --end-date 2026-02-01 --end-time "7:00 AM" \
  --input-tz PST --log-tz UTC

# 24-hour format
python3 nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time 06:40:00 \
  --end-date 2026-02-01 --end-time 07:00:00 \
  --input-tz PST --log-tz UTC

# Custom timezone offsets
python3 nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 01/02/2026 --start-time 14:40 \
  --end-date 01/02/2026 --end-time 15:00 \
  --input-tz-offset -8 --log-tz-offset 0

# No timezone specified (assumes UTC for both)
python3 nmea_trimmer.py -i Logs/LogRR21526.txt -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time 14:40:00 \
  --end-date 2026-02-01 --end-time 15:00:00
```

## Timezone Handling

NMEA 0183 logs can be in UTC (standard) or local time depending on your device configuration. This tool lets you specify:
- The timezone of your input times (e.g., PST for Pacific Standard Time)
- The timezone of the log file (typically UTC, but may be local time)

All times are converted to UTC internally for accurate comparison.

### Supported Timezones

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

You can also use numeric offsets (e.g. `-8` for PST) in interactive mode, or `--input-tz-offset` / `--log-tz-offset` in command-line mode.

## Time Format Options

**24-hour format:**
- `14:40:00` (with seconds)
- `14:40` (without seconds)
- `06:40` (leading zero optional for hours < 10)

**12-hour format:**
- `2:40 PM`
- `6:40 AM`
- `2:40:30 PM` (with seconds)

**Note:** In command-line mode, wrap 12-hour times in quotes (`"6:40 AM"`) because of the space. In interactive mode, just type them normally.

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
4. If they match, use `PST` (or your local timezone)
5. If the log time is 8 hours ahead, it's in UTC

## Requirements

- Python 3.6 or higher
- No external dependencies required
