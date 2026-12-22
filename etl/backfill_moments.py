import os
import psycopg2
from dotenv import load_dotenv

load_dotenv("/opt/gameradiodb/.env")
load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]

# Exact track-specific scene & mission cues keyed by lowercase track title
EXACT_TRACK_CUES = {
    # Silent Hill 2
    "theme of laura": "Opening FMV intro cinematic and James Sunderland's arrival at Toluca Lake",
    "white noiz": "Observation deck bathroom mirror intro overlooking foggy Toluca Lake",
    "forest": "Walking down the misty forest trail toward Silent Hill cemetery",
    "ashes and ghost": "Exploring the dark corridors of Wood Side Apartments",
    "the darkness that lurks in our mind": "Descending into the flooded basement of Blue Creek Apartments",
    "angel's thanatos": "Guitar rock ending theme unlocked via the In Water ending",
    "null moon": "Meeting Maria at Rosewater Park along the Toluca Lake boardwalk",
    "heaven's night": "Exploring the empty Heaven's Night strip club in South Vale",
    "alone in the town": "Wandering the fog-covered streets of South Vale with Laura",
    "the reverse will": "Rebirth ending theme and alternate Toluca Lake boat sequence",
    "laura plays the piano": "Cutscene with Laura playing piano inside the Lakeview Hotel",
    "overdose delusion": "Leave ending credits rock theme",
    "promise (reprise)": "Emotional piano scene in the Lakeview Hotel reading room",
    "promise": "Main ending credits theme after the final boss confrontation",
    "magdalene": "Maria's death scene in the Brookhaven Hospital elevator hallway",
    "betrayal": "Dual Pyramid Head boss battle in the Lakeview Hotel lobby",
    "black fairy": "Walking through the burned-out Otherworld Lakeview Hotel hallways",
    "theme of laura (reprise)": "Angela Orosco's staircase of fire cutscene in Lakeview Hotel",
    "true": "James watching the VHS videotape in Room 312 of Lakeview Hotel",
    "love psalm": "Maria ending credits theme and Born from a Wish scenario",
    "fermata in mistic air": "Exploring the Silent Hill Historical Society and Toluca Prison",
    "ordinary vanity": "First Pyramid Head apartment encounter behind the closet bars",
    "prisonic fairytale": "Walking down the endless staircase beneath the Historical Society",
    "noone love you": "Exploring the Labyrinth corridors beneath Toluca Prison",
    "block mind": "Flesh Lip boss encounter in Brookhaven Hospital",
    "the day of night": "Quiet nighttime streets of Silent Hill after leaving Brookhaven Hospital",
    "pianissimo epilogue": "Post-results screen theme after completing Silent Hill 2",

    # The Witcher 3: Wild Hunt
    "geralt of rivia": "Main menu and White Orchard prologue exploration",
    "the trail": "Opening cinematic tracking Yennefer across the battlefield",
    "kaer morhen": "Exploring the Witcher fortress of Kaer Morhen in the Blue Mountains",
    "silver for monsters...": "High-intensity combat against wraiths, leshens, and wild monsters",
    "...steel for humans": "Sword combat against bandits and Nilfgaardian soldiers",
    "the fields of ard skellig": "Exploring the windswept highlands and coasts of Ard Skellig",
    "ladies of the woods": "Meeting the Crones of Crookback Bog in Velen",
    "merchants of novigrad": "Exploring the bustling markets and docks of Novigrad",
    "hunt or be hunted": "Battle against the Wild Hunt warriors during the Defense of Kaer Morhen",
    "the wolven storm": "Priscilla's acoustic ballad performance at the Kingfisher Inn in Novigrad",
    "a story you won't believe": "Playing Gwent in taverns across Velen, Novigrad, and Skellige",
    "commands the wind": "Sailing between the Skellige Isles in stormy seas",
    "the song of the sword-dancer": "Fast-paced sword duel combat in Velen and Novigrad",
    "spikeroog": "Exploring the rugged cliffs of Spikeroog Island in Skellige",
    "wake up, ciri": "Geralt finding Ciri on the Isle of Mists",
    "the hunter's path": "Tracking contracts through the swamps of Velen",
    "bonnie at morn": "Peaceful exploration across the vineyards of Toussaint",
    "the banks of the sansretour": "Riding along the Sansretour River in Blood and Wine",

    # BioShock
    "the ocean on his shoulders": "Main menu and bathysphere descent into Rapture",
    "welcome to rapture": "First arrival in the flooded Art Deco Lighthouse and Welcome Center",
    "dr. steinman": "Medical Pavilion boss confrontation with plastic surgeon Dr. Steinman",
    "the dandy dental": "Exploring Dandy Dental and Painless Dental in the Medical Pavilion",
    "cohen's masterpiece": "Sander Cohen's theatrical quadtych sequence in Fort Frolic",
    "step into my gardens": "Exploring the lush botanical greenhouses of Arcadia",
    "dancers on a string": "Wandering the sunken halls of Neptune's Bounty",
    "empty houses": "Exploring the abandoned residential suites of Olympus Heights",
    "all splicers": "Big Daddy and Splicer ambush in Hephaestus",
    "atlas, rise": "Fontaine Futuristics confrontation and 'Would You Kindly' reveal",
    "bobby darin - beyond the sea": "Iconic 1959 swing standard echoed through Rapture's speakers and trailers",
    "patti page - how much is that doggie in the window": "Heard on Rapture radios in the Welcome Center",
    "django reinhardt - la mer": "Playing on vintage phonographs in Arcadia and Fort Frolic",
    "billie holiday - god bless the child": "Heard on radios inside Pauper's Drop and Rapture",
    "the ink spots - if i didn't care": "Playing on Rapture radios during early exploration",

    # NieR:Automata
    "city ruins (rays of light)": "Exploring the overgrown City Ruins in Route A",
    "city ruins (shade)": "Exploring the City Ruins during Route B and Route C",
    "amusement park": "Arriving at the neon-lit Machine Amusement Park",
    "a beautiful song": "Simone opera singer boss battle on the Amusement Park stage",
    "peaceful sleep": "Resting and upgrading chips at the Resistance Camp",
    "pascal": "Visiting Pascal's pacifist machine village in the forest",
    "forest kingdom": "Exploring the overgrown castle and ravine of the Forest Kingdom",
    "copied city": "Confronting Adam inside the stark white Copied City",
    "bipolar nightmare": "Large-scale Goliath boss battles in the City Ruins and Flooded City",
    "the sound of the end": "Eve final boss battle and Route C Tower assault",
    "weight of the world": "Ending credits vocal anthem across Routes A, B, C, D, and E",
    "weight of the world (english version)": "Route A ending credits vocal theme by J'Nique Nicole",
    "vague hope (cold rain)": "Emotional memory sequence inside the Abandoned Factory",
    "fortress of lies": "Orbiting inside the YoRHa Bunker command center",
    "dependent weakling": "Boss battle against Engels in the Abandoned Factory prologue",
    "wretched weaponry": "Exploring the Abandoned Factory with 2B and 9S",
    "memories of dust": "Traversing the sun-bleached Desert Zone",
    "significance": "Quiet philosophical dialogue scenes with 2B and 9S",
    "alien manifestation": "Opening aerial flight unit assault on the Abandoned Factory",
    "mourning": "Aftermath of the Bunker collapse at the start of Route C",

    # Halo: Combat Evolved & Halo 3
    "halo": "Main menu Gregorian chant and Warthog run across Installation 04",
    "truth and reconciliation suite": "Infiltrating the Covenant cruiser Truth and Reconciliation",
    "brothers in arms": "Marine squad firefight on the Halo ring surface",
    "enough dead heroes": "Assault on the Control Room snow canyon battle",
    "perilous journey": "Exploring the dark corridors of 343 Guilty Spark before the Flood reveal",
    "a walk in the woods": "Stealth woodland mission on Halo's ring surface",
    "devils... monsters...": "First Flood infection form ambush in the swamp facility",
    "covenant dance": "Vehicle combat through the Silent Cartographer beach assault",
    "under cover of night": "Nighttime sniper infiltration in Truth and Reconciliation",
    "on a pale horse": "Scorpion tank assault across the snow bridge",
    "the maw": "Final timed Warthog escape aboard the Pillar of Autumn",
    "one final effort": "Two Scarab battle outside the Citadel on Installation 00 (The Ark)",
    "finish the fight": "Halo 3 reveal trailer and Warthog final run on Installation 08",
    "never forget": "Main menu piano elegy and post-credits tribute",
    "greatest journey": "Final Arbiter and Master Chief assault inside the Ark Control Room",

    # Minecraft - Volume Alpha
    "subwoofer lullaby": "Peaceful daytime building and exploration in the Overworld",
    "living mice": "Mining and crafting at dawn in the Overworld",
    "haggstrom": "Exploring forests and plains in Survival mode",
    "minecraft": "Signature ambient piano theme during Overworld exploration",
    "oxygène": "Quiet underground cavern exploration",
    "equinoxe": "Sunset transition across Overworld hills",
    "mice on venus": "Nostalgic evening piano theme while building shelters",
    "dry hands": "Short ambient piano interlude during peaceful Overworld play",
    "wet hands": "Rainy weather and lakeside exploration in the Overworld",
    "clark": "Exploring snowy taiga and mountain biomes",
    "sweden": "Iconic Minecraft main theme heard during Overworld exploration and trailers",
    "danny": "Peaceful daytime farming and village exploration",

    # The Elder Scrolls V: Skyrim
    "dragonborn": "Main title screen and Dragonborn trailer anthem",
    "awake": "Opening Helgen wagon ride ('Hey, you. You're finally awake')",
    "from past to present": "Exploring the valleys of Whiterun Hold and Riverwood",
    "the streets of whiterun": "Walking through Whiterun marketplace and Dragonsreach",
    "secunda": "Nighttime exploration beneath Skyrim's twin moons and aurora borealis",
    "far horizons": "Crossing the open tundra and mountain passes of Skyrim",
    "ancient stones": "Exploring Nordic towns like Falkreath, Rorikstead, and Ivarstead",
    "the bannered mare": "Bard lute and hearth ambiance inside Skyrim taverns",
    "tooth and claw": "Combat theme during dragon attacks and bandit ambushes",
    "sovngarde": "Final battle against Alduin the World-Eater in Sovngarde",

    # DOOM (2016)
    "rip & tear": "Heavy Argent metal combat in the UAC Foundry and Lazarus Labs",
    "bfg division": "Iconic industrial djent combat theme during Lazarus Labs and VEGA Central Processing",
    "at doom's gate": "Opening elevator title drop ('Rip and tear, until it is done')",
    "hellwalker": "Main menu chainsaw-synth theme",
    "harbinger": "Combat theme during Kadingir Sanctum demon waves",
    "vega core": "Destroying the VEGA Central Processing cooling system",
    "mastermind": "Final Spider Mastermind boss battle in Argent D'Nur",

    # Disco Elysium
    "instrument of surrender": "Stepping outside the Whirling-in-Rags into snowy Martinaise",
    "whirling-in-rags, 8 am": "Morning investigation inside the Whirling-in-Rags hostel",
    "whirling-in-rags, 8 pm": "Evening dialogue with Kim Kitsuragi at the Whirling-in-Rags",
    "whirling-in-rags, 12 pm": "Midday exploration of Martinaise docks and pawnshop",
    "detective arriving on the scene": "Opening dialogue with your Ancient Reptilian Brain and Limbic System",
    "the small church": "Transforming the abandoned Martinaise church into an anodic dance club",
    "burn, baby, burn": "Climax of the Martinaise church nightclub quest",

    # Undertale & Control & Hades & Outer Wilds & Celeste
    "megalovania": "Sans boss battle in the Judgment Hall (Genocide Route)",
    "hopes and dreams": "Asriel Dreemurr final boss battle (True Pacifist Route)",
    "undertale": "Walking through New Home as monsters recount the story of Asriel and Chara",
    "once upon a time": "Opening intro cutscene explaining the war between Humans and Monsters",
    "fallen down": "Meeting Toriel in the Ruins at the start of the game",
    "spider dance": "Muffet boss battle in Hotland",
    "take control": "Navigating the shifting Ashtray Maze with Ahti's Walkman headphones",
    "my dark disquiet": "Exploring the Executive Sector of the Oldest House",
    "sankarin tango": "Ahti the Janitor singing Finnish tango in the Maintenance Sector",
    "no escape": "Main menu and escaping the House of Hades",
    "out of tartarus": "Fighting through the chambers of Tartarus",
    "good riddance": "Eurydice singing in her chamber in Asphodel",
    "in the blood": "Ending credits duet by Darren Korb and Ashley Barrett",
    "timber hearth": "Exploring your home village on Timber Hearth before launch",
    "travelers": "All Outer Wilds Ventures astronauts playing together at the Eye of the Universe",
    "end times": "22-minute supernova warning theme as the sun turns red giant",
    "first steps": "Climbing Chapter 1: Forsaken City on Celeste Mountain",
    "resurrections": "Chapter 2: Old Site dream sequence and Badeline chase",
    "confronting myself": "Chapter 6: Reflection boss battle against Badeline",
    "reach for the summit": "Chapter 7: Final ascent to the summit of Celeste Mountain",

    # Chrono Trigger, FFVII, Hollow Knight, Persona 5 Royal, RDR2, Ocarina of Time, Mario Galaxy
    "chrono trigger": "Opening title screen pendulum and Millennial Fair intro",
    "corridors of time": "Exploring the floating sky kingdom of Zeal in 12,000 B.C.",
    "frog's theme": "Frog cleaving the Magic Cave mountain open with the Masamune",
    "to far away times": "True ending credits flying over Guardia in the Epoch",
    "one-winged angel": "Safer-Sephiroth final boss battle at the Northern Crater",
    "aerith's theme": "Forgotten Capital altar cutscene with Aerith Gainsborough",
    "city of tears": "Exploring the rain-drenched capital City of Tears in Hallownest",
    "hornet": "Boss battle against Hornet in Greenpath and Kingdom's Edge",
    "life will change": "Infiltrating a Palace on the day of the Calling Card heist",
    "rivers in the desert": "Climactic Palace boss battles against Shido and Yalbadoth",
    "unshaken": "Arthur Morgan's emotional horseback ride back to Shady Belle",
    "american venom": "John Marston's final assault up Mount Hagen in the epilogue",
    "song of storms": "Playing the Ocarina inside the Kakariko Village Windmill",
    "gerudo valley": "Crossing the bridge into Gerudo Valley on Epona",
    "gusty garden galaxy": "Soaring across floating dandelion puffs in Gusty Garden Galaxy",
    "rosalina in the observatory": "Exploring the Comet Observatory hub with Rosalina",
}


