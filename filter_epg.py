import gzip
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

SOURCE_GZ = "epg_ripper_ALL_SOURCES1.gz"
OUTPUT_XML = "filtered_epg.xml"
OUTPUT_GZ = "filtered_epg.xml.gz"
HOURS = 24

SUFFIXES = (".in", ".uk", ".hk", ".us", ".us2", ".au", ".za", ".al", ".pl", ".no", ".my", ".ie")

CHANNELS_TEXT = """
9x.jalwa.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9X_Jalwa.png

9x.jhakaas.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9x_Jhakaas.png

9x.tashan.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9X_Tashan.png

9xm.in https://jiotv.catchup.cdn.jio.com/dare_images/images/9XM.png

aaj.tak.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Aaj_Tak.png

and.flix.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Flix_HD.png

and.pictures.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/AndPicturesHD.png

and.prive.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_Prive_HD.png

and.tv.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/And_TV_HD.png

and.xplorhd.in https://static.wikia.nocookie.net/logopedia/images/1/1f/%26xplor_HD_%282025%29.svg/revision/latest?cb=20250608131144

animal.planet.hd.world.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Animal_Planet_HD.png

astro.cricket.in http://greenpa1.com/astrocricket.png

b4u.kadak.in https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Kadak.png

b4u.movies.in https://jiotv.catchup.cdn.jio.com/dare_images/images/b4u_movies.png

b4u.music.in https://jiotv.catchup.cdn.jio.com/dare_images/images/B4U_Music.png

baby.tv.english.(gb,en).in https://upload.wikimedia.org/wikipedia/pt/c/ca/Baby_TV.png

big.magic.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Big_Magic.png

bollywood.hd.in https://i.imgur.com/scDKOLS.png

cartoon.network.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Cartoon_Network_Hindi.png

cn.hd+.english.in https://www.lyngsat.com/logo/tv/cc/cartoon-network-us.svg

colors.cineplex.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Color_Cineplex_HD.png

colors.cineplex.superhits.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Cineplex.png

colors.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/ColorsHD.png

colors.infinity.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Infinity_HD.png

colors.rishtey.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Rishtey.png

colors.super.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Colors_Super.png

dangal.2.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Dangal_2.png

dangal.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Dangal.png

dd.sports.in https://jiotv.catchup.cdn.jio.com/dare_images/images/DD_Sports.png

discovery.hd.world.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_HD_World.png

discovery.kids.in https://ltsk-cdn.s3.eu-west-1.amazonaws.com/jumpstart/Temp_Live/cdn/HLS/Channel/transparentImages/Discovery%20Kids.png

discovery.science.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Science.png

discovery.turbo.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Discovery_Turbo.png

disney.channel.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Disney_Channel.png

disney.junior.in https://www.dsmart.com.tr/api/v1/public/images/kanallar/disneyjr.png

eurosports.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Dsports_HD.png

food.food.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Food_Food.png

foxcricket.in http://greenpa1.com/fox.png

goldmines.in https://www.lyngsat.com/logo/tv/gg/goldmines-bollywood-in.png

haryana.beats.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Haryana_Beats.png

history.tv18.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/History_HD.png

hungama.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Hungama.png

india.tv.in https://jiotv.catchup.cdn.jio.com/dare_images/images/India_TV.png

mastiii.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Mastiii.png

mn+.hd.in https://ltsk-cdn.s3.eu-west-1.amazonaws.com/jumpstart/Temp_Live/cdn/HLS/Channel/transparentImages/MNPlusHD.png

mnx.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Movies_Now2.png

movies.now.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Movies_Now_HD.png

movies.now.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Movies_Now_HD.png

mtv.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/MTV_HD_Plus.png

mtv.in https://jiotv.catchup.cdn.jio.com/dare_images/images/MTV.png

music.india.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Music_India.png

nat.geo.wild.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nat_Geo_Wild.png

national.geographic.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/National_Geographic.png

nick.hd+.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nick_HD+.png

nick.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nickelodeon.png

nick.jr.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Nickelodeon_Jr.png

pogo.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Pogo_Hindi.png

romedy.now.in http://logo.protv.cc/picons/logos/ASIA/ROMEDY-NOW.png

sab.hd.in https://www.sonypicturesnetworks.com/images/logos/SONY%20SAB%20HD_WHITE.png

set.hd.in https://www.sonypicturesnetworks.com/images/logos/SET-LOGO-HD.png

showbox.in https://xstreamcp-assets-msp.streamready.in/assets/LIVETV/LIVECHANNEL/LIVETV_LIVETVCHANNEL_SHOWBOX/images/LOGO_HD/image.png

sky.sports.cricket.hd.ie http://one-iptv.com/imageslogo/SkySportsCricket.uk.png

skysp.cricket.in http://one-iptv.com/imageslogo/SkySportsCricket.uk.png

sonic.nickelodeon.in https://jiotv.catchup.cdn.jio.com/dare_images/images/sonic_Hindi.png

sony.bbc.earth.hd.in https://www.sonypicturesnetworks.com/images/logos/SBBCE_LOGO_NEW_PNG.png

sony.max.1.in https://www.sonypicturesnetworks.com/images/logos/Sony_MAX.png

sony.max.2.in https://www.sonypicturesnetworks.com/images/logos/Sony_MAX2.png

sony.max.hd.in https://www.sonypicturesnetworks.com/images/logos/Sony_MAX-HD_WHITE.png

sony.pal.in https://www.sonypicturesnetworks.com/images/logos/SONY%20PAL.png

sony.pix.hd.in https://www.sonypicturesnetworks.com/images/logos/PIX%20HD_WHITE.png

sony.sab.in https://www.sonypicturesnetworks.com/images/logos/SONY%20SAB%20SD.png

sony.sports.ten.1.hd.in https://www.sonypicturesnetworks.com/images/logos/SONY_SportsTen1_HD_Logo_CLR.png

sony.sports.ten.2.hd.in https://www.sonypicturesnetworks.com/images/logos/SONY_SportsTen2_HD_Logo_CLR.png

sony.sports.ten.3.hd.in https://www.sonypicturesnetworks.com/images/logos/Sony_Sports_Ten_3_Hindi_HD.png

sony.sports.ten.5.hd.in https://www.sonypicturesnetworks.com/images/logos/SONY_SportsTen5_HD_Logo_CLR.png

sony.wah.in https://www.sonypicturesnetworks.com/images/logos/Sony_WAH.png

sony.yay.in https://www.sonypicturesnetworks.com/images/logos/SONY%20YAY.png

sports.18.2.in http://greenpa1.com/ssh2.png

star.bharat.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Bharat_HD.png

star.gold.2.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Gold_2.png

star.gold.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Gold_HD.png

star.gold.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Gold.png

star.gold.romance.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Gold_Romance.png

star.gold.select.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Gold_Select.png

star.gold.thrills.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Gold_Thrills.png

star.life.in https://upload.wikimedia.org/wikipedia/commons/6/63/Star_Life_%28India%29.svg

star.movies.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Movies_HD.png

star.movies.select.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Movies_Select.png

star.plus.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Plus_HD.png

star.sports.1.hd.hindi.in https://img.media.jio.com/tvpimages/5/6/301982_1749665314605_l_medium.jpg

star.sports.1.hd.in https://img10.hotstar.com/image/upload/sources/r1/cms/prod/7433/567433-h

star.sports.2.hd.in https://i.ibb.co/x8739M8d/SS2HD.jpg

star.sports.2.hindi.hd.in https://i.ibb.co/YBMBDWtd/SS2HD-HINDI.jpg

star.sports.3.in http://greenpa1.com/ss3.png

star.sports.first.in https://i.ibb.co/FV8KN54/images-1.png

star.sports.khel.in https://i.ibb.co/YVrrBGT/khel.jpg

star.sports.select.1.hd.in https://img.media.jio.com/tvpimages/13/82/301994_1749664069587_l_medium.jpg

star.sports.select.2.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Sports_Select_HD_2.png

star.utsav.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Utsav.png

star.utsav.movies.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Star_Utsav_Movies.png

supersport.school.hd.in http://greenpa1.com/ssc.png

the.q.india.in https://jiotv.catchup.cdn.jio.com/dare_images/images/TheQIndia.png

tlc.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/TLC_HD_World.png

travelxp.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Travel_XP_HD.png

tv9.kannada.in https://d2jo35ozacw6sq.cloudfront.net/wp-content/themes/tv9kannada/images/Tv9-Kannada-57x57.png

tv9.marathi.in https://ltsk-cdn.s3.eu-west-1.amazonaws.com/jumpstart/Temp_Live/cdn/HLS/Channel/transparentImages/TV9%20Marathi1.png

vh1.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/VH1.png

willow.cricket.hd.in https://static.epg.best/us/WillowCricket.us.png

willow.xtra.in http://greenpa1.com/willowxtra.png

zee.action.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Action.png

zee.anmol.cinema.2.in https://dvdh7g0f0hwck.cloudfront.net/assets/images/channel/AnmolCinema2_Transparent_49fbb3ad-ca3c-4e37-9746-e826fcb521ee.png

zee.anmol.cinema.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Anmol_Cinema.png

zee.anmol.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Anmol.png

zee.bollywood.in https://i.imgur.com/yQm0vdC.png

zee.cinema.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/ZeeCinemaHD.png

zee.classic.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zee_Classic.png

zee.tv.hd.in https://jiotv.catchup.cdn.jio.com/dare_images/images/ZeeTVHD.png

zing.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zing.png

zoom.in https://jiotv.catchup.cdn.jio.com/dare_images/images/Zoom.png
"""


