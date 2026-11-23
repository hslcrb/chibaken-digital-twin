"""Colour swatches for ESA WorldCover classes, expressed in linear RGB."""
COLORS = {
    10:(.080,.187,.103),  # Tree cover
    20:(.156,.251,.127),  # Shrubland
    30:(.280,.347,.173),  # Grassland
    40:(.364,.418,.201),  # Cropland
    50:(.389,.350,.310),  # Built-up
    60:(.51,.42,.295),    # Bare and sparsely vegetated
    70:(.75,.82,.89),     # Snow and ice
    80:(.074,.220,.269),  # Permanent water
    90:(.244,.314,.190),  # Herbaceous wetland
    95:(.08,.25,.13),     # Mangrove
    100:(.27,.32,.21),    # Moss and lichen
}

def terrain_color(class_code, elevation_color):
    """Blend spectral land class with original relief palette for readability."""
    land = COLORS.get(class_code)
    if not land:
        return elevation_color
    return tuple(.77*cover + .23*height for cover,height in zip(land,elevation_color))
