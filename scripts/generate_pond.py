
import math
import random
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

WIDTH, HEIGHT = 720, 360
FRAME_COUNT = 40
FRAME_DURATION = 85


def make_background():
    random.seed(42)
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()

    # Deep teal water with a soft central glow.
    for y in range(HEIGHT):
        for x in range(WIDTH):
            glow = max(
                0,
                1 - ((x - 360) / 440) ** 2
                  - ((y - 175) / 250) ** 2
            )
            pixels[x, y] = (
                int(4 + 5 * glow),
                int(27 + 25 * glow),
                int(31 + 20 * glow)
            )

    draw = ImageDraw.Draw(image)

    # Subtle pixel-art water texture.
    for _ in range(1800):
        x = random.randrange(WIDTH)
        y = random.randrange(HEIGHT)
        length = random.randint(2, 9)
        color = random.choice([
            (12, 57, 53),
            (14, 64, 57),
            (18, 72, 61),
            (8, 43, 45)
        ])
        draw.line((x, y, x + length, y), fill=color, width=1)

    # Stones around the pond edges.
    rocks = [
        (8, 16, 32), (42, 335, 29),
        (687, 17, 35), (710, 329, 30),
        (652, 350, 22)
    ]

    for x, y, radius in rocks:
        draw.ellipse(
            (x-radius, y-radius//2+5,
             x+radius, y+radius//2+5),
            fill=(2, 17, 22)
        )
        draw.ellipse(
            (x-radius, y-radius//2,
             x+radius, y+radius//2),
            fill=(83, 94, 78),
            outline=(40, 64, 57),
            width=3
        )
        draw.arc(
            (x-radius+4, y-radius//2+2,
             x+radius-4, y+radius//2-2),
            190, 330, fill=(145, 149, 117), width=2
        )

    # Lily pads.
    pads = [
        (85, 85, 43), (630, 75, 38),
        (75, 275, 37), (620, 275, 45),
        (300, 22, 25), (390, 337, 29)
    ]

    for x, y, radius in pads:
        draw.ellipse(
            (x-radius, y-radius//2+5,
             x+radius, y+radius//2+5),
            fill=(1, 20, 25)
        )
        draw.ellipse(
            (x-radius, y-radius//2,
             x+radius, y+radius//2),
            fill=(24, 91, 53),
            outline=(13, 58, 43),
            width=2
        )
        draw.line(
            (x, y, x+radius-5, y-radius//4),
            fill=(56, 125, 67),
            width=2
        )
        draw.polygon(
            [(x, y), (x+radius, y-4),
             (x+radius-5, y+8)],
            fill=(4, 32, 32)
        )

    # Pink lotus flowers.
    def lotus(cx, cy, scale=1):
        for i in range(9):
            angle = i * math.tau / 9
            px = cx + math.cos(angle) * 10 * scale
            py = cy + math.sin(angle) * 6 * scale

            draw.ellipse(
                (px-5*scale, py-9*scale,
                 px+5*scale, py+9*scale),
                fill=(222, 102, 151),
                outline=(151, 62, 111)
            )

        draw.ellipse(
            (cx-4*scale, cy-3*scale,
             cx+4*scale, cy+3*scale),
            fill=(255, 205, 111)
        )

    lotus(85, 54, 1.15)
    lotus(625, 235, 1.0)
    lotus(312, 30, .7)

    # Floating aquatic vegetation.
    for _ in range(180):
        x = random.choice([
            random.randrange(0, 65),
            random.randrange(655, WIDTH)
        ])
        y = random.randrange(HEIGHT)
        color = random.choice([
            (28, 103, 59),
            (40, 118, 63),
            (19, 76, 48),
            (60, 132, 68)
        ])
        draw.rectangle((x, y, x+3, y+3), fill=color)

    return image


def make_fish(body, markings, scale=1, tail_phase=0, seed=0):
    rng = random.Random(seed)

    fish = Image.new("RGBA", (100, 56), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fish)

    # Animated tail.
    flick = math.sin(tail_phase) * 5

    draw.polygon(
        [(27, 28), (5, 8+flick), (9, 28),
         (5, 48-flick)],
        fill=body,
        outline=(43, 47, 39)
    )

    # Fins.
    draw.polygon(
        [(37, 13), (48, 3), (60, 14)],
        fill=body
    )
    draw.polygon(
        [(40, 43), (53, 54), (64, 43)],
        fill=body
    )

    # Main body.
    draw.ellipse(
        (18, 9, 87, 47),
        fill=body,
        outline=(45, 49, 40),
        width=2
    )

    # Koi markings.
    spots = [
        (35, 21, 8),
        (52, 35, 7),
        (65, 19, 8),
        (76, 31, 5)
    ]

    for i, (x, y, radius) in enumerate(spots):
        colour = markings[i % len(markings)]
        draw.ellipse(
            (x-radius, y-radius*.65,
             x+radius, y+radius*.65),
            fill=colour
        )

    # Eyes.
    draw.ellipse((81, 20, 86, 25), fill=(15, 20, 19))
    draw.ellipse((82, 20, 83, 21), fill=(255, 255, 230))

    # Gills.
    draw.arc((70, 18, 79, 36), 70, 285,
             fill=(130, 117, 96), width=1)

    if scale != 1:
        fish = fish.resize(
            (int(100*scale), int(56*scale)),
            Image.Resampling.NEAREST
        )

    return fish


def put_fish(canvas, x, y, angle, fish):
    rotated = fish.rotate(
        -angle,
        resample=Image.Resampling.NEAREST,
        expand=True
    )

    canvas.alpha_composite(
        rotated,
        (int(x-rotated.width/2),
         int(y-rotated.height/2))
    )


def render_frame(frame_number, background):
    t = frame_number / FRAME_COUNT * math.tau

    canvas = background.convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Five main koi with different swimming paths.
    fish_data = [
        (360, 180, 235, 100, 0.0, 1.0,
         (239, 232, 204), [(195, 49, 43), (35, 38, 35)]),

        (360, 180, 130, 60, 2.1, .83,
         (229, 158, 65), [(164, 73, 28)]),

        (360, 180, 190, 33, 4.1, .7,
         (222, 220, 202), [(38, 43, 43)]),

        (360, 180, 85, 115, 3.0, .59,
         (237, 229, 202), [(190, 48, 43)]),

        (360, 180, 165, 78, 5.2, .46,
         (217, 135, 65), [(157, 59, 40)])
    ]

    rendered_fish = []

    for i, (cx, cy, rx, ry, offset, scale,
            body, markings) in enumerate(fish_data):

        phase = t + offset

        x = cx + rx * math.cos(phase)
        y = cy + ry * math.sin(phase)

        dx = -rx * math.sin(phase)
        dy = ry * math.cos(phase)

        heading = math.degrees(math.atan2(dy, dx))

        # Ripples behind the larger swimming koi.
        if i in (0, 2, 3):
            radius = 22 + 3 * math.sin(t*2+i)
            draw.ellipse(
                (x-radius, y-radius*.45,
                 x+radius, y+radius*.45),
                outline=(42, 140, 128),
                width=2
            )

        fish = make_fish(
            body, markings, scale,
            tail_phase=t*2+i,
            seed=i+10
        )

        rendered_fish.append((y, x, y, heading, fish))

    # Draw fish in depth order.
    for _, x, y, angle, fish in sorted(rendered_fish):
        put_fish(canvas, x, y, angle, fish)

    # Smaller companion fish around the pond.
    for i in range(5):
        angle = t*1.15 + i*math.tau/5

        x = 360 + 300*math.cos(angle)
        y = 180 + 145*math.sin(angle*1.1)

        draw.ellipse(
            (x-5, y-3, x+5, y+3),
            fill=(175, 187, 157)
        )
        draw.polygon(
            [(x-4, y), (x-10, y-4), (x-10, y+4)],
            fill=(175, 187, 157)
        )

    # Floating flower petals.
    random.seed(18)

    for i in range(25):
        x = (i*67 + frame_number*1.5) % WIDTH
        y = (i*37 + math.sin(t+i)*8) % HEIGHT

        draw.ellipse(
            (x, y, x+4, y+2),
            fill=(235, 133, 169)
        )

    return canvas.convert("RGB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default="pond/koi-pond.gif"
    )
    args = parser.parse_args()

    background = make_background()

    frames = [
        render_frame(i, background)
        for i in range(FRAME_COUNT)
    ]

    # Use one shared palette for a consistent GIF.
    palette = frames[0].convert(
        "P",
        palette=Image.Palette.ADAPTIVE,
        colors=192
    )

    gif_frames = [
        frame.quantize(
            palette=palette,
            dither=Image.Dither.NONE
        )
        for frame in frames
    ]

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    gif_frames[0].save(
        output,
        save_all=True,
        append_images=gif_frames[1:],
        duration=FRAME_DURATION,
        loop=0,
        optimize=True,
        disposal=2
    )

    print(f"Generated {output}")


if __name__ == "__main__":
    main()
