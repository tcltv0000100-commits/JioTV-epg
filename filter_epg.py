import gzip
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

SOURCE_GZ = "epg_ripper_ALL_SOURCES1.gz"
OUTPUT_XML = "filtered_epg.xml"
OUTPUT_GZ = "filtered_epg.xml.gz"

# Only keep programmes within the next 24 hours (UTC)
HOURS_AHEAD = 24

# ==============================
# CHANNEL LIST (PLAIN FORMAT)
# channel [single space] logo_url(optional)
# 1 blank line after every channel
# ==============================

CHANNELS_TEXT = """
9x.jalwa.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/9x.jalwa.in.png

9x.jhakaas.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/9x.jhakaas.in.png

9xm.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/9xm.in.png

9x.tashan.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/9x.tashan.in.png

aaj.tak.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/aaj.tak.in.png

and.flix.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/and.flix.hd.in.png

and.pictures.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/and.pictures.hd.in.png

And.Prive.HD.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/And.Prive.HD.in.png

and.tv.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/and.tv.hd.in.png

and.xplorhd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/and.xplorhd.in.png

animal.planet.hd.world.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/animal.planet.hd.world.in.png

b4u.kadak.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/b4u.kadak.in.png

b4u.movies.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/b4u.movies.in.png

b4u.music.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/b4u.music.in.png

big.magic.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/big.magic.in.png

cartoon.network.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/cartoon.network.in.png

cn.hd+.english.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/cn.hd_.english.in.png

Colors.Cineplex.HD.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/Colors.Cineplex.HD.in.png

colors.cineplex.superhits.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/colors.cineplex.superhits.in.png

colors.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/colors.hd.in.png

colors.infinity.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/colors.infinity.hd.in.png

colors.rishtey.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/colors.rishtey.in.png

colors.super.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/colors.super.in.png

dangal.2.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/dangal.2.in.png

dangal.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/dangal.in.png

dd.sports.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/dd.sports.in.png

dhoom.music.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/dhoom.music.in.png

discovery.hd.world.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/discovery.hd.world.in.png

discovery.kids.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/discovery.kids.in.png

discovery.science.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/discovery.science.in.png

discovery.turbo.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/discovery.turbo.in.png

disney.channel.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/disney.channel.in.png

disney.junior.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/disney.junior.in.png

eurosports.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/eurosports.hd.in.png

food.food.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/food.food.in.png

history.tv18.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/history.tv18.hd.in.png

hungama.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/hungama.in.png

india.tv.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/india.tv.in.png

Sony.Max.HD.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/Sony.Max.HD.in.png

mn+.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/mn_.hd.in.png

mnx.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/mnx.hd.in.png

movies.now.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/movies.now.in.png

Movies.Now.HD.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/Movies.Now.HD.in.png

mtv.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/mtv.hd.in.png

mtv.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/mtv.in.png

nat.geo.wild.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/nat.geo.wild.hd.in.png

national.geographic.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/national.geographic.hd.in.png

nick.hd+.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/nick.hd_.in.png

nick.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/nick.in.png

nick.jr.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/nick.jr.in.png

pogo.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/pogo.in.png

romedy.now.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/romedy.now.in.png

sab.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sab.hd.in.png

set.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/set.hd.in.png

showbox.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/showbox.in.png

sonic.nickelodeon.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sonic.nickelodeon.in.png

sony.bbc.earth.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.bbc.earth.hd.in.png

sony.max.1.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.max.1.in.png

sony.max.2.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.max.2.in.png

sony.pal.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.pal.in.png

sony.pix.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.pix.hd.in.png

sony.sab.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.sab.in.png

sony.sports.ten.1.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.sports.ten.1.hd.in.png

sony.sports.ten.2.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.sports.ten.2.hd.in.png

sony.sports.ten.3.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.sports.ten.3.hd.in.png

sony.sports.ten.5.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.sports.ten.5.hd.in.png

sony.wah.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.wah.in.png

sony.yay.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sony.yay.in.png

star.bharat.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.bharat.hd.in.png

Star.Gold.2.HD.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/Star.Gold.2.HD.in.png

star.gold.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.gold.in.png

star.gold.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.gold.hd.in.png

star.gold.romance.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.gold.romance.in.png

star.gold.select.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.gold.select.hd.in.png

star.gold.thrills.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.gold.thrills.in.png

star.movies.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.movies.hd.in.png

star.movies.select.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.movies.select.hd.in.png

star.plus.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.plus.hd.in.png

star.sports.1.hd.hindi.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.1.hd.hindi.in.png

star.sports.1.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.1.hd.in.png

star.sports.2.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.2.hd.in.png

star.sports.2.hindi.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.2.hindi.hd.in.png

star.sports.3.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.3.in.png

star.sports.first.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_STAR_SPORTS_FIRST/images/LOGO_HD/LOGO_HD_image.png

star.sports.khel.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.khel.in.png

star.sports.select.1.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.select.1.hd.in.png

star.sports.select.2.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.sports.select.2.hd.in.png

star.utsav.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.utsav.in.png

star.utsav.movies.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.utsav.movies.in.png

tlc.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/tlc.hd.in.png

Travelxp.HD.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/Travelxp.HD.in.png

tv9.kannada.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/tv9.kannada.in.png

tv9.marathi.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/tv9.marathi.in.png

zee.action.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.action.in.png

zee.anmol.cinema.2.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.anmol.cinema.2.in.png

zee.anmol.cinema.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.anmol.cinema.in.png

zee.anmol.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.anmol.in.png

zee.bollywood.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.bollywood.in.png

zee.cinema.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.cinema.hd.in.png

zee.classic.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.classic.in.png

zee.tv.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zee.tv.hd.in.png

zing.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zing.in.png

zoom.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/zoom.in.png

skysp.cricket.in https://media.info/i/lf/0/1507600280/1134.png

astro.cricket.in https://i.ibb.co/TgcnKsz/Astro-Cricket.png

Astro.Cricket.my https://i.ibb.co/TgcnKsz/Astro-Cricket.png

foxcricket.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/foxcricket.in.png

willow.cricket.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/willow.cricket.hd.in.png

willow.xtra.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/willow.xtra.in.png

supersport.school.hd.in http://billu.xyz/logos2/supersports_cricket.jpg

mastiii.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/mastiii.in.png

music.india.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/music.india.in.png

baby.tv.english.(gb,en).in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/baby.tv.english._gb_en_.in.png

star.life.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/star.life.in.png

the.q.india.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/the.q.india.in.png

goldmines.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/goldmines.in.png

haryana.beats.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/haryana.beats.in.png

vh1.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/vh1.hd.in.png

bollywood.hd.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/bollywood.hd.in.png

sports.18.2.in https://raw.githubusercontent.com/tcltv0000100-commits/JioTV-epg/main/logos/sports.18.2.in.png

Sky.Sports.Cricket.HD.ie https://media.info/i/lf/0/1507600280/1134.png
"""

