; pcb-mesh-probe.g

M291 P"The measurement will now start." R"PCB Mesh Probe" S3

; ==== SETTINGS ====
var width = 50            ; measurement length in the X-axis
var height = 80           ; measurement length in the Y-axis
var targetStep = 5        ; required point spacing in mm
var safeZ = 2             ; lift after probing
var travelZ = 5           ; safe travel height before XY move
var depthZ = -5          ; maximum Z-axis travel down
var feed = 15             ; probe feedrate
var margin = 0            ; margin size

; ==== FILE ====
var file = "0:/sys/pcb_probe.csv"

; ==== DERIVED VALUES ====
var xMin = var.margin
var xMax = { var.width - var.margin }
var yMin = var.margin
var yMax = { var.height - var.margin }

var usableX = { var.xMax - var.xMin }
var usableY = { var.yMax - var.yMin }

if { var.usableX <= 0 || var.usableY <= 0 }
  abort "Invalid width/height or margin"

if { var.targetStep <= 0 }
  abort "targetStep must be > 0"

var pointsX = { max(2, round(var.usableX / var.targetStep) + 1) }
var pointsY = { max(2, round(var.usableY / var.targetStep) + 1) }

var dx = { var.usableX / (var.pointsX - 1) }
var dy = { var.usableY / (var.pointsY - 1) }

echo {"PCB probe: usableX=" ^ var.usableX ^ " usableY=" ^ var.usableY}
echo {"PCB probe: pointsX=" ^ var.pointsX ^ " pointsY=" ^ var.pointsY}
echo {"PCB probe: dx=" ^ var.dx ^ " dy=" ^ var.dy}

if { fileexists(var.file) }
  M472 P{var.file}

echo >{var.file} "x,y,z"

G90
G21
G0 Z{var.travelZ}

var row = 0

while { var.row < var.pointsY }

  var yPos = { var.yMin + (var.row * var.dy) }
  if { var.yPos > var.yMax }
    set var.yPos = var.yMax

  if { mod(var.row, 2) = 0 }
    var col = 0
    while { var.col < var.pointsX }

      var xPos = { var.xMin + (var.col * var.dx) }
      if { var.xPos > var.xMax }
        set var.xPos = var.xMax

      G90
      G0 Z{var.travelZ}
      G0 X{var.xPos} Y{var.yPos}

      G91
      G38.2 Z{var.depthZ} F{var.feed}
      if { result != 0 }
        abort {"Probe fail at X" ^ var.xPos ^ " Y" ^ var.yPos}

      echo >>{var.file} {move.axes[0].userPosition ^ "," ^ move.axes[1].userPosition ^ "," ^ move.axes[2].userPosition}

      G0 Z{var.safeZ}
      G4 P150
      G90

      set var.col = { var.col + 1 }

  else
    var col = { var.pointsX - 1 }
    while { var.col >= 0 }

      var xPos = { var.xMin + (var.col * var.dx) }
      if { var.xPos < var.xMin }
        set var.xPos = var.xMin

      G90
      G0 Z{var.travelZ}
      G0 X{var.xPos} Y{var.yPos}

      G91
      G38.2 Z{var.depthZ} F{var.feed}
      if { result != 0 }
        abort {"Probe fail at X" ^ var.xPos ^ " Y" ^ var.yPos}

      echo >>{var.file} {move.axes[0].userPosition ^ "," ^ move.axes[1].userPosition ^ "," ^ move.axes[2].userPosition}

      G0 Z{var.safeZ}
      G4 P150
      G90

      set var.col = { var.col - 1 }

  set var.row = { var.row + 1 }

G90
G0 Z{var.travelZ}

M291 R"Done" P{"Saved to " ^ var.file ^ "\nPoints: " ^ var.pointsX ^ " x " ^ var.pointsY} S1