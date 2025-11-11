from plotter_controller import PenPlotter

#connect to the plotter
plotter = PenPlotter(port='COM3')

try:
    # Draw a Square
    plotter.draw_square(100,100,30)

    # Draw a Circle
    plotter.draw_circle(170, 130, 35)

    #Draw a Line
    plotter.draw_line(20,100,100,100)

finally:
    plotter.close()