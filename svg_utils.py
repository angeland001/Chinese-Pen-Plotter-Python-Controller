"""
Simple SVG path parser for the pen plotter
Supports basic SVG path commands: M, L, H, V, Z
"""
from plotter_controller import PenPlotter
import re
from typing import List, Tuple


def parse_svg_path(path_data: str) -> List[Tuple[str, List[float]]]:
    """
    Parse SVG path data into commands
    
    Returns list of tuples: (command, [coordinates])
    """
    commands = []
    
    # Remove extra whitespace and commas
    path_data = re.sub(r'[\s,]+', ' ', path_data.strip())
    
    # Split into command segments
    tokens = re.findall(r'[MmLlHhVvZzCcSsQqTtAa][^MmLlHhVvZzCcSsQqTtAa]*', path_data)
    
    for token in tokens:
        cmd = token[0]
        coords_str = token[1:].strip()
        
        if coords_str:
            # Parse coordinates
            coords = [float(x) for x in coords_str.split()]
        else:
            coords = []
        
        commands.append((cmd, coords))
    
    return commands


def draw_svg_path(plotter: PenPlotter, path_data: str, scale: float = 1.0, 
                  offset_x: float = 0, offset_y: float = 0):
    """
    Draw an SVG path on the plotter
    
    Args:
        plotter: PenPlotter instance
        path_data: SVG path data string
        scale: Scale factor for the drawing
        offset_x: X offset in mm
        offset_y: Y offset in mm
    """
    commands = parse_svg_path(path_data)
    
    current_x, current_y = 0.0, 0.0
    start_x, start_y = 0.0, 0.0
    
    for cmd, coords in commands:
        if cmd == 'M':  # Move to (absolute)
            plotter.pen_up()
            current_x = coords[0] * scale + offset_x
            current_y = coords[1] * scale + offset_y
            start_x, start_y = current_x, current_y
            plotter.move_to(current_x, current_y)
            
            # Handle additional coordinate pairs as line-to
            for i in range(2, len(coords), 2):
                current_x = coords[i] * scale + offset_x
                current_y = coords[i+1] * scale + offset_y
                plotter.pen_down()
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'm':  # Move to (relative)
            plotter.pen_up()
            current_x += coords[0] * scale
            current_y += coords[1] * scale
            start_x, start_y = current_x, current_y
            plotter.move_to(current_x, current_y)
            
            for i in range(2, len(coords), 2):
                current_x += coords[i] * scale
                current_y += coords[i+1] * scale
                plotter.pen_down()
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'L':  # Line to (absolute)
            plotter.pen_down()
            for i in range(0, len(coords), 2):
                current_x = coords[i] * scale + offset_x
                current_y = coords[i+1] * scale + offset_y
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'l':  # Line to (relative)
            plotter.pen_down()
            for i in range(0, len(coords), 2):
                current_x += coords[i] * scale
                current_y += coords[i+1] * scale
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'H':  # Horizontal line to (absolute)
            plotter.pen_down()
            for x in coords:
                current_x = x * scale + offset_x
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'h':  # Horizontal line to (relative)
            plotter.pen_down()
            for dx in coords:
                current_x += dx * scale
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'V':  # Vertical line to (absolute)
            plotter.pen_down()
            for y in coords:
                current_y = y * scale + offset_y
                plotter.draw_to(current_x, current_y)
        
        elif cmd == 'v':  # Vertical line to (relative)
            plotter.pen_down()
            for dy in coords:
                current_y += dy * scale
                plotter.draw_to(current_x, current_y)
        
        elif cmd in ['Z', 'z']:  # Close path
            plotter.pen_down()
            plotter.draw_to(start_x, start_y)
    
    plotter.pen_up()


def draw_svg_file(plotter: PenPlotter, filename: str, scale: float = 1.0,
                  offset_x: float = 0, offset_y: float = 0):
    """
    Draw all paths from an SVG file
    Note: This is a very basic parser - for complex SVGs use proper conversion tools
    
    Args:
        plotter: PenPlotter instance
        filename: Path to SVG file
        scale: Scale factor
        offset_x: X offset in mm
        offset_y: Y offset in mm
    """
    import xml.etree.ElementTree as ET
    
    tree = ET.parse(filename)
    root = tree.getroot()
    
    # Handle SVG namespace
    ns = {'svg': 'http://www.w3.org/2000/svg'}
    
    # Find all path elements
    paths = root.findall('.//svg:path', ns) or root.findall('.//path')
    
    print(f"Found {len(paths)} paths in SVG")
    
    for i, path in enumerate(paths):
        path_data = path.get('d')
        if path_data:
            print(f"Drawing path {i+1}/{len(paths)}")
            draw_svg_path(plotter, path_data, scale, offset_x, offset_y)


def main():
    """Example usage of SVG path drawing"""
    plotter = PenPlotter(port='COM3', baudrate=115200)
    
    try:
        # Example 1: Draw a simple house from SVG path
        print("\n=== Drawing house from SVG path ===")
        house_path = "M 10 50 L 30 30 L 50 50 L 50 70 L 10 70 Z M 20 60 L 20 50 L 30 50 L 30 60 Z"
        draw_svg_path(plotter, house_path, scale=1.0, offset_x=10, offset_y=10)
        
        # Example 2: Draw a heart shape
        print("\n=== Drawing heart ===")
        heart_path = "M 50 30 Q 35 15 20 30 T 50 60 T 80 30 Q 65 15 50 30"
        # Note: Q (quadratic bezier) would need approximation - simplified version:
        heart_simple = "M 50 60 L 35 45 L 20 30 L 25 20 L 35 15 L 45 20 L 50 25 L 55 20 L 65 15 L 75 20 L 80 30 L 65 45 Z"
        draw_svg_path(plotter, heart_simple, scale=0.5, offset_x=60, offset_y=10)
        
        # Example 3: Draw from SVG file (if you have one)
        # draw_svg_file(plotter, "my_drawing.svg", scale=1.0)
        
    finally:
        plotter.close()


if __name__ == "__main__":
    main()
