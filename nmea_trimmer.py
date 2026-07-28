#!/usr/bin/env python3
"""
NMEA 0183 Log Trimmer
Trims NMEA 0183 log files by date and time range.
Handles timezone conversion between log file timezone and user input timezone.
"""

import re
import os
import glob
from datetime import datetime, time, timezone, timedelta
import argparse
import sys

TZ_MAP = {
    'UTC': 0, 'GMT': 0,
    'PST': -8, 'PDT': -7,
    'MST': -7, 'MDT': -6,
    'CST': -6, 'CDT': -5,
    'EST': -5, 'EDT': -4,
}


def parse_nmea_time(sentence, log_tz_offset=None):
    """
    Extract time from NMEA sentence (GPZDA or GPRMC).
    
    Args:
        sentence: NMEA sentence string
        log_tz_offset: Timezone offset in hours for the log file (e.g., -8 for PST, 0 for UTC)
                       If None, assumes UTC
    
    Returns:
        datetime object in UTC, or None if parsing fails
    """
    dt = None
    
    if sentence.startswith('$GPZDA'):
        # $GPZDA,144007,01,02,2026,08,00*43
        # Format: hhmmss,dd,mm,yyyy,zh,zm
        parts = sentence.split(',')
        if len(parts) >= 5:
            try:
                time_str = parts[1]  # hhmmss
                day = int(parts[2])
                month = int(parts[3])
                year = int(parts[4])
                
                hours = int(time_str[0:2])
                minutes = int(time_str[2:4])
                seconds = int(time_str[4:6])
                
                dt = datetime(year, month, day, hours, minutes, seconds)
            except (ValueError, IndexError):
                return None
    
    elif sentence.startswith('$GPRMC'):
        # $GPRMC,144008,A,3345.1081,N,11806.7297,W,0.0,0.0,010226,11.3,E,A*38
        # Format: hhmmss,status,...,ddmmyy
        parts = sentence.split(',')
        if len(parts) >= 10:
            try:
                time_str = parts[1]  # hhmmss
                date_str = parts[9]  # ddmmyy
                
                hours = int(time_str[0:2])
                minutes = int(time_str[2:4])
                seconds = int(time_str[4:6])
                
                day = int(date_str[0:2])
                month = int(date_str[2:4])
                year = 2000 + int(date_str[4:6])
                
                dt = datetime(year, month, day, hours, minutes, seconds)
            except (ValueError, IndexError):
                return None
    
    if dt is None:
        return None
    
    # Apply timezone offset if specified
    if log_tz_offset is not None:
        # Create timezone-aware datetime
        log_tz = timezone(timedelta(hours=log_tz_offset))
        dt = dt.replace(tzinfo=log_tz)
        # Convert to UTC
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    
    return dt


def trim_log(input_file, output_file, start_time, end_time, log_tz_offset=None):
    """
    Trim NMEA log file by time range.
    
    Args:
        input_file: Path to input log file
        output_file: Path to output log file
        start_time: Start datetime in UTC (inclusive)
        end_time: End datetime in UTC (inclusive)
        log_tz_offset: Timezone offset in hours for the log file
    """
    lines_written = 0
    lines_read = 0
    current_time = None
    in_range = False
    
    with open(input_file, 'rb') as infile, open(output_file, 'wb') as outfile:
        for raw_line in infile:
            lines_read += 1
            line = raw_line.decode('ascii', errors='ignore').strip()
            
            if not line:
                continue
            
            # Check if this line contains time information
            parsed_time = parse_nmea_time(line, log_tz_offset)
            if parsed_time:
                current_time = parsed_time
                
                # Check if we're in the desired range
                if start_time <= current_time <= end_time:
                    in_range = True
                elif current_time > end_time:
                    # We've passed the end time, stop processing
                    break
                else:
                    in_range = False
            
            # Write original line exactly as-is
            if in_range and current_time:
                outfile.write(raw_line)
                lines_written += 1
    
    return lines_read, lines_written


