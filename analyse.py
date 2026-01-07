import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import re
from scipy.signal import argrelmax, find_peaks
from scipy.interpolate import interp1d

class RFile():
    def __init__(self, file_path):
        self.file_path = file_path
        self.file_name = ""
        self.plain_file_name = ""
        self.laser_name = ""
        self.current = None
        self.temperature = None
        self.series_of_measurements = ""
        self.exposure_time = None
        self.is_log = False
        self.ext = ""
    

    def read_file(self):
        """
        Read spectrum files with extensions .txt, .csv.
        Tries common separators (whitespace, tab, comma, semicolon).
        Result stored in self.data_db as columns ['wavelength','intensity'] (floats).
        Also attempts to parse filename-based metadata into laser_name, current, temperature,
        series_of_measurements using the leading letter rules (J, S, T, N).
        for 'J and 'S' give no extenstion for 'N' give '.csv' and for 'T' give '.txt'
        """
        self.file_name = os.path.basename(self.file_path)
        self.ext = os.path.splitext(self.file_path)[1].lower()
        name = os.path.splitext(self.file_name)[0]
        ext_l = [".csv", ".txt"]
        if self.file_name[-4:] in ext_l:
            self.plain_file_name = self.file_name[:-4]
        else:
            self.plain_file_name = self.file_name

        LASER_NAME_LENGTHS = {
        'J': 10,  # e.g. J1HC10_B66_
        'S': 26,  # e.g. SPEC_CURR_J1_HC_A32_UC10__
        'T': 9,   # e.g. T1_HP1_00_
        'N': 14   # e.g. N1037_UC02_A58_
        }

        # Extract the first type letter (J/S/T/N)
        match_type = re.search(r'([JSTN])', name)
        if not match_type:
            return  # unknown type, skip
        file_type = match_type.group(1)


        # Get fixed-length laser name
        length = LASER_NAME_LENGTHS.get(file_type)
        if length:
            self.laser_name = name[:length]
        else:
            self.laser_name = ""

        if file_type == 'J':
            # Format: laser + J... + current + temperature + series
            curr_match = re.search(r'(\d+\.?\d*)mA', name)
            temp_match = re.search(r'(\d+\.?\d*)C', name)
            series_match = re.search(r'_(\d+)$', name)
            self.is_log = False
        elif file_type == 'S':
            # Format: laser + S... + temperature + current
            # print(self.file_name)
            name_clean = self.file_name.rstrip('_')
            parts = name_clean.split('_')
            # print(parts)
            current_str = parts[-1]
            if current_str == 'int.txt':
                current_str = parts[-2]
            self.current = float(current_str)
            temp_match = re.search(r'(\d+\.?\d*)C', self.file_name)
            # print(temp_match)
            series_match = None
            curr_match = None
            self.is_log = False
        elif file_type == 'T':
            # Format: laser + T... + temp + current + series
            temp_match = re.search(r'(\d+\.?\d*)C', name)
            curr_match = re.search(r'(\d+\.?\d*)mA', name)
            series_match = re.search(r'_(\w+)$', name)
            self.is_log = True

        elif file_type == 'N':
            # N: temperature, current (no series)
            temp_match = re.search(r'(\d+\.?\d*)C', name)
            curr_match = re.search(r'(\d+\.?\d*)mA', name)
            series_match = None
            self.is_log = False

        if curr_match:
            self.current = float(curr_match.group(1))
        if temp_match:
            self.temperature = float(temp_match.group(1))
        if series_match:
            self.series_of_measurements = series_match.group(1)


        # try reading with pandas using several common separators
        df = None
        read_attempts = []

        # Determine how many rows to skip
        if self.file_name[0] == 'N':
            skip_rows = 1
        elif self.file_name[0] in ['J', 'S']:
            name_clean = self.file_name.rstrip('_')
            parts = name_clean.split('_')
            if parts[-1] == 'int.txt':
                skip_rows = 0
            else:
                skip_rows = 35  # Python is 0-indexed, so row 36 → index 35
        else:
            skip_rows = 0

        print(f"Skipping {skip_rows} rows")

        # Try reading CSV/TXT with common separators
        separators = [{'sep': r'\s+'}, {'sep': '\t'}, {'sep': ','}, {'sep': ';'}]
        df = None
        read_attempts = []

        for kw in separators:
            try:
                df = pd.read_csv(self.file_path, comment='#', skiprows=skip_rows, **kw, engine='python')
                if df.shape[1] >= 2:  # found numeric data
                    break
            except Exception as e:
                read_attempts.append(f"{kw}: {e}")
                df = None

        if df is None:
            raise ValueError("Could not parse file. Attempts: " + " | ".join(read_attempts))


        # Normalize column names (optional, for consistency)
        df.columns = ['wavelength', 'intensity']

        # Convert to numeric just in case
        df['wavelength'] = pd.to_numeric(df['wavelength'], errors='coerce')
        df['intensity'] = pd.to_numeric(df['intensity'], errors='coerce')

        # Drop any invalid rows
        df = df.dropna().reset_index(drop=True)

        raw = df['intensity']

        if self.is_log:
            df['intensity_logarithmic'] = raw
            df['intensity_linear'] = 10 ** (raw)

        else:
            I = raw.to_numpy()

            eps = 1e-12
            if I.min() <= 0:
                I_pos = I - I.min() + eps
            else:
                I_pos = I

            df['intensity_linear'] = I
            df['intensity_logarithmic'] = np.log10(I_pos)

        # Store processed data
        self.data_db = df

        print(f"\nData from file: {self.file_name}")
        print(self.data_db.head(10))

    """
    def plot_data(self):
        # eventually add curve fitting
        unit = "log Db" if self.is_log else "Db"

        self.data_db.plot(x='wavelength', y='intensity', kind='scatter')
        plt.title(f'Selected file: {self.file_name}')
        plt.xlabel('Wavelength [nm]')
        plt.ylabel(f'Indtensity [{unit}]')
        plt.grid(True)

        # If log scale is requested, use symmetric log to handle negative values
        # linthresh sets the linear region around zero to avoid issues with log(0)
        if self.is_log:
            plt.yscale('symlog', linthresh=1e-2)

        plt.show()


    def log_scale(self):
        # Enable logarithmic scale for plotting
        self.is_log = True

    """

    def plot_linear(self, ax=None, color=None, label=None, clear=True):
        self.is_log = False
        unit = "Db"
        if ax is None:
            fig, ax_plot = plt.subplots()
            show_window = True
        else:
            ax_plot = ax
            if clear:
                ax_plot.clear()
            show_window = False

        plot_kwargs = {'x': 'wavelength', 'y': 'intensity_linear', 'kind': 'scatter', 'ax': ax_plot, 's': 15}
        if color is not None:
            plot_kwargs['color'] = color
        if label is not None:
            plot_kwargs['label'] = label

        self.data_db.plot(**plot_kwargs)

        # Only set title/labels if not overlaying many plots without clear
        if clear:
            ax_plot.set_title(f'Selected file: {self.file_name}')
        if label is not None:
            ax_plot.legend()

        ax_plot.set_xlabel('Wavelength [nm]')
        ax_plot.set_ylabel(f'Indtensity [{unit}]')
        ax_plot.grid(True)
        if show_window:
            plt.show()


    def plot_logarithmic(self, ax=None, color=None, label=None, clear=True):
        unit = "log Db"
        self.is_log = True
        if ax is None:
            fig, ax_plot = plt.subplots()
            show_window = True
        else:
            ax_plot = ax
            if clear:
                ax_plot.clear()
            show_window = False

        plot_kwargs = {'x': 'wavelength', 'y': 'intensity_logarithmic', 'kind': 'scatter', 'ax': ax_plot, 's': 15}
        if color is not None:
            plot_kwargs['color'] = color
        if label is not None:
            plot_kwargs['label'] = label

        self.data_db.plot(**plot_kwargs)

        if clear:
            ax_plot.set_title(f'Selected file: {self.file_name}')
        if label is not None:
            ax_plot.legend()

        ax_plot.set_ylabel(f'Indtensity [{unit}]')
        ax_plot.set_xlabel('Wavelength [nm]')
        ax_plot.grid(True)
        if show_window:
            plt.show()

    def __repr__(self):
        return (f"RFile(laser_name={self.laser_name}, "
                f"current={self.current}, temperature={self.temperature}, "
                f"series={self.series_of_measurements}, ext={self.ext})")
    
    def find_maximas(self, wmin=None, wmax=None, threshold=None):
        values = self.data_db['intensity'].values
        indices = np.arange(len(values))

        if wmin is not None and wmax is not None:
            mask = (self.data_db['wavelength'] >= wmin) & (self.data_db['wavelength'] <= wmax) #filter data within selected range
            values = values[mask]
            indices = indices[mask]

        # no_of_points = len(values)
        # Think of the number
        peaks = argrelmax(values, order=int(10))[0]  # Distance between peaks set to 2% of total no of points
        #peaks = argrelmax(self.data_db['intensity'].values, order=750) #fixed peak distance for all files
        
        if threshold is not None:
            peaks = peaks[values[peaks] >= threshold]  # Apply threshold filtering

        print(peaks)

        original_indices = indices[peaks]

        if len(original_indices) < 1:
            self.spectral_width = None   
            self.peaks_indices = None
            self.peak_wavelengths = None
            self.peak_value = None
            self.peak_values_linear = None
            self.peak_values_log = None
            return None

        wavelengths = self.data_db['wavelength'].values[original_indices]

        
        self.spectral_width = wavelengths.max() - wavelengths.min()    
        self.peaks_indices = original_indices
        self.peak_wavelengths = self.data_db['wavelength'].values[original_indices]
        self.peak_value = self.data_db['intensity'].values[original_indices]
        self.peak_values_linear = self.data_db['intensity_linear'].iloc[self.peaks_indices].values
        self.peak_values_log = self.data_db['intensity_logarithmic'].iloc[self.peaks_indices].values

        self.peak_range_min = wmin
        self.peak_range_max = wmax
        # Debug prints
        #print("no of peaks", len(original_indices))
        #print("length of data", len(values))
        #print("corresponding values", self.peak_value)
        #print("corresponding wavelengths", self.peak_wavelengths)

    def compute_mode_density(self, wmin, wmax, step):

            if not hasattr(self, 'peak_wavelengths'):
                raise ValueError("Peaks not found. Call find_maximas() first.")

            bins = np.arange(wmin, wmax + step, step)
            counts, edges = np.histogram(self.peak_wavelengths, bins=bins)
            bin_centers = (edges[:-1] + edges[1:]) / 2

            return bin_centers, counts
        
    def interpolation(self, step =0.004, out_dir=None): 
        #                                   directory to save the new file    
        if not hasattr(self, 'data_db'):
            raise RuntimeError("No data loaded. Call read_file() first.")
        df_copy = self.data_db.copy()
        w = df_copy['wavelength'].values
        I_lin = df_copy['intensity_linear'].values
        I_log = df_copy['intensity_logarithmic']
        #for files in the database the smallest jump is 0.004 nm, but they change
        w_new = np.arange(w.min(), w.max(), step)

        f_lin = interp1d(w, I_lin, kind='linear', bounds_error=False, fill_value="extrapolate")
        f_log = interp1d(w, I_log, kind='linear', bounds_error=False, fill_value="extrapolate")

        I_lin_new = f_lin(w_new)
        I_log_new = f_log(w_new)

        if self.is_log:
            intensity_new = I_log_new
        else:
            intensity_new = I_lin_new

        self.data_db = pd.DataFrame({
            'wavelength': w_new,
            'intensity': intensity_new,
            'intensity_linear': I_lin_new,
            'intensity_logarithmic': I_log_new
        })

        self.peak_wavelengths = None
        self.peaks_indices = None
        self.peak_values_linear = None 
        self.peak_values_log = None
        self.spectral_width = None

        print(f"Interpolation complete. New data points: {len(self.data_db)}")
        # self.data_interp = pd.DataFrame({
        #     'wavelength': w_new,
        #     'intensity': intensity_new
        # })

        # base_dir = out_dir if out_dir else os.path.dirname(self.file_path)
        # base_name = os.path.splitext(self.file_name)[0]
        # out_name = f"{base_name}_int.txt"
        # out_path = os.path.join(base_dir, out_name)

        # with open(out_path, 'w') as f:
        #     if self.file_name[0] == 'N':
        #         f.write("Interpolated spectrum\n")
            
        #     self.data_interp.to_csv(
        #         f,
        #         sep='\t',
        #         index=False,
        #         header=False,
        #         float_format="%.6e"
        #     )
        # print(f"Interpolated file written to:\n{out_path}")
        # return self.data_interp


