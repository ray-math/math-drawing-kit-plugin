# Math Drawing Kit inputs

Use millimeters for width. The default is 80 mm. Provide a width from 30 to 120 mm when the user specifies a print size.

## Polynomial

To draw the curve y = (x - 1)² - 1 over [-1, 3], expand the polynomial to x² - 2x. The coefficients are in descending degree. The plotted domain must sit within x_range. The y_range is the visible vertical interval.

    {"type":"polynomial","coefficients":[1,-2,0],"domain":[-1,3],"x_range":[-2,4],"y_range":[-2,5],"width_mm":80}

## Probability balls

Use light, gray, dark_gray, or dark. Omit the number for a blank ball. A group of more than three balls wraps into two centered rows.

    {"type":"balls","balls":[{"tone":"light","number":3},{"tone":"gray","number":7},{"tone":"dark"}],"width_mm":65}
