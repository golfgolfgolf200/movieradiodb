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


WAVE1_CATALOG = [
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Universe"),
        "game": {
            "slug": "reservoir-dogs",
            "title": "Reservoir Dogs",
            "release_year": 1992,
            "developer": "Quentin Tarantino",
            "publisher": "Miramax Films",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Crime",
            "summary": "1992 diamond-heist thriller anchored by K-Billy's Super Sounds of the Seventies radio broadcast."
        },
        "station": {
            "slug": "k-billys-super-sounds-of-the-seventies",
            "title": "K-Billy's Super Sounds of the Seventies",
            "collection_type": "radio_station",
            "frequency_mhz": "K-Billy AM",
            "genre_tags": ["1970s Pop", "Classic Rock", "AM Gold"],
            "in_universe_location": "Los Angeles Warehouse",
            "lore_description": "Deadpan 1970s AM radio countdown hosted by K-Billy throughout the warehouse standoff."
        },
        "dj": ("k-billy-reservoir-dogs", "K-Billy", "steven-wright", "Steven Wright"),
        "tracks": [
            (1, "Stuck in the Middle with You", "Stealers Wheel", "Mr. Blonde turns on K-Billy and dances with Officer Marvin Nash in the warehouse"),
            (2, "Little Green Bag", "George Baker Selection", "Slow-motion opening credits walk out of the Los Angeles diner"),
            (3, "Hooked on a Feeling", "Blue Swede", "K-Billy's Super Sounds of the Seventies weekend broadcast intro"),
            (4, "Coconut", "Harry Nilsson", "Closing credits roll after the final warehouse Mexican standoff"),
            (5, "Magic Carpet Ride", "Steppenwolf", "Mr. Pink flees the diamond store shootout on foot"),
            (6, "Fool for Love", "Sandy Rogers", "Flashback sequence detailing Mr. Orange's undercover preparation"),
            (7, "Harvest Moon", "Bedlam", "K-Billy mid-day DJ monologue transition"),
            (8, "I Gotcha", "Joe Tex", "Mr. Blonde arrives at the warehouse with a hostage in his trunk"),
            (9, "Bohemian Rhapsody", "Queen", "Referenced during the diner tip debate"),
            (10, "Like a Virgin", "Madonna", "Opening diner booth discussion led by Mr. Brown"),
            (11, "Heartache Tonight", "Eagles", "K-Billy 70s flashback segue"),
            (12, "Super Sounds Jingle", "K-Billy", "Station identification bumper voiced by Steven Wright"),
        ]
    },
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Universe"),
        "game": {
            "slug": "pulp-fiction",
            "title": "Pulp Fiction",
            "release_year": 1994,
            "developer": "Quentin Tarantino",
            "publisher": "Miramax Films",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Neo-Noir",
            "summary": "Interlocking Los Angeles crime chapters driven by surf rock, soul needle-drops, and Jack Rabbit Slim's jukebox."
        },
        "station": {
            "slug": "jack-rabbit-slims-la-airwaves",
            "title": "Jack Rabbit Slim's & L.A. Airwaves",
            "collection_type": "ost",
            "frequency_mhz": "L.A. Jukebox",
            "genre_tags": ["Surf Rock", "Soul", "1950s Rock & Roll"],
            "in_universe_location": "Jack Rabbit Slim's, Los Angeles",
            "lore_description": "1950s themed diner jukebox and Los Angeles car-radio needle-drops."
        },
        "dj": ("ed-sullivan-emcee", "Jack Rabbit Slim's Emcee", "steve-buscemi", "Steve Buscemi"),
        "tracks": [
            (1, "Misirlou", "Dick Dale & His Del-Tones", "Explosive opening title sequence immediately following the Hawthorne Grill holdup"),
            (2, "You Never Can Tell", "Chuck Berry", "Vincent Vega and Mia Wallace twist contest at Jack Rabbit Slim's"),
            (3, "Girl, You'll Be a Woman Soon", "Urge Overkill", "Mia Wallace dances alone in her living room before finding Vincent's heroin"),
            (4, "Son of a Preacher Man", "Dusty Springfield", "Vincent arrives at Mia Wallace's house and listens via reel-to-reel"),
            (5, "Jungle Boogie", "Kool & The Gang", "Jules and Vincent drive to Brett's apartment discussing Royale with Cheese"),
            (6, "Let's Stay Together", "Al Green", "Marsellus Wallace bribes Butch Coolidge to take a dive in the fifth round"),
            (7, "Bustin' Surfboards", "The Tornadoes", "Jack Rabbit Slim's 1950s diner ambient floor mix"),
            (8, "Bullwinkle Part II", "The Centurions", "Vincent Vega drives his 1964 Chevelle Malibu high after buying from Lance"),
            (9, "Comanche", "The Revels", "Butch rescues Marsellus Wallace inside Maynard's pawnshop basement"),
            (10, "Flowers on the Wall", "The Statler Brothers", "Butch drives his Honda Civic past Marsellus Wallace at a crosswalk"),
            (11, "Surf Rider", "The Lively Ones", "Jules and Vincent walk out of the diner in beachwear into the end credits"),
            (12, "Lonesome Town", "Ricky Nelson", "Played at Jack Rabbit Slim's by Buddy Holly waiter"),
        ]
    },
    {
        "franchise": ("lucasfilm-classics", "Lucasfilm Classics"),
        "game": {
            "slug": "american-graffiti",
            "title": "American Graffiti",
            "release_year": 1973,
            "developer": "George Lucas",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Coming-of-Age",
            "summary": "One final summer night in 1962 Modesto, California scored continuously by Wolfman Jack on XERB 1090 AM."
        },
        "station": {
            "slug": "xerb-1090-am-wolfman-jack",
            "title": "XERB 1090 AM (Wolfman Jack)",
            "collection_type": "radio_station",
            "frequency_mhz": "1090 AM",
            "genre_tags": ["1950s Rock & Roll", "Doo-Wop", "Early R&B"],
            "in_universe_location": "Modesto, California",
            "lore_description": "Border-blaster AM broadcast piped into every hot-rod dashboard across Modesto in 1962."
        },
        "dj": ("wolfman-jack-american-graffiti", "Wolfman Jack", "wolfman-jack", "Robert Weston Smith"),
        "tracks": [
            (1, "(We're Gonna) Rock Around the Clock", "Bill Haley & His Comets", "Opening title card over Mel's Drive-In at dusk"),
            (2, "Sixteen Candles", "The Crests", "Curt Henderson spots the blonde woman in the white T-Bird"),
            (3, "Runaway", "Del Shannon", "Cruising the main strip in Modesto at night"),
            (4, "Why Do Fools Fall in Love", "Frankie Lymon & The Teenagers", "Toad borrows Steve's 1958 Chevy Impala"),
            (5, "That'll Be the Day", "Buddy Holly", "John Milner's yellow 1932 Ford Coupe cruises past Mel's"),
            (6, "Green Onions", "Booker T. & the M.G.'s", "Bob Falfa challenges John Milner to a dawn drag race"),
            (7, "Only You (And You Alone)", "The Platters", "Slow dance at the high school sock hop"),
            (8, "Barbara Ann", "The Regents", "Wolfman Jack howls between tracks on XERB"),
            (9, "Smoke Gets in Your Eyes", "The Platters", "Curt visits the XERB transmitter station to meet Wolfman Jack"),
            (10, "Johnny B. Goode", "Chuck Berry", "Drag strip showdown on Paradise Road at sunrise"),
            (11, "All Summer Long", "The Beach Boys", "Curt boards the airplane and looks down at the white T-Bird"),
            (12, "At the Hop", "Flash Cadillac & The Continental Kids", "Live band performance at the gymnasium dance"),
        ]
    },
    {
        "franchise": ("paramount-cult", "Paramount Cult Classics"),
        "game": {
            "slug": "the-warriors",
            "title": "The Warriors",
            "release_year": 1979,
            "developer": "Walter Hill",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray"],
            "era": "1970s Urban Action",
            "summary": "A Coney Island street gang fights 30 miles back through nocturnal New York guided by an anonymous WBLS DJ."
        },
        "station": {
            "slug": "wbls-nyc-night-broadcast",
            "title": "WBLS Midnight NYC Broadcast",
            "collection_type": "radio_station",
            "frequency_mhz": "107.5 FM",
            "genre_tags": ["1970s Funk", "Disco", "Synthesizer Score"],
            "in_universe_location": "New York City Boroughs",
            "lore_description": "Sultry late-night NYC radio announcer broadcasting coded bounties on The Warriors."
        },
        "dj": ("the-dj-the-warriors", "The DJ", "lynne-thigpen", "Lynne Thigpen"),
        "tracks": [
            (1, "Theme from The Warriors", "Barry De Vorzon", "Opening subway train convergence from Coney Island to the Bronx"),
            (2, "Nowhere to Run", "Arnold McCuller", "The DJ dedicates the hit to The Warriors as every gang mobilizes"),
            (3, "In the City", "Joe Walsh", "Dawn arrival back on the Coney Island boardwalk and end credits"),
            (4, "Baseball Furies Chase", "Barry De Vorzon", "Midnight sprint through Riverside Park pursued by the Baseball Furies"),
            (5, "Echoes in My Mind", "Mandrill", "Late-night subway platform tension in Manhattan"),
            (6, "The Fight", "Barry De Vorzon", "Subway bathroom brawl against the Turnbull ACs and Punks"),
            (7, "Love Is a Fire", "Genya Ravan", "Mercy and Swan escape through Union Square"),
            (8, "Last of an Ancient Breed", "Desmond Child", "Confrontation with the Rogues on Coney Island beach"),
            (9, "Luther's Theme", "Barry De Vorzon", "Cyrus's Van Cortlandt Park summit speech"),
            (10, "Riff's Call", "Barry De Vorzon", "Gramercy Riffs mobilize across all five boroughs"),
            (11, "Subway Standoff", "Barry De Vorzon", "96th Street station police ambush"),
            (12, "Boppers Interlude", "Lynne Thigpen", "Close-up lips radio broadcast putting out the hit"),
        ]
    },
    {
        "franchise": ("touchstone-classics", "Touchstone Pictures"),
        "game": {
            "slug": "good-morning-vietnam",
            "title": "Good Morning, Vietnam",
            "release_year": 1987,
            "developer": "Barry Levinson",
            "publisher": "Touchstone Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray"],
            "era": "1960s Broadcast",
            "summary": "Armed Forces Radio DJ Adrian Cronauer shakes up 1965 Saigon with irreverent humor and rock-and-roll."
        },
        "station": {
            "slug": "afn-saigon-540-am",
            "title": "AFN Saigon 540 AM",
            "collection_type": "radio_station",
            "frequency_mhz": "540 AM",
            "genre_tags": ["1960s Soul", "Motown", "Classic Rock"],
            "in_universe_location": "Saigon, South Vietnam",
            "lore_description": "Armed Forces Network booth commandeered by Airman Adrian Cronauer."
        },
        "dj": ("adrian-cronauer", "Adrian Cronauer", "robin-williams", "Robin Williams"),
        "tracks": [
            (1, "What a Wonderful World", "Louis Armstrong", "Poignant montage contrasting war footage with daily life in Saigon"),
            (2, "Nowhere to Run", "Martha and the Vandellas", "Cronauer's debut morning broadcast energizing troops across Vietnam"),
            (3, "I Get Around", "The Beach Boys", "Early morning Saigon street hustle before sign-on"),
            (4, "Game of Love", "Wayne Fontana & The Mindbenders", "Replacing polka records with rock and roll in the AFN studio"),
            (5, "Sugar and Spice", "The Searchers", "Troops tuning in from jungle outposts"),
            (6, "Liar, Liar", "The Castaways", "Cronauer improvises weather and news reports"),
            (7, "The Warmth of the Sun", "The Beach Boys", "Evening walk through Saigon after English class"),
            (8, "I Got You (I Feel Good)", "James Brown", "High-energy studio sign-on broadcast"),
            (9, "Baby Please Don't Go", "Them", "Convoy traffic jam comedy broadcast on the road"),
            (10, "Danger Heartbreak Dead Ahead", "The Marvelettes", "Censorship standoff with Lt. Hauk and Sgt. Major Dickerson"),
            (11, "Five O'Clock World", "The Vogues", "Morning wake-up call across Saigon barracks"),
            (12, "California Sun", "The Rivieras", "Final improvised softball game with Vietnamese students"),
        ]
    },
    {
        "franchise": ("linklater-classics", "Richard Linklater Films"),
        "game": {
            "slug": "dazed-and-confused",
            "title": "Dazed and Confused",
            "release_year": 1993,
            "developer": "Richard Linklater",
            "publisher": "Gramercy Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Coming-of-Age",
            "summary": "Last day of school in May 1976 Austin, Texas scored wall-to-wall with 70s arena rock and muscle-car anthems."
        },
        "station": {
            "slug": "1976-austin-fm-rock",
            "title": "1976 Austin FM Rock & 8-Track",
            "collection_type": "ost",
            "frequency_mhz": "KUT / 8-Track",
            "genre_tags": ["1970s Classic Rock", "Southern Rock", "Hard Rock"],
            "in_universe_location": "Austin, Texas",
            "lore_description": "8-track tape decks and Austin FM rock blasting from Pontiac GTOs and Chevelles."
        },
        "dj": ("wooderson-austin", "David Wooderson", "matthew-mcconaughey", "Matthew McConaughey"),
        "tracks": [
            (1, "Sweet Emotion", "Aerosmith", "Opening slow-motion arrival of Pickford's orange 1970 Pontiac GTO Judge"),
            (2, "School's Out", "Alice Cooper", "Final bell rings at Lee High School for summer 1976"),
            (3, "Hurricane", "Bob Dylan", "Pink, Wooderson, and Slater walk into the Emporium pool hall"),
            (4, "Slow Ride", "Foghat", "Dawn road trip to Houston to buy Aerosmith tickets"),
            (5, "Low Rider", "War", "Cruising through Top Notch drive-in burger stand"),
            (6, "Tuesday's Gone", "Lynyrd Skynyrd", "End of the Moontower kegger party at sunrise"),
            (7, "Paranoid", "Black Sabbath", "O'Bannion's senior paddling ritual"),
            (8, "Rock and Roll, Hoochie Koo", "Rick Derringer", "Cruising the Austin drag at midnight"),
            (9, "Cherry Bomb", "The Runaways", "Freshman girls hazing ritual in the parking lot"),
            (10, "Tush", "ZZ Top", "Muscle car burnout outside the Emporium"),
            (11, "Stranglehold", "Ted Nugent", "Late-night beer run across Austin"),
            (12, "No More Mr. Nice Guy", "Alice Cooper", "Freshman boys chased after school dismissal"),
        ]
    },
    {
        "franchise": ("marvel-cinematic-universe", "Marvel Cinematic Universe"),
        "game": {
            "slug": "guardians-of-the-galaxy",
            "title": "Guardians of the Galaxy",
            "release_year": 2014,
            "developer": "James Gunn",
            "publisher": "Walt Disney Studios",
            "platforms": ["Theatrical", "Blu-ray", "4K UHD", "Disney+"],
            "era": "2010s Sci-Fi",
            "summary": "Intergalactic outlaw adventure anchored by Peter Quill's Sony Walkman cassette 'Awesome Mix Vol. 1'."
        },
        "station": {
            "slug": "awesome-mix-vol-1",
            "title": "Awesome Mix Vol. 1 (Walkman Tape)",
            "collection_type": "ost",
            "frequency_mhz": "TPS-L2 Tape",
            "genre_tags": ["1970s Pop", "Soft Rock", "Classic Soul"],
            "in_universe_location": "The Milano / Morag",
            "lore_description": "Meredith Quill's hand-labeled 1970s cassette tape played on Peter Quill's Walkman."
        },
        "dj": ("star-lord-peter-quill", "Peter Quill (Star-Lord)", "chris-pratt", "Chris Pratt"),
        "tracks": [
            (1, "Come and Get Your Love", "Redbone", "Peter Quill dances across the ruined temple of Morag using a lizard as a mic"),
            (2, "Hooked on a Feeling", "Blue Swede", "Kyln prison intake processing as a guard steals Quill's Walkman"),
            (3, "Escape (The Piña Colada Song)", "Rupert Holmes", "Quill reclaims his Walkman during the Kyln prison breakout"),
            (4, "O-o-h Child", "Five Stairsteps", "Peter Quill distracts Ronan the Accuser with a dance-off on Xandar"),
            (5, "Spirit in the Sky", "Norman Greenbaum", "Trailer anthem and Milano spaceflight sequence"),
            (6, "Moonage Daydream", "David Bowie", "The Milano enters the severed Celestial head of Knowhere"),
            (7, "Fooled Around and Fell in Love", "Elvin Bishop", "Peter shares his Walkman headphones with Gamora on Knowhere"),
            (8, "Cherry Bomb", "The Runaways", "Guardians suit up in slow motion before the Battle of Xandar"),
            (9, "I'm Not in Love", "10cc", "1988 hospital opening scene as young Peter receives the gift"),
            (10, "Go All the Way", "Raspberries", "The Milano blasts off from Knowhere"),
            (11, "I Want You Back", "The Jackson 5", "Baby Groot dances in his pot while Drax polishes his knives"),
            (12, "Ain't No Mountain High Enough", "Marvin Gaye & Tammi Terrell", "Quill unwraps Awesome Mix Vol. 2 aboard the repaired Milano"),
        ]
    },
    {
        "franchise": ("edgar-wright-films", "Edgar Wright Films"),
        "game": {
            "slug": "baby-driver",
            "title": "Baby Driver",
            "release_year": 2017,
            "developer": "Edgar Wright",
            "publisher": "TriStar Pictures",
            "platforms": ["Theatrical", "Blu-ray", "4K UHD"],
            "era": "2010s Heist Action",
            "summary": "Choreographed Atlanta getaway heist film where every gunshot, gearshift, and footstep syncs to iPod playlists."
        },
        "station": {
            "slug": "baby-driver-ipod-mixes",
            "title": "Baby's Tinnitus iPod Playlists",
            "collection_type": "ost",
            "frequency_mhz": "iPod Classic",
            "genre_tags": ["Funk", "Soul", "Punk Rock", "Electronic"],
            "in_universe_location": "Downtown Atlanta",
            "lore_description": "Curated iPod Classic playlists used by getaway driver Baby to drown out his tinnitus."
        },
        "dj": ("baby-miles", "Baby (Miles)", "ansel-elgort", "Ansel Elgort"),
        "tracks": [
            (1, "Bellbottoms", "The Jon Spencer Blues Explosion", "Opening red Subaru WRX bank-heist getaway chase through downtown Atlanta"),
            (2, "Harlem Shuffle", "Bob & Earl", "Single-take coffee run through Atlanta streets synced to street graffiti"),
            (3, "Neat Neat Neat", "The Damned", "Armored-car heist getaway under Interstate 85"),
            (4, "Brighton Rock", "Queen", "Final parking-deck showdown against Buddy's stolen police cruiser"),
            (5, "Tequila", "Button Down Brass", "Warehouse arms deal shootout timed to every snare hit"),
            (6, "Nowhere to Run", "Martha and the Vandellas", "Post-office heist escape through Atlanta traffic"),
            (7, "B-A-B-Y", "Carla Thomas", "Baby meets Debora at Bo's Diner"),
            (8, "Easy", "Commodores", "Quiet apartment vinyl listening session with Joseph"),
            (9, "Hocus Pocus", "Focus", "Foot chase through Peachtree Center mall after the botched heist"),
            (10, "Radar Love", "Golden Earring", "Late-night highway escape out of Georgia"),
            (11, "Debora", "T. Rex", "Diner jukebox conversation about road-trip songs"),
            (12, "Baby Driver", "Simon & Garfunkel", "Closing credits roll after Baby's release"),
        ]
    },
    {
        "franchise": ("refn-neo-noir", "Nicolas Winding Refn Films"),
        "game": {
            "slug": "drive-2011",
            "title": "Drive",
            "release_year": 2011,
            "developer": "Nicolas Winding Refn",
            "publisher": "FilmDistrict",
            "platforms": ["Theatrical", "Blu-ray", "4K UHD"],
            "era": "2010s Synthwave Noir",
            "summary": "Neon-lit Los Angeles stunt-driver neo-noir that defined modern dark synthwave and outrun aesthetics."
        },
        "station": {
            "slug": "drive-2011-la-night-radio",
            "title": "2011 Los Angeles Night Radio & Score",
            "collection_type": "score",
            "frequency_mhz": "L.A. Night FM",
            "genre_tags": ["Synthwave", "Outrun", "Ambient Electronic"],
            "in_universe_location": "Downtown Los Angeles / L.A. River",
            "lore_description": "Cliff Martinez ambient score paired with Kavinsky and College synthwave classics."
        },
        "dj": ("the-driver-2011", "The Driver", "ryan-gosling", "Ryan Gosling"),
        "tracks": [
            (1, "Nightcall", "Kavinsky", "Opening credits drive through downtown Los Angeles after escaping police at Staples Center"),
            (2, "A Real Hero", "College & Electric Youth", "Afternoon cruise along the concrete Los Angeles River aqueduct with Irene and Benicio"),
            (3, "Under Your Spell", "Desire", "Hallway scene outside Irene's apartment during Shannon's party"),
            (4, "Tick of the Clock", "Chromatics", "Opening heist getaway waiting outside the warehouse"),
            (5, "Oh My Love", "Riz Ortolani feat. Katyna Ranieri", "Driver stalks Nino at the pizzeria wearing the stunt mask"),
            (6, "Bride of Deluxe", "Cliff Martinez", "Elevator kiss and brutal stomp sequence"),
            (7, "I Drive", "Cliff Martinez", "Midnight highway cruise in the silver Chevelle"),
            (8, "Wrong Floor", "Cliff Martinez", "Motel bathroom ambush shootout"),
            (9, "Hammer", "Cliff Martinez", "Confrontation at the strip club dressing room"),
            (10, "Kick Your Teeth", "Cliff Martinez", "Final parking lot meeting with Bernie Rose"),
            (11, "Where's the Deluxe Version?", "Cliff Martinez", "Shannon's auto garage preparation"),
            (12, "After the Chase", "Cliff Martinez", "Final drive into the Los Angeles night"),
        ]
    },
    {
        "franchise": ("pta-classics", "Paul Thomas Anderson Films"),
        "game": {
            "slug": "boogie-nights",
            "title": "Boogie Nights",
            "release_year": 1997,
            "developer": "Paul Thomas Anderson",
            "publisher": "New Line Cinema",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1970s/1980s Ensemble",
            "summary": "Rise and fall of San Fernando Valley disco-era filmmakers tracked through 1977–1984 needle-drops."
        },
        "station": {
            "slug": "san-fernando-valley-77-84",
            "title": "San Fernando Valley 77–84 Airwaves",
            "collection_type": "ost",
            "frequency_mhz": "Hot Traxx FM",
            "genre_tags": ["1970s Disco", "1980s Pop", "Classic Rock"],
            "in_universe_location": "Reseda / San Fernando Valley",
            "lore_description": "Disco dancefloors and 1980s cassette boomboxes across Reseda."
        },
        "dj": ("dirk-diggler", "Dirk Diggler", "mark-wahlberg", "Mark Wahlberg"),
        "tracks": [
            (1, "Best of My Love", "The Emotions", "Iconic unbroken Steadicam opening shot entering the Reseda nightclub in 1977"),
            (2, "Sister Christian", "Night Ranger", "Tense firecracker-throwing drug deal at Rahad Jackson's mansion"),
            (3, "Jessie's Girl", "Rick Springfield", "Cosmo tosses firecrackers while Rahad Jackson sings along"),
            (4, "99 Luftballons", "Nena", "Climax of the botched robbery at Rahad Jackson's house"),
            (5, "Boogie Shoes", "KC and the Sunshine Band", "Rollergirl skates across the disco floor"),
            (6, "Machine Gun", "Commodores", "Poolside party at Jack Horner's San Fernando Valley estate"),
            (7, "Spill the Wine", "Eric Burdon & War", "New Year's Eve 1979 party at Jack Horner's house"),
            (8, "Got to Give It Up", "Marvin Gaye", "1978 awards ceremony celebration"),
            (9, "Driver's Seat", "Sniff 'n' the Tears", "Late-night cruising down Ventura Boulevard"),
            (10, "Lonely Boy", "Andrew Gold", "Eddie Adams leaves home for Jack Horner's crew"),
            (11, "Livin' Thing", "Electric Light Orchestra", "Closing montage of the reconciled ensemble in 1984"),
            (12, "Feel the Heat", "Dirk Diggler", "Dirk and Reed's 1980s studio recording session"),
        ]
    },
]


def run_wave1():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False

    for entry in WAVE1_CATALOG:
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
    logger.info("MovieRadioDB Wave 1 catalog ingestion completed.")


if __name__ == "__main__":
    run_wave1()
