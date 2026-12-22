import os
import urllib.parse
import psycopg2
from dotenv import load_dotenv

load_dotenv(".env", override=True)
load_dotenv("/opt/gameradiodb/.env")
load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
AMAZON_TAG = (os.getenv("AMAZON_PARTNER_TAG") or "gameradiodb-20").strip()


def amz_search(query: str) -> str:
    params = {"k": query, "i": "popular"}
    if AMAZON_TAG:
        params["tag"] = AMAZON_TAG
    return f"https://www.amazon.com/s?{urllib.parse.urlencode(params)}"


# (game_slug, collection_slug, format, label, catalog_number, release_year, amazon_asin, query)
RELEASES = [
    ("bioshock", "bioshock-soundtrack", "Vinyl LP", "2K Games", "2K-BS1-LP", 2016, None, "BioShock Official Soundtrack Vinyl LP"),
    ("castlevania-symphony-of-the-night", "castlevania-sotn-soundtrack", "Vinyl LP", "Mondo", "MOND-137", 2018, None, "Castlevania Symphony of the Night Mondo Vinyl LP"),
    ("chrono-trigger", "chrono-trigger-original-soundtrack", "CD Box Set", "Square Enix Music", "SQEX-10167-9", 2009, None, "Chrono Trigger Original Soundtrack CD Box Set"),
    ("chrono-trigger", "chrono-trigger-original-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10724-5", 2019, None, "Chrono Trigger Orchestral Arrangement Vinyl LP"),
    ("cuphead", "cuphead-original-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8071", 2017, None, "Cuphead 4xLP Deluxe Vinyl Soundtrack iam8bit"),
    ("cyberpunk-2077", "cyberpunk-2077-soundtrack", "Vinyl LP", "Milan Records", "19658845461", 2023, None, "Cyberpunk 2077 Original Score Vinyl LP"),
    ("death-stranding", "death-stranding-timefall-soundtrack", "Vinyl LP", "Mondo", "MOND-182", 2020, None, "Death Stranding Original Video Game Score Mondo Vinyl"),
    ("donkey-kong-country", "donkey-kong-country-soundtrack", "Vinyl LP", "Jammin' Sam Miller / Musique pour la Danse", "MPD-029", 2021, None, "Donkey Kong Country Recreated Vinyl LP"),
    ("doom-2016", "doom-2016-original-game-soundtrack", "Vinyl LP", "Laced Records", "LMLP013", 2018, None, "DOOM 2016 Original Game Soundtrack Vinyl Laced Records"),
    ("doom-2016", "doom-2016-original-game-soundtrack", "CD Box Set", "Laced Records", "LMCD014", 2018, None, "DOOM 2016 Double CD Soundtrack Laced Records"),
    ("fallout-3", "featured-selections-from-the-fallout-3-soundtrack", "Vinyl LP", "Spacelab9", "SL9-2016-1", 2015, None, "Fallout 3 Original Game Soundtrack Vinyl Spacelab9"),
    ("fallout-4", "diamond-city-radio-fallout-4", "Vinyl LP", "Spacelab9", "SL9-2031-1", 2016, None, "Fallout 4 Deluxe Vinyl Soundtrack Box Set Spacelab9"),
    ("fallout-new-vegas", "fallout-new-vegas-soundtrack", "Vinyl LP", "Bethesda / Spacelab9", "SL9-2090-1", 2021, None, "Fallout New Vegas Soundtrack Vinyl"),
    ("final-fantasy-vii", "final-fantasy-vii-original-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10726-7", 2020, None, "Final Fantasy VII Remake and Original Vinyl LP Square Enix"),
    ("final-fantasy-vii", "final-fantasy-vii-original-soundtrack", "CD Box Set", "Square Enix Music", "SQEX-10001-4", 2004, None, "Final Fantasy VII Original Soundtrack 4CD Box Set"),
    ("grand-theft-auto-iv", "vladivostok-fm-gta-iv", "CD Box Set", "Rockstar Games", "RSTAR-GTA4-CD", 2008, None, "The Music of Grand Theft Auto IV Soundtrack CD"),
    ("grand-theft-auto-san-andreas", "grand-theft-auto-san-andreas-soundtrack", "CD Box Set", "Interscope Records", "B0003766-02", 2004, None, "Grand Theft Auto San Andreas Official Soundtrack Box Set"),
    ("grand-theft-auto-v", "grand-theft-auto-v-soundtrack", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0018LP", 2014, None, "The Music of Grand Theft Auto V Limited Edition Vinyl Box Set"),
    ("grand-theft-auto-vice-city", "flash-fm-vice-city", "CD Box Set", "Epic Records", "E7K 87039", 2002, None, "Grand Theft Auto Vice City Official Soundtrack Box Set"),
    ("halo-combat-evolved", "halo-combat-evolved-soundtrack", "Vinyl LP", "Sumthing Else Music Works", "SE-3012-1", 2012, None, "Halo Combat Evolved Anniversary Original Soundtrack Vinyl"),
    ("hollow-knight", "hollow-knight-original-soundtrack", "Vinyl LP", "Ghost Ramp / Fangamer", "GR-026", 2018, None, "Hollow Knight Official Soundtrack 2xLP Picture Disc Vinyl"),
    ("hotline-miami", "hotline-miami-soundtrack", "Vinyl LP", "Laced Records", "LMLP001", 2016, None, "Hotline Miami Official Soundtrack 3xLP Vinyl Laced Records"),
    ("hotline-miami-2-wrong-number", "hotline-miami-2-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8011", 2015, None, "Hotline Miami 2 Wrong Number 3xLP Vinyl iam8bit"),
    ("jet-set-radio", "jet-set-radio-pirate-broadcast", "Vinyl LP", "Data Discs", "DATA-031", 2022, None, "Jet Set Radio Original Soundtrack Vinyl Data Discs"),
    ("katamari-damacy", "katamari-fortissimo-damacy", "Vinyl LP", "Mondo", "MOND-117", 2018, None, "Katamari Damacy Original Video Game Soundtrack Mondo 2xLP"),
    ("metal-gear-solid-3-snake-eater", "metal-gear-solid-3-soundtrack", "Vinyl LP", "Mondo", "MOND-168", 2019, None, "Metal Gear Solid 3 Snake Eater Mondo Vinyl"),
    ("metal-gear-solid-v-the-phantom-pain", "metal-gear-solid-v-the-phantom-pain-soundtrack", "CD Box Set", "Konami Digital Entertainment", "GFCA-393-4", 2015, None, "Metal Gear Solid V The Phantom Pain Original Soundtrack CD"),
    ("nier-automata", "nier-automata-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10614-5", 2017, None, "NieR Automata Original Soundtrack Vinyl Box Set Square Enix"),
    ("persona-3-reload", "persona-3-reload-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8265", 2024, None, "Persona 3 Reload 4xLP Vinyl Soundtrack iam8bit"),
    ("persona-4-golden", "persona-4-golden-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8150", 2021, None, "Persona 4 Golden 4xLP Vinyl Soundtrack iam8bit"),
    ("persona-5", "persona-5-original-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8066", 2017, None, "Persona 5 4xLP Essential Edition Vinyl Soundtrack iam8bit"),
    ("red-dead-redemption-2", "the-music-of-red-dead-redemption-2", "Vinyl LP", "Lakeshore Records", "LKS35611", 2019, None, "The Music of Red Dead Redemption 2 Original Soundtrack Vinyl LP"),
    ("red-dead-redemption-2", "the-music-of-red-dead-redemption-2", "CD Box Set", "Lakeshore Records", "LKS35612", 2019, None, "The Music of Red Dead Redemption 2 Original Soundtrack CD"),
    ("silent-hill-2", "silent-hill-2-soundtrack", "Vinyl LP", "Mondo", "MOND-150", 2019, None, "Silent Hill 2 Original Video Game Soundtrack Mondo 2xLP"),
    ("streets-of-rage-2", "streets-of-rage-2-ym2612-ost", "Vinyl LP", "Data Discs", "DATA-003", 2016, None, "Streets of Rage 2 Original Soundtrack Vinyl Data Discs"),
    ("super-mario-galaxy", "super-mario-galaxy-soundtrack", "CD Box Set", "Club Nintendo / Nintendo", "CN-SMG-2CD", 2008, None, "Super Mario Galaxy Original Soundtrack Platinum Edition 2CD"),
    ("the-elder-scrolls-v-skyrim", "skyrim-original-game-soundtrack", "Vinyl LP", "Spacelab9", "SL9-2037-1", 2017, None, "The Elder Scrolls V Skyrim Ultimate Edition 4xLP Vinyl Box Set"),
    ("the-elder-scrolls-v-skyrim", "skyrim-original-game-soundtrack", "Cassette", "Spacelab9", "SL9-2055-4", 2019, None, "The Elder Scrolls V Skyrim Atmospheres Cassette"),
    ("the-last-of-us", "the-last-of-us-soundtrack", "Vinyl LP", "Mondo", "MOND-046", 2015, None, "The Last of Us Original Score 4xLP Vinyl Box Set Mondo"),
    ("the-legend-of-zelda-ocarina-of-time", "ocarina-of-time-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8053", 2017, None, "Hero of Time Music from The Legend of Zelda Ocarina of Time Vinyl"),
    ("the-witcher-3-wild-hunt", "the-witcher-3-wild-hunt-soundtrack", "Vinyl LP", "Spacelab9", "SL9-2044-1", 2017, None, "The Witcher 3 Wild Hunt Original Game Soundtrack 4xLP Vinyl"),
    ("undertale", "undertale-soundtrack", "Vinyl LP", "iam8bit / Fangamer", "8BIT-8052", 2016, None, "Undertale Complete Soundtrack 2xLP Vinyl Fangamer"),
    ("hades", "hades-original-soundtrack", "Vinyl LP", "iam8bit / Supergiant Games", "8BIT-8150", 2021, None, "Hades Original Soundtrack 4xLP Vinyl Box Set iam8bit"),
    ("celeste", "celeste-original-soundtrack", "Vinyl LP", "Ship to Shore PhonoCo.", "STS-034", 2018, None, "Celeste Original Soundtrack 2xLP Vinyl Lena Raine"),
    ("tetris-effect", "tetris-effect-soundtrack", "Vinyl LP", "Limited Run Games", "LRG-V012", 2020, None, "Tetris Effect Original Soundtrack Vinyl Hydelic"),
    ("persona-5-royal", "persona-5-royal-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8145", 2021, None, "Persona 5 Royal 3xLP Vinyl Soundtrack iam8bit"),
    ("grand-theft-auto-san-andreas", "k-dst-san-andreas", "CD Box Set", "Interscope Records", "B0003771-02", 2004, None, "Grand Theft Auto San Andreas Official Soundtrack Box Set CD"),
    ("fallout-new-vegas", "radio-new-vegas", "Vinyl LP", "Spacelab9", "SL9-2041", 2019, None, "Fallout New Vegas Soundtrack Vinyl LP"),
    ("cyberpunk-2077", "body-heat-radio-cyberpunk-2077", "Vinyl LP", "Lakeshore Records", "LKS36252", 2023, None, "Cyberpunk 2077 Radio Vol 1 2 Vinyl LP"),
    ("rocket-league", "rocket-league-monstercat-vol-1", "Vinyl LP", "iam8bit / Monstercat", "8BIT-8095", 2018, None, "Rocket League x Monstercat Vinyl Soundtrack"),
    ("the-elder-scrolls-v-skyrim", "skyrim-original-game-soundtrack", "Vinyl LP", "Spacelab9", "SL9-2030", 2017, None, "The Elder Scrolls V Skyrim Ultimate Edition 4xLP Vinyl Box Set"),
    ("the-elder-scrolls-v-skyrim", "skyrim-original-game-soundtrack", "CD Box Set", "DirectSong", "DS-SKYRIM-4CD", 2011, None, "The Elder Scrolls V Skyrim 4 CD Soundtrack Jeremy Soule"),
    ("undertale", "undertale-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8053", 2016, None, "Undertale Complete Soundtrack 5xLP Vinyl Box Set Toby Fox"),
    ("minecraft", "minecraft-volume-alpha", "Vinyl LP", "Ghostly International", "GI-243LP", 2015, None, "Minecraft Volume Alpha Vinyl LP C418 Ghostly"),
    ("cuphead", "cuphead-original-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8082", 2019, None, "Cuphead Original Soundtrack 4xLP Vinyl Deluxe Box Set"),
    ("doom-2016", "doom-2016-original-soundtrack", "Vinyl LP", "Laced Records", "LMLP008", 2018, None, "DOOM 2016 Original Game Soundtrack 4xLP Vinyl Mick Gordon"),
    ("doom-2016", "doom-2016-original-soundtrack", "CD Box Set", "Laced Records", "LMCD008", 2018, None, "DOOM 2016 Original Game Soundtrack Double CD Mick Gordon"),
    ("fallout-3", "galaxy-news-radio-fallout-3", "Vinyl LP", "Spacelab9", "SL9-2015", 2015, None, "Fallout 3 Original Game Soundtrack Vinyl Box Set Spacelab9"),
    ("chrono-cross", "chrono-cross-original-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10742-3", 2020, None, "Chrono Cross Revival Disc Vinyl LP Yasunori Mitsuda"),
    ("chrono-cross", "chrono-cross-original-soundtrack", "CD Box Set", "Square Enix Music", "SQEX-10065-7", 2005, None, "Chrono Cross Original Soundtrack 3CD Box Set"),
    ("silent-hill-3", "silent-hill-3-original-soundtrack", "Vinyl LP", "Mondo", "MOND-215", 2021, None, "Silent Hill 3 Original Video Game Soundtrack 2xLP Mondo"),
    ("bloodborne", "bloodborne-original-soundtrack", "Vinyl LP", "Laced Records", "LMLP033", 2019, None, "Bloodborne Original Soundtrack 2xLP Vinyl Laced Records"),
    ("elden-ring", "elden-ring-original-soundtrack", "Vinyl LP", "Bandai Namco Entertainment", "BNE-ER-8LP", 2022, None, "Elden Ring The Vinyl Collection 8xLP Box Set"),
    ("elden-ring", "elden-ring-original-soundtrack", "CD Box Set", "Bandai Namco Entertainment", "BNE-ER-CD", 2022, None, "Elden Ring Official Original Soundtrack CD"),
    ("cyberpunk-2077", "89-7-growl-fm-cyberpunk-2077", "Vinyl LP", "Milan Records", "19658869211", 2024, None, "Cyberpunk 2077 Phantom Liberty Original Score Vinyl LP"),
    ("grand-theft-auto-san-andreas", "radio-los-santos-san-andreas", "CD Box Set", "Interscope Records", "B0003766-02", 2004, None, "Grand Theft Auto San Andreas Official Soundtrack Box Set"),
    ("fallout-new-vegas", "mojave-music-radio", "Vinyl LP", "Spacelab9", "SL9-2090-1", 2021, None, "Fallout New Vegas Soundtrack Vinyl LP"),
    ("final-fantasy-x", "final-fantasy-x-original-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10750-1", 2020, None, "Final Fantasy X Vinyl LP Picture Disc Square Enix"),
    ("final-fantasy-x", "final-fantasy-x-original-soundtrack", "CD Box Set", "Square Enix Music", "SQEX-10013-6", 2004, None, "Final Fantasy X Original Soundtrack 4CD Box Set"),
    ("shadow-of-the-colossus", "shadow-of-the-colossus-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8077", 2018, None, "Shadow of the Colossus 2xLP Vinyl Soundtrack iam8bit"),
    ("nier-replicant", "nier-replicant-original-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10855-8", 2021, None, "NieR Replicant ver.1.22474487139 Vinyl LP Box Set"),
    ("nier-replicant", "nier-replicant-original-soundtrack", "CD Box Set", "Square Enix Music", "SQEX-10852-4", 2021, None, "NieR Replicant ver.1.22474487139 Original Soundtrack 3CD"),
    ("metal-gear-solid-2-sons-of-liberty", "metal-gear-solid-2-soundtrack", "Vinyl LP", "Mondo", "MOND-248", 2022, None, "Metal Gear Solid 2 Sons of Liberty Original Soundtrack Vinyl Mondo"),
    ("the-legend-of-zelda-breath-of-the-wild", "breath-of-the-wild-soundtrack", "CD Box Set", "Nippon Columbia", "COCX-40308-12", 2018, None, "The Legend of Zelda Breath of the Wild Original Soundtrack 5CD"),
    ("grand-theft-auto-v", "west-coast-classics-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0018LP-WCC", 2014, None, "The Music of Grand Theft Auto V Vinyl Box Set"),
    ("grand-theft-auto-v", "los-santos-rock-radio-gta-v", "CD Box Set", "Mass Appeal / Rockstar Games", "MSAP0018CD", 2014, None, "The Music of Grand Theft Auto V 3CD Box Set"),
    ("persona-3-fes", "persona-3-fes-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8155", 2022, None, "Persona 3 Portable and FES Vinyl Soundtrack iam8bit"),
    ("persona-3-fes", "persona-3-fes-soundtrack", "CD Box Set", "Aniplex / Atlus", "SVWC-7464", 2007, None, "Persona 3 FES Original Soundtrack CD Shoji Meguro"),
    ("far-cry-5", "hope-county-cult-radio-far-cry-5", "Vinyl LP", "Mondo", "MOND-142", 2018, None, "Far Cry 5 Original Game Soundtrack Mondo 3xLP Vinyl"),
    ("far-cry-5", "hope-county-cult-radio-far-cry-5", "CD Box Set", "Ubisoft Music", "UBI-FC5-CD", 2018, None, "Far Cry 5 Original Game Soundtrack CD Dan Romer"),
    ("grand-theft-auto-iii", "head-radio-gta-iii", "CD Box Set", "Rockstar Games", "RSTAR-GTA3-CD", 2001, None, "Grand Theft Auto III Official Soundtrack CD Head Radio"),
    ("grand-theft-auto-iii", "flashback-95-6-gta-iii", "Vinyl LP", "Rockstar Games", "RSTAR-GTA3-10TH", 2011, None, "Grand Theft Auto III 10th Anniversary Soundtrack Vinyl"),
    ("grand-theft-auto-vice-city", "espantoso-vice-city", "CD Box Set", "Epic Records", "E7K 87039-ESP", 2002, None, "Grand Theft Auto Vice City Radio Espantoso Soundtrack CD"),
    ("grand-theft-auto-vice-city", "wildstyle-vice-city", "CD Box Set", "Epic Records", "E7K 87039-WLD", 2002, None, "Grand Theft Auto Vice City Wildstyle Pirate Radio Soundtrack CD"),
    ("grand-theft-auto-san-andreas", "k-rose-san-andreas", "CD Box Set", "Interscope Records", "B0003766-KR", 2004, None, "Grand Theft Auto San Andreas K-Rose Official Soundtrack CD"),
    ("the-elder-scrolls-iv-oblivion", "oblivion-original-soundtrack", "Vinyl LP", "Spacelab9 / Bethesda", "SL9-2088", 2022, None, "The Elder Scrolls IV Oblivion Original Soundtrack Vinyl Box Set"),
    ("the-elder-scrolls-iv-oblivion", "oblivion-original-soundtrack", "CD Box Set", "DirectSong / Bethesda", "DS-OBL-CD", 2006, None, "The Elder Scrolls IV Oblivion Official Soundtrack CD Jeremy Soule"),
    ("forza-horizon-5", "horizon-pulse-forza-horizon-5", "Vinyl LP", "Hospital Records / Xbox", "NHS450LP", 2022, None, "Forza Horizon 5 Soundtrack Vinyl LP"),
    ("chrono-trigger", "chrono-trigger-yasunori-mitsuda-ost", "Vinyl LP", "Square Enix Music", "SQEX-10641-2", 2018, None, "Chrono Trigger Chrono Cross Arrangement Album Vinyl LP"),
    ("chrono-trigger", "chrono-trigger-yasunori-mitsuda-ost", "CD Box Set", "Square Enix Music", "SQEX-10167-70", 2009, None, "Chrono Trigger Original Soundtrack 3CD Box Set Yasunori Mitsuda"),
    ("grand-theft-auto-vice-city", "emotion-98-3-vice-city", "CD Box Set", "Epic Records", "E7K 87039-EMO", 2002, None, "Grand Theft Auto Vice City Emotion 98.3 Soundtrack CD"),
    ("grand-theft-auto-san-andreas", "radio-x-san-andreas-alt", "CD Box Set", "Interscope Records", "B0003766-RX", 2004, None, "Grand Theft Auto San Andreas Radio X Official Soundtrack CD"),
    ("grand-theft-auto-iv", "liberty-rock-radio-97-8-gta-iv", "CD Box Set", "Rockstar Games", "RSTAR-GTA4-LRR", 2008, None, "The Music of Grand Theft Auto IV Liberty Rock Radio CD"),
    ("tony-hawks-pro-skater-4", "thps4-soundtrack", "Vinyl LP", "Activision / Bootleg Pressing", "THPS4-LP", 2020, None, "Tony Hawk Pro Skater 4 Soundtrack Vinyl LP"),
    ("nier-automata", "nier-automata-original-soundtrack", "Vinyl LP", "Square Enix Music", "SQEX-10614-7", 2017, None, "NieR Automata NieR Gestalt and Replicant Original Soundtrack Vinyl Box Set"),
    ("nier-automata", "nier-automata-original-soundtrack", "CD Box Set", "Square Enix Music", "SQEX-10589-91", 2017, None, "NieR Automata Original Soundtrack 3CD Box Set Keiichi Okabe"),
    ("persona-4-golden", "persona-4-golden-soundtrack", "Vinyl LP", "iam8bit", "8BIT-8133", 2021, None, "Persona 4 Golden 4xLP Vinyl Soundtrack iam8bit"),
    ("persona-4-golden", "persona-4-golden-soundtrack", "CD Box Set", "Aniplex / Atlus", "SVWC-7859", 2012, None, "Persona 4 Golden Original Soundtrack CD Shoji Meguro"),
    ("forza-horizon-4", "horizon-bass-arena-forza-horizon-4", "Vinyl LP", "Hospital Records / Xbox", "NHS345LP", 2018, None, "Forza Horizon 4 Hospital Soundtrack Vinyl LP"),
    ("grand-theft-auto-vice-city", "v-rock-vice-city", "CD Box Set", "Epic Records", "E7K 87039-VRK", 2002, None, "Grand Theft Auto Vice City V-Rock Official Soundtrack CD"),
    ("grand-theft-auto-vice-city", "wave-103-vice-city", "CD Box Set", "Epic Records", "E7K 87039-WAV", 2002, None, "Grand Theft Auto Vice City Wave 103 Official Soundtrack CD"),
    ("grand-theft-auto-v", "space-103-2-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0018LP-SPC", 2014, None, "The Music of Grand Theft Auto V Space 103.2 Vinyl LP"),
    ("the-elder-scrolls-v-skyrim", "skyrim-original-soundtrack", "Vinyl LP", "Spacelab9 / Bethesda", "SL9-2017", 2017, None, "The Elder Scrolls V Skyrim Ultimate Edition 4xLP Vinyl Box Set"),
    ("the-elder-scrolls-v-skyrim", "skyrim-original-soundtrack", "CD Box Set", "DirectSong / Bethesda", "DS-SKY-4CD", 2011, None, "The Elder Scrolls V Skyrim Original Game Soundtrack 4CD Box Set Jeremy Soule"),
    ("jet-set-radio-future", "jet-set-radio-future-ost", "CD Box Set", "Sega / Wave Master", "WM-0516", 2002, None, "Jet Set Radio Future Music Sampler Official Soundtrack CD Hideki Naganuma"),
    ("grand-theft-auto-san-andreas", "k-dst-san-andreas", "CD Box Set", "Interscope Records", "B0003766-KDST", 2004, None, "Grand Theft Auto San Andreas K-DST Official Soundtrack CD"),
    ("grand-theft-auto-san-andreas", "radio-los-santos-san-andreas", "CD Box Set", "Interscope Records", "B0003766-RLS", 2004, None, "Grand Theft Auto San Andreas Radio Los Santos Official Soundtrack CD"),
    ("grand-theft-auto-v", "west-coast-classics-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0018LP-WCC", 2014, None, "The Music of Grand Theft Auto V West Coast Classics Vinyl LP"),
    ("grand-theft-auto-vice-city", "fever-105-vice-city", "CD Box Set", "Epic Records", "E7K 87039-FEV", 2002, None, "Grand Theft Auto Vice City Fever 105 Official Soundtrack CD"),
    ("grand-theft-auto-iii", "rise-fm-gta-iii", "Vinyl LP", "Game Recordings / Rockstar Games", "GR007-RISE", 2001, None, "Grand Theft Auto III Rise FM Official Soundtrack 12 Inch Vinyl"),
    ("grand-theft-auto-iii", "msx-fm-gta-iii", "Vinyl LP", "Moving Shadow / Rockstar Games", "MSX-GTA3-LP", 2001, None, "Grand Theft Auto III MSX FM Moving Shadow Soundtrack Vinyl LP"),
    ("grand-theft-auto-iv", "the-beat-102-7-gta-iv", "CD Box Set", "Rockstar Games", "RSTAR-GTA4-BEAT", 2008, None, "The Music of Grand Theft Auto IV The Beat 102.7 Official CD"),
    ("grand-theft-auto-iv", "the-classics-104-1-gta-iv", "CD Box Set", "Rockstar Games", "RSTAR-GTA4-CLS", 2008, None, "The Music of Grand Theft Auto IV The Classics 104.1 DJ Premier CD"),
    ("grand-theft-auto-v", "flylo-fm-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0018LP-FLY", 2014, None, "The Music of Grand Theft Auto V FlyLo FM Flying Lotus Vinyl LP"),
    ("grand-theft-auto-v", "radio-mirror-park-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0018LP-RMP", 2014, None, "The Music of Grand Theft Auto V Radio Mirror Park Vinyl LP"),
    ("cyberpunk-2077", "91-9-royal-blue-radio-cyberpunk-2077", "Vinyl LP", "Milan Records / CD Projekt Red", "M2-37159-RBR", 2023, None, "Cyberpunk 2077 Radio Volume 3 Royal Blue Radio Vinyl LP"),
    ("grand-theft-auto-iii", "chatterbox-fm-gta-iii", "CD Box Set", "Game Recordings / Rockstar Games", "CTIR0001-CBX", 2001, None, "Grand Theft Auto III Chatterbox FM Lazlow Official Soundtrack CD"),
    ("grand-theft-auto-iv", "k109-the-studio-gta-iv", "CD Box Set", "Rockstar Games", "RSTAR-GTA4-K109", 2008, None, "The Music of Grand Theft Auto IV K109 The Studio Karl Lagerfeld CD"),
    ("grand-theft-auto-v", "the-lab-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0014LP-LAB", 2014, None, "The Music of Grand Theft Auto V Volume 1 Welcome to Los Santos The Lab Vinyl LP"),
    ("grand-theft-auto-v", "worldwide-fm-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0014LP-WWF", 2014, None, "The Music of Grand Theft Auto V Volume 3 Worldwide FM Gilles Peterson Vinyl LP"),
    ("grand-theft-auto-v", "blonded-los-santos-97-8-fm-gta-v", "Vinyl LP", "XL Recordings / Boys Don't Cry", "BLONDED-GTAV-LP", 2017, None, "Blonded Los Santos 97.8 FM Frank Ocean Collector Vinyl LP"),
    ("grand-theft-auto-v", "the-lowdown-91-1-gta-v", "Vinyl LP", "Mass Appeal / Rockstar Games", "MSAP0014LP-LOW", 2014, None, "The Music of Grand Theft Auto V The Lowdown 91.1 Pam Grier Vinyl LP"),
    ("cyberpunk-2077", "95-2-samizdat-radio-cyberpunk-2077", "Vinyl LP", "Milan Records / CD Projekt Red", "M2-37159-SAM", 2023, None, "Cyberpunk 2077 Radio Volume 2 95.2 Samizdat Radio Nina Kraviz Vinyl LP"),
    ("mafia-iii", "wbyu-new-bordeaux-mafia-iii", "Vinyl LP", "ABKCO / 2K Games", "018771834816", 2016, None, "Mafia III Official Soundtrack of New Bordeaux 180g 2xLP Vinyl"),
    ("mafia-ii", "empire-central-radio-mafia-ii", "CD Box Set", "2K Games", "39863-3", 2010, None, "Mafia II Official Orchestral Score Limited Edition Collector CD"),
    ("watch-dogs-2", "bay-area-hip-hop-watch-dogs-2", "Vinyl LP", "Warp Records / Ubisoft", "WARP281", 2016, None, "Hudson Mohawke DedSec Watch Dogs 2 Official 2xLP Vinyl"),
    ("fallout-3", "enclave-radio-fallout-3", "Vinyl LP", "Spacelab9 / Bethesda Softworks", "SL9-2059-1-7", 2019, None, "Fallout 3 10th Anniversary Ultimate Vinyl Edition 4xLP Box Set"),
    ("fallout-new-vegas", "black-mountain-radio-new-vegas", "Vinyl LP", "Spacelab9 / Bethesda Softworks", "SL9-FNV-LP", 2019, None, "Fallout New Vegas Mojave Wasteland Collector Vinyl LP"),
    ("forza-horizon-4", "horizon-pulse-forza-horizon-4", "Vinyl LP", "Hospital Records / Microsoft Studios", "NHS345LP", 2018, None, "Forza Horizon 4 Official Soundtrack Collector Vinyl LP"),
    ("jet-set-radio-future", "jet-set-radio-future-2024", "Vinyl LP", "Data Discs", "DATA-035", 2024, None, "Jet Set Radio Future Original Soundtrack Vinyl LP Data Discs"),
    ("burnout-paradise", "crash-fm-burnout-paradise", "CD Box Set", "EA Recordings / Criterion", "EA-BP-2008", 2008, None, "Burnout Paradise Official Soundtrack CD"),
    ("sleeping-dogs", "ninja-tune-radio-sleeping-dogs", "Vinyl LP", "Ninja Tune / Square Enix", "ZEN-SD-LP", 2012, None, "Sleeping Dogs Ninja Tune Soundtrack Vinyl LP"),
    ("sleeping-dogs", "daptone-radio-sleeping-dogs", "Vinyl LP", "Daptone Records", "DAP-030", 2012, None, "Daptone Records Soul & Funk Vinyl LP"),
    ("the-warriors-2005", "wnyg-1979-nyc-pirate-broadcast-the-warriors", "Vinyl LP", "A&M Records / Waxwork", "WW-WAR-1979", 2016, None, "The Warriors Original Motion Picture Soundtrack Vinyl LP"),
    ("the-warriors-2005", "wnyg-1979-nyc-pirate-broadcast-the-warriors", "CD Box Set", "A&M Records", "AM-CD-4761", 1998, None, "The Warriors Original Motion Picture Soundtrack CD"),
    ("crazy-taxi", "west-coast-cab-radio-crazy-taxi", "Vinyl LP", "Epitaph / Sega", "EPI-CT-LP", 2020, None, "The Offspring Americana Crazy Taxi Soundtrack Vinyl LP"),
    ("forza-horizon-4", "hospital-records-radio-forza-horizon-4", "Vinyl LP", "Hospital Records", "NHS343LP", 2018, None, "Forza Horizon 4 Hospital Soundtrack Vinyl LP"),
    ("forza-horizon-4", "hospital-records-radio-forza-horizon-4", "CD Box Set", "Hospital Records", "NHS343CD", 2018, None, "Forza Horizon 4 Hospital Soundtrack CD"),
    ("tony-hawks-pro-skater-1", "warehouse-skate-tape-thps1", "Vinyl LP", "Epitaph / Neversoft", "THPS-1999-LP", 2020, None, "Tony Hawk's Pro Skater Soundtrack Vinyl LP"),
    # Wave 20 Physical Releases
    ("bioshock-2", "rapture-radio-bioshock-2", "Vinyl LP", "2K Games", "2K-BS2-LP", 2010, None, "BioShock 2 Official Soundtrack Vinyl LP"),
    ("bioshock-2", "rapture-radio-bioshock-2", "CD Box Set", "2K Games", "2K-BS2-CD", 2010, None, "BioShock 2 Sounds From the Lighthouse CD"),
    ("bioshock-infinite", "columbia-phonograph-bioshock-infinite", "Vinyl LP", "2K Games", "2K-BSI-LP", 2013, None, "BioShock Infinite Original Soundtrack Vinyl LP"),
    ("bomb-rush-cyberfunk", "new-amsterdam-mixtape-bomb-rush-cyberfunk", "Vinyl LP", "iam8bit", "8BIT-8244", 2024, None, "Bomb Rush Cyberfunk 3xLP Vinyl Soundtrack iam8bit"),
    ("hi-fi-rush", "vandelay-campus-broadcast-hi-fi-rush", "Vinyl LP", "Laced Records", "LMLP162", 2024, None, "Hi-Fi RUSH 4xLP Deluxe Vinyl Soundtrack Laced Records"),
    ("marvels-guardians-of-the-galaxy", "star-lords-awesome-mix-gotg", "Vinyl LP", "Mondo", "MOND-252", 2022, None, "Marvel's Guardians of the Galaxy Original Video Game Soundtrack Mondo 2xLP"),
    ("marvels-guardians-of-the-galaxy", "star-lords-awesome-mix-gotg", "Cassette", "Hollywood Records", "D003940204", 2021, None, "Star-Lord Band Space Rider Cassette Tape"),
    ("wipeout-2097", "f5000-anti-gravity-broadcast-wipeout-2097", "CD Box Set", "Virgin Records", "CDV2813", 1996, None, "Wipeout 2097 The Soundtrack CD"),
    ("wipeout-2097", "f5000-anti-gravity-broadcast-wipeout-2097", "Vinyl LP", "Virgin Records", "V2813", 1996, None, "Wipeout 2097 The Soundtrack Double Vinyl LP"),
    ("ridge-racer-type-4", "r4-direct-audio-ridge-racer-type-4", "CD Box Set", "Namco / Media Rings", "MGCD-1064", 1999, None, "R4 Ridge Racer Type 4 Direct Audio CD"),
    ("ridge-racer-type-4", "r4-direct-audio-ridge-racer-type-4", "Vinyl LP", "Laced Records", "LMLP115", 2022, None, "Ridge Racer Type 4 Direct Audio 2xLP Vinyl Laced Records"),
    ("mafia-definitive-edition", "lost-heaven-radio-mafia-de", "Vinyl LP", "2K Games", "2K-MAFIA1-LP", 2020, None, "Mafia Definitive Edition Original Score Vinyl LP"),
    ("far-cry-3", "rook-island-radio-far-cry-3", "CD Box Set", "Ubisoft Music", "UBI-FC3-CD", 2012, None, "Far Cry 3 Original Game Soundtrack CD"),
    ("far-cry-4", "radio-free-kyrat-far-cry-4", "CD Box Set", "Ubisoft Music", "UBI-FC4-CD", 2014, None, "Far Cry 4 Original Game Soundtrack CD"),
    ("far-cry-6", "radio-libertad-far-cry-6", "Vinyl LP", "Lakeshore Records", "LKS36021", 2022, None, "Far Cry 6 Original Game Soundtrack Vinyl LP"),
    ("watch-dogs-2014", "ctos-chicago-media-player-watch-dogs", "CD Box Set", "Invada Records", "INV136CD", 2014, None, "Watch Dogs Original Game Soundtrack CD"),
    ("watch-dogs-legion", "dedsec-radio-watch-dogs-legion", "Vinyl LP", "Lakeshore Records", "LKS35891", 2021, None, "Watch Dogs Legion Original Game Soundtrack Vinyl LP"),
    ("brutal-legend", "the-mouth-of-metal-brutal-legend", "Vinyl LP", "Double Fine Productions", "DF-BL-LP", 2019, None, "Brutal Legend Original Soundtrack Vinyl LP"),
]

import json
import time
import urllib.error
import urllib.request

DISCOGS_TOKEN = (os.getenv("DISCOGS_TOKEN") or "").strip()


def _discogs_get(params: dict) -> list:
    url = f"https://api.discogs.com/database/search?{urllib.parse.urlencode(params)}"
    for attempt in range(3):
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Discogs token={DISCOGS_TOKEN}",
                "User-Agent": "GameRadioDB/1.0 +https://gameradiodb.com",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("results") or []
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait_s = int(e.headers.get("Retry-After", "62")) + 2
                print(f"[DISCOGS RATE LIMIT] Sleeping {wait_s}s before retry...")
                time.sleep(wait_s)
                continue
            print(f"[DISCOGS WARN] HTTP {e.code} for {params.get('q')}: {e}")
            return []
        except Exception as e:
            print(f"[DISCOGS WARN] {params.get('q')}: {e}")
            return []
    return []


def discogs_search_release(query: str, catno: str | None = None, fmt: str | None = None) -> dict | None:
    if not DISCOGS_TOKEN:
        return None
    params = {"q": query, "type": "release", "per_page": 5}
    if fmt:
        if "Vinyl" in fmt:
            params["format"] = "Vinyl"
        elif "CD" in fmt:
            params["format"] = "CD"
        elif "Cassette" in fmt:
            params["format"] = "Cassette"

    if catno and not catno.startswith(("2K-", "RSTAR-", "CN-", "DS-", "UBI-", "EA-", "DF-", "THPS-")):
        cat_params = dict(params, catno=catno)
        results = _discogs_get(cat_params)
        if results:
            return results[0]
        time.sleep(1.35)

    results = _discogs_get(params)
    return results[0] if results else None


def enrich_discogs_metadata(conn, max_lookups: int = 45):
    if not DISCOGS_TOKEN:
        print("[DISCOGS] DISCOGS_TOKEN not set; skipping Discogs enrichment.")
        return

    updated = 0
    discovered = 0
    lookups = 0

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT pr.id, g.title, pr.format, pr.label, pr.catalog_number, pr.release_year
            FROM physical_releases pr
            JOIN games g ON g.id = pr.game_id
            WHERE pr.discogs_release_id IS NULL
            ORDER BY pr.id ASC
            LIMIT %s;
            """,
            (max_lookups,),
        )
        rows = cur.fetchall()
        for rel_id, game_title, fmt, label, cat_num, year in rows:
            q = f"{game_title} soundtrack {label or ''}".strip()
            hit = discogs_search_release(q, catno=cat_num, fmt=fmt)
            lookups += 1
            if hit and hit.get("id"):
                d_id = int(hit["id"])
                d_catno = hit.get("catno") or cat_num
                d_year = int(hit["year"]) if str(hit.get("year", "")).isdigit() else year
                d_labels = hit.get("label") or []
                d_label = d_labels[0] if d_labels and not label else label
                cur.execute(
                    """
                    UPDATE physical_releases
                    SET discogs_release_id = %s,
                        catalog_number = COALESCE(%s, catalog_number),
                        release_year = COALESCE(%s, release_year),
                        label = COALESCE(%s, label)
                    WHERE id = %s;
                    """,
                    (d_id, d_catno, d_year, d_label, rel_id),
                )
                updated += 1
            time.sleep(1.35)

        remaining = max(0, max_lookups - lookups)
        if remaining > 0:
            cur.execute(
                """
                SELECT g.id, g.title, g.release_year
                FROM games g
                LEFT JOIN physical_releases pr ON pr.game_id = g.id
                WHERE pr.id IS NULL
                ORDER BY g.release_year DESC
                LIMIT %s;
                """,
                (remaining,),
            )
            missing_games = cur.fetchall()
            for game_id, game_title, game_year in missing_games:
                q = f"{game_title} original soundtrack"
                hit = discogs_search_release(q)
                if hit and hit.get("id"):
                    formats = [f.lower() for f in (hit.get("format") or [])]
                    if any("vinyl" in f or "lp" in f for f in formats):
                        fmt = "Vinyl LP"
                    elif any("cassette" in f for f in formats):
                        fmt = "Cassette"
                    elif any("cd" in f for f in formats):
                        fmt = "CD Box Set"
                    else:
                        time.sleep(1.35)
                        continue

                    d_id = int(hit["id"])
                    d_labels = hit.get("label") or []
                    d_label = (d_labels[0] if d_labels else "Official Release")[:140]
                    d_catno = (hit.get("catno") or f"DISCOGS-{d_id}")[:75]
                    d_year = int(hit["year"]) if str(hit.get("year", "")).isdigit() else game_year

                    cur.execute(
                        "SELECT id FROM audio_collections WHERE game_id = %s ORDER BY id ASC LIMIT 1;",
                        (game_id,),
                    )
                    col_row = cur.fetchone()
                    col_id = col_row[0] if col_row else None

                    cur.execute(
                        """
                        INSERT INTO physical_releases (
                            game_id, collection_id, format, label, catalog_number,
                            release_year, discogs_release_id, affiliate_url
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                        """,
                        (
                            game_id,
                            col_id,
                            fmt,
                            d_label,
                            d_catno,
                            d_year,
                            d_id,
                            amz_search(f"{game_title} {fmt} soundtrack"),
                        ),
                    )
                    discovered += 1
                time.sleep(1.35)

    conn.commit()
    print(f"Discogs enrichment complete: {updated} existing releases linked, {discovered} new releases discovered.")


def run_ingest_releases():
    conn = psycopg2.connect(DATABASE_URL)
    inserted = 0
    skipped = 0

    with conn.cursor() as cur:
        for game_slug, col_slug, fmt, label, cat_num, year, asin, query in RELEASES:
            cur.execute("SELECT id FROM games WHERE slug = %s LIMIT 1;", (game_slug,))
            game_row = cur.fetchone()
            if not game_row:
                print(f"[SKIP] Missing game slug: {game_slug}")
                skipped += 1
                continue
            game_id = game_row[0]

            cur.execute(
                "SELECT id FROM audio_collections WHERE game_id = %s AND slug = %s LIMIT 1;",
                (game_id, col_slug),
            )
            col_row = cur.fetchone()
            if not col_row:
                cur.execute(
                    "SELECT id FROM audio_collections WHERE game_id = %s ORDER BY id ASC LIMIT 1;",
                    (game_id,),
                )
                col_row = cur.fetchone()
            collection_id = col_row[0] if col_row else None

            cur.execute(
                """
                SELECT id FROM physical_releases
                WHERE game_id = %s AND format = %s AND COALESCE(catalog_number, '') = %s
                LIMIT 1;
                """,
                (game_id, fmt, cat_num or ""),
            )
            if cur.fetchone():
                skipped += 1
                continue

            cur.execute(
                """
                INSERT INTO physical_releases (
                    game_id, collection_id, format, label, catalog_number,
                    release_year, amazon_asin, affiliate_url
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """,
                (game_id, collection_id, fmt, label, cat_num, year, asin, amz_search(query)),
            )
            inserted += 1

    conn.commit()
    print(f"Physical releases ingestion complete: {inserted} inserted, {skipped} already present/skipped.")
    enrich_discogs_metadata(conn, max_lookups=160)
    conn.close()


if __name__ == "__main__":
    run_ingest_releases()
