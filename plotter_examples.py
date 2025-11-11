"""
Advanced examples for controlling the pen plotter
"""
from plotter_controller import PenPlotter
import math


def draw_spiral(plotter: PenPlotter, center_x: float, center_y: float, 
                max_radius: float, turns: int = 5, points: int = 360):
    """Draw an Archimedean spiral"""
    print("Drawing spiral...")
    
    points_list = []
    for i in range(points * turns):
        angle = (2 * math.pi * i) / points
        radius = (max_radius * i) / (points * turns)
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        points_list.append((x, y))
    
    plotter.draw_polyline(points_list, closed=False)


def draw_grid(plotter: PenPlotter, x: float, y: float, 
              width: float, height: float, rows: int, cols: int):
    """Draw a grid pattern"""
    print("Drawing grid...")
    
    cell_width = width / cols
    cell_height = height / rows
    
    # Draw vertical lines
    for i in range(cols + 1):
        x_pos = x + i * cell_width
        plotter.draw_line(x_pos, y, x_pos, y + height)
    
    # Draw horizontal lines
    for i in range(rows + 1):
        y_pos = y + i * cell_height
        plotter.draw_line(x, y_pos, x + width, y_pos)


def draw_star(plotter: PenPlotter, center_x: float, center_y: float, 
              outer_radius: float, inner_radius: float, points: int = 5):
    """Draw a star shape"""
    print("Drawing star...")
    
    star_points = []
    for i in range(points * 2):
        angle = (2 * math.pi * i) / (points * 2) - math.pi / 2
        radius = outer_radius if i % 2 == 0 else inner_radius
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        star_points.append((x, y))
    
    plotter.draw_polyline(star_points, closed=True)


def draw_wave(plotter: PenPlotter, x_start: float, y_start: float, 
              length: float, amplitude: float, frequency: int = 3, points: int = 100):
    """Draw a sine wave"""
    print("Drawing wave...")
    
    wave_points = []
    for i in range(points):
        x = x_start + (length * i) / points
        y = y_start + amplitude * math.sin(2 * math.pi * frequency * i / points)
        wave_points.append((x, y))
    
    plotter.draw_polyline(wave_points, closed=False)


def draw_text_simple(plotter: PenPlotter, text: str, x: float, y: float, size: float = 10):
    """
    Draw simple block letters (very basic, just for demonstration)
    Note: For better text, you'd want to use an SVG-to-GCode converter
    """
    print(f"Drawing text: {text}")
    
    char_width = size * 0.6
    char_spacing = size * 0.2
    
    for i, char in enumerate(text.upper()):
        char_x = x + i * (char_width + char_spacing)
        
        if char == 'H':
            plotter.draw_line(char_x, y, char_x, y + size)
            plotter.draw_line(char_x + char_width, y, char_x + char_width, y + size)
            plotter.draw_line(char_x, y + size/2, char_x + char_width, y + size/2)
        
        elif char == 'I':
            plotter.draw_line(char_x, y, char_x + char_width, y)
            plotter.draw_line(char_x + char_width/2, y, char_x + char_width/2, y + size)
            plotter.draw_line(char_x, y + size, char_x + char_width, y + size)
        
        elif char == ' ':
            pass  # Just skip space
        
        # Add more letters as needed...


def calibration_test(plotter: PenPlotter):
    """Run a calibration test pattern"""
    print("\n=== Running calibration test ===")
    
    # Draw border
    plotter.draw_square(5, 5, 100)
    
    # Draw diagonal lines
    plotter.draw_line(5, 5, 105, 105)
    plotter.draw_line(105, 5, 5, 105)
    
    # Draw circles at corners
    plotter.draw_circle(5, 5, 5)
    plotter.draw_circle(105, 5, 5)
    plotter.draw_circle(5, 105, 5)
    plotter.draw_circle(105, 105, 5)
    
    # Draw center cross
    plotter.draw_line(55, 45, 55, 65)
    plotter.draw_line(45, 55, 65, 55)


def demo_all_shapes(plotter: PenPlotter):
    """Demonstrate all available shapes"""
    print("\n=== Drawing all shapes demo ===")
    
    # Row 1: Basic shapes
    plotter.draw_square(10, 10, 20)
    plotter.draw_circle(50, 20, 10)
    plotter.draw_star(90, 20, 15, 7, 5)
    
    # Row 2: Patterns
    draw_spiral(plotter, 20, 60, 15, turns=3)
    draw_wave(plotter, 35, 60, 40, 10, frequency=2)
    draw_grid(plotter, 80, 50, 30, 30, 3, 3)


def main():
    """Main demonstration program"""
    # Connect to plotter (change COM port as needed)
    plotter = PenPlotter(port='COM3', baudrate=115200)
    
    try:
        print("\nWhat would you like to draw?")
        print("1. Calibration test")
        print("2. All shapes demo")
        print("3. Spiral")
        print("4. Star")
        print("5. Wave pattern")
        print("6. Grid")
        
        choice = input("\nEnter choice (1-6): ")
        
        if choice == '1':
            calibration_test(plotter)
        elif choice == '2':
            demo_all_shapes(plotter)
        elif choice == '3':
            draw_spiral(plotter, 100, 100, 30, turns=5)
        elif choice == '4':
            draw_star(plotter, 55, 55, 40, 20, points=7)
        elif choice == '5':
            draw_wave(plotter, 10, 55, 90, 20, frequency=4)
        elif choice == '6':
            draw_grid(plotter, 10, 10, 90, 90, 5, 5)
        else:
            print("Invalid choice!")
            
    finally:
        plotter.close()


if __name__ == "__main__":
    main()
