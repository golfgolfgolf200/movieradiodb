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


WAVE3_CATALOG = [
    {
        "franchise": ("spike-lee-joints", "Spike Lee Joints"),
        "game": {
            "slug": "do-the-right-thing",
            "title": "Do the Right Thing",
            "release_year": 1989,
            "developer": "Spike Lee",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Brooklyn Hip-Hop & Soul",
            "summary": "Hottest day of the summer in Bedford-Stuyvesant, Brooklyn narrated live from storefront studio We Love Radio 108 FM."
        },
        "station": {
            "slug": "we-love-radio-108-fm",
            "title": "We Love Radio 108 FM (Mister Señor Love Daddy)",
            "collection_type": "radio_station",
            "frequency_mhz": "108.0 FM",
            "genre_tags": ["Golden Age Hip-Hop", "1980s R&B", "Jazz"],
            "in_universe_location": "Bedford-Stuyvesant, Brooklyn",
            "lore_description": "Storefront window radio booth operated by Mister Señor Love Daddy on Stuyvesant Avenue."
        },
        "dj": ("mister-senor-love-daddy", "Mister Señor Love Daddy", "samuel-l-jackson", "Samuel L. Jackson"),
        "tracks": [
            (1, "Fight the Power", "Public Enemy", "Radio Raheem blasts his boombox down the block and Rosie Perez dances in the opening titles"),
            (2, "Can't Stand It", "Steel Pulse", "Mister Señor Love Daddy's morning 'Wake Up!' wake-up call across Bed-Stuy"),
            (3, "Why Don't We Try?", "Eu", "Afternoon stoop hangout outside Sal's Famous Pizzeria"),
            (4, "Don't Shoot Me", "Take 6", "A cappella harmony break during the heatwave"),
            (5, "Hard to Say", "Lori Perry", "Mookie and Tina cool off with ice cubes"),
            (6, "Prove to Me", "Perri", "Sunset transition on Stuyvesant Avenue"),
            (7, "Feel So Good", "Perri", "Neighborhood kids open the fire hydrant in the street"),
            (8, "My Fantasy", "Teddy Riley feat. Guy", "Mookie delivers pizza across the block"),
            (9, "Party Hearty", "Eu", "Block party street celebration"),
            (10, "Never Explain Love", "Al Jarreau", "Da Mayor and Mother Sister talk from the brownstone window"),
            (11, "Tu Y Yo / We Love", "Rubén Blades", "Puerto Rican stoop dominoes and boombox showdown"),
            (12, "Love Daddy Roll Call", "Samuel L. Jackson", "Mister Señor Love Daddy shouts out every soul and jazz legend live on 108 FM"),
        ]
    },
    {
        "franchise": ("universal-comedy-classics", "Universal Comedy Classics"),
        "game": {
            "slug": "the-blues-brothers",
            "title": "The Blues Brothers",
            "release_year": 1980,
            "developer": "John Landis",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Chicago R&B",
            "summary": "Jake and Elwood Blues reunite their rhythm-and-blues band on a 'mission from God' across Chicago."
        },
        "station": {
            "slug": "chicago-rhythm-and-blues-radio",
            "title": "1980 Chicago R&B & Bluesmobile 8-Track",
            "collection_type": "ost",
            "frequency_mhz": "WBBM / 8-Track",
            "genre_tags": ["Chicago Blues", "Soul", "Rhythm & Blues"],
            "in_universe_location": "Chicago / Palace Hotel Ballroom",
            "lore_description": "Decommissioned Mount Prospect police cruiser 8-track deck and live Chicago soul revues."
        },
        "dj": ("elwood-blues", "Elwood Blues", "dan-aykroyd", "Dan Aykroyd"),
        "tracks": [
            (1, "Everybody Needs Somebody to Love", "The Blues Brothers", "Palace Hotel Ballroom comeback show in front of the Chicago police"),
            (2, "Shake a Tail Feather", "Ray Charles", "Ray Charles's Music Exchange street dance outside the pawnshop"),
            (3, "Think", "Aretha Franklin", "Aretha Franklin's soul food diner showdown with Matt 'Guitar' Murphy"),
            (4, "Sweet Home Chicago", "The Blues Brothers", "Encore performance before Jake and Elwood escape through the tunnel"),
            (5, "Gimme Some Lovin'", "The Blues Brothers", "Bob's Country Bunker roadhouse gig behind chicken wire"),
            (6, "Minnie the Moocher", "Cab Calloway", "Cab Calloway stalls the Palace Hotel audience in a white tuxedo"),
            (7, "Boom Boom", "John Lee Hooker", "Live Maxwell Street market sidewalk performance"),
            (8, "Peter Gunn Theme", "Henry Mancini", "Bluesmobile highway chase into downtown Chicago"),
            (9, "She Caught the Katy", "The Blues Brothers", "Elwood picks Jake up outside Joliet Prison in the Bluesmobile"),
            (10, "Theme from Rawhide", "The Blues Brothers", "Calming angry country patrons at Bob's Country Bunker"),
            (11, "The Old Landmark", "James Brown", "Triple Rock Baptist Church epiphany service"),
            (12, "Jailhouse Rock", "The Blues Brothers", "Closing prison cafeteria performance with the whole band"),
        ]
    },
    {
        "franchise": ("kubrick-collection", "Stanley Kubrick Collection"),
        "game": {
            "slug": "a-clockwork-orange",
            "title": "A Clockwork Orange",
            "release_year": 1971,
            "developer": "Stanley Kubrick",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Electronic Classical",
            "summary": "Dystopian near-future Britain scored by Wendy Carlos's Moog synthesizer transcriptions of Beethoven and Rossini."
        },
        "station": {
            "slug": "korova-milkbar-moog-radio",
            "title": "Korova Milkbar & Moog Classical Airwaves",
            "collection_type": "score",
            "frequency_mhz": "BBC Futuristic",
            "genre_tags": ["Moog Synthesizer", "Classical", "Avant-Garde"],
            "in_universe_location": "Dystopian London",
            "lore_description": "Wendy Carlos Moog modular synthesizer arrangements piped into Alex DeLarge's cassette deck."
        },
        "dj": ("alex-delarge", "Alex DeLarge", "malcolm-mcdowell", "Malcolm McDowell"),
        "tracks": [
            (1, "Title Music from A Clockwork Orange", "Wendy Carlos", "Slow zoom out from Alex's eyes inside the Korova Milkbar"),
            (2, "Singin' in the Rain", "Gene Kelly", "Closing credits and infamous home invasion sequence"),
            (3, "March from A Clockwork Orange (Ninth Symphony, Fourth Movement)", "Wendy Carlos", "Alex listens to Ludwig Van on his bedroom micro-cassette player"),
            (4, "The Thieving Magpie (Abridged)", "Gioachino Rossini", "Abandoned casino brawl against Billyboy's gang"),
            (5, "William Tell Overture (Abridged)", "Wendy Carlos", "Fast-motion bedroom sequence in Alex's flat"),
            (6, "Pomp and Circumstance March No. 1", "Edward Elgar", "Minister of the Interior visits Alex in prison"),
            (7, "Timesteps (Excerpt)", "Wendy Carlos", "Ludovico Technique aversion-therapy cinema screening"),
            (8, "Overture to the Sun", "Terry Tucker", "Chelsea Drugstore record-boutique browsing scene"),
            (9, "I Want to Marry a Lighthouse Keeper", "Erika Eigen", "Returning home to find Joe the lodger living in his room"),
            (10, "Beethoviana", "Wendy Carlos", "Hospital recovery and stereo speaker test at the finale"),
            (11, "Theme from A Clockwork Orange (Beethoviana)", "Wendy Carlos", "Durango 95 midnight joyride down country lanes"),
            (12, "Suicide Scherzo (Ninth Symphony, Second Movement)", "Wendy Carlos", "Trapped in the upstairs bedroom at HOME"),
        ]
    },
    {
        "franchise": ("coen-brothers", "Coen Brothers Films"),
        "game": {
            "slug": "the-big-lebowski",
            "title": "The Big Lebowski",
            "release_year": 1998,
            "developer": "Joel & Ethan Coen",
            "publisher": "Gramercy Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Cult Comedy",
            "summary": "1991 Los Angeles neo-noir bowling odyssey driven by The Dude's Creedence Clearwater Revival cassette tapes."
        },
        "station": {
            "slug": "venice-beach-bowling-ccr-tape",
            "title": "Hollywood Star Lanes & Creedence Tape",
            "collection_type": "ost",
            "frequency_mhz": "KUSC / Cassette",
            "genre_tags": ["Swamp Rock", "Psychedelic", "Classic Rock"],
            "in_universe_location": "Venice Beach / Hollywood Star Lanes",
            "lore_description": "The Dude's recovered Ford Torino cassette deck and psychedelic dream-sequence jukebox."
        },
        "dj": ("the-stranger-lebowski", "The Stranger", "sam-elliott", "Sam Elliott"),
        "tracks": [
            (1, "The Man in Me", "Bob Dylan", "Opening bowling alley montage and The Dude's flying dream sequence"),
            (2, "Just Dropped In (To See What Condition My Condition Was In)", "Kenny Rogers & The First Edition", "Jackie Treehorn's psychedelic bowling pin dance hallucination"),
            (3, "Hotel California", "Gipsy Kings", "Jesus Quintana polishes his purple bowling ball in slow motion"),
            (4, "Lookin' Out My Back Door", "Creedence Clearwater Revival", "The Dude slaps the roof of his Ford Torino while drinking a White Russian"),
            (5, "Tumbling Tumbleweeds", "Sons of the Pioneers", "The Stranger introduces Los Angeles and The Dude in the opening narration"),
            (6, "Run Through the Jungle", "Creedence Clearwater Revival", "Walter Sobchak tosses the 'ringer' briefcase from the moving car"),
            (7, "Dead Flowers", "Townes Van Zandt", "Closing credits after Donny's ashes scatter on the cliffs"),
            (8, "Oye Como Va", "Santana", "Jesus Quintana threatens Walter and The Dude at the lane"),
            (9, "Peaceful Easy Feeling", "Eagles", "Taxi cab argument before The Dude gets kicked out onto the street"),
            (10, "Her Eyes Are a Blue Million Miles", "Captain Beefheart", "Maude Lebowski's loft painting sequence"),
            (11, "Viva Las Vegas", "Shawn Colvin", "Highway drive montage"),
            (12, "Requiem in D Minor: Lacrimosa", "Wolfgang Amadeus Mozart", "Bunny Lebowski's convertible arrival at the mansion"),
        ]
    },
    {
        "franchise": ("kubrick-collection", "Stanley Kubrick Collection"),
        "game": {
            "slug": "2001-a-space-odyssey",
            "title": "2001: A Space Odyssey",
            "release_year": 1968,
            "developer": "Stanley Kubrick",
            "publisher": "Metro-Goldwyn-Mayer",
            "platforms": ["70mm Cinerama", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Sci-Fi Landmark",
            "summary": "Humanity's evolution from the African savannah to Jupiter scored by Strauss waltzes and Ligeti choral works."
        },
        "station": {
            "slug": "discovery-one-hal-9000-classical",
            "title": "Discovery One & Space Station V Classical Feed",
            "collection_type": "score",
            "frequency_mhz": "Deep Space Comms",
            "genre_tags": ["Symphonic", "Avant-Garde Choral", "Space Waltz"],
            "in_universe_location": "Orbit / Discovery One",
            "lore_description": "Orbital docking waltzes and HAL 9000's final memory-bank lullaby."
        },
        "dj": ("hal-9000", "HAL 9000", "douglas-rain", "Douglas Rain"),
        "tracks": [
            (1, "Also sprach Zarathustra", "Richard Strauss", "Opening planetary alignment sunrise and the Dawn of Man bone-to-satellite match cut"),
            (2, "The Blue Danube", "Johann Strauss II", "Pan Am Orion III spaceplane docking ballet with Space Station V"),
            (3, "Lux Aeterna", "György Ligeti", "Moonbus flight across Clavius crater toward the Tycho monolith"),
            (4, "Atmosphères", "György Ligeti", "Overture and Stargate corridor light-speed voyage"),
            (5, "Requiem for Soprano, Mezzo-Soprano, Two Mixed Choirs and Orchestra", "György Ligeti", "Apes touch the black monolith at dawn"),
            (6, "Gayane Ballet Suite (Adagio)", "Aram Khachaturian", "Frank Poole jogging inside the Discovery One centrifuge"),
            (7, "Daisy Bell (Bicycle Built for Two)", "HAL 9000 (Douglas Rain)", "Dave Bowman disconnects HAL 9000's logic memory center"),
            (8, "The Blue Danube (Reprise)", "Johann Strauss II", "Closing credits waltz after the Star Child appears"),
            (9, "Adventures (Excerpt)", "György Ligeti", "White neoclassical bedroom echoes beyond Jupiter"),
            (10, "Also sprach Zarathustra (Star Child Finale)", "Richard Strauss", "The Star Child gazes down upon Earth"),
            (11, "Jupiter and Beyond the Infinite", "György Ligeti", "Pod bay entry into the monolith orbit"),
            (12, "Clavius Base Transmission", "HAL 9000", "BBC 12 interview broadcast aboard Discovery One"),
        ]
    },
    {
        "franchise": ("paramount-70s-classics", "Paramount 1970s Classics"),
        "game": {
            "slug": "saturday-night-fever",
            "title": "Saturday Night Fever",
            "release_year": 1977,
            "developer": "John Badham",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Brooklyn Disco",
            "summary": "Bay Ridge paint-store clerk Tony Manero rules the illuminated dancefloor of 2001 Odyssey every Saturday night."
        },
        "station": {
            "slug": "2001-odyssey-brooklyn-disco-fm",
            "title": "2001 Odyssey Brooklyn Disco & WKTU",
            "collection_type": "ost",
            "frequency_mhz": "92.3 WKTU",
            "genre_tags": ["1970s Disco", "Funk", "Pop"],
            "in_universe_location": "Bay Ridge, Brooklyn",
            "lore_description": "Monty's booth at 2001 Odyssey spinning Bee Gees and Kool & The Gang."
        },
        "dj": ("monty-2001-odyssey", "DJ Monty", "monti-rock-iii", "Monti Rock III"),
        "tracks": [
            (1, "Stayin' Alive", "Bee Gees", "Tony Manero struts down 86th Street in Brooklyn carrying a can of paint"),
            (2, "Night Fever", "Bee Gees", "Line dance choreography across the light-up floor at 2001 Odyssey"),
            (3, "How Deep Is Your Love", "Bee Gees", "Tony and Stephanie ride the subway to Manhattan at dawn"),
            (4, "More Than a Woman", "Bee Gees", "Tony and Stephanie rehearse their ballroom routine in the dance studio"),
            (5, "You Should Be Dancing", "Bee Gees", "Tony Manero's solo dancefloor showcase at 2001 Odyssey"),
            (6, "Disco Inferno", "The Trammps", "Mid-night club peak as Monty hypes the Brooklyn crowd"),
            (7, "Boogie Shoes", "KC and the Sunshine Band", "Faces group warm-up on the dancefloor"),
            (8, "A Fifth of Beethoven", "Walter Murphy", "Opening club arrival at 2001 Odyssey"),
            (9, "If I Can't Have You", "Yvonne Elliman", "Dance competition finals night"),
            (10, "Open Sesame", "Kool & The Gang", "Late-night club groove"),
            (11, "Jive Talkin'", "Bee Gees", "Tony gets dressed in his bedroom mirror"),
            (12, "Manhattan Skyline", "David Shire", "Crossing the Verrazzano-Narrows Bridge at night"),
        ]
    },
    {
        "franchise": ("paramount-90s-classics", "Paramount 1990s Classics"),
        "game": {
            "slug": "forrest-gump",
            "title": "Forrest Gump",
            "release_year": 1994,
            "developer": "Robert Zemeckis",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1950s–1980s American Jukebox",
            "summary": "Four decades of modern American history chronicled through 32 era-defining radio hits."
        },
        "station": {
            "slug": "greenbow-to-vietnam-american-jukebox",
            "title": "Greenbow to Vietnam American Jukebox",
            "collection_type": "ost",
            "frequency_mhz": "AFN / AM Gold",
            "genre_tags": ["1960s Rock", "Folk Rock", "1950s Rock & Roll", "Motown"],
            "in_universe_location": "Savannah Bench / Mekong Delta",
            "lore_description": "Era-spanning American radio soundtrack from Elvis Presley to Fleetwood Mac."
        },
        "dj": ("forrest-gump-narrator", "Forrest Gump", "tom-hanks", "Tom Hanks"),
        "tracks": [
            (1, "Fortunate Son", "Creedence Clearwater Revival", "Helicopter arrival in Vietnam as Lieutenant Dan greets Forrest and Bubba"),
            (2, "All Along the Watchtower", "The Jimi Hendrix Experience", "Mekong Delta monsoon patrol before the ambush"),
            (3, "California Dreamin'", "The Mamas & The Papas", "Forrest writes letters to Jenny from the rain-soaked jungle"),
            (4, "Respect", "Aretha Franklin", "Jenny performs at the strip club in Memphis"),
            (5, "Hound Dog", "Elvis Presley", "Young Forrest teaches Elvis his hip-shaking dance in Greenbow"),
            (6, "San Francisco (Be Sure to Wear Flowers in Your Hair)", "Scott McKenzie", "1967 Haight-Ashbury hippie bus arrival"),
            (7, "Turn! Turn! Turn!", "The Byrds", "1960s anti-war rally montage"),
            (8, "Sweet Home Alabama", "Lynyrd Skynyrd", "Forrest and Jenny dance at the Greenbow reunion"),
            (9, "Go Your Own Way", "Fleetwood Mac", "Forrest begins his three-year cross-country run"),
            (10, "Running on Empty", "Jackson Browne", "Crossing Monument Valley with followers trailing behind"),
            (11, "For What It's Worth", "Buffalo Springfield", "Night patrol through the Vietnamese elephant grass"),
            (12, "Free Bird", "Lynyrd Skynyrd", "Jenny stands on the hotel balcony ledge in Los Angeles"),
        ]
    },
    {
        "franchise": ("sofia-coppola-films", "Sofia Coppola Films"),
        "game": {
            "slug": "lost-in-translation",
            "title": "Lost in Translation",
            "release_year": 2003,
            "developer": "Sofia Coppola",
            "publisher": "Focus Features",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2000s Shoegaze & Dream Pop",
            "summary": "Jet-lagged Tokyo nights scored by Kevin Shields, My Bloody Valentine, The Jesus and Mary Chain, and Phoenix."
        },
        "station": {
            "slug": "tokyo-park-hyatt-midnight-fm",
            "title": "Tokyo Park Hyatt Midnight & Shibuya FM",
            "collection_type": "ost",
            "frequency_mhz": "J-Wave 81.3",
            "genre_tags": ["Shoegaze", "Dream Pop", "Ambient Electronic"],
            "in_universe_location": "Shinjuku / Shibuya, Tokyo",
            "lore_description": "Neon taxi rides across Shibuya Crossing and 52nd-floor New York Bar nights."
        },
        "dj": ("bob-harris-tokyo", "Bob Harris", "bill-murray", "Bill Murray"),
        "tracks": [
            (1, "Just Like Honey", "The Jesus and Mary Chain", "Bob whispers in Charlotte's ear on a crowded Tokyo street and rides toward Narita"),
            (2, "Sometimes", "My Bloody Valentine", "Charlotte gazes out the taxi window at neon Shinjuku skyscrapers"),
            (3, "Alone in Kyoto", "Air", "Charlotte rides the bullet train and walks through Kyoto temples"),
            (4, "City Girl", "Kevin Shields", "Late-night Tokyo cityscape montage"),
            (5, "Too Young", "Phoenix", "House party in Daikanyama with Charlie Brown"),
            (6, "More Than This", "Roxy Music", "Bob Harris sings karaoke in the private booth"),
            (7, "Brass in Pocket", "The Pretenders", "Charlotte sings karaoke in a pink wig"),
            (8, "Girls", "Death in Vegas", "Opening taxi ride from Narita Airport into Tokyo"),
            (9, "Ikebana", "Kevin Shields", "Charlotte arranges flowers in her hotel room"),
            (10, "Tommib", "Squarepusher", "Strip club sequence in Shinjuku"),
            (11, "Goodbye", "Kevin Shields", "Quiet morning in the Park Hyatt lobby"),
            (12, "The State We're In", "The Chemical Brothers", "Late-night arcade games in Shibuya"),
        ]
    },
    {
        "franchise": ("disney-scifi", "Disney Sci-Fi Classics"),
        "game": {
            "slug": "tron-legacy",
            "title": "Tron: Legacy",
            "release_year": 2010,
            "developer": "Joseph Kosinski",
            "publisher": "Walt Disney Studios",
            "platforms": ["IMAX 3D", "Blu-ray", "4K UHD", "Disney+"],
            "era": "2010s Electronic Orchestral",
            "summary": "Sam Flynn enters the digital frontier of The Grid scored end-to-end by Daft Punk."
        },
        "station": {
            "slug": "the-grid-daft-punk-end-of-line",
            "title": "The Grid & End of Line Club Broadcast",
            "collection_type": "score",
            "frequency_mhz": "Grid 89.0",
            "genre_tags": ["French Electro", "Orchestral Synth", "Cyberpunk"],
            "in_universe_location": "The Grid / End of Line Club",
            "lore_description": "Daft Punk's DJ booth inside Castor's End of Line Club above Tron City."
        },
        "dj": ("daft-punk-end-of-line", "Daft Punk (MP3 Programs)", "daft-punk", "Thomas Bangalter & Guy-Manuel de Homem-Christo"),
        "tracks": [
            (1, "Derezzed", "Daft Punk", "Daft Punk spins live in the End of Line Club booth as fight breaks out"),
            (2, "The Son of Flynn", "Daft Punk", "Sam Flynn rides his Ducati through downtown streets to Flynn's Arcade"),
            (3, "The Grid", "Daft Punk & Jeff Bridges", "Kevin Flynn narrates the birth of the digital frontier"),
            (4, "End of Line", "Daft Punk", "Arrival at Castor's high-rise club above Tron City"),
            (5, "Recognizer", "Daft Punk", "Sam is captured by a Recognizer patrol ship"),
            (6, "The Game Has Changed", "Daft Punk", "Light Cycle arena battle against Clu's squad"),
            (7, "Solar Sailer", "Daft Punk", "Voyage aboard the Solar Sailer toward the portal"),
            (8, "Separate Ways (Worlds Apart)", "Journey", "Sam powers up the dusty 1980s jukebox inside Flynn's Arcade"),
            (9, "Sweet Dreams (Are Made of This)", "Eurythmics", "Flynn's Arcade basement power-up sequence"),
            (10, "Fall", "Daft Punk", "Clu's carrier airship battle"),
            (11, "Outlands", "Daft Punk", "Quorra rescues Sam in the Light Runner off-road"),
            (12, "Tron Legacy (End Titles)", "Daft Punk", "Closing credits synth-orchestra suite"),
        ]
    },
    {
        "franchise": ("miramax-cult", "Miramax Cult Classics"),
        "game": {
            "slug": "the-crow-1994",
            "title": "The Crow",
            "release_year": 1994,
            "developer": "Alex Proyas",
            "publisher": "Miramax Films",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Gothic Alternative",
            "summary": "Rain-soaked Devil's Night Detroit revenge fable anchored by Nine Inch Nails, The Cure, and Stone Temple Pilots."
        },
        "station": {
            "slug": "devils-night-detroit-goth-fm",
            "title": "Devil's Night Detroit Goth & Industrial FM",
            "collection_type": "ost",
            "frequency_mhz": "89X Detroit",
            "genre_tags": ["Gothic Rock", "Industrial", "Grunge"],
            "in_universe_location": "Devil's Night Detroit",
            "lore_description": "Nocturnal Detroit rock radio and Hangman's Joke rooftop guitar solos."
        },
        "dj": ("eric-draven", "Eric Draven", "brandon-lee", "Brandon Lee"),
        "tracks": [
            (1, "Burn", "The Cure", "Eric Draven applies his white-and-black makeup in the rain-streaked loft mirror"),
            (2, "Dead Souls", "Nine Inch Nails", "Eric leaps across burning Detroit rooftops pursuing Tin Tin and Funboy"),
            (3, "Big Empty", "Stone Temple Pilots", "Eric confronts Top Dollar's lieutenants"),
            (4, "Golgotha Tenement Blues", "Machines of Loving Grace", "Devil's Night arson fires erupt across Detroit"),
            (5, "Time Baby III", "Medicine", "Live club performance at My Life with the Thrill Kill Kult's venue"),
            (6, "After the Flesh", "My Life with the Thrill Kill Kult", "Top Dollar's nightclub shootout"),
            (7, "Darkness", "Rage Against the Machine", "T-Bird's Thunderbird car-bomb chase"),
            (8, "Color Me Once", "Violent Femmes", "Gideon's pawnshop explosion"),
            (9, "Ghostrider", "Rollins Band", "Police precinct showdown with Sergeant Albrecht"),
            (10, "Milktoast", "Helmet", "Alleyway confrontation in the pouring rain"),
            (11, "The Badge", "Pantera", "My Life with the Thrill Kill Kult club brawl"),
            (12, "It Can't Rain All the Time", "Jane Siberry", "Closing church rooftop resolution and end credits"),
        ]
    },
]


def run_wave3():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False

    for entry in WAVE3_CATALOG:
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
    logger.info("MovieRadioDB Wave 3 catalog ingestion completed.")


if __name__ == "__main__":
    run_wave3()
