# Usage Examples for Your B&G Zeus 3S Logs

## Quick Start (Recommended)

Just run the script — it will walk you through everything:

```bash
python3 nmea_trimmer.py
```

1. Pick your log file from the auto-discovered list
2. Accept or change the default output filename
3. Enter your date/time range (invalid input is caught and re-prompted)
4. Set timezones (defaults to UTC)
5. Confirm and run

Your logs were taken in PST and the log file is in UTC, so when prompted:
- **Your times are in**: `PST`
- **Log file is in**: `UTC`

## Command-Line Examples

For scripting or if you prefer one-liners:

### Using 12-hour format (easier to read):

```bash
# Example: Extract data from 6:40 AM to 7:00 AM PST on Feb 1, 2026
python3 nmea_trimmer.py \
  -i Logs/LogRR21526.txt \
  -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time "6:40 AM" \
  --end-date 2026-02-01 --end-time "7:00 AM" \
  --input-tz PST --log-tz UTC
```

### Using 24-hour format:

```bash
# Example: Extract data from 06:40 to 07:00 PST on Feb 1, 2026
python3 nmea_trimmer.py \
  -i Logs/LogRR21526.txt \
  -o trimmed_output.txt \
  --start-date 2026-02-01 --start-time 06:40:00 \
  --end-date 2026-02-01 --end-time 07:00:00 \
  --input-tz PST --log-tz UTC
```

## How to Determine Your Log's Timezone

Looking at your log file, I see timestamps like:
```
$GPZDA,144007,01,02,2026,08,00*43
```

This shows `14:40:07` on `01/02/2026`.

**To determine if this is UTC or PST:**
1. Check what the actual local time was when this was recorded
2. If it was 2:40 PM PST when recorded → log is in PST (local time)
3. If it was 6:40 AM PST when recorded → log is in UTC

The `08,00` in the GPZDA sentence is supposed to indicate timezone offset, but this field is often unreliable.

## Common Scenarios

These work in both interactive mode (just enter the values when prompted) and command-line mode.

### Scenario 1: "I want to extract 30 minutes starting at 9:00 AM PST"

```bash
python3 nmea_trimmer.py \
  -i Logs/LogRR21526.txt \
  -o morning_session.txt \
  --start-date 2026-02-01 --start-time "9:00 AM" \
  --end-date 2026-02-01 --end-time "9:30 AM" \
  --input-tz PST --log-tz UTC
```

### Scenario 2: "I want data from 2:00 PM to 4:00 PM PST"

```bash
python3 nmea_trimmer.py \
  -i Logs/LogRR21526.txt \
  -o afternoon_session.txt \
  --start-date 2026-02-01 --start-time "2:00 PM" \
  --end-date 2026-02-01 --end-time "4:00 PM" \
  --input-tz PST --log-tz UTC
```

### Scenario 3: "I want a specific time range across midnight"

```bash
python3 nmea_trimmer.py \
  -i Logs/LogRR21526.txt \
  -o overnight_session.txt \
  --start-date 2026-02-01 --start-time "11:00 PM" \
  --end-date 2026-02-02 --end-time "1:00 AM" \
  --input-tz PST --log-tz UTC
```

### Scenario 4: "I want the entire afternoon (noon to 6 PM)"

```bash
python3 nmea_trimmer.py \
  -i Logs/LogRR21526.txt \
  -o full_afternoon.txt \
  --start-date 2026-02-01 --start-time "12:00 PM" \
  --end-date 2026-02-01 --end-time "6:00 PM" \
  --input-tz PST --log-tz UTC
```

## Tips

1. **Interactive mode is easiest** — just run `python3 nmea_trimmer.py` with no arguments
2. **Input validation** — interactive mode catches bad dates/times immediately and re-prompts
3. **PST is UTC-8**, so 9:00 AM PST = 5:00 PM UTC (same day)
4. **Your log file is in UTC** (confirmed by location data)
5. The tool will show you the UTC times it's using, so you can verify the conversion
6. Start with a small time range to test before extracting large sections
7. In command-line mode, **use quotes around 12-hour times**: `"9:00 AM"` not `9:00 AM`

## Time Format Quick Reference

**12-hour format (recommended for readability):**
- Morning: `6:40 AM`, `9:15 AM`, `11:59 AM`
- Afternoon/Evening: `12:00 PM`, `2:30 PM`, `11:45 PM`
- In command-line mode, use quotes: `"6:40 AM"`

**24-hour format:**
- Morning: `06:40`, `09:15`, `11:59`
- Afternoon/Evening: `12:00`, `14:30`, `23:45`
