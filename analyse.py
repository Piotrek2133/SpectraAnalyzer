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
        self.step = None
        self.spectral_width = None
        self.edges = None
        self.counts = None
        self.bin_centers = None
    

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
            # if parts[-1] == 'int.txt':
            #     skip_rows = 0
            # else:
            #     skip_rows = 35  # Python is 0-indexed, so row 36 → index 35
            skip_rows = 35  # Python is 0-indexed, so row 36 → index 35
        else:
            skip_rows = 0

        # print(f"Skipping {skip_rows} rows")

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
        # Store the original data for interpolation
        self.data_db_original = df.copy()

        # print(f"\nData from file: {self.file_name}")
        # print(self.data_db.head(10))

    def plot_linear(self, ax=None, color=None, label=None, clear=True):
        """
        Function for creating linear plot.
        
        :param ax: 
        :param color: 
        :param label: 
        :param clear: 
        """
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
        
        # Set shared maximas and mode density variables to none
        self.clear_maximas()

    def plot_logarithmic(self, ax=None, color=None, label=None, clear=True):
        """
        Function for creating logarithmic plot.
        
        :param ax: 
        :param color: 
        :param label: 
        :param clear: 
        """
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

        # Set shared maximas and mode density variables to none
        self.clear_maximas()

    def clear_maximas(self):
        """
        Helper function to clear found maximas and mode densities.
        """
        self.spectral_width = None   
        self.peaks_indices = None
        self.peak_wavelengths = None
        self.peak_value = None
        self.peak_values_linear = None
        self.peak_values_log = None
        self.peak_range_min = None
        self.peak_range_max = None
        self.bin_centers = None
        self.edges = None
        self.counts = None

    def __repr__(self):
        """
        Funcrion for displaying informations about the current instance of class.
        """
        return (f"RFile(laser_name={self.laser_name}, "
                f"current={self.current}, temperature={self.temperature}, "
                f"series={self.series_of_measurements}, ext={self.ext})")
    
    def find_maximas(self, wmin=None, wmax=None, threshold=None):
        """
        Function for finding the maximas.
        
        :param float wmin: left bound
        :param float wmax: right bound
        :param float threshold: minimum height
        """
        # Assign variables for easier access later
        values = self.data_db['intensity'].values
        indices = np.arange(len(values))

        # Filter data within selected range
        if wmin is not None and wmax is not None:
            mask = (self.data_db['wavelength'] >= wmin) & (self.data_db['wavelength'] <= wmax) 
            values = values[mask]
            indices = indices[mask]

        # Think of the number
        peaks = argrelmax(values, order=int(10))[0]  # Find local maxima with a minimum distance
        
        if threshold is not None:
            peaks = peaks[values[peaks] >= threshold]  # Apply threshold filtering

        original_indices = indices[peaks]

        # Handle case with no peaks found
        if len(original_indices) < 1:
            # Set shared maximas and mode density variables to none
            self.clear_maximas()    
            return None
        
        # Get corresponding wavelengths
        wavelengths = self.data_db['wavelength'].values[original_indices]

        # Store results in the object
        self.spectral_width = wavelengths.max() - wavelengths.min()    
        self.peaks_indices = original_indices
        self.peak_wavelengths = self.data_db['wavelength'].values[original_indices]
        self.peak_value = self.data_db['intensity'].values[original_indices]
        self.peak_values_linear = self.data_db['intensity_linear'].iloc[self.peaks_indices].values
        self.peak_values_log = self.data_db['intensity_logarithmic'].iloc[self.peaks_indices].values

        self.peak_range_min = wmin
        self.peak_range_max = wmax

    def compute_mode_density(self, wmin, wmax, step):
        """
        Function for computing mode density.
        
        :param float wmin: left bound
        :param float wmax: right bound
        :param float step: width of the bars
        :return: center of created bins and counts for each bin
        """
        if not hasattr(self, 'peak_wavelengths'):
            raise ValueError("Peaks not found. Call find_maximas() first.")

        bins = np.arange(wmin, wmax + step, step)
        counts, edges = np.histogram(self.peak_wavelengths, bins=bins)
        self.edges = edges
        self.counts = counts
        bin_centers = (edges[:-1] + edges[1:]) / 2
        self.bin_centers = bin_centers

        return bin_centers, counts

    def save_mode_density_to_csv(self, folder_path):
        """
        Function for saving mode density to csv.
        
        :param string folder_path: path to the output folder
        :return: message to be displayed
        :rtype: array
        """
        filename = f"{self.plain_file_name}_mode_density.csv"
        export_path = os.path.join(folder_path, filename)
        base, ext = os.path.splitext(filename)
        i = 1
        while os.path.exists(export_path):
            export_path = os.path.join(folder_path, f"{base}_{i}{ext}")
            i += 1

        if export_path:                
            try:
                density_data = {
                    'bin_left_bound_wavelength': self.edges[:-1],
                    'bin_right_bound_wavelength': self.edges[1:],
                    'bin_center_wavelength': self.bin_centers,
                    'mode_density_counts': self.counts
                }
                df_density = pd.DataFrame(density_data)
                df_density.to_csv(export_path, index=False)
                sw_value = self.to_float_or_nan(self.spectral_width)
                step_value = self.to_float_or_nan(self.step)

                sw_str = "N/A" if np.isnan(sw_value) else f"{sw_value}"
                step_str = "Original step" if np.isnan(step_value) else f"{step_value}"

                # write a small header block (commented) (title (name of the input file), spectral width, interpolation step)
                try:
                    with open(export_path, 'w', newline='', encoding='utf-8') as f:
                        f.write(f"# {self.plain_file_name}\n")
                        f.write(f"# Spectral width: {sw_str}\n")
                        f.write(f"# Interpolated step: {step_str}\n")
                        f.write("\n")
                        df_density.to_csv(f, index=False)
                    return ["i", "Success", f"Mode density exported to {export_path}"]
                except Exception as e:
                    return ["e", "Error", f"Failed to export mode density:\n{e}"]
            except Exception as e:
                return ["e", "Error", f"Failed to export mode density:\n{e}"]
        else:
            return ["w", "No Path", "No export path defined."]
        
    def interpolation(self, step =0.004): 
        """
        Function for performing interpolation
        :param float step: new step for the interpolation
        """  
        if not hasattr(self, 'data_db'):
            raise RuntimeError("No data loaded. Call read_file() first.")
        df_copy = self.data_db_original.copy()
        w = df_copy['wavelength'].values
        I_lin = df_copy['intensity_linear'].values
        I_log = df_copy['intensity_logarithmic'].values

        self.step = step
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

        self.clear_maximas()

    def save_interpolated_to_csv(self, folder_path = None):
        """
        Function for saving interpolated values to csv.
        
        :param string folder_path: path to the output folder
        :return: message to be displayed
        :rtype: array
        """
        filename = f"{self.plain_file_name}_int.csv"
        export_path = os.path.join(folder_path, filename)
        base, ext = os.path.splitext(filename)
        i = 1
        while os.path.exists(export_path):
            export_path = os.path.join(folder_path, f"{base}_{i}{ext}")
            i += 1

        df_copy = self.data_db.drop(columns=["intensity"])

        if export_path:                
            # write a small header block (commented) (title (name of the input file), information, interpolation step)
            try:
                step_value = self.to_float_or_nan(self.step)
                step_str = "Original step" if np.isnan(step_value) else f"{step_value}"
                with open(export_path, 'w', newline='', encoding='utf-8') as f:
                    f.write(f"# {self.plain_file_name}\n")
                    f.write("# Interpolated spectrum\n")
                    f.write(f"# Interpolated step: {step_str}\n")
                    f.write("\n")
                    df_copy.to_csv(
                        f,
                        index=False,
                        float_format="%.6e"
                    )
                return ["i", "Success", f"Interpolated data exported to {export_path}"]
            except Exception as e:
                return ["e", "Error", f"Failed to export interpolated data:\n{e}"]
        else:
            return ["w", "No Path", "No export path defined."]

    def to_float_or_nan(self, value):
        """
        Helper function to return float.
        """
        try:
            return float(value)
        except Exception:
            return float('nan')

    def save_peaks_to_csv(self, folder_path):
        """
        Saves maximas to csv file
        
        :param string folder_path: output directory
        :return: Message to be displayed
        :rtype: array
        """
        if self.peak_wavelengths is not None:
            # build a safe path and if the file exists, add a numeric suffix
            filename = f"{self.plain_file_name}_peaks.csv"
            export_path = os.path.join(folder_path, filename)
            base, ext = os.path.splitext(filename)
            i = 1
            while os.path.exists(export_path):
                export_path = os.path.join(folder_path, f"{base}_{i}{ext}")
                i += 1

            if export_path:
                try:
                    peak_data = {
                        'wavelength': self.peak_wavelengths,
                        'intensity_linear': self.peak_values_linear,
                        'intensity_logarithmic': self.peak_values_log
                    }
                    df_peaks = pd.DataFrame(peak_data)

                    sw_value = self.to_float_or_nan(self.spectral_width)
                    step_value = self.to_float_or_nan(self.step)

                    sw_str = "N/A" if np.isnan(sw_value) else f"{sw_value}"
                    step_str = "Original step" if np.isnan(step_value) else f"{step_value}"

                    # write a small header block (commented) (title (name of the input file), spectral width, interpolation step)
                    try:
                        with open(export_path, 'w', newline='', encoding='utf-8') as f:
                            f.write(f"# {self.plain_file_name}\n")
                            f.write(f"# Spectral width: {sw_str}\n")
                            f.write(f"# Interpolated step: {step_str}\n")
                            f.write("\n")
                            df_peaks.to_csv(f, index=False)
                        return ["i", "Success", f"Peaks exported to {export_path}"]
                    except Exception as e:
                        return ["e", "Error", f"Failed to export peaks:\n{e}"]
                except Exception as e:
                    return ["e", "Error", f"Failed to export peaks:\n{e}"]
        else:
            return ["w", "No Peaks", "No peaks found to export. Please find maximas first."]


if __name__ == "__main__":
    file_path = r"C:\Users\matri\OneDrive\Pulpit\Marta\Studia\Programming\DATA\BEC\SPEC_CURR_J1_HC_A32_UC10__20.0C_1.1"
    rf = RFile(file_path)
    rf.read_file()          # read and parse file + filename metadata
    print(rf.plain_file_name)
    rf.interpolation()
