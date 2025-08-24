from PIL import Image

image_path = "pixel_art.png"
output_path = "sprite.lua"


def rgba_to_hex(rgba):
    r, g, b, a = rgba
    return f"#{r:02x}{g:02x}{b:02x}"


def generate_sprite_and_hl(image_path):
    im = Image.open(image_path).convert("RGBA")
    w, h = im.size
    sprite_lines = []
    hl_commands = []
    hl_table = []

    for y in range(0, h, 2):
        line = ""
        row_hl = []
        for x in range(w):
            top = im.getpixel((x, y))
            bottom = im.getpixel((x, y + 1)) if y + 1 < h else (0, 0, 0, 0)

            top_filled = top[3] > 0
            bottom_filled = bottom[3] > 0

            pixel_name = f"PokePixel_{y}_{x}"

            if top_filled and bottom_filled:
                char = "▀"
                fg = rgba_to_hex(top)
                bg = rgba_to_hex(bottom)
                hl_commands.append(
                    f'vim.api.nvim_set_hl(0, "{pixel_name}", {{ fg = "{fg}", bg = "{bg}" }})'
                )
                row_hl.append((pixel_name, x, x + 1))
            elif top_filled and not bottom_filled:
                char = "▀"
                fg = rgba_to_hex(top)
                hl_commands.append(
                    f'vim.api.nvim_set_hl(0, "{pixel_name}", {{ fg = "{fg}" }})'
                )
                row_hl.append((pixel_name, x, x + 1))
            elif not top_filled and bottom_filled:
                char = "▄"
                fg = rgba_to_hex(bottom)
                hl_commands.append(
                    f'vim.api.nvim_set_hl(0, "{pixel_name}", {{ fg = "{fg}" }})'
                )
                row_hl.append((pixel_name, x, x + 1))
            else:
                char = " "
            line += char

        sprite_lines.append(line)
        hl_table.append(row_hl)

    return sprite_lines, hl_commands, hl_table


def write_lua(sprite_lines, hl_commands, hl_table, output_path):
    with open(output_path, "w") as f:
        # sprite
        f.write("local sprite = {\n")
        for line in sprite_lines:
            f.write(f"  [[{line}]],\n")
        f.write("}\n\n")

        # set_colors function
        f.write("local function set_colors()\n")
        for cmd in hl_commands:
            f.write(f"  {cmd}\n")
        f.write("end\n\n")

        # hl table
        f.write("local hl = {\n")
        for row in hl_table:
            row_items = []
            for pixel in row:
                row_items.append(f'{{ "{pixel[0]}", {pixel[1]}, {pixel[2]} }}')
            f.write("  {" + ", ".join(row_items) + "},\n")
        f.write("}\n")


sprite_lines, hl_commands, hl_table = generate_sprite_and_hl(image_path)
write_lua(sprite_lines, hl_commands, hl_table, output_path)
print(f"Lua sprite saved to {output_path}")
