# Math Drawing Kit

Make printable monochrome figures for mathematics lessons and assessment materials. The first version supports polynomial graphs with exact domains and axis ranges, plus groups of probability balls using the kit's radial shading. It returns a 300 dpi PNG, an editable SVG, and the JSON conditions needed to regenerate the result. The bundled renderer runs in Python 3.10 or later. It uses Computer Modern Roman outlines for ball numbers when Matplotlib is already installed with that font. With Python alone, it uses built-in strokes and reports the fallback.

In a supported chat, select Math Drawing Kit and enter your equation or ball conditions. Try “Draw the graph of y = (x - 1)^2 - 1 on [-1, 3].” Use the PNG for a document and keep the input file for revisions. Equation labels and 3D diagrams are outside this first release.

Install in Claude Code 2.1.275 or later with:

    /plugin install math-drawing-kit --marketplace ray-math/math-drawing-kit-plugin