def parse_datetime_arg(date_str, time_str, tz_offset=0):
    """
    Parse date and time arguments into datetime object.
    
    Args:
        date_str: Date string (YYYY-MM-DD or DD/MM/YYYY)
        time_str: Time string (HH:MM:SS, HH:MM, HH:MM:SS AM/PM, or HH:MM AM/PM)
        tz_offset: Timezone offset in hours (e.g., -8 for PST)
    
    Returns:
        datetime object in UTC
    """
    try:
        # Parse date (YYYY-MM-DD or DD/MM/YYYY)
        if '-' in date_str:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            date_obj = datetime.strptime(date_str, '%d/%m/%Y').date()
        
        # Parse time - check for AM/PM format first
        time_upper = time_str.upper().strip()
        if 'AM' in time_upper or 'PM' in time_upper:
            # 12-hour format with AM/PM
            if time_upper.count(':') == 2:
                # HH:MM:SS AM/PM
                time_obj = datetime.strptime(time_upper, '%I:%M:%S %p').time()
            else:
                # HH:MM AM/PM
                time_obj = datetime.strptime(time_upper, '%I:%M %p').time()
        else:
            # 24-hour format
            if time_str.count(':') == 2:
                # HH:MM:SS
                time_obj = datetime.strptime(time_str, '%H:%M:%S').time()
            else:
                # HH:MM
                time_obj = datetime.strptime(time_str, '%H:%M').time()
        
        # Combine date and time
        dt = datetime.combine(date_obj, time_obj)
        
        # Apply timezone offset and convert to UTC
        if tz_offset != 0:
            input_tz = timezone(timedelta(hours=tz_offset))
            dt = dt.replace(tzinfo=input_tz)
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        
        return dt
    except ValueError as e:
        raise ValueError(f"Invalid date/time format: {e}")


def find_log_files():
    """Find .txt and .log files in common locations."""
    patterns = ['Logs/*.txt', 'Logs/*.log', '*.txt', '*.log']
    files = []
    for p in patterns:
        files.extend(glob.glob(p))
    # Deduplicate and exclude obvious output files
    seen = set()
    result = []
    for f in files:
        if f not in seen:
            seen.add(f)
            result.append(f)
    return result


def prompt_timezone(label):
    """Prompt user for a timezone, return offset in hours."""
    tz_list = ', '.join(TZ_MAP.keys())
    while True:
        val = input(f"  {label} [{tz_list}] (default: UTC): ").strip()
        if not val:
            return 0
        upper = val.upper()
        if upper in TZ_MAP:
            return TZ_MAP[upper]
        try:
            return float(val)
        except ValueError:
            print(f"  Unknown timezone '{val}'. Enter an abbreviation or numeric offset (e.g. -8).")


def validate_date(s):
    """Validate a date string. Returns the parsed date or None."""
    try:
        if '-' in s:
            return datetime.strptime(s, '%Y-%m-%d').date()
        elif '/' in s:
            return datetime.strptime(s, '%d/%m/%Y').date()
    except ValueError:
        pass
    return None


def validate_time(s):
    """Validate a time string. Returns the parsed time or None."""
    upper = s.upper().strip()
    try:
        if 'AM' in upper or 'PM' in upper:
            if upper.count(':') == 2:
                return datetime.strptime(upper, '%I:%M:%S %p').time()
            else:
                return datetime.strptime(upper, '%I:%M %p').time()
        else:
            if s.count(':') == 2:
                return datetime.strptime(s, '%H:%M:%S').time()
            else:
                return datetime.strptime(s, '%H:%M').time()
    except ValueError:
        pass
    return None


def prompt_date(label):
    """Prompt for a valid date, retrying on bad input. Returns the raw string."""
    while True:
        val = input(f"  {label}: ").strip()
        if not val:
            return None
        if validate_date(val):
            return val
        print("  Invalid date. Use YYYY-MM-DD or DD/MM/YYYY.")


def prompt_time(label):
    """Prompt for a valid time, retrying on bad input. Returns the raw string."""
    while True:
        val = input(f"  {label}: ").strip()
        if not val:
            return None
        if validate_time(val):
            return val
        print("  Invalid time. Use HH:MM, HH:MM:SS, or \"H:MM AM/PM\".")


