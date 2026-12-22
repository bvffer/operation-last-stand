"""Layered parallax background rendering."""

def draw_background(
    surface, scroll, screen_height, background_colour, sky, mountain, pine1, pine2
):
    surface.fill(background_colour)
    width = sky.get_width()
    for x in range(5):
        surface.blit(sky, ((x * width) - scroll * 0.5, 0))
        surface.blit(
            mountain,
            (
                (x * width) - scroll * 0.6,
                screen_height - mountain.get_height() - 300,
            ),
        )
        surface.blit(
            pine1,
            (
                (x * width) - scroll * 0.7,
                screen_height - pine1.get_height() - 150,
            ),
        )
        surface.blit(
            pine2,
            ((x * width) - scroll * 0.8, screen_height - pine2.get_height()),
        )
