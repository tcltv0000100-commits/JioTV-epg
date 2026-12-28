import os
import re
import io
import sys
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

try:
    import cairosvg
    HAS_CAIROSVG = True
except ImportError:
    HAS_CAIROSVG = False

FILTER_SCRIPT = Path("filter_epg.py")
OUTPUT_DIR = Path("logos")

CANVAS_SIZE = 512
SUPERSAMPLE = 2
PADDING_RATIO = 0.11

WHITE_BG = (255, 255, 255)
WHITE_BORDER = (224, 229, 236)
CHARCOAL = (28, 35, 48)       # crisp dark color for all-white logos on white bg
OUTLINE_COLOR = (30, 38, 52)  # dark outline for mixed color + white-text logos

CORNER_RADIUS = 56
BORDER_WIDTH = 3

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# Embedded original clean source URLs so rebuilding works even after
# filter_epg.py already points to GitHub raw logos/*.png links.
ORIGINAL_LOGOS = {
    '9x.jalwa.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/9X_Jalwa.png',
    '9x.jhakaas.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/9x_Jhakaas.png',
    '9xm.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/9XM.png',
    '9x.tashan.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/9X_Tashan.png',
    'aaj.tak.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Aaj_Tak.png',
    'and.flix.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Flix_HD.png',
    'and.pictures.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Pictures_HD.png',
    'And.Prive.HD.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Prive_HD.png',
    'and.tv.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/And_TV_HD.png',
    'and.xplorhd.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_SYMANDXPLOR_HD/images/LOGO_HD/LOGO_HD_image.png',
    'animal.planet.hd.world.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Animal_Planet_HD.png',
    'b4u.kadak.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Kadak.png',
    'b4u.movies.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Movies.png',
    'b4u.music.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Music.png',
    'big.magic.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Big_Magic.png',
    'cartoon.network.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Cartoon_Network_Hindi.png',
    'cn.hd+.english.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/CN_HD_English.png',
    'Colors.Cineplex.HD.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Color_Cineplex_HD.png',
    'colors.cineplex.superhits.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Rishtey_Cineplex.png',
    'colors.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_HD.png',
    'colors.infinity.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Infinity_HD.png',
    'colors.rishtey.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Rishtey.png',
    'colors.super.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Super.png',
    'dangal.2.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_DANGAL_2/images/LOGO_HD/image.png',
    'dangal.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Dangal.png',
    'dd.sports.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/DD_Sports.png',
    'dhoom.music.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_DHOOM_MUSIC/images/LOGO_HD/image.png',
    'discovery.hd.world.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_HD_World.png',
    'discovery.kids.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Kids_2.png',
    'discovery.science.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Science.png',
    'discovery.turbo.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Turbo.png',
    'disney.channel.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Disney_Channel.png',
    'disney.junior.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_DISNEY_JUNIOR/images/LOGO_HD/image.png',
    'eurosports.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Dsports_HD.png',
    'food.food.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Food_Food.png',
    'history.tv18.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/History_HD.png',
    'hungama.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_HUNGAMA/images/LOGO_HD/image.png',
    'india.tv.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/India_TV.png',
    'Sony.Max.HD.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Max_HD.png',
    'mn+.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/MNPLUS.png',
    'mnx.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Movies_Now2_HD.png',
    'movies.now.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Movies_Now_HD.png',
    'Movies.Now.HD.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Movies_Now_HD.png',
    'mtv.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/MTV_HD_Plus.png',
    'mtv.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/MTV.png',
    'nat.geo.wild.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Nat_Geo_Wild_HD.png',
    'national.geographic.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/National_Geographic_HD.png',
    'nick.hd+.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_HD_Plus.png',
    'nick.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_Hindi.png',
    'nick.jr.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_Junior.png',
    'pogo.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Pogo_Hindi.png',
    'romedy.now.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Romedy_Now_HD.png',
    'sab.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_SAB_HD.png',
    'set.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_HD.png',
    'showbox.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_SHOWBOX/images/LOGO_HD/image.png',
    'sonic.nickelodeon.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/sonic_Hindi.png',
    'sony.bbc.earth.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_BBC_Earth_HD.png',
    'sony.max.1.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Sony_Max_SD.png',
    'sony.max.2.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_MAX2.png',
    'sony.pal.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Pal.png',
    'sony.pix.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Pix_HD.png',
    'sony.sab.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_SAB.png',
    'sony.sports.ten.1.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Ten_HD.png',
    'sony.sports.ten.2.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Ten2_HD.png',
    'sony.sports.ten.3.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Ten3_HD.png',
    'sony.sports.ten.5.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Six_HD.png',
    'sony.wah.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Wah.png',
    'sony.yay.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Yay_Hindi.png',
    'star.bharat.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Bharat_HD.png',
    'Star.Gold.2.HD.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_2_HD.png',
    'star.gold.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold.png',
    'star.gold.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_HD.png',
    'star.gold.romance.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_Romance.png',
    'star.gold.select.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_Select_HD.png',
    'star.gold.thrills.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_Thrills.png',
    'star.movies.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Movies_HD.png',
    'star.movies.select.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Movies_Select_HD.png',
    'star.plus.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Plus_HD.png',
    'star.sports.1.hd.hindi.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_1.png',
    'star.sports.1.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_1.png',
    'star.sports.2.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_2.png',
    'star.sports.2.hindi.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Sports18_1_HD.png',
    'star.sports.3.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_STAR_SPORTS_3/images/LOGO_HD/image.png',
    'star.sports.first.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_STAR_SPORTS_FIRST/images/LOGO_HD/LOGO_HD_image.png',
    'star.sports.khel.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sports18_Khel.png',
    'star.sports.select.1.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_Select_1.png',
    'star.sports.select.2.hd.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_Select_2.png',
    'star.utsav.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Utsav.png',
    'star.utsav.movies.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Star_Utsav_Movies.png',
    'tlc.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/TLC_HD_World.png',
    'Travelxp.HD.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Travel_XP_HD.png',
    'tv9.kannada.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/TV9_Karnataka.png',
    'tv9.marathi.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/TV9_Maharashtra.png',
    'zee.action.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Action.png',
    'zee.anmol.cinema.2.in': 'https://jiotvimages.cdn.jio.com/dare_images/images/Zee_Ganga.png',
    'zee.anmol.cinema.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Anmol_Cinema.png',
    'zee.anmol.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Anmol.png',
    'zee.bollywood.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Classic.png',
    'zee.cinema.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Cinema_HD.png',
    'zee.classic.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Classic_SD.png',
    'zee.tv.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_TV_HD.png',
    'zing.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zing.png',
    'zoom.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Zoom.png',
    'skysp.cricket.in': 'https://media.info/i/lf/0/1507600280/1134.png',
    'astro.cricket.in': 'https://i.ibb.co/TgcnKsz/Astro-Cricket.png',
    'Astro.Cricket.my': 'https://i.ibb.co/TgcnKsz/Astro-Cricket.png',
    'foxcricket.in': 'https://upload.wikimedia.org/wikipedia/en/f/f4/Fox_Cricket_Logo.png',
    'willow.cricket.hd.in': 'https://static.epg.best/us/WillowCricket.us.png',
    'willow.xtra.in': 'https://raw.githubusercontent.com/tv-logo/tv-logos/main/countries/united-states/willow-xtra-us.png',
    'supersport.school.hd.in': 'http://billu.xyz/logos2/supersports_cricket.jpg',
    'mastiii.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Mastiii.png',
    'music.india.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Music_India.png',
    'baby.tv.english.(gb,en).in': 'https://upload.wikimedia.org/wikipedia/pt/c/ca/Baby_TV.png',
    'star.life.in': 'https://upload.wikimedia.org/wikipedia/commons/6/63/Star_Life_%28India%29.svg',
    'the.q.india.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/TheQIndia.png',
    'goldmines.in': 'https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_GOLDMINES/images/LOGO_HD/image.png',
    'haryana.beats.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Haryana_Beats.png',
    'vh1.hd.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/VH1_HD.png',
    'bollywood.hd.in': 'https://i.imgur.com/scDKOLS.png',
    'sports.18.2.in': 'https://jiotv.catchup.cdn.jio.com/dare_images/images/Sports18_Khel.png',
    'Sky.Sports.Cricket.HD.ie': 'https://media.info/i/lf/0/1507600280/1134.png',
}


