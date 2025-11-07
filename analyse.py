import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


class RFile():
    def __init__(self, file_path):
        self.file_path = file_path
        self.file_name = ""
        self.laser_name = ""
        self.current = None
        self.temperature = None
        self.series_of_measurements = ""
        self.exposure_time = None
        self.is_log = False
    

    def read_file(self):
        # self.data_db = 
        pass


    def plot_data(self):
        # eventually add curve fitting
        unit = "db"if self.is_log else "log Db"
        self.data_db.plot(x='wavelength', y='intensity', kind='scatter')
        plt.title('Plot')
        plt.xlabel('Wavelength [nm]')
        plt.ylabel(f'Indtensity [{unit}]')
        plt.grid(True)
        plt.show()



    def log_scale(self):
        pass
