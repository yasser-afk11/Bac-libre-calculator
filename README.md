# Bac Libre Calculator 🇲🇦

A Windows and Linux app that estimates the Moroccan Baccalauréat grade for independent candidates (bac libre), built with Python and Flet.

## Download

[![Download for Windows](https://img.shields.io/badge/Download-Windows-0078D6?style=for-the-badge)](https://github.com/yasser-afk11/Bac-libre-calculator/releases/latest/download/BacLibre.exe)
[![Download for Linux](https://img.shields.io/badge/Download-Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)](https://github.com/yasser-afk11/Bac-libre-calculator/releases/latest/download/BacLibre-linux.tar.gz)
![Android coming soon](https://img.shields.io/badge/Android-Coming_soon-9E9E9E?style=for-the-badge)

**Windows:** download `BacLibre.exe` and double-click it. If Windows shows a warning, it is because the app is not signed.

**Linux (64-bit):** download `BacLibre-linux.tar.gz`, then run:

```bash
mkdir BacLibre
tar -xzf BacLibre-linux.tar.gz -C BacLibre
./BacLibre/BacLibre
```

## Features

- Scientific tracks: SVT, PC, SM A and SM B
- Subjects and coefficients shown for each track (read-only)
- Grade updates live as you type, even with a single mark
- Shows how much each subject affects the final grade
- Press Enter to jump to the next subject
- Dark theme with smooth animations

## How the grade is calculated

**Bac = 25% × regional average + 75% × national average**

Each average is weighted by the subject coefficients. The main score counts empty subjects as 0. "At your current level" estimates the result from the marks entered so far. Sport is not included.

## Run it

```bash
pip install flet==0.28.3 flet-desktop==0.28.3
python main.py
```

## Build a Windows .exe

```bash
pip install pyinstaller
flet pack main.py --name BacLibre --add-data "bac_maroc_libre_coefficients.csv:."
```

The program is created in the `dist` folder.

## Project files

| File | Purpose |
|---|---|
| `main.py` | The application |
| `bac_maroc_libre_coefficients.csv` | Subjects and coefficients |
| `requirements.txt` | Dependency for building |

## Disclaimer

This is an unofficial tool. Check the coefficients and rules against official sources from the Moroccan Ministry of Education.

## Credits

Made by Yasser, with code written with the help of Claude, an AI assistant by Anthropic.