def safe_filename(channel_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", channel_id).strip("_")
    return f"{cleaned}.png"


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def classify_logo(img: Image.Image) -> str:
    """Returns one of:
    - 'NORMAL': looks crisp directly on white background
    - 'ALL_WHITE': monochrome white logo -> recolor to crisp charcoal on white
    - 'MIXED_WHITE_EDGE': colorful logo with white text/edges -> add dark outline + soft shadow on white
    """
    sample = img.copy()
    sample.thumbnail((160, 160), Image.Resampling.BILINEAR)
    w, h = sample.size
    px = sample.load()

    visible = 0
    bright = 0
    colorful = 0
    edge_total = 0
    edge_white = 0
    lum_sum = 0.0

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 50:
                continue
            visible += 1
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            sat = max(r, g, b) - min(r, g, b)
            lum_sum += lum

            is_very_light = (lum >= 210 and sat <= 40)
            if is_very_light:
                bright += 1
            if sat >= 45:
                colorful += 1

            touches_transparent = (x == 0 or y == 0 or x == w - 1 or y == h - 1)
            if not touches_transparent:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if px[x + dx, y + dy][3] < 80:
                        touches_transparent = True
                        break
            if touches_transparent:
                edge_total += 1
                if is_very_light:
                    edge_white += 1

    if visible == 0:
        return "NORMAL"

    avg_lum = lum_sum / visible
    bright_ratio = bright / visible
    colorful_ratio = colorful / visible
    edge_white_ratio = (edge_white / edge_total) if edge_total else 0.0

    # Pure monochrome white logo (almost no color, mostly bright)
    if colorful_ratio < 0.06 and bright_ratio >= 0.55 and avg_lum >= 200:
        return "ALL_WHITE"

    # Colored/mixed logo with white text directly touching transparency
    if edge_white_ratio >= 0.25 and bright_ratio >= 0.10:
        return "MIXED_WHITE_EDGE"

    return "NORMAL"


def recolor_to_charcoal(img: Image.Image) -> Image.Image:
    """Turn monochrome white logo into crisp dark charcoal while preserving smooth alpha."""
    alpha = img.split()[3]
    dark = Image.new("RGBA", img.size, (*CHARCOAL, 255))
    dark.putalpha(alpha)
    return dark


def add_contrast_outline_and_shadow(img: Image.Image) -> Image.Image:
    """Add tight dark outline + subtle soft drop shadow behind transparent logo
    so white text pops cleanly on a 100% white background."""
    pad = 14
    nw, nh = img.width + pad * 2, img.height + pad * 2
    base = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    base.paste(img, (pad, pad), mask=img.split()[3])

    alpha = base.split()[3]

    # Soft drop shadow
    shadow_alpha = alpha.filter(ImageFilter.GaussianBlur(radius=5))
    shadow_alpha = shadow_alpha.point(lambda p: int(p * 0.45))
    shadow = Image.new("RGBA", (nw, nh), (15, 23, 42, 255))
    shadow.putalpha(shadow_alpha)

    # Tight dark outline (dilate alpha mask)
    outline_alpha = alpha.filter(ImageFilter.MaxFilter(size=7))
    outline_alpha = outline_alpha.point(lambda p: int(min(255, p * 0.90)))
    outline = Image.new("RGBA", (nw, nh), (*OUTLINE_COLOR, 255))
    outline.putalpha(outline_alpha)

    combined = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    combined.alpha_composite(shadow, dest=(0, 3))
    combined.alpha_composite(outline)
    combined.alpha_composite(base)
    return combined


def make_white_box_card(logo_rgba: Image.Image, mode: str) -> Image.Image:
    big = CANVAS_SIZE * SUPERSAMPLE
    radius = CORNER_RADIUS * SUPERSAMPLE
    bw = BORDER_WIDTH * SUPERSAMPLE

    # Every single logo gets a 100% solid white rounded-border card
    card = Image.new("RGB", (big, big), WHITE_BG)
    draw = ImageDraw.Draw(card)
    margin = int(bw * 1.5)
    draw.rounded_rectangle(
        [margin, margin, big - margin - 1, big - margin - 1],
        radius=radius,
        fill=WHITE_BG,
        outline=WHITE_BORDER,
        width=bw,
    )

    if mode == "ALL_WHITE":
        logo_rgba = recolor_to_charcoal(logo_rgba)

    max_inner = int(big * (1.0 - 2 * PADDING_RATIO))
    orig_w, orig_h = logo_rgba.size
    if orig_w <= 0 or orig_h <= 0:
        return card.resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.LANCZOS)

    scale = min(max_inner / orig_w, max_inner / orig_h)
    new_w = max(1, int(round(orig_w * scale)))
    new_h = max(1, int(round(orig_h * scale)))

    resized = logo_rgba.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # Gently sharpen only if source logo had to be upscaled
    if scale > 1.35:
        rgb = resized.convert("RGB").filter(
            ImageFilter.UnsharpMask(radius=1.2, percent=95, threshold=3)
        )
        resized = Image.merge("RGBA", (*rgb.split(), resized.split()[3]))

    if mode == "MIXED_WHITE_EDGE":
        resized = add_contrast_outline_and_shadow(resized)
        if resized.width > max_inner or resized.height > max_inner:
            resized.thumbnail((max_inner, max_inner), Image.Resampling.LANCZOS)

    offset_x = (big - resized.width) // 2
    offset_y = (big - resized.height) // 2
    card.paste(resized, (offset_x, offset_y), mask=resized.split()[3])

    return card.resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.LANCZOS)


