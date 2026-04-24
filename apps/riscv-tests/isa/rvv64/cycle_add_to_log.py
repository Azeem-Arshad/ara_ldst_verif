# ==============================================================================
# cycle_add_to_log.py - Simulation Cycle Timestamp Annotator
# ==============================================================================
# Prepends absolute simulation time (ps) to each line of a spike-dasm log.
# Used after: make simv TRACE=1 TEST=<n>
#
# How it works:
#   - Reads the .simv.log file produced by spike-dasm
#   - Each log line starts with a cycle count (from Verilator trace)
#   - Converts cycle count to simulation time using:
#       sim_time = RESET_TIME_PS + (cycle * CLOCK_PERIOD_PS)
#   - Writes annotated log to <filename>_cycle.log
#
# Constants (match your Verilator waveform settings):
#   RESET_TIME_PS  = 21  ps  (reset deasserts at 21ps in ara_tb_verilator)
#   CLOCK_PERIOD_PS = 2  ps  (500 MHz clock = 2ps period)
#
# Output format:
#   <sim_time_ps>  <cycle>  <pc>  <instruction>  ...
#
# Usage:
#   python3 cycle_add_to_log.py build/logs/<test>.simv.log
#   (Called automatically by: make simv TEST=<n>)
# ==============================================================================

import sys
import re
import os

def process_log(input_file):
    # Constants based on your waveform
    RESET_TIME_PS = 21
    CLOCK_PERIOD_PS = 2
    
    # Generate output filename
    file_base, file_ext = os.path.splitext(input_file)
    output_file = f"{file_base}_cycle{file_ext}"

    try:
        with open(input_file, 'r') as f_in, open(output_file, 'w') as f_out:
            for line in f_in:
                # Find the first number in the line (the cycle count)
                match = re.search(r'^\s*(\d+)', line)
                
                if match:
                    cycle_val = int(match.group(1))
                    # Calculate absolute simulation time
                    sim_time = RESET_TIME_PS + (cycle_val * CLOCK_PERIOD_PS)
                    
                    # Create the new line: [SimTime] + original line
                    # Using ljust to keep columns aligned
                    new_line = f"{str(sim_time).ljust(10)} {line}"
                    f_out.write(new_line)
                else:
                    # If line doesn't start with a number, just copy it (headers/empty lines)
                    f_out.write(f"{' ' * 10} {line}")
                    
        # print(f"Success! Processed file saved as: {output_file}")
        
    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 add_cycles.py <your_log_file.log>")
    else:
        process_log(sys.argv[1])