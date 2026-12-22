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


WAVE2_CATALOG = [
    {
        "franchise": ("new-line-cult", "New Line Cinema Cult"),
        "game": {
            "slug": "pump-up-the-volume",
            "title": "Pump Up the Volume",
            "release_year": 1990,
            "developer": "Allan Moyle",
            "publisher": "New Line Cinema",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray"],
            "era": "1990s Indie Radio",
            "summary": "Shy Arizona teenager Mark Hunter runs an illicit late-night pirate FM station as 'Hard Harry' that sparks a high school rebellion."
        },
        "station": {
            "slug": "hard-harry-pirate-fm",
            "title": "Hard Harry Pirate FM (92.5)",
            "collection_type": "radio_station",
            "frequency_mhz": "92.5 FM",
            "genre_tags": ["Alternative Rock", "Punk", "College Radio"],
            "in_universe_location": "Paradise Hills, Arizona",
            "lore_description": "Basement shortwave/FM pirate transmitter operated by Hard Harry after 10 PM."
        },
        "dj": ("hard-harry-mark-hunter", "Hard Harry", "christian-slater", "Christian Slater"),
        "tracks": [
            (1, "Everybody Knows", "Concrete Blonde", "Hard Harry's signature nightly sign-on anthem over Paradise Hills"),
            (2, "Why Can't I Fall in Love", "Ivan Neville", "Mark Hunter bikes home from Hubert Humphrey High before going on air"),
            (3, "Kick Out the Jams", "Bad Brains & Henry Rollins", "Hard Harry blasts pirate punk across suburban bedrooms"),
            (4, "If It Be Your Will", "Leonard Cohen", "Quiet late-night confession broadcast after Malcolm's call"),
            (5, "Tale O' the Twister", "Chagall Guevara", "Students distribute bootleg Hard Harry cassette tapes in school hallways"),
            (6, "We've Been Had", "Uncle Tupelo", "Mobile Jeep transmitter broadcast dodging the FCC triangulation van"),
            (7, "Wave of Mutilation (UK Surf)", "Pixies", "Nora Diniro tracks down Hard Harry's anonymous PO box"),
            (8, "Me and the Devil Blues", "Cowboy Junkies", "Midnight pirate broadcast during the principal's crack-down"),
            (9, "Stand!", "Liquid Jesus", "Students rally outside the high school parking lot"),
            (10, "Freedom of Speech", "Above the Law", "Hard Harry challenges school censorship over the airwaves"),
            (11, "Titanium Expose", "Sonic Youth", "High-speed desert chase evading FCC direction-finding trucks"),
            (12, "Everybody Knows (Original)", "Leonard Cohen", "Closing credits as dozens of new student pirate stations sign on"),
        ]
    },
    {
        "franchise": ("working-title-films", "Working Title Films"),
        "game": {
            "slug": "pirate-radio-2009",
            "title": "Pirate Radio (The Boat That Rocked)",
            "release_year": 2009,
            "developer": "Richard Curtis",
            "publisher": "Focus Features",
            "platforms": ["Theatrical", "DVD", "Blu-ray"],
            "era": "1960s Offshore Pirate",
            "summary": "1966 North Sea pirate radio ship defying the BBC's 45-minute daily pop limit with 24/7 rock and soul."
        },
        "station": {
            "slug": "radio-rock-north-sea",
            "title": "Radio Rock (North Sea Pirate Ship)",
            "collection_type": "radio_station",
            "frequency_mhz": "203m MW",
            "genre_tags": ["1960s Rock", "British Invasion", "Motown"],
            "in_universe_location": "North Sea International Waters",
            "lore_description": "Anchored trawler broadcasting banned rock and soul to 25 million British listeners."
        },
        "dj": ("the-count-radio-rock", "The Count", "philip-seymour-hoffman", "Philip Seymour Hoffman"),
        "tracks": [
            (1, "All Day and All of the Night", "The Kinks", "Opening 1966 montage of British teenagers tuning in under bedsheets"),
            (2, "Stay with Me", "Lorraine Ellison", "The Count's emotional late-night soul dedication from the studio deck"),
            (3, "Elenore", "The Turtles", "Gavin Kavanagh returns aboard the Radio Rock tender boat"),
            (4, "Dancing in the Street", "Martha and the Vandellas", "Morning DJ shift handover in the ship's galley"),
            (5, "My Generation", "The Who", "The Count defies the Marine Offences Act live on air"),
            (6, "So Long, Marianne", "Leonard Cohen", "Midnight watch on the North Sea bridge"),
            (7, "I Can See for Miles", "The Who", "Gavin and The Count climb the radio mast in a game of chicken"),
            (8, "These Arms of Mine", "Otis Redding", "Midnight Bob's 3 AM slow-jam broadcast"),
            (9, "Let's Spend the Night Together", "The Rolling Stones", "Saturday night boat party with visiting fans"),
            (10, "A Whiter Shade of Pale", "Procol Harum", "The Radio Rock trawler begins taking on water in the storm"),
            (11, "Father and Son", "Cat Stevens", "Quentin and Carl share a quiet moment on deck"),
            (12, "Stay with Me Baby", "Duffy", "Closing credits rescue flotilla montage"),
        ]
    },
    {
        "franchise": ("universal-70s", "Universal 1970s Classics"),
        "game": {
            "slug": "fm-1978",
            "title": "FM",
            "release_year": 1978,
            "developer": "John A. Alonzo",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray"],
            "era": "1970s AOR Radio",
            "summary": "Los Angeles free-form FM DJs barricade their studio to save album-oriented rock from corporate ad executives."
        },
        "station": {
            "slug": "qsky-94-7-fm-los-angeles",
            "title": "QSKY 94.7 FM Los Angeles",
            "collection_type": "radio_station",
            "frequency_mhz": "94.7 FM",
            "genre_tags": ["1970s AOR", "Classic Rock", "Soft Rock"],
            "in_universe_location": "Los Angeles, California",
            "lore_description": "Commercial-free rebel FM station barricaded by Jeff Dugan and the QSKY air staff."
        },
        "dj": ("jeff-dugan-qsky", "Jeff Dugan", "michael-brandon", "Michael Brandon"),
        "tracks": [
            (1, "FM (No Static at All)", "Steely Dan", "Title theme over Los Angeles freeways and QSKY transmitter towers"),
            (2, "Life in the Fast Lane", "Eagles", "Jeff Dugan's morning drive-time broadcast in L.A."),
            (3, "Tumbling Dice", "Linda Ronstadt", "Live concert simulcast broadcast from the civic auditorium"),
            (4, "We Will Rock You", "Queen", "DJs barricade the QSKY control room doors against police"),
            (5, "More Than a Feeling", "Boston", "Listeners rally in the parking lot below the studio"),
            (6, "Night Moves", "Bob Seger", "Late-night graveyard shift broadcast by Mother"),
            (7, "Breakdown", "Tom Petty and the Heartbreakers", "On-air rebellion against corporate Army ad mandates"),
            (8, "Lido Shuffle", "Boz Scaggs", "Afternoon studio spin by Eric Swan"),
            (9, "Cold as Ice", "Foreigner", "Showdown with corporate sales manager Regis Lamar"),
            (10, "Fly Like an Eagle", "Steve Miller Band", "Aerial helicopter shot over downtown Los Angeles"),
            (11, "Poor Poor Pitiful Me", "Linda Ronstadt", "Backstage dressing room broadcast feed"),
            (12, "Do It Again", "Steely Dan", "Victory broadcast as QSKY wins editorial independence"),
        ]
    },
    {
        "franchise": ("20th-century-comedy", "20th Century Fox Comedy"),
        "game": {
            "slug": "airheads",
            "title": "Airheads",
            "release_year": 1994,
            "developer": "Michael Lehmann",
            "publisher": "20th Century Fox",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray"],
            "era": "1990s Rock Comedy",
            "summary": "Unsigned L.A. metal trio The Lone Rangers hijack KPPX Rebel Radio with squirt guns just to get their demo played."
        },
        "station": {
            "slug": "kppx-93-7-rebel-radio",
            "title": "KPPX 93.7 Rebel Radio",
            "collection_type": "radio_station",
            "frequency_mhz": "93.7 FM",
            "genre_tags": ["Hard Rock", "Grunge", "Heavy Metal"],
            "in_universe_location": "Los Angeles, California",
            "lore_description": "Corporate-acquired L.A. rock station taken hostage by Chazz, Rex, and Pip."
        },
        "dj": ("ian-the-shark-kppx", "Ian 'The Shark'", "joe-mantegna", "Joe Mantegna"),
        "tracks": [
            (1, "Born to Raise Hell", "Motörhead feat. Ice-T & Whitfield Crane", "Opening credits and L.A. rock club circuit montage"),
            (2, "Degenerated", "The Lone Rangers (Reagan Youth cover)", "The Lone Rangers' demo tape finally spins live on KPPX"),
            (3, "Feed the Gods", "White Zombie", "Live outdoor concert performance in front of LAPD SWAT"),
            (4, "Bastardizing Jethro", "Primus", "Chazz, Rex, and Pip sneak into the KPPX lobby"),
            (5, "London", "Anthrax", "Crowd mosh pit erupts outside the radio station"),
            (6, "No Way Out", "DGeneration", "Ian 'The Shark' negotiates on air with police"),
            (7, "Fuel", "Stick", "Rex and Pip raid the KPPX CD library"),
            (8, "We're Not Gonna Take It", "Twisted Sister", "Hostages and band unite against corporate station manager Milo"),
            (9, "I'm the Man", "Anthrax", "Chazz reads his absurd hostage demands live on 93.7 FM"),
            (10, "Can't Give In", "Candlebox", "Late-night standoff inside the broadcast booth"),
            (11, "Curious George Blues", "Dig", "Pip plays drums on studio consoles"),
            (12, "Inheritance", "4 Non Blondes", "Closing credits after the Lone Rangers' prison album goes platinum"),
        ]
    },
    {
        "franchise": ("cameron-crowe-films", "Cameron Crowe Films"),
        "game": {
            "slug": "almost-famous",
            "title": "Almost Famous",
            "release_year": 2000,
            "developer": "Cameron Crowe",
            "publisher": "DreamWorks Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Rock Road Movie",
            "summary": "15-year-old Rolling Stone journalist William Miller goes on the 1973 road with fictional band Stillwater."
        },
        "station": {
            "slug": "1973-stillwater-tour-kmet",
            "title": "1973 Stillwater Tour Bus & KMET FM",
            "collection_type": "ost",
            "frequency_mhz": "94.7 KMET",
            "genre_tags": ["1970s Classic Rock", "Southern Rock", "Singer-Songwriter"],
            "in_universe_location": "Doris Tour Bus / Los Angeles",
            "lore_description": "Tour-bus cassette decks and L.A. FM radio scoring Stillwater's 1973 tour."
        },
        "dj": ("penny-lane-almost-famous", "Penny Lane", "kate-hudson", "Kate Hudson"),
        "tracks": [
            (1, "Tiny Dancer", "Elton John", "Full tour bus sing-along healing the band after the Topeka party"),
            (2, "America", "Simon & Garfunkel", "Anita leaves home to become a stewardess and hands William her record stash"),
            (3, "Fever Dog", "Stillwater", "Stillwater takes the stage in front of a packed 1973 arena"),
            (4, "Sparks", "The Who", "William opens Anita's secret stash of classic rock LPs under his bed"),
            (5, "It's All Over Now", "Rod Stewart", "Backstage pass arrival at the San Diego Sports Arena"),
            (6, "Simple Man", "Lynyrd Skynyrd", "Topeka house party before Russell climbs onto the roof"),
            (7, "That's the Way", "Led Zeppelin", "Quiet morning departure after the tour bus leaves Cleveland"),
            (8, "Everybody Knows This Is Nowhere", "Neil Young", "Cruising down the highway in the Stillwater tour bus"),
            (9, "Misty Mountain Hop", "Led Zeppelin", "Hotel room interview session with Russell Hammond"),
            (10, "River", "Joni Mitchell", "Penny Lane recovers in her New York hotel room"),
            (11, "Search and Destroy", "The Stooges", "Lester Bangs gives William late-night advice at the diner"),
            (12, "Tangerine", "Led Zeppelin", "Closing montage as Russell arrives at William's house for the interview"),
        ]
    },
    {
        "franchise": ("scorsese-crime", "Martin Scorsese Crime Classics"),
        "game": {
            "slug": "goodfellas",
            "title": "Goodfellas",
            "release_year": 1990,
            "developer": "Martin Scorsese",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1950s–1980s Crime",
            "summary": "Three decades of New York mob rise and paranoia scored by wall-to-wall jukebox and car-radio needle-drops."
        },
        "station": {
            "slug": "copacabana-nyc-mob-airwaves",
            "title": "Copacabana & NYC Mob Airwaves",
            "collection_type": "ost",
            "frequency_mhz": "WINS / Jukebox",
            "genre_tags": ["1950s Doo-Wop", "Classic Rock", "1960s Soul"],
            "in_universe_location": "Brooklyn / Copacabana NYC",
            "lore_description": "Brooklyn cabstand jukeboxes and 1980 helicopter-paranoia car radio."
        },
        "dj": ("henry-hill-goodfellas", "Henry Hill", "ray-liotta", "Ray Liotta"),
        "tracks": [
            (1, "Rags to Riches", "Tony Bennett", "Young Henry Hill narrates 'As far back as I can remember, I always wanted to be a gangster'"),
            (2, "Then He Kissed Me", "The Crystals", "Famous unbroken Steadicam tracking shot through the Copacabana kitchen"),
            (3, "Layla (Piano Exit)", "Derek and the Dominos", "Slow-motion discovery of the Lufthansa heist conspirators"),
            (4, "Gimme Shelter", "The Rolling Stones", "Henry Hill's cocaine-fueled Sunday helicopter paranoia in 1980"),
            (5, "Sunshine of Your Love", "Cream", "Jimmy Conway smokes at the bar plotting Morrie's fate"),
            (6, "Atlantis", "Donovan", "Billy Batts beaten inside Henry's club"),
            (7, "Jump into the Fire", "Harry Nilsson", "Henry drives frantically across Long Island dodging helicopters"),
            (8, "Beyond the Sea", "Bobby Darin", "Idlewild Airport cargo heist celebration"),
            (9, "Leader of the Pack", "The Shangri-Las", "Bamboo Lounge neighborhood hangout montage"),
            (10, "Mannish Boy", "Muddy Waters", "Henry sells stolen cigarettes outside the factory"),
            (11, "Monkey Man", "The Rolling Stones", "Paranoid Pittsburgh drug pickup"),
            (12, "My Way", "Sid Vicious", "Closing credits after Henry enters Witness Protection"),
        ]
    },
    {
        "franchise": ("danny-boyle-films", "Danny Boyle Films"),
        "game": {
            "slug": "trainspotting",
            "title": "Trainspotting",
            "release_year": 1996,
            "developer": "Danny Boyle",
            "publisher": "PolyGram Filmed Entertainment",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Britpop & Club",
            "summary": "Kinetic 1990s Edinburgh anti-hero classic defined by Iggy Pop, Underworld, Blur, and Pulp."
        },
        "station": {
            "slug": "1996-edinburgh-club-britpop",
            "title": "1996 Edinburgh Club & Britpop Mix",
            "collection_type": "ost",
            "frequency_mhz": "Forth FM / Club",
            "genre_tags": ["Britpop", "Techno", "Punk Rock"],
            "in_universe_location": "Edinburgh / London",
            "lore_description": "Edinburgh club anthems and 1990s British alternative classics."
        },
        "dj": ("mark-renton", "Mark Renton", "ewan-mcgregor", "Ewan McGregor"),
        "tracks": [
            (1, "Lust for Life", "Iggy Pop", "Opening 'Choose Life' sprint down Princes Street in Edinburgh"),
            (2, "Born Slippy .NUXX", "Underworld", "Renton walks across Waterloo Bridge with the bag of money in the finale"),
            (3, "Perfect Day", "Lou Reed", "Renton's overdose trip sinking into the carpet"),
            (4, "Mile End", "Pulp", "Moving into the squalid London flat"),
            (5, "Sing", "Blur", "Walking down the Edinburgh street after Tommy's funeral"),
            (6, "Atomic", "Sleeper", "Volcano nightclub scene with Diane"),
            (7, "Temptation", "New Order", "Morning after at Diane's parents' breakfast table"),
            (8, "Nightclubbing", "Iggy Pop", "Cold turkey withdrawal hallucinations in Renton's bedroom"),
            (9, "Deep Blue Day", "Brian Eno", "Diving into the 'Worst Toilet in Scotland'"),
            (10, "Trainspotting", "Primal Scream", "Corrour railway station trip in the Scottish Highlands"),
            (11, "A Final Hit", "Leftfield", "London heroin deal test run"),
            (12, "Closet Romantic", "Damon Albarn", "Closing beat as Renton steps into his new life"),
        ]
    },
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Universe"),
        "game": {
            "slug": "kill-bill-vol-1",
            "title": "Kill Bill: Vol. 1",
            "release_year": 2003,
            "developer": "Quentin Tarantino",
            "publisher": "Miramax Films",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2000s Martial Arts Grindhouse",
            "summary": "Revenge epic blending spaghetti-western whistles, Japanese surf rock, and Isaac Hayes soul."
        },
        "station": {
            "slug": "house-of-blue-leaves-airwaves",
            "title": "House of Blue Leaves & Okinawa Airwaves",
            "collection_type": "ost",
            "frequency_mhz": "Tokyo FM",
            "genre_tags": ["Japanese Garage Rock", "Spaghetti Western", "Funk"],
            "in_universe_location": "Tokyo / Okinawa",
            "lore_description": "The 5.6.7.8's live floor set at the House of Blue Leaves and grindhouse needle-drops."
        },
        "dj": ("the-bride-beatrix-kiddo", "The Bride (Beatrix Kiddo)", "uma-thurman", "Uma Thurman"),
        "tracks": [
            (1, "Bang Bang (My Baby Shot Me Down)", "Nancy Sinatra", "Black-and-white opening wedding chapel massacre"),
            (2, "Battle Without Honor or Humanity", "Tomoyasu Hotei", "O-Ren Ishii and the Crazy 88 stride into the House of Blue Leaves"),
            (3, "Woo Hoo", "The 5.6.7.8's", "Live band performance on the House of Blue Leaves balcony"),
            (4, "Twisted Nerve", "Bernard Herrmann", "Elle Driver whistles down the hospital corridor disguised as a nurse"),
            (5, "The Lonely Shepherd", "Gheorghe Zamfir", "Hattori Hanzo presents the samurai sword in Okinawa"),
            (6, "Run Fay Run", "Isaac Hayes", "Showdown in Pasadena with Vernita Green"),
            (7, "Green Hornet Theme", "Al Hirt", "Yellow-jumpsuit flight from Okinawa to Tokyo"),
            (8, "Ironside (Excerpt)", "Quincy Jones", "Red-screen fury flashback trigger"),
            (9, "Don't Let Me Be Misunderstood", "Santa Esmeralda", "Snowy Japanese garden sword duel against O-Ren Ishii"),
            (10, "Flower of Carnage", "Meiko Kaji", "O-Ren Ishii's final snow garden monologue"),
            (11, "Super 16", "Neu!", "Crazy 88 motorcycle escort through Tokyo streets"),
            (12, "Crane / White Lightning", "RZA & Charles Bernstein", "Training and limb-severing sword choreography"),
        ]
    },
    {
        "franchise": ("coen-brothers", "Coen Brothers Films"),
        "game": {
            "slug": "o-brother-where-art-thou",
            "title": "O Brother, Where Art Thou?",
            "release_year": 2000,
            "developer": "Joel & Ethan Coen",
            "publisher": "Touchstone Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1930s Depression Americana",
            "summary": "1937 Mississippi Odyssey where three escaped convicts become accidental radio sensations as The Soggy Bottom Boys."
        },
        "station": {
            "slug": "wezy-1937-mississippi-am",
            "title": "WEZY 1937 Mississippi Delta AM",
            "collection_type": "radio_station",
            "frequency_mhz": "WEZY AM",
            "genre_tags": ["Bluegrass", "Old-Time Country", "Delta Blues", "Gospel"],
            "in_universe_location": "Yazoo River, Mississippi",
            "lore_description": "Blind radio engineer Mr. Lund's rural Mississippi station broadcasting 'Man of Constant Sorrow' statewide."
        },
        "dj": ("pappy-odaniel-wezy", "Governor Pappy O'Daniel", "charles-durning", "Charles Durning"),
        "tracks": [
            (1, "Man of Constant Sorrow", "The Soggy Bottom Boys", "Recorded into a tin can at WEZY and performed live at Pappy O'Daniel's rally"),
            (2, "Big Rock Candy Mountain", "Harry McClintock", "Opening chain-gang escape through the Mississippi cotton fields"),
            (3, "Down to the River to Pray", "Alison Krauss", "White-robed congregation baptism along the river"),
            (4, "Didn't Leave Nobody but the Baby", "Emmylou Harris, Alison Krauss & Gillian Welch", "Three river sirens hypnotize Everett, Pete, and Delmar"),
            (5, "O Death", "Ralph Stanley", "A cappella Ku Klux Klan rally ceremony in the woods"),
            (6, "Hard Time Killing Floor Blues", "Chris Thomas King", "Tommy Johnson picked up at the crossroads with his guitar"),
            (7, "I'll Fly Away", "Alison Krauss & Gillian Welch", "Riding the boxcar out of town"),
            (8, "In the Highways", "The Peasall Sisters", "Wharvey girls perform at the campaign rally"),
            (9, "Keep on the Sunny Side", "The Whites", "Pappy O'Daniel's Flour Hour radio jingle"),
            (10, "Po' Lazarus", "James Carter & The Prisoners", "Chain gang sledgehammer work song"),
            (11, "You Are My Sunshine", "Norman Blake", "Homer Stokes's reform campaign broadcast"),
            (12, "Angel Band", "The Stanley Brothers", "Closing credits after the valley floods"),
        ]
    },
    {
        "franchise": ("ridley-scott-scifi", "Ridley Scott Sci-Fi"),
        "game": {
            "slug": "blade-runner-1982",
            "title": "Blade Runner",
            "release_year": 1982,
            "developer": "Ridley Scott",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "LaserDisc", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Cyberpunk Noir",
            "summary": "Rain-drenched November 2019 Los Angeles tech-noir scored by Vangelis's Yamaha CS-80 synthesizer masterpiece."
        },
        "station": {
            "slug": "2019-los-angeles-vangelis-radio",
            "title": "2019 Los Angeles Vangelis & Animoid Radio",
            "collection_type": "score",
            "frequency_mhz": "Spinner Comms",
            "genre_tags": ["Ambient Synth", "Cyberpunk Score", "Space Jazz"],
            "in_universe_location": "2019 Los Angeles / Tyrell Pyramid",
            "lore_description": "Vangelis CS-80 synthesizer score and nocturnal Spinner police-cruiser radio chatter."
        },
        "dj": ("rick-deckard-2019", "Rick Deckard", "harrison-ford", "Harrison Ford"),
        "tracks": [
            (1, "Main Titles (Blade Runner)", "Vangelis", "Flying Spinner sweeps over the flaming industrial towers of 2019 Los Angeles"),
            (2, "Blade Runner Blues", "Vangelis", "Deckard stands on his apartment balcony in the acid rain after retiring Zhora"),
            (3, "Love Theme", "Vangelis", "Saxophone noir cue in Deckard's apartment with Rachael"),
            (4, "Memories of Green", "Vangelis", "Rachael examines her childhood photographs at the piano"),
            (5, "Tears in Rain", "Vangelis", "Roy Batty's rooftop monologue in the pouring rain"),
            (6, "Tales of the Future", "Vangelis & Demis Roussos", "Animoid Row street market pursuit"),
            (7, "Rachel's Song", "Vangelis & Mary Hopkin", "Tyrell Corporation pyramid sunset interview"),
            (8, "Damask Rose", "Vangelis", "Taffey Lewis's Snake Pit nightclub dressing room"),
            (9, "Wait for Me", "Vangelis", "J.F. Sebastian's Bradbury Building apartment"),
            (10, "Blush Response", "Vangelis", "Leon Kowalski Voight-Kampff interrogation"),
            (11, "One More Kiss, Dear", "Vangelis & Don Percival", "1930s radio crooner echo through neon L.A. alleys"),
            (12, "End Titles (Blade Runner)", "Vangelis", "High-energy synthesizer finale over closing credits"),
        ]
    },
]


def run_wave2():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False

    for entry in WAVE2_CATALOG:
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
    logger.info("MovieRadioDB Wave 2 catalog ingestion completed.")


if __name__ == "__main__":
    run_wave2()
