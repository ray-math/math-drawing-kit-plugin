---
name: math-drawing-kit
description: Create printable monochrome math figures from exact inputs. Use for polynomial graphs and radial-shaded probability balls, including 수학 그래프 and 확률 공 그림.
---

# Math Drawing Kit

Read [input examples](references/inputs.md) for the requested type. Convert the supplied conditions to JSON, preserving the function, domain, axes, numbers, and tones. Ask only if a missing value changes the math. Keep the listed defaults for unspecified paper width.

Save the JSON as a new input file. Run the bundled renderer with Python 3.10 or later.

    python "<skill folder>/scripts/render.py" "<input.json>" "<new output directory>"

Return the generated PNG, editable SVG, and input JSON. Inspect the PNG when the chat can display it. Report the output format and any missing requested features. With no Python execution, offer the reusable JSON for a later render.

The included renderer supports polynomial curves up to degree four and groups of one to six shaded balls. Use the existing ball gradients in assets/ball.json. Ball numbers use Computer Modern Roman outlines from an existing Matplotlib installation when available. If the renderer reports that it used the built-in stroke fallback, relay the warning to the user. Axis labels use built-in strokes. Equation typesetting, bags, cards, general geometry, and spatial figures are outside the supported range.
