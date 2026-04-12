#! /usr/bin/python3

import matplotlib.pyplot as plt
import numpy as np
import sys

usage = \
"""
usage: grid_thermal_map.py [options] <flp_file> <grid_temp_file> <filename>.png (or)
       grid_thermal_map.py [options] <flp_file> <grid_temp_file> <rows> <cols> <filename>.png (or)
       grid_thermal_map.py [options] <flp_file> <grid_temp_file> <rows> <cols> <min> <max> <filename>.png

Saves a heat map as a PNG image with the filename <filename>.png

  --no-labels      Do not draw floorplan block names (black text on the map)
  --no-outlines    Do not draw floorplan block outlines (black rectangle edges)

<flp_file>       -- path to the file containing the floorplan (eg: example.flp)
<grid_temp_file> -- path to the grid temperatures file (eg: layer_0.grid.steady)
<rows>           -- no. of rows in the grid (default 64)
<cols>           -- no. of columns in the grid (default 64)
<min>            -- min. temperature of the scale (defaults to min. from <grid_temp_file>)
<max>            -- max. temperature of the scale (defaults to max. from <grid_temp_file>)
"""

argv = sys.argv[1:]
show_block_names = True
show_block_outlines = True
while argv and argv[0].startswith('--'):
  opt = argv[0]
  if opt == '--no-labels':
    show_block_names = False
  elif opt == '--no-outlines':
    show_block_outlines = False
  else:
    print(f"Unknown option: {opt}\n")
    print(usage)
    sys.exit(1)
  argv = argv[1:]

if len(argv) == 3:
  flp_filename = argv[0]
  temperatures_filename = argv[1]
  output_filename = argv[2]
  rows = 64
  cols = 64
  min_temp = None
  max_temp = None
elif len(argv) == 5:
  flp_filename = argv[0]
  temperatures_filename = argv[1]
  rows = int(argv[2])
  cols = int(argv[3])
  output_filename = argv[4]
  min_temp = None
  max_temp = None
elif len(argv) == 7:
  flp_filename = argv[0]
  temperatures_filename = argv[1]
  rows = int(argv[2])
  cols = int(argv[3])
  min_temp = float(argv[4])
  max_temp = float(argv[5])
  output_filename = argv[6]
else:
  print(usage)
  sys.exit(0)

fig, axs = plt.subplots(1)
total_width = -np.inf
total_length = -np.inf
with open(flp_filename, "r") as fp:
  for line in fp:

    # Ignore blank lines and comments
    if line == "\n" or line[0] == '#':
      continue

    parts = line.split()
    name = parts[0]
    width = float(parts[1])
    length = float(parts[2])
    x = float(parts[3])
    y = float(parts[4])

    if show_block_outlines:
      rectangle = plt.Rectangle((x, y), width, length, fc="none", ec="black")
      axs.add_patch(rectangle)
    if show_block_names:
      plt.text(x, y, name)

    total_width = max(total_width, x + width)
    total_length = max(total_length, y + length)

temps = []
with open(temperatures_filename, "r") as fp:
  for line in fp:
    temps.append(float(line.strip().split()[1]))

temps = np.reshape(temps, (rows, cols))

im = axs.imshow(temps, cmap='hot_r', extent=(0, total_width, 0, total_length))

if min_temp is None and max_temp is None:
  im.set_clim(np.min(temps), np.max(temps))
else:
  im.set_clim(min_temp, max_temp)

cbar = fig.colorbar(im, ax=axs)

axs.set_title(f"Heat Map\nMaximum Temperature = {np.max(temps)}")

axs.set_xticks([n for n in np.linspace(0, total_width, 5)])
axs.set_xticklabels([n*(10**3) for n in np.linspace(0, total_width, 5)])
axs.set_xlabel("Horizontal Position (mm)")

axs.set_yticks([n for n in np.linspace(0, total_length, 5)])
axs.set_yticklabels([n*(10**3) for n in np.linspace(0, total_length, 5)])
axs.set_ylabel("Vertical Position (mm)")

plt.axis('scaled')
plt.savefig(output_filename)
