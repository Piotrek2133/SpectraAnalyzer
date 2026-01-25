# SpectraAnalyzer
SpectraAnalyzer is a desktop application for processing and visualizing spectral data.  
It provides a graphical interface for loading, analyzing, and plotting spectra using scientific Python libraries.

---

## 📦 Executable
A standalone executable version of the application is available in the `dist/` directory.  
Users do **not** need Python or any dependencies installed to run it.

---

## 🧩 Source Code
- **GUI.py** — main graphical interface  
- **analyse.py** — spectral processing and analysis logic  
- **requirements.txt** — Python dependencies required for building the app  

---

## 🛠️ Building Executables

PyInstaller creates **platform‑specific** executables.  
This means:

- Build on **Windows** → produces Windows `.exe`  
- Build on **Linux** → produces Linux ELF binary  
- Build on **macOS** → produces macOS `.app` bundle  

There is **no cross‑compiling**.

Below are the instructions for each platform.

---

# 🪟 Windows Build

### 1. Create a clean virtual environment
```
python -m venv build-venv
```

### 2. Activate it
```
build-venv\Scripts\activate
```

### 3. Install build tools
```
pip install pyinstaller
```

### 4. Install application dependencies
```
pip install -r requirements.txt
```

### 5. Build the executable
```
pyinstaller --onefile --windowed --name "SpectraAnalyzer" --icon=icon.ico GUI.py
```

The final `.exe` will appear in the `dist/` folder.

---

# 🐧 Linux Build

### 1. Create a virtual environment
```
python3 -m venv build-venv
```

### 2. Activate it
```
source build-venv/bin/activate
```

### 3. Install build tools
```
pip install pyinstaller
```

### 4. Install dependencies
```
pip install -r requirements.txt
```

### 5. Build the executable
```
pyinstaller --onefile --name "SpectraAnalyzer" --icon=icon.png GUI.py
```

The output will be an ELF binary in `dist/`.

---

# 🍏 macOS Build

### 1. Create a virtual environment
```
python3 -m venv build-venv
```

### 2. Activate it
```
source build-venv/bin/activate
```

### 3. Install build tools
```
pip install pyinstaller
```

### 4. Install dependencies
```
pip install -r requirements.txt
```

### 5. Build the macOS application bundle
```
pyinstaller --onefile --windowed --name "SpectraAnalyzer" GUI.py
```

 The output will be a `.app` bundle inside `dist/`.

---