# ==============================
# CLEAN ID (ONLY FOR MATCHING)
# ==============================

SUFFIXES = [
    ".in", ".uk", ".hk", ".us", ".us2",
    ".au", ".za", ".al", ".pl", ".no",
    ".my", ".ie",
]


def clean_id(cid):
    cid = cid.strip().lower()
    for s in SUFFIXES:
        if cid.endswith(s):
            cid = cid[:-len(s)]
            break
    return cid + ".in"


def parse_xmltv_time(value):
    if not value:
        return None
    value = value.strip()
    for fmt in ("%Y%m%d%H%M%S %z", "%Y%m%d%H%M%S%z"):
        try:
            return datetime.strptime(value, fmt).astimezone(timezone.utc)
        except ValueError:
            continue
    try:
        return datetime.strptime(value[:14], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


# ==============================
# PARSE CHANNELS (KEEP ORIGINAL)
# ==============================

CHANNELS = {}
for line in CHANNELS_TEXT.splitlines():
    line = line.strip()
    if not line:
        continue

    parts = line.split(maxsplit=1)
    original_id = parts[0].strip().lower()
    logo = parts[1].strip() if len(parts) == 2 else None

    cleaned = clean_id(original_id)

    # Preserve existing logo if a duplicate entry has no logo
    if cleaned in CHANNELS:
        if logo and not CHANNELS[cleaned]["logo"]:
            CHANNELS[cleaned]["logo"] = logo
    else:
        CHANNELS[cleaned] = {
            "original": original_id,
            "logo": logo,
        }


# ==============================
# MAIN LOGIC
# ==============================

def main():
    now_utc = datetime.now(timezone.utc)
    cutoff_utc = now_utc + timedelta(hours=HOURS_AHEAD)

    kept = set()
    programmes = 0
    skipped_time = 0

    with open(OUTPUT_XML, "wb") as out:
        out.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
        out.write(
            f'<tv generator-info-name="filtered_epg" '
            f'date="{now_utc.strftime("%Y%m%d%H%M%S +0000")}">\n'.encode()
        )

        with gzip.open(SOURCE_GZ, "rb") as f:
            for _, elem in ET.iterparse(f, events=("end",)):

                # ---------- CHANNEL ----------
                if elem.tag == "channel":
                    raw_id = elem.attrib.get("id", "")
                    cid = clean_id(raw_id)

                    if cid in CHANNELS:
                        elem.attrib["id"] = CHANNELS[cid]["original"]
                        kept.add(cid)

                        logo = CHANNELS[cid]["logo"]
                        if logo:
                            for i in elem.findall("icon"):
                                elem.remove(i)
                            icon = ET.Element("icon")
                            icon.set("src", logo)
                            elem.append(icon)

                        out.write(ET.tostring(elem, encoding="utf-8") + b"\n")

                    elem.clear()

                # ---------- PROGRAMME (NEXT 24 HOURS ONLY) ----------
                elif elem.tag == "programme":
                    raw_id = elem.attrib.get("channel", "")
                    cid = clean_id(raw_id)

                    if cid in kept:
                        start_dt = parse_xmltv_time(elem.attrib.get("start"))
                        stop_dt = parse_xmltv_time(elem.attrib.get("stop"))

                        if start_dt is not None and start_dt < cutoff_utc and (stop_dt is None or stop_dt > now_utc):
                            elem.attrib["channel"] = CHANNELS[cid]["original"]
                            out.write(ET.tostring(elem, encoding="utf-8") + b"\n")
                            programmes += 1
                        else:
                            skipped_time += 1

                    elem.clear()

        out.write(b"</tv>\n")

    # ---------- COMPRESS ----------
    with open(OUTPUT_XML, "rb") as fi, gzip.open(OUTPUT_GZ, "wb") as fo:
        fo.writelines(fi)

    print("DONE")
    print("Window UTC:", now_utc.isoformat(), "->", cutoff_utc.isoformat())
    print("Channels :", len(kept))
    print("Programmes kept (24h):", programmes)
    print("Programmes skipped (outside 24h):", skipped_time)


# ==============================
# RUN
# ==============================

if __name__ == "__main__":
    main()