def interactive_mode():
    """Walk the user through all inputs interactively."""
    print("=" * 50)
    print("  NMEA 0183 Log Trimmer — Interactive Mode")
    print("=" * 50)
    print()

    # --- Input file ---
    log_files = find_log_files()
    if log_files:
        print("Found log files:")
        for i, f in enumerate(log_files, 1):
            size_mb = os.path.getsize(f) / (1024 * 1024)
            print(f"  {i}. {f}  ({size_mb:.1f} MB)")
        while True:
            choice = input(f"Select a file [1-{len(log_files)}] or type a path: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(log_files):
                input_file = log_files[int(choice) - 1]
                break
            elif os.path.isfile(choice):
                input_file = choice
                break
            else:
                print("  File not found. Try again.")
    else:
        while True:
            input_file = input("Input log file path: ").strip()
            if os.path.isfile(input_file):
                break
            print("  File not found. Try again.")

    print(f"  → {input_file}")
    print()

    # --- Output file ---
    base, ext = os.path.splitext(input_file)
    default_output = f"{base}_trimmed{ext}"
    while True:
        output_file = input(f"Output file (default: {default_output}): ").strip() or default_output
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.isdir(output_dir):
            print(f"  Directory '{output_dir}' does not exist. Try again.")
            continue
        if os.path.abspath(output_file) == os.path.abspath(input_file):
            print("  Output file cannot be the same as input file. Try again.")
            continue
        break
    print(f"  → {output_file}")
    print()

    # --- Date/time range ---
    print("Enter the time range to extract.")
    print("  Date formats: YYYY-MM-DD or DD/MM/YYYY")
    print("  Time formats: 14:40, 14:40:00, \"2:40 PM\"")
    print()

    start_date = prompt_date("Start date")
    start_time = prompt_time("Start time")
    end_date = prompt_date("End date (Enter = same as start)") or start_date
    end_time = prompt_time("End time")
    print()

    # --- Timezones ---
    print("Timezone settings:")
    input_tz_offset = prompt_timezone("Your times are in")
    log_tz_offset = prompt_timezone("Log file is in")
    print()

    # --- Confirm ---
    print("-" * 50)
    print(f"  Input:      {input_file}")
    print(f"  Output:     {output_file}")
    print(f"  Start:      {start_date} {start_time}")
    print(f"  End:        {end_date} {end_time}")
    print(f"  Input TZ:   UTC{input_tz_offset:+.1f}")
    print(f"  Log TZ:     UTC{log_tz_offset:+.1f}")
    print("-" * 50)

    confirm = input("Proceed? [Y/n]: ").strip().lower()
    if confirm and confirm != 'y':
        print("Cancelled.")
        return 0

    # --- Run ---
    start_dt = parse_datetime_arg(start_date, start_time, input_tz_offset)
    end_dt = parse_datetime_arg(end_date, end_time, input_tz_offset)

    if start_dt > end_dt:
        print("Error: Start time must be before end time", file=sys.stderr)
        return 1

    print(f"\nTrimming from {start_dt} to {end_dt} (UTC)...")
    lines_read, lines_written = trim_log(input_file, output_file, start_dt, end_dt, log_tz_offset)

    print(f"\nComplete!")
    print(f"  Lines read:    {lines_read:,}")
    print(f"  Lines written: {lines_written:,}")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description='Trim NMEA 0183 log files by date and time range with timezone support',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Trim log using PST times with 12-hour format (input times are in PST, log is in UTC)
  python nmea_trimmer.py -i input.txt -o output.txt \\
    --start-date 2026-02-01 --start-time "6:40 AM" \\
    --end-date 2026-02-01 --end-time "6:45 AM" \\
    --input-tz PST --log-tz UTC
  
  # Using 24-hour format
  python nmea_trimmer.py -i input.txt -o output.txt \\
    --start-date 2026-02-01 --start-time 06:40:00 \\
    --end-date 2026-02-01 --end-time 06:45:00 \\
    --input-tz PST --log-tz UTC
  
  # If log file is in PST and you want to use PST times
  python nmea_trimmer.py -i input.txt -o output.txt \\
    --start-date 2026-02-01 --start-time "2:40 PM" \\
    --end-date 2026-02-01 --end-time "2:45 PM" \\
    --input-tz PST --log-tz PST
  
  # Using timezone offsets directly
  python nmea_trimmer.py -i input.txt -o output.txt \\
    --start-date 01/02/2026 --start-time 14:40 \\
    --end-date 01/02/2026 --end-time 14:45 \\
    --input-tz-offset -8 --log-tz-offset 0

Timezone Notes:
  - NMEA 0183 standard specifies UTC, but some devices may log in local time
  - PST = UTC-8, PDT = UTC-7
  - Use --input-tz to specify the timezone of your input times
  - Use --log-tz to specify the timezone of the log file
  - All times are converted to UTC internally for comparison
  
Time Format Notes:
  - 24-hour format: 14:40:00 or 14:40
  - 12-hour format: "2:40 PM" or "6:40 AM" (use quotes if there's a space)
        """
    )
    
    parser.add_argument('-i', '--input', required=True,
                        help='Input NMEA log file')
    parser.add_argument('-o', '--output', required=True,
                        help='Output trimmed log file')
    parser.add_argument('--start-date', required=True,
                        help='Start date (YYYY-MM-DD or DD/MM/YYYY)')
    parser.add_argument('--start-time', required=True,
                        help='Start time (HH:MM:SS, HH:MM, or 12-hour with AM/PM like "6:40 AM")')
    parser.add_argument('--end-date', required=True,
                        help='End date (YYYY-MM-DD or DD/MM/YYYY)')
    parser.add_argument('--end-time', required=True,
                        help='End time (HH:MM:SS, HH:MM, or 12-hour with AM/PM like "7:00 PM")')
    
    # Timezone options
    tz_group = parser.add_argument_group('timezone options')
    tz_group.add_argument('--input-tz', 
                        help='Timezone for input times (e.g., PST, PDT, UTC, EST)')
    tz_group.add_argument('--input-tz-offset', type=float,
                        help='Timezone offset for input times in hours (e.g., -8 for PST)')
    tz_group.add_argument('--log-tz',
                        help='Timezone of the log file (e.g., PST, PDT, UTC, EST)')
    tz_group.add_argument('--log-tz-offset', type=float,
                        help='Timezone offset for log file in hours (e.g., 0 for UTC, -8 for PST)')
    
    args = parser.parse_args()
    
    # Determine input timezone offset
    input_tz_offset = 0
    if args.input_tz_offset is not None:
        input_tz_offset = args.input_tz_offset
    elif args.input_tz:
        tz_upper = args.input_tz.upper()
        if tz_upper in TZ_MAP:
            input_tz_offset = TZ_MAP[tz_upper]
        else:
            print(f"Error: Unknown timezone '{args.input_tz}'. Use --input-tz-offset instead.", 
                  file=sys.stderr)
            return 1
    
    # Determine log timezone offset
    log_tz_offset = 0  # Default to UTC
    if args.log_tz_offset is not None:
        log_tz_offset = args.log_tz_offset
    elif args.log_tz:
        tz_upper = args.log_tz.upper()
        if tz_upper in TZ_MAP:
            log_tz_offset = TZ_MAP[tz_upper]
        else:
            print(f"Error: Unknown timezone '{args.log_tz}'. Use --log-tz-offset instead.", 
                  file=sys.stderr)
            return 1
    
    try:
        start_dt = parse_datetime_arg(args.start_date, args.start_time, input_tz_offset)
        end_dt = parse_datetime_arg(args.end_date, args.end_time, input_tz_offset)
        
        if start_dt > end_dt:
            print("Error: Start time must be before end time", file=sys.stderr)
            return 1
        
        print(f"Input times timezone: UTC{input_tz_offset:+.1f}")
        print(f"Log file timezone: UTC{log_tz_offset:+.1f}")
        print(f"Trimming log from {start_dt} to {end_dt} (UTC)")
        print(f"Input: {args.input}")
        print(f"Output: {args.output}")
        
        lines_read, lines_written = trim_log(args.input, args.output, start_dt, end_dt, log_tz_offset)
        
        print(f"\nComplete!")
        print(f"Lines read: {lines_read:,}")
        print(f"Lines written: {lines_written:,}")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    if len(sys.argv) == 1:
        sys.exit(interactive_mode())
    else:
        sys.exit(main())