def to_white_box_png(raw: bytes, url: str):
    is_svg = (
        url.lower().split("?")[0].endswith(".svg")
        or raw.lstrip()[:200].lower().startswith((b"<svg", b"<?xml"))
    )
    if is_svg:
        if not HAS_CAIROSVG:
            raise RuntimeError("SVG logo mila hai, cairosvg install nahi hai.")
        raw = cairosvg.svg2png(
            bytestring=raw,
            output_width=CANVAS_SIZE * SUPERSAMPLE,
            output_height=CANVAS_SIZE * SUPERSAMPLE,
        )

    img = Image.open(io.BytesIO(raw))
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    alpha = img.split()[3]
    bbox = alpha.getbbox()
    if bbox:
        img = img.crop(bbox)

    mode = classify_logo(img)
    card = make_white_box_card(img, mode=mode)
    return card, mode


def main():
    if not FILTER_SCRIPT.exists():
        print("ERROR: filter_epg.py nahi mila!", file=sys.stderr)
        sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    text = FILTER_SCRIPT.read_text(encoding="utf-8")

    m = re.search(r'(CHANNELS_TEXT\s*=\s*""")(.*?)(""")', text, re.S)
    if not m:
        print("ERROR: CHANNELS_TEXT block filter_epg.py mein nahi mila!", file=sys.stderr)
        sys.exit(1)

    repo_raw_base = os.environ.get("REPO_RAW_BASE", "").rstrip("/")
    lines = [ln.strip() for ln in m.group(2).splitlines() if ln.strip()]

    updated_lines = []
    counts = {"NORMAL": 0, "ALL_WHITE": 0, "MIXED_WHITE_EDGE": 0, "FAIL": 0}

    for line in lines:
        parts = line.split(" ", 1)
        ch_id = parts[0]
        current_url = parts[1].strip() if len(parts) > 1 else ""

        source_url = ORIGINAL_LOGOS.get(ch_id) or current_url
        if not source_url:
            updated_lines.append(ch_id)
            continue

        out_name = safe_filename(ch_id)
        out_path = OUTPUT_DIR / out_name

        try:
            raw = download_bytes(source_url)
            card, mode = to_white_box_png(raw, source_url)
            card.save(out_path, format="PNG", optimize=True)
            counts[mode] += 1

            if repo_raw_base:
                new_url = f"{repo_raw_base}/{OUTPUT_DIR.name}/{out_name}"
                updated_lines.append(f"{ch_id} {new_url}")
            else:
                updated_lines.append(line)
            print(f"[OK - {mode}] {ch_id} -> {out_path}")
        except Exception as e:
            counts["FAIL"] += 1
            updated_lines.append(line)
            print(f"[FAIL] {ch_id} ({source_url}) -> {e}")

    if repo_raw_base:
        new_block = "\n" + "\n\n".join(updated_lines) + "\n"
        new_text = text[:m.start(2)] + new_block + text[m.end(2):]
        FILTER_SCRIPT.write_text(new_text, encoding="utf-8")
        print(f"filter_epg.py updated with {repo_raw_base}/{OUTPUT_DIR.name}/ URLs")

    print(
        f"\nDONE (100% WHITE CARDS): {counts['NORMAL']} normal, "
        f"{counts['ALL_WHITE']} recolored-charcoal, "
        f"{counts['MIXED_WHITE_EDGE']} outlined, "
        f"{counts['FAIL']} failed (total {len(lines)})"
    )


if __name__ == "__main__":
    main()
