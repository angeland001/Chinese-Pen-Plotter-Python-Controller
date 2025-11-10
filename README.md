# Chinese Pen Plotter Python Controller

Python library to control your Chinese pen plotter (GRBL-based with Arduino UNO + CNC Shield V3).

## Hardware Setup

Your plotter should have:
- Arduino UNO (or clone)
- CNC Shield V3
- 2x Stepper motors
- 2x A4988 stepper drivers
- Servo for pen up/down
- GRBL firmware with CoreXY and servo support

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Find your serial port:

**Windows:**
- Open Device Manager → Ports (COM & LPT)
- Look for "USB Serial Port (COMx)" or "Arduino Uno (COMx)"
- Note the COM number (e.g., COM3, COM4)

**Linux:**
```bash
ls /dev/ttyUSB* /dev/ttyACM*
```
Usually `/dev/ttyUSB0` or `/dev/ttyACM0`

**Mac:**
```bash
ls /dev/tty.usb*
```

## Quick Start

### Basic Usage

```python
from plotter_controller import PenPlotter

# Connect to plotter (change port as needed)
plotter = PenPlotter(port='COM3', baudrate=115200)

try:
    # Draw a square
    plotter.draw_square(10, 10, 30)
    
    # Draw a circle
    plotter.draw_circle(60, 60, 20)
    
    # Draw a line
    plotter.draw_line(10, 100, 100, 100)
    
finally:
    plotter.close()
```

### Running Examples

```bash
python plotter_examples.py
```

## Key Methods

### Basic Movement
- `move_to(x, y, feed_rate=1000)` - Move to position (pen up)
- `draw_to(x, y, feed_rate=500)` - Draw to position (pen down)
- `pen_up()` - Raise the pen
- `pen_down()` - Lower the pen

### Drawing Shapes
- `draw_line(x1, y1, x2, y2)` - Draw a line
- `draw_square(x, y, size)` - Draw a square
- `draw_circle(center_x, center_y, radius, segments=36)` - Draw a circle
- `draw_polyline(points, closed=False)` - Draw through multiple points

### Other
- `execute_gcode_file(filename)` - Execute G-code from a file
- `get_status()` - Get current plotter status
- `reset()` - Soft reset the plotter
- `home()` - Home the plotter (requires limit switches)

## G-Code Commands Reference

If you want to send custom G-code:

```python
plotter._send_command("G0 X50 Y50 F1000")  # Move to (50,50)
plotter._send_command("G1 X100 Y100 F500") # Draw to (100,100)
plotter._send_command("M3 S90")             # Pen down
plotter._send_command("M3 S0")              # Pen up
```

### Common G-Code Commands
- `G0` - Rapid move (pen up)
- `G1` - Linear move (pen down)
- `M3 Sxx` - Servo control (S0=up, S90=down)
- `F` - Feed rate in mm/min
- `$H` - Homing cycle
- `?` - Status query
- `Ctrl-X` - Soft reset

## Coordinate System

- Origin (0, 0) is typically at the home position (front-left corner)
- X-axis: left to right
- Y-axis: front to back
- Units are in millimeters

## Troubleshooting

### Connection Issues
- **"Port already in use"**: Close any other programs using the port (like Arduino IDE Serial Monitor, Universal GCode Sender)
- **"Access denied"**: On Linux, add user to dialout group: `sudo usermod -a -G dialout $USER` (then logout/login)

### Movement Issues
- **Wrong direction**: Check GRBL settings (`$$`) - may need to invert axis direction
- **Skipping steps**: 
  - Adjust stepper driver VREF (try 0.6V)
  - Reduce feed_rate in commands
- **One motor stronger**: Calibrate A4988 voltage using the article's guide

### Servo Issues
- **Pen doesn't lift**: Adjust servo values in `pen_up()` and `pen_down()` methods
  - Try different S values: `M3 S0`, `M3 S30`, `M3 S60`, `M3 S90`
- **Servo not responding**: Verify servo is connected to correct pin on CNC Shield

### GRBL Settings
View current settings:
```python
plotter._send_command("$$")
```

Important settings from the article:
- `$100` - X steps/mm
- `$101` - Y steps/mm
- `$110` - X max rate (mm/min)
- `$111` - Y max rate (mm/min)
- `$120` - X acceleration (mm/sec²)
- `$121` - Y acceleration (mm/sec²)

## SVG to G-Code Conversion

For complex drawings, convert SVG files to G-code:

1. **Using Inkscape + gcodetools plugin**
2. **Using online converters**:
   - https://sameer.github.io/svg2gcode/
   - https://jscut.org/

Then execute the G-code:
```python
plotter.execute_gcode_file("drawing.gcode")
```

## Tips from the Article

1. **Use a good pen** - Technical/architecture pens (like Artline 0.3mm) work best
2. **Stabilize the pen** - Make sure the pen holder is secure and stable
3. **Calibrate voltage** - Set A4988 drivers to ~0.6V
4. **Test patterns** - Run calibration test before important drawings
5. **Speed settings**:
   - Fast moves (G0): 1000-2000 mm/min
   - Drawing (G1): 300-800 mm/min (depends on pen and paper)

## Advanced: Working with canvas-sketch

If you want to use canvas-sketch like in the article:

1. Create drawings in canvas-sketch
2. Use gcode-file library to export
3. Save as .gcode file
4. Execute with `plotter.execute_gcode_file()`

## Contributing

Feel free to add more drawing functions or improve existing ones!

## References

- [Original article](https://luruke.medium.com/chinese-penplotter-at-55-aka-cnc-v3-shield-toys-diy-ly-drawbot-pen-lettering-corexy-xy-plotter-82f79b28dea1)
- [GRBL Documentation](https://github.com/gnea/grbl/wiki)
- [GRBL with Servo Support](https://github.com/lavolpecheprogramma/grbl-1-1h-servo)
- [CoreXY Kinematics](https://corexy.com/theory.html)