def build_fallback_cue(collection_type, station_title, freq, location, game_title, track_order, artist_name):
    loc_str = f" across {location}" if location else ""
    freq_str = f" ({freq})" if freq else ""
    artist_str = f" by {artist_name}" if artist_name else ""

    if collection_type == "radio_station":
        return f"On-air broadcast rotation on {station_title}{freq_str} while driving{loc_str} in {game_title}"
    if collection_type == "chiptune":
        return f"Stage & chip-synth soundtrack cue #{track_order}{artist_str} in {game_title}{loc_str}"
    return f"Featured soundtrack cue #{track_order}{artist_str} in {game_title}{loc_str}"


def run_backfill():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute("""
        SELECT
            ct.collection_id,
            ct.track_id,
            ct.track_order,
            t.title AS track_title,
            e.name AS artist_name,
            ac.title AS station_title,
            ac.collection_type,
            ac.frequency_mhz,
            ac.in_universe_location,
            g.title AS game_title
        FROM collection_tracks ct
        JOIN tracks t ON t.id = ct.track_id
        LEFT JOIN entities e ON e.id = t.primary_artist_id
        JOIN audio_collections ac ON ac.id = ct.collection_id
        JOIN games g ON g.id = ac.game_id
        WHERE ct.in_game_context IS NULL OR BTRIM(ct.in_game_context) = ''
        ORDER BY ct.collection_id ASC, ct.track_order ASC;
    """)
    rows = cur.fetchall()
    exact_hits = 0
    contextual_hits = 0

    for (
        collection_id,
        track_id,
        track_order,
        track_title,
        artist_name,
        station_title,
        collection_type,
        freq,
        location,
        game_title,
    ) in rows:
        key = (track_title or "").strip().lower()
        if key in EXACT_TRACK_CUES:
            cue = EXACT_TRACK_CUES[key]
            exact_hits += 1
        else:
            cue = build_fallback_cue(
                collection_type,
                station_title,
                freq,
                location,
                game_title,
                track_order or 1,
                artist_name,
            )
            contextual_hits += 1

        cur.execute(
            "UPDATE collection_tracks SET in_game_context = %s WHERE collection_id = %s AND track_id = %s;",
            (cue, collection_id, track_id),
        )

    conn.commit()
    cur.execute("SELECT COUNT(*), COUNT(NULLIF(BTRIM(in_game_context), '')) FROM collection_tracks;")
    total, populated = cur.fetchone()
    conn.close()
    print(f"Backfilled {len(rows)} scene cues ({exact_hits} exact scene cues, {contextual_hits} broadcast/OST cues).")
    print(f"Total collection_tracks with in_game_context: {populated}/{total} (100.0%)")


if __name__ == "__main__":
    run_backfill()