def clean_id(cid: str) -> str:
    cid = cid.strip().lower()
    for suf in SUFFIXES:
        if cid.endswith(suf):
            return cid[: -len(suf)]
    return cid


def parse_xmltv_time(ts: str):
    ts = ts.strip().replace(" ", "")
    if len(ts) >= 19 and ts[14] in "+-":
        return datetime.strptime(ts[:19], "%Y%m%d%H%M%S%z")
    if len(ts) >= 14:
        return datetime.strptime(ts[:14], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    return None


CHANNELS = {}
for line in CHANNELS_TEXT.splitlines():
    parts = line.strip().split(None, 1)
    if len(parts) == 2:
        CHANNELS[clean_id(parts[0])] = parts[1].strip()


def main():
    now = datetime.now(timezone.utc)
    cutoff = now + timedelta(hours=HOURS)

    with gzip.open(SOURCE_GZ, "rb") as f:
        root = ET.parse(f).getroot()

    out = ET.Element("tv", {
        "generator-info-name": "filtered_epg",
        "date": now.strftime("%Y%m%d%H%M%S +0000"),
    })

    matched = set()
    for ch in root.findall("channel"):
        cid = clean_id(ch.get("id", ""))
        if cid in CHANNELS:
            matched.add(cid)
            for icon in ch.findall("icon"):
                ch.remove(icon)
            ET.SubElement(ch, "icon", {"src": CHANNELS[cid]})
            out.append(ch)

    prog_count = 0
    for prog in root.findall("programme"):
        if clean_id(prog.get("channel", "")) not in matched:
            continue
        start = parse_xmltv_time(prog.get("start", ""))
        stop = parse_xmltv_time(prog.get("stop", ""))
        if start and stop and stop > now and start < cutoff:
            out.append(prog)
            prog_count += 1

    tree = ET.ElementTree(out)
    ET.indent(tree, space="  ")
    tree.write(OUTPUT_XML, encoding="utf-8", xml_declaration=True)

    with open(OUTPUT_XML, "rb") as fin, gzip.open(OUTPUT_GZ, "wb") as fout:
        fout.write(fin.read())

    missing = sorted(set(CHANNELS) - matched)
    print(f"Done: {len(matched)}/{len(CHANNELS)} channels, {prog_count} programmes ({HOURS}h) -> {OUTPUT_GZ}")
    if missing:
        print(f"Missing ({len(missing)}): {', '.join(missing)}")


if __name__ == "__main__":
    main()
