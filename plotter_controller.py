"""
Python controller for Chinese pen plotter with GRBL firmware
"""
import serial
import time
from typing import List, Tuple


class PenPlotter:
    def __init__(self, port: str = 'COM3', baudrate: int = 115200):
        """
        Initialize connection to the plotter
        
        Args:
            port: Serial port (e.g., 'COM3' on Windows, '/dev/ttyUSB0' on Linux)
            baudrate: Communication speed (default 115200 for GRBL)
        """
        self.ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(2)  # Wait for Arduino to reset
        
        # Wake up GRBL
        self.ser.write(b"\r\n\r\n")
        time.sleep(2)
        self.ser.flushInput()
        
        print("Plotter connected!")
        self._read_response()
    
    def _send_command(self, command: str) -> str:
        """Send a G-code command and wait for response"""
        self.ser.write((command + '\n').encode())
        return self._read_response()
    
    def _read_response(self) -> str:
        """Read response from GRBL"""
        response = []
        while True:
            line = self.ser.readline().decode().strip()
            if line:
                response.append(line)
                print(f"<- {line}")
                if 'ok' in line or 'error' in line:
                    break
            else:
                break
        return '\n'.join(response)
    
    def home(self):
        """Home the plotter (requires limit switches)"""
        print("Homing...")
        self._send_command("$H")
    
    def move_to(self, x: float, y: float, feed_rate: int = 1000):
        """
        Move to absolute position (pen up)
        
        Args:
            x: X coordinate in mm
            y: Y coordinate in mm
            feed_rate: Movement speed in mm/min
        """
        command = f"G0 X{x} Y{y} F{feed_rate}"
        print(f"Moving to X{x} Y{y}")
        self._send_command(command)
    
    def draw_to(self, x: float, y: float, feed_rate: int = 500):
        """
        Draw line to position (pen down)
        
        Args:
            x: X coordinate in mm
            y: Y coordinate in mm
            feed_rate: Drawing speed in mm/min
        """
        command = f"G1 X{x} Y{y} F{feed_rate}"
        print(f"Drawing to X{x} Y{y}")
        self._send_command(command)
    
    def pen_up(self):
        """Raise the pen (servo up)"""
        print("Pen up")
        self._send_command("M3 S0")  # Servo to up position
        time.sleep(0.5)  # Wait for servo to move
    
    def pen_down(self):
        """Lower the pen (servo down)"""
        print("Pen down")
        self._send_command("M3 S90")  # Servo to down position
        time.sleep(0.5)  # Wait for servo to move
    
    def draw_line(self, x1: float, y1: float, x2: float, y2: float):
        """Draw a line from (x1,y1) to (x2,y2)"""
        self.pen_up()
        self.move_to(x1, y1)
        self.pen_down()
        self.draw_to(x2, y2)
        self.pen_up()
    
    def draw_square(self, x: float, y: float, size: float):
        """Draw a square at position (x,y) with given size"""
        self.pen_up()
        self.move_to(x, y)
        self.pen_down()
        
        # Draw the square
        self.draw_to(x + size, y)
        self.draw_to(x + size, y + size)
        self.draw_to(x, y + size)
        self.draw_to(x, y)
        
        self.pen_up()
    
    def draw_circle(self, center_x: float, center_y: float, radius: float, segments: int = 36):
        """
        Draw a circle
        
        Args:
            center_x: X coordinate of center
            center_y: Y coordinate of center
            radius: Circle radius in mm
            segments: Number of line segments (more = smoother)
        """
        import math
        
        # Calculate first point
        angle = 0
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        
        self.pen_up()
        self.move_to(x, y)
        self.pen_down()
        
        # Draw circle as polygon
        for i in range(1, segments + 1):
            angle = (2 * math.pi * i) / segments
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            self.draw_to(x, y)
        
        self.pen_up()
    
    def draw_polyline(self, points: List[Tuple[float, float]], closed: bool = False):
        """
        Draw a polyline through multiple points
        
        Args:
            points: List of (x, y) tuples
            closed: If True, connect last point back to first
        """
        if len(points) < 2:
            return
        
        # Move to first point
        self.pen_up()
        self.move_to(points[0][0], points[0][1])
        self.pen_down()
        
        # Draw through all points
        for x, y in points[1:]:
            self.draw_to(x, y)
        
        # Close the shape if requested
        if closed:
            self.draw_to(points[0][0], points[0][1])
        
        self.pen_up()
    
    def execute_gcode_file(self, filename: str):
        """Execute G-code from a file"""
        print(f"Executing G-code file: {filename}")
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith(';') and not line.startswith('('):
                    self._send_command(line)
                    time.sleep(0.01)  # Small delay between commands
    
    def get_status(self):
        """Get current plotter status"""
        self.ser.write(b'?')
        return self._read_response()
    
    def reset(self):
        """Soft reset the plotter"""
        print("Resetting...")
        self.ser.write(b'\x18')  # Ctrl-X
        time.sleep(2)
        self._read_response()
    
    def close(self):
        """Close the serial connection"""
        self.pen_up()
        self.ser.close()
        print("Connection closed")


def main():
    """Example usage"""
    # Connect to plotter (adjust COM port for your system)
    plotter = PenPlotter(port='COM3', baudrate=115200)
    
    try:
        # Example 1: Draw a square
        print("\n=== Drawing a square ===")
        plotter.draw_square(10, 10, 20)
        
        # Example 2: Draw a circle
        print("\n=== Drawing a circle ===")
        plotter.draw_circle(50, 50, 15)
        
        # Example 3: Draw a triangle
        print("\n=== Drawing a triangle ===")
        triangle = [(80, 10), (100, 40), (60, 40)]
        plotter.draw_polyline(triangle, closed=True)
        
        # Example 4: Draw a simple line
        print("\n=== Drawing a line ===")
        plotter.draw_line(10, 60, 100, 60)
        
    finally:
        # Always close connection
        plotter.close()


if __name__ == "__main__":
    main()
