# Milo v1.5 PCB Autolevel Workflow

Complete workflow for PCB probing on Milo v1.5:
- probing macro
- CSV export
- heightmap visualization
- autolevel G-code generation

This project is intended for CNC PCB milling and helps compensate surface unevenness of the PCB/material.

---

## What this repository contains

This repository includes the complete process:

1. Probe macro for Milo v1.5
2. Probe data export to CSV
3. Desktop application for heightmap visualization
4. Autolevel correction of G-code

The goal is to make PCB milling more reliable, especially for isolation routing and shallow engraving where even small Z differences matter.

---

## Workflow overview

### 1. Run probing on Milo v1.5

Before starting the probing macro, you must correctly set the machine origin and probe reference:

#### Preparation (IMPORTANT)

1. Move the tool/probe above the PCB starting point (usually bottom-left corner)
2. Set **X = 0 and Y = 0** at this position
3. Enable the probe in Milo
4. Perform a **single surface probe (Z probe)** to detect the PCB surface
5. Set this position as **Z = 0**

At this point:
- X0 Y0 = start of your PCB
- Z0 = surface of the PCB

Only after this setup run the probing macro.

<img width="1135" height="720" alt="image" src="https://github.com/user-attachments/assets/5c577bb7-e8e6-45c1-8d95-faebf0505c2d" />

---

Use the probing macro to measure the PCB surface in a defined grid.

The macro:
- moves the probe across the defined area
- measures Z height at each point
- stores all points as XYZ values

You can configure:
- probing area (width / height)
- number of points (resolution)
- safe Z height
- probing depth
- feedrate

---

### 2. Export measured data to CSV

After probing is complete, export the measured points into a CSV file in the format:

x,y,z
0,0,0.012
10,0,0.018
20,0,0.021

Requirements:
- UTF-8 encoding
- decimal point (not comma)
- one point per line

This CSV represents the measured surface of your PCB.

<img width="199" height="496" alt="image" src="https://github.com/user-attachments/assets/6816692a-e121-41a1-9ee0-c20b3aa24c76" />

---

### 3. Load CSV into the application

Open the desktop application and load the probe CSV.

The application will display:
- heatmap of PCB surface
- probe points
- grid lines
- Z height differences
- detected outliers

<img width="1492" height="1107" alt="image" src="https://github.com/user-attachments/assets/160f838b-2963-45c4-8ece-5c0e633fa076" />

---

### 4. Load source G-code

Load your original PCB milling G-code generated from CAM.

The application overlays:
- original toolpath
- corrected toolpath preview

<img width="1489" height="1107" alt="image" src="https://github.com/user-attachments/assets/48bef3d4-c41f-4105-b0a8-7ed68ca93bd9" />

---

### 5. Configure autolevel settings

Before export you can adjust:
- outlier filtering
- threshold
- apply below Z

---

### 6. Export autoleveled G-code

The application generates a new G-code file with corrected Z values based on probe data.

---
