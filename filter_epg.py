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
9x.jalwa.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9X_Jalwa.png

9x.jhakaas.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9x_Jhakaas.png

9xm.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9XM.png

9x.tashan.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9X_Tashan.png

aaj.tak.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Aaj_Tak.png

and.flix.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Flix_HD.png

and.pictures.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Pictures_HD.png

And.Prive.HD.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Prive_HD.png

and.tv.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_TV_HD.png

and.xplorhd.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_SYMANDXPLOR_HD/images/LOGO_HD/LOGO_HD_image.png

animal.planet.hd.world.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Animal_Planet_HD.png

b4u.kadak.in https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Kadak.png

b4u.movies.in https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Movies.png

b4u.music.in https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Music.png

big.magic.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Big_Magic.png

cartoon.network.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Cartoon_Network_Hindi.png

cn.hd+.english.in https://jiotv.catchup.cdn.jio.com/dare_images/images/CN_HD_English.png

Colors.Cineplex.HD.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Color_Cineplex_HD.png

colors.cineplex.superhits.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Rishtey_Cineplex.png

colors.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_HD.png

colors.infinity.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Infinity_HD.png

colors.rishtey.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Rishtey.png

colors.super.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Super.png

dangal.2.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_DANGAL_2/images/LOGO_HD/image.png

dangal.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Dangal.png

dd.sports.in https://jiotv.catchup.cdn.jio.com/dare_images/images/DD_Sports.png

dhoom.music.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_DHOOM_MUSIC/images/LOGO_HD/image.png

discovery.hd.world.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_HD_World.png

discovery.kids.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Kids_2.png

discovery.science.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Science.png

discovery.turbo.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Turbo.png

disney.channel.in https://jiotvimages.cdn.jio.com/dare_images/images/Disney_Channel.png

disney.junior.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_DISNEY_JUNIOR/images/LOGO_HD/image.png

eurosports.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Dsports_HD.png

food.food.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Food_Food.png

history.tv18.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/History_HD.png

hungama.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_HUNGAMA/images/LOGO_HD/image.png

india.tv.in https://jiotv.catchup.cdn.jio.com/dare_images/images/India_TV.png

Sony.Max.HD.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Max_HD.png

mn+.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/MNPLUS.png

mnx.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Movies_Now2_HD.png

movies.now.in https://jiotvimages.cdn.jio.com/dare_images/images/Movies_Now_HD.png

Movies.Now.HD.in https://jiotvimages.cdn.jio.com/dare_images/images/Movies_Now_HD.png

mtv.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/MTV_HD_Plus.png

mtv.in https://jiotv.catchup.cdn.jio.com/dare_images/images/MTV.png

nat.geo.wild.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Nat_Geo_Wild_HD.png

national.geographic.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/National_Geographic_HD.png

nick.hd+.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_HD_Plus.png

nick.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_Hindi.png

nick.jr.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_Junior.png

pogo.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Pogo_Hindi.png

romedy.now.in https://jiotvimages.cdn.jio.com/dare_images/images/Romedy_Now_HD.png

sab.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_SAB_HD.png

set.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_HD.png

showbox.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_SHOWBOX/images/LOGO_HD/image.png

sonic.nickelodeon.in https://jiotv.catchup.cdn.jio.com/dare_images/images/sonic_Hindi.png

sony.bbc.earth.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_BBC_Earth_HD.png

sony.max.1.in https://jiotvimages.cdn.jio.com/dare_images/images/Sony_Max_SD.png

sony.max.2.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_MAX2.png

sony.pal.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Pal.png

sony.pix.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Pix_HD.png

sony.sab.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_SAB.png

sony.sports.ten.1.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Ten_HD.png

sony.sports.ten.2.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Ten2_HD.png

sony.sports.ten.3.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Ten3_HD.png

sony.sports.ten.5.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Six_HD.png

sony.wah.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Wah.png

sony.yay.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sony_Yay_Hindi.png

star.bharat.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Bharat_HD.png

Star.Gold.2.HD.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_2_HD.png

star.gold.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold.png

star.gold.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_HD.png

star.gold.romance.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_Romance.png

star.gold.select.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_Select_HD.png

star.gold.thrills.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Gold_Thrills.png

star.movies.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Movies_HD.png

star.movies.select.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Movies_Select_HD.png

star.plus.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Plus_HD.png

star.sports.1.hd.hindi.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_1.png

star.sports.1.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_1.png

star.sports.2.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_2.png

star.sports.2.hindi.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Sports18_1_HD.png

star.sports.3.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_STAR_SPORTS_3/images/LOGO_HD/image.png

star.sports.first.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_STAR_SPORTS_FIRST/images/LOGO_HD/LOGO_HD_image.png

star.sports.khel.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sports18_Khel.png

star.sports.select.1.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_Select_1.png

star.sports.select.2.hd.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Sports_Select_2.png

star.utsav.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Utsav.png

star.utsav.movies.in https://jiotvimages.cdn.jio.com/dare_images/images/Star_Utsav_Movies.png

tlc.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/TLC_HD_World.png

Travelxp.HD.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Travel_XP_HD.png

tv9.kannada.in https://jiotv.catchup.cdn.jio.com/dare_images/images/TV9_Karnataka.png

tv9.marathi.in https://jiotv.catchup.cdn.jio.com/dare_images/images/TV9_Maharashtra.png

zee.action.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Action.png

zee.anmol.cinema.2.in https://jiotvimages.cdn.jio.com/dare_images/images/Zee_Ganga.png

zee.anmol.cinema.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Anmol_Cinema.png

zee.anmol.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Anmol.png

zee.bollywood.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Classic.png

zee.cinema.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Cinema_HD.png

zee.classic.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Classic_SD.png

zee.tv.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_TV_HD.png

zing.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zing.png

zoom.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zoom.png

skysp.cricket.in https://media.info/i/lf/0/1507600280/1134.png

astro.cricket.in https://i.ibb.co/TgcnKsz/Astro-Cricket.png

Astro.Cricket.my https://i.ibb.co/TgcnKsz/Astro-Cricket.png

foxcricket.in https://upload.wikimedia.org/wikipedia/en/f/f4/Fox_Cricket_Logo.png

willow.cricket.hd.in https://static.epg.best/us/WillowCricket.us.png

willow.xtra.in https://raw.githubusercontent.com/tv-logo/tv-logos/main/countries/united-states/willow-xtra-us.png

supersport.school.hd.in http://billu.xyz/logos2/supersports_cricket.jpg

mastiii.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Mastiii.png

music.india.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Music_India.png

baby.tv.english.(gb,en).in https://upload.wikimedia.org/wikipedia/pt/c/ca/Baby_TV.png

star.life.in https://upload.wikimedia.org/wikipedia/commons/6/63/Star_Life_%28India%29.svg

the.q.india.in https://jiotv.catchup.cdn.jio.com/dare_images/images/TheQIndia.png

goldmines.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_GOLDMINES/images/LOGO_HD/image.png

haryana.beats.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Haryana_Beats.png

vh1.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/VH1_HD.png

bollywood.hd.in https://i.imgur.com/scDKOLS.png

sports.18.2.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Sports18_Khel.png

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