if __name__ == "__main__":
    # example_run.py
    # file_path = r"file_path"
    # C:\Users\Piotr\Desktop\Studia\PDP\Data\big apertures\big apertures\T1_HP1_00_20C_2.0mA_final.txt
    #file_path = r"C:\Users\Piotr\Desktop\Studia\PDP\Data\LightMachinery\LightMachinery\N1037_UC02_A58_25C_1.5mA.csv"
    # C:\Users\Piotr\Desktop\Studia\PDP\Data\BEC\BEC\SPEC_CURR_J1_HC_A32_UC10__20.0C_0.16
    # Data/BEC/BEC/SPEC_CURR_J1_HC_A32_UC10__20.0C_0
    # Data/BEC/BEC/SPEC_CURR_J1_HC_A32_UC10__20.0C_0.2
    file_path = r"C:\Users\matri\OneDrive\Pulpit\Marta\Studia\Programming\DATA\BEC\SPEC_CURR_J1_HC_A32_UC10__20.0C_1.1"
    rf = RFile(file_path)
    rf.read_file()          # read and parse file + filename metadata
    print(rf.plain_file_name)
    #rf.log_scale()         # Enable logarithmic scale for plotting
    #print(rf)               # show parsed metadata
    #rf.plot_data()          # display the plot
    rf.interpolation()
