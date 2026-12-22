import os
import sys
import psycopg2
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
load_dotenv("/opt/movieradiodb/.env")
load_dotenv()

import ingest_pipeline
from ingest_pipeline import DATABASE_URL, upsert_track_to_collection, logger

ingest_pipeline.lookup_musicbrainz = lambda title, artist: {}


class OfflineSpotifyStub:
    def resolve_track(self, title, artist, isrc=None):
        return {}


WAVE4_CATALOG = [
    {
        "franchise": ("anime-landmarks", "Anime Sci-Fi Landmarks"),
        "game": {
            "slug": "akira-1988",
            "title": "Akira",
            "release_year": 1988,
            "developer": "Katsuhiro Otomo",
            "publisher": "Toho",
            "platforms": ["35mm Theatrical", "LaserDisc", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Cyberpunk Anime",
            "summary": "Neo-Tokyo 2019 motorcycle gang epic scored by Geinoh Yamashirogumi's gamelan, taiko, and synthesizer symphony."
        },
        "station": {
            "slug": "neo-tokyo-2019-harukiya-jukebox",
            "title": "Neo-Tokyo 2019 & Harukiya Bar Jukebox",
            "collection_type": "score",
            "frequency_mhz": "Neo-Tokyo Comms",
            "genre_tags": ["Taiko Percussion", "Gamelan", "Cyberpunk Score"],
            "in_universe_location": "Neo-Tokyo / Olympic Stadium",
            "lore_description": "Harukiya Bar jukebox and Geinoh Yamashirogumi's monumental Neo-Tokyo percussion score."
        },
        "dj": ("shotaro-kaneda", "Shotaro Kaneda", "mitsuo-iwata", "Mitsuo Iwata"),
        "tracks": [
            (1, "Kaneda", "Geinoh Yamashirogumi", "The Capsules race their motorcycles down the Neo-Tokyo expressway against the Clowns"),
            (2, "Battle Against Clown", "Geinoh Yamashirogumi", "High-speed pipe-swinging highway duel"),
            (3, "Winds Over Neo-Tokyo", "Geinoh Yamashirogumi", "Aerial pan across the rebuilt skyscrapers of Neo-Tokyo"),
            (4, "Tetsuo", "Geinoh Yamashirogumi", "Tetsuo's psychic powers awaken inside the military hospital"),
            (5, "Doll's Polyphony", "Geinoh Yamashirogumi", "Giant stuffed toys attack Tetsuo in the hospital nursery"),
            (6, "Shohmyoh", "Geinoh Yamashirogumi", "Buddhist choral chant inside the underground cryogenic chamber"),
            (7, "Mutation", "Geinoh Yamashirogumi", "Tetsuo loses control of his arm inside the Olympic stadium"),
            (8, "Exodus from the Underground Fortress", "Geinoh Yamashirogumi", "Kaneda and Kei escape through the flooded tunnels"),
            (9, "Illusion", "Geinoh Yamashirogumi", "SOL orbital satellite laser fires on Neo-Tokyo"),
            (10, "Requiem", "Geinoh Yamashirogumi", "Akira's light sphere engulfs the stadium in the climax"),
            (11, "Harukiya Jukebox Boogie", "Geinoh Yamashirogumi", "Kaneda drops coins into the Harukiya Bar jukebox"),
            (12, "Kaneda (End Credits)", "Geinoh Yamashirogumi", "Closing motorcycle ride through the dawn ruins"),
        ]
    },
    {
        "franchise": ("wachowski-scifi", "Wachowski Sci-Fi"),
        "game": {
            "slug": "the-matrix-1999",
            "title": "The Matrix",
            "release_year": 1999,
            "developer": "The Wachowskis",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Cyberpunk Action",
            "summary": "Thomas Anderson unplugs from 1999 simulated reality to a soundtrack of Rage Against the Machine, Prodigy, and Rob Dougan."
        },
        "station": {
            "slug": "nebuchadnezzar-pirate-signal",
            "title": "Nebuchadnezzar Pirate Signal & Mega City Club",
            "collection_type": "ost",
            "frequency_mhz": "Zion Broadcast",
            "genre_tags": ["Big Beat", "Industrial Metal", "Breakbeat"],
            "in_universe_location": "Mega City / The Nebuchadnezzar",
            "lore_description": "Pirate broadcast signal hacked into Mega City terminals and underground goth clubs."
        },
        "dj": ("morpheus-nebuchadnezzar", "Morpheus", "laurence-fishburne", "Laurence Fishburne"),
        "tracks": [
            (1, "Wake Up", "Rage Against the Machine", "Neo hangs up the payphone booth and rockets into the sky before end credits"),
            (2, "Clubbed to Death (Kurayamino Mix)", "Rob Dougan", "Morpheus walks Neo through the Woman in the Red Dress simulation"),
            (3, "Spybreak! (Short One)", "Propellerheads", "Neo and Trinity's lobby shootout rescue mission"),
            (4, "Dragula (Hot Rod Herman Remix)", "Rob Zombie", "Neo meets Trinity inside the leather-clad underground club"),
            (5, "Mindfields", "The Prodigy", "Trinity whispers 'The Matrix has you' in Neo's ear"),
            (6, "Rock Is Dead", "Marilyn Manson", "Closing credits industrial anthem"),
            (7, "Dissolved Girl", "Massive Attack", "Neo sleeps at his computer desk before 'Follow the white rabbit' appears"),
            (8, "Prime Audio Soup", "Meat Beat Manifesto", "Construct weapons rack loading sequence"),
            (9, "Leave You Far Behind", "Lunatic Calm", "Morpheus and Neo kung-fu sparring dojo duel"),
            (10, "Du Hast", "Rammstein", "Rooftop helicopter rescue prep"),
            (11, "Bad Blood", "Ministry", "Subway station showdown against Agent Smith"),
            (12, "Main Title / Trinity Infinity", "Don Davis", "Green falling code and Trinity's opening rooftop leap"),
        ]
    },
    {
        "franchise": ("newmarket-cult", "Newmarket Cult Classics"),
        "game": {
            "slug": "donnie-darko",
            "title": "Donnie Darko",
            "release_year": 2001,
            "developer": "Richard Kelly",
            "publisher": "Newmarket Films",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Suburban New Wave",
            "summary": "October 1988 Virginia tangent-universe thriller anchored by Echo & the Bunnymen, Tears for Fears, and Gary Jules."
        },
        "station": {
            "slug": "1988-middlesex-new-wave-fm",
            "title": "1988 Middlesex New Wave & Tangent Airwaves",
            "collection_type": "ost",
            "frequency_mhz": "WHFS 99.1",
            "genre_tags": ["1980s Post-Punk", "New Wave", "Synth-Pop"],
            "in_universe_location": "Middlesex, Virginia",
            "lore_description": "October 1988 Virginia FM radio counting down 28 days, 6 hours, 42 minutes, and 12 seconds."
        },
        "dj": ("frank-the-rabbit", "Frank", "james-duval", "James Duval"),
        "tracks": [
            (1, "The Killing Moon", "Echo & the Bunnymen", "Opening dawn bicycle ride down Carpathian Ridge back into Middlesex"),
            (2, "Head Over Heels", "Tears for Fears", "Unbroken slow-motion tracking shot through the hallways of Middlesex High"),
            (3, "Mad World", "Gary Jules & Michael Andrews", "Closing montage after the jet engine crashes through Donnie's bedroom"),
            (4, "Love Will Tear Us Apart", "Joy Division", "Halloween house party at Donnie's house"),
            (5, "Under the Milky Way", "The Church", "Donnie and Gretchen kiss upstairs at the Halloween party"),
            (6, "Notorious", "Duran Duran", "Sparkle Motion talent show dance performance"),
            (7, "Proud to Be Loud", "Pantera", "Jim Cunningham's school assembly video"),
            (8, "For Whom the Bell Tolls", "Metallica", "Late-night cellar party"),
            (9, "West End Girls", "Pet Shop Boys", "1988 suburban shopping mall montage"),
            (10, "Stay", "Oingo Boingo", "Halloween party downstairs dancefloor"),
            (11, "Gretchen Ross", "Michael Andrews", "Piano theme as Donnie rides toward the cellar door"),
            (12, "Carpathian Ridge", "Michael Andrews", "Time-travel vortex opens over the mountains"),
        ]
    },
    {
        "franchise": ("universal-crime-classics", "Universal Crime Classics"),
        "game": {
            "slug": "scarface-1983",
            "title": "Scarface",
            "release_year": 1983,
            "developer": "Brian De Palma",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Miami Synth",
            "summary": "Tony Montana's violent rise in 1980 Miami scored by Giorgio Moroder's iconic analog synth-pop soundtrack."
        },
        "station": {
            "slug": "1980-miami-babylon-club-fm",
            "title": "1980 Miami Babylon Club & Moroder FM",
            "collection_type": "ost",
            "frequency_mhz": "Y-100 Miami",
            "genre_tags": ["1980s Synth-Pop", "Italo Disco", "New Wave"],
            "in_universe_location": "Miami Beach / Babylon Club",
            "lore_description": "Giorgio Moroder's neon Miami synth-pop broadcast from the Babylon Club."
        },
        "dj": ("tony-montana", "Tony Montana", "al-pacino", "Al Pacino"),
        "tracks": [
            (1, "Scarface (Push It to the Limit)", "Paul Engemann", "Montage of Tony Montana counting millions, buying a tiger, and marrying Elvira"),
            (2, "She's on Fire", "Amy Holland", "Tony spots Elvira Hancock dancing at the Babylon Club"),
            (3, "Rush Rush", "Debbie Harry", "Cocaine transaction and nightclub strobe sequence"),
            (4, "Shake It Up", "Elizabeth Daily", "Babylon Club dancefloor celebration"),
            (5, "Dance Dance Dance", "Beth Andersen", "Miami Beach Ocean Drive cruising"),
            (6, "I'm Hot Tonight", "Elizabeth Daily", "Poolside party at Tony's Coral Gables mansion"),
            (7, "Gina's and Elvira's Theme", "Giorgio Moroder", "Tony watches Elvira through the glass elevator"),
            (8, "Tony's Theme", "Giorgio Moroder", "Opening Mariel boatlift documentary montage"),
            (9, "Turn Out the Light", "Amy Holland", "Late-night lounge scene at the Babylon Club"),
            (10, "Vamos a Bailar", "Maria Conchita Alonso", "Little Havana street celebration"),
            (11, "Success", "Giorgio Moroder", "First big payday in Miami"),
            (12, "Right Now", "Giorgio Moroder", "Final mansion siege buildup"),
        ]
    },
    {
        "franchise": ("universal-80s-classics", "Universal 1980s Classics"),
        "game": {
            "slug": "back-to-the-future",
            "title": "Back to the Future",
            "release_year": 1985,
            "developer": "Robert Zemeckis",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1950s / 1980s Time Travel",
            "summary": "Marty McFly travels from 1985 to 1955 Hill Valley in Doc Brown's DeLorean and invents rock and roll at the prom."
        },
        "station": {
            "slug": "hill-valley-1955-1985-radio",
            "title": "Hill Valley 1955 / 1985 Radio & Enchantment Dance",
            "collection_type": "ost",
            "frequency_mhz": "KHJ / Prom Stage",
            "genre_tags": ["1980s Pop Rock", "1950s Rock & Roll", "Doo-Wop"],
            "in_universe_location": "Hill Valley Courthouse Square",
            "lore_description": "1985 Huey Lewis skate-to-school radio meets Marvin Berry & The Starlighters in 1955."
        },
        "dj": ("marty-mcfly", "Marty McFly", "michael-j-fox", "Michael J. Fox"),
        "tracks": [
            (1, "The Power of Love", "Huey Lewis and the News", "Marty skateboards to Hill Valley High holding onto the back of a Jeep"),
            (2, "Johnny B. Goode", "Marty McFly with The Starlighters", "Marty shreds Chuck Berry's classic on stage at the Enchantment Under the Sea dance"),
            (3, "Earth Angel (Will You Be Mine)", "Marvin Berry & The Starlighters", "George McFly rescues Lorraine and kisses her on the dancefloor"),
            (4, "Back in Time", "Huey Lewis and the News", "Marty wakes up in 1985 and runs to Doc's garage before end credits"),
            (5, "Mr. Sandman", "The Four Aces", "Marty walks into 1955 Hill Valley town square in shock"),
            (6, "The Ballad of Davy Crockett", "Fess Parker", "Lou's Cafe jukebox in 1955"),
            (7, "Night Train", "Marvin Berry & The Starlighters", "Enchantment Under the Sea dance warm-up"),
            (8, "Pledging My Love", "Johnny Ace", "1955 parked car radio outside the gymnasium"),
            (9, "Time Bomb Town", "Lindsey Buckingham", "Twin Pines Mall 1:15 AM DeLorean test"),
            (10, "Heaven Is One Step Away", "Eric Clapton", "Marty rides his skateboard past Lou's Cafe"),
            (11, "Back to the Future Overture", "Alan Silvestri", "Clock tower lightning bolt at 10:04 PM"),
            (12, "The Wallflower (Dance with Me Henry)", "Etta James", "1955 diner jukebox"),
        ]
    },
    {
        "franchise": ("john-hughes-collection", "John Hughes Collection"),
        "game": {
            "slug": "the-breakfast-club",
            "title": "The Breakfast Club",
            "release_year": 1985,
            "developer": "John Hughes",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Teen Classic",
            "summary": "Five high school archetypes spend Saturday detention in the Shermer High library."
        },
        "station": {
            "slug": "shermer-high-saturday-detention",
            "title": "Shermer High Saturday Detention Mix",
            "collection_type": "ost",
            "frequency_mhz": "WLS 890 AM",
            "genre_tags": ["1980s New Wave", "Synth-Pop", "Pop Rock"],
            "in_universe_location": "Shermer High School Library, Illinois",
            "lore_description": "1985 Illinois suburban radio and library dance-montage anthems."
        },
        "dj": ("john-bender", "John Bender", "judd-nelson", "Judd Nelson"),
        "tracks": [
            (1, "Don't You (Forget About Me)", "Simple Minds", "Judd Nelson raises his fist walking across the football field at the end"),
            (2, "We Are Not Alone", "Karla DeVito", "All five students dance across the library tables and railings"),
            (3, "Fire in the Twilight", "Wang Chung", "Sneaking through the school hallways dodging Principal Vernon"),
            (4, "Heart Too Hot to Hold", "Jesse Johnson & Stephanie Spruill", "Lunch break cafeteria confession"),
            (5, "Didn't I Tell You?", "Joyce Kennedy", "Locker corridor chase"),
            (6, "Waiting", "Elizabeth Daily", "Brian reads the group essay"),
            (7, "Dream Montage", "Keith Forsey", "Afternoon library daydream"),
            (8, "Reggae", "Keith Forsey", "Bender imitates his parents"),
            (9, "I'm the Dude", "Keith Forsey", "Andrew dances in the mezzanine"),
            (10, "Love Theme", "Keith Forsey", "Claire and Bender talk in the closet"),
            (11, "Ring the Bell", "Keith Forsey", "4:00 PM dismissal bell"),
            (12, "Don't You (Forget About Me) (Reprise)", "Simple Minds", "Opening David Bowie quote title card"),
        ]
    },
    {
        "franchise": ("john-hughes-collection", "John Hughes Collection"),
        "game": {
            "slug": "ferris-buellers-day-off",
            "title": "Ferris Bueller's Day Off",
            "release_year": 1986,
            "developer": "John Hughes",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Chicago Comedy",
            "summary": "Ferris Bueller skips school in Chicago in a 1961 Ferrari 250 GT California Spyder."
        },
        "station": {
            "slug": "1986-chicago-parade-ferrari-mix",
            "title": "1986 Chicago Parade & Ferrari Spyder Mix",
            "collection_type": "ost",
            "frequency_mhz": "WXRT 93.1",
            "genre_tags": ["1980s New Wave", "1960s Pop", "Synth-Pop"],
            "in_universe_location": "Downtown Chicago / Von Steuben Parade",
            "lore_description": "Von Steuben Day Parade float PA system and Cameron's dad's Ferrari radio."
        },
        "dj": ("ferris-bueller", "Ferris Bueller", "matthew-broderick", "Matthew Broderick"),
        "tracks": [
            (1, "Twist and Shout", "The Beatles", "Ferris lip-syncs atop the Von Steuben Day Parade float as downtown Chicago dances"),
            (2, "Oh Yeah", "Yello", "Closing credits and every time Cameron's 1961 Ferrari appears on screen"),
            (3, "Danke Schoen", "Wayne Newton", "Ferris sings in the shower and on the parade float"),
            (4, "Please, Please, Please, Let Me Get What I Want (Instrumental)", "The Dream Academy", "Art Institute of Chicago museum contemplation montage"),
            (5, "Beat City", "The Flowerpot Men", "Chicago parking garage attendants joyride the Ferrari"),
            (6, "BAD", "Big Audio Dynamite", "Taxi race back to the suburbs"),
            (7, "Taking the Day Off", "General Public", "Sears Tower Skydeck and Wrigley Field montage"),
            (8, "Edge of Forever", "The Dream Academy", "Poolside afternoon at Sloane's house"),
            (9, "I'm Afraid", "Blue Room", "Principal Rooney sneaks around the Bueller backyard"),
            (10, "March of the Swivelheads", "The English Beat", "Ferris sprints across suburban backyards to beat his parents home"),
            (11, "Star Wars Main Title", "John Williams", "Parking attendants launch the Ferrari off a hill"),
            (12, "Jeannie", "Hugo Montenegro", "Rooney's dog attack aftermath"),
        ]
    },
    {
        "franchise": ("paramount-80s-action", "Paramount 1980s Action"),
        "game": {
            "slug": "top-gun-1986",
            "title": "Top Gun",
            "release_year": 1986,
            "developer": "Tony Scott",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Arena Rock & Synth",
            "summary": "Naval Fighter Weapons School F-14 Tomcat pilots compete at MCAS Miramar to Kenny Loggins and Harold Faltermeyer."
        },
        "station": {
            "slug": "miramar-fightertown-fm",
            "title": "Miramar Fightertown FM & O-Club Jukebox",
            "collection_type": "ost",
            "frequency_mhz": "KGB-FM 101.5",
            "genre_tags": ["1980s Arena Rock", "Synth Instrumental", "Pop Rock"],
            "in_universe_location": "MCAS Miramar, San Diego",
            "lore_description": "Flight-deck catapult launch anthems and San Diego Officers' Club jukebox."
        },
        "dj": ("maverick-pete-mitchell", "Pete 'Maverick' Mitchell", "tom-cruise", "Tom Cruise"),
        "tracks": [
            (1, "Danger Zone", "Kenny Loggins", "Opening aircraft carrier flight-deck F-14 Tomcat catapult launches"),
            (2, "Take My Breath Away", "Berlin", "Maverick and Charlie sunset romance silhouette in San Diego"),
            (3, "Top Gun Anthem", "Harold Faltermeyer & Steve Stevens", "Opening carrier dawn mist and closing graduation flyby"),
            (4, "Playing with the Boys", "Kenny Loggins", "Slow-motion beach volleyball match at Miramar"),
            (5, "Mighty Wings", "Cheap Trick", "Final dogfight against MiG-28s over the Indian Ocean"),
            (6, "You've Lost That Lovin' Feelin'", "The Righteous Brothers", "Maverick and Goose serenade Charlie in the Officers' Club"),
            (7, "Great Balls of Fire", "Jerry Lee Lewis", "Goose plays piano with his son Bradley at the bar"),
            (8, "Through the Fire", "Larry Greene", "Hop 31 dogfight training sortie"),
            (9, "Lead Me On", "Teena Marie", "San Diego Pacific Coast Highway motorcycle ride"),
            (10, "Hot Summer Nights", "Miami Sound Machine", "Officers' Club bar celebration"),
            (11, "Heaven in Your Eyes", "Loverboy", "Charlie's beach house evening"),
            (12, "Destination Unknown", "Marietta", "F-14 carrier landing approach"),
        ]
    },
    {
        "franchise": ("wes-anderson-collection", "Wes Anderson Collection"),
        "game": {
            "slug": "rushmore",
            "title": "Rushmore",
            "release_year": 1998,
            "developer": "Wes Anderson",
            "publisher": "Touchstone Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1960s British Invasion",
            "summary": "Polymath tenth-grader Max Fischer wages an eccentric turf war over a teacher at Rushmore Academy."
        },
        "station": {
            "slug": "rushmore-academy-british-invasion",
            "title": "Rushmore Academy British Invasion Mix",
            "collection_type": "ost",
            "frequency_mhz": "KLOL / PA System",
            "genre_tags": ["British Invasion", "1960s Rock", "Baroque Pop"],
            "in_universe_location": "Rushmore Academy, Houston",
            "lore_description": "Max Fischer's backstage stage-manager cue deck of Creation, Kinks, and Faces classics."
        },
        "dj": ("max-fischer", "Max Fischer", "jason-schwartzman", "Jason Schwartzman"),
        "tracks": [
            (1, "Making Time", "The Creation", "Opening montage of Max Fischer's 17 extracurricular clubs at Rushmore Academy"),
            (2, "Ooh La La", "Faces", "Closing slow-motion curtain call dance with Miss Cross"),
            (3, "Nothin' in the World Can Stop Me Worryin' 'Bout That Girl", "The Kinks", "Herman Blume dives into the pool in slow motion holding a drink"),
            (4, "A Quick One, While He's Away", "The Who", "Max and Herman sabotage each other's bicycles, bees, and brakes"),
            (5, "Here Comes My Baby", "Cat Stevens", "Max rides his bike past Miss Cross's classroom"),
            (6, "The Wind", "Cat Stevens", "Quiet aquarium visit with Miss Cross"),
            (7, "I Am Waiting", "The Rolling Stones", "Max gets expelled from Rushmore Academy"),
            (8, "Concrete and Clay", "Unit 4 + 2", "Max builds the aquarium groundbreaking ceremony"),
            (9, "Rue St. Vincent", "Yves Montand", "Serpico school play performance"),
            (10, "Oh Yoko!", "John Lennon", "Max flies kites with Dirk Calloway"),
            (11, "Stephanie Says", "The Velvet Underground", "Barber shop visit with Bert Fischer"),
            (12, "Biff's Theme", "Mark Mothersbaugh", "Vietnam War play pyrotechnics finale"),
        ]
    },
    {
        "franchise": ("wes-anderson-collection", "Wes Anderson Collection"),
        "game": {
            "slug": "the-royal-tenenbaums",
            "title": "The Royal Tenenbaums",
            "release_year": 2001,
            "developer": "Wes Anderson",
            "publisher": "Touchstone Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1960s/1970s Folk & Baroque",
            "summary": "Estranged New York family of former child prodigies reunites at 111 Archer Avenue."
        },
        "station": {
            "slug": "111-archer-avenue-nyc-folk",
            "title": "111 Archer Avenue NYC Folk & Baroque Radio",
            "collection_type": "ost",
            "frequency_mhz": "WNYC / Turntable",
            "genre_tags": ["Baroque Pop", "Folk Rock", "Proto-Punk"],
            "in_universe_location": "111 Archer Avenue, New York",
            "lore_description": "Margot Tenenbaum's bathroom record player spinning Nico, Nick Drake, and Elliott Smith."
        },
        "dj": ("margot-tenenbaum", "Margot Tenenbaum", "gwyneth-paltrow", "Gwyneth Paltrow"),
        "tracks": [
            (1, "These Days", "Nico", "Margot steps off the Green Line bus in slow motion to meet Richie"),
            (2, "Needle in the Hay", "Elliott Smith", "Richie Tenenbaum shaves his beard in the bathroom mirror"),
            (3, "Fly", "Nick Drake", "Royal and Pagoda walk through New York City"),
            (4, "Judy Is a Punk", "Ramones", "Margot's secret smoking and travel montage"),
            (5, "Hey Jude", "Mutato Muzika Orchestra", "Opening prologue introducing all three Tenenbaum prodigies"),
            (6, "Me and Julio Down by the Schoolyard", "Paul Simon", "Royal takes Ari and Uzi on an unauthorized NYC adventure"),
            (7, "She Smiled Sweetly", "The Rolling Stones", "Richie and Margot talk inside the rooftop tent"),
            (8, "Ruby Tuesday", "The Rolling Stones", "Rooftop falcon Mordecai release"),
            (9, "Police & Thieves", "The Clash", "Eli Cash crashes his car into 111 Archer Avenue"),
            (10, "Wigwam", "Bob Dylan", "Royal's funeral procession at the end"),
            (11, "Everyone", "Van Morrison", "Closing credits montage"),
            (12, "Christmas Time Is Here", "Vince Guaraldi Trio", "Etheline and Henry's quiet study conversation"),
        ]
    },
]


def run_wave4():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False

    for entry in WAVE4_CATALOG:
        with conn.cursor() as cur:
            f_slug, f_name = entry["franchise"]
            cur.execute("SELECT id FROM franchises WHERE slug = %s LIMIT 1;", (f_slug,))
            row = cur.fetchone()
            if row:
                franchise_id = row[0]
            else:
                cur.execute("INSERT INTO franchises (slug, name) VALUES (%s, %s) RETURNING id;", (f_slug, f_name))
                franchise_id = cur.fetchone()[0]

            g = entry["game"]
            cur.execute("SELECT id FROM games WHERE slug = %s LIMIT 1;", (g["slug"],))
            row = cur.fetchone()
            if row:
                game_id = row[0]
            else:
                cur.execute(
                    "INSERT INTO games (franchise_id, slug, title, release_year, developer, publisher, platforms, era, summary) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;",
                    (franchise_id, g["slug"], g["title"], g["release_year"], g["developer"], g["publisher"], g["platforms"], g["era"], g["summary"]),
                )
                game_id = cur.fetchone()[0]

            s = entry["station"]
            cur.execute("SELECT id FROM audio_collections WHERE slug = %s LIMIT 1;", (s["slug"],))
            row = cur.fetchone()
            if row:
                collection_id = row[0]
            else:
                cur.execute(
                    "INSERT INTO audio_collections (game_id, slug, title, collection_type, frequency_mhz, genre_tags, in_universe_location, lore_description) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;",
                    (game_id, s["slug"], s["title"], s["collection_type"], s["frequency_mhz"], s["genre_tags"], s["in_universe_location"], s["lore_description"]),
                )
                collection_id = cur.fetchone()[0]

            if entry.get("dj"):
                dj_slug, dj_name, va_slug, va_name = entry["dj"]
                cur.execute("SELECT id FROM entities WHERE slug = %s LIMIT 1;", (dj_slug,))
                row = cur.fetchone()
                if row:
                    dj_id = row[0]
                else:
                    cur.execute("INSERT INTO entities (slug, name, entity_type) VALUES (%s, %s, 'fictional_dj') RETURNING id;", (dj_slug, dj_name))
                    dj_id = cur.fetchone()[0]

                cur.execute("SELECT id FROM entities WHERE slug = %s LIMIT 1;", (va_slug,))
                row = cur.fetchone()
                if row:
                    va_id = row[0]
                else:
                    cur.execute("INSERT INTO entities (slug, name, entity_type) VALUES (%s, %s, 'voice_actor') RETURNING id;", (va_slug, va_name))
                    va_id = cur.fetchone()[0]

                cur.execute(
                    "INSERT INTO collection_hosts (collection_id, dj_entity_id, voiced_by_entity_id, role_notes) SELECT %s, %s, %s, 'Host' WHERE NOT EXISTS (SELECT 1 FROM collection_hosts WHERE collection_id = %s AND dj_entity_id = %s);",
                    (collection_id, dj_id, va_id, collection_id, dj_id),
                )

        conn.commit()
        logger.info("=== Ingesting %s (%s) ===", g["title"], s["title"])
        for order, title, artist, context in entry["tracks"]:
            try:
                upsert_track_to_collection(conn, OfflineSpotifyStub(), collection_id, order, title, artist, in_game_context=context)
            except Exception as exc:
                conn.rollback()
                logger.warning("Skipped %s - %s: %s", artist, title, exc)

    conn.close()
    logger.info("MovieRadioDB Wave 4 catalog ingestion completed.")


if __name__ == "__main__":
    run_wave4()
