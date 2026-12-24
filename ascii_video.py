import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# SETTINGS
INPUT_VIDEO = "input.mp4"
OUTPUT_VIDEO = "ascii_output.mp4"

COLS = 110
CHAR_WIDTH = 8
CHAR_HEIGHT = 14

# Dark to bright ASCII characters
ASCII_CHARS = " .:-=+*#%@"

def convert_to_ascii(frame):

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    h, w = gray.shape

    rows = int(COLS * h / w * 0.55)

    small = cv2.resize(
        gray,
        (COLS, rows),
        interpolation=cv2.INTER_AREA
    )

    # Improve contrast
    small = np.clip(small, 25, 220)
    small = ((small - 25) / 195 * 255).astype(np.uint8)

    # Convert brightness to ASCII
    indexes = (small / 256 * len(ASCII_CHARS)).astype(int)
    indexes = np.clip(indexes, 0, len(ASCII_CHARS) - 1)

    ascii_lines = []

    for row in indexes:
        line = "".join(ASCII_CHARS[i] for i in row)
        ascii_lines.append(line)

    return ascii_lines


def render_ascii(lines):

    rows = len(lines)
    cols = len(lines[0])

    width = cols * CHAR_WIDTH
    height = rows * CHAR_HEIGHT

    image = Image.new("RGB", (width, height), (3, 3, 15))
    draw = ImageDraw.Draw(image)

    font = ImageFont.truetype(
        r"C:\Windows\Fonts\consola.ttf", 12
    )

    for y, line in enumerate(lines):
        draw.text(
            (0, y * CHAR_HEIGHT),
            line,
            font=font,
            fill=(230, 230, 240)
        )

    return cv2.cvtColor(
        np.array(image),
        cv2.COLOR_RGB2BGR
    )


def main():

    cap = cv2.VideoCapture(INPUT_VIDEO)

    if not cap.isOpened():
        print("Error: Video not found!")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30

    output = None

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        # Convert frame into ASCII
        lines = convert_to_ascii(frame)

        # Render ASCII characters
        ascii_frame = render_ascii(lines)

        if output is None:
            h, w = ascii_frame.shape[:2]

            output = cv2.VideoWriter(
                OUTPUT_VIDEO,
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                (w, h)
            )

        output.write(ascii_frame)

        cv2.imshow("ASCII VIDEO", ascii_frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()

    if output:
        output.release()

    cv2.destroyAllWindows()

    print("ASCII Video Created Successfully!")
    print("Saved as:", OUTPUT_VIDEO)


if __name__ == "__main__":
    main()