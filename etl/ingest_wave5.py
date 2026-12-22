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


WAVE5_CATALOG = [
    {
        "franchise": ("guy-ritchie-crime", "Guy Ritchie Crime Capers"),
        "game": {
            "slug": "snatch-2000",
            "title": "Snatch",
            "release_year": 2000,
            "developer": "Guy Ritchie",
            "publisher": "Screen Gems",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2000s London Crime Funk",
            "summary": "Diamond heist, unlicensed boxing, and London underworld collisions scored by Oasis, Massive Attack, and The Stranglers."
        },
        "station": {
            "slug": "2000-london-underworld-caravan-fm",
            "title": "2000 London Underworld & Caravan FM",
            "collection_type": "ost",
            "frequency_mhz": "Kiss 100 London",
            "genre_tags": ["Trip-Hop", "Britpop", "Funk"],
            "in_universe_location": "Hatton Garden / Pikey Camp",
            "lore_description": "London pirate radio and caravan boxing ring needle-drops."
        },
        "dj": ("turkish-snatch", "Turkish", "jason-statham", "Jason Statham"),
        "tracks": [
            (1, "Fuckin' in the Bushes", "Oasis", "Mickey O'Neil's bare-knuckle boxing rematch montage"),
            (2, "Golden Brown", "The Stranglers", "Gorgeous George gets knocked out in slow motion"),
            (3, "Angel", "Massive Attack", "Brick Top's thugs burn down the caravan camp"),
            (4, "Disco Science", "Mirwais", "Hare-coursing greyhound chase across the field"),
            (5, "Dreadlock Holiday", "10cc", "Sol, Vinny, and Tyrone drive through London"),
            (6, "Lucky Star", "Madonna", "Bullet-Tooth Tony's desert eagle shootout in the pub"),
            (7, "Ghost Town", "The Specials", "Tyrone crashes into Franky Four Fingers' van"),
            (8, "Diamond", "Klint", "Opening Antwerp diamond heist credits"),
            (9, "Sensual Woman", "The Herbaliser", "Cousin Avi flies back and forth between New York and London"),
            (10, "Supermoves", "Overseer", "Final boxing ring double-cross"),
            (11, "Cross the Tracks (We Better Go Back)", "Maceo & The Macks", "Bookies robbery gone wrong"),
            (12, "Hava Nagila", "John Murphy & Daniel L. Griffiths", "Antwerp Hasidic jewelers disguise heist"),
        ]
    },
    {
        "franchise": ("90s-indie-music", "1990s Indie Music Classics"),
        "game": {
            "slug": "empire-records",
            "title": "Empire Records",
            "release_year": 1995,
            "developer": "Allan Moyle",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray"],
            "era": "1990s Alternative Store PA",
            "summary": "Independent record store employees throw a rooftop concert on Rex Manning Day to stop a corporate chain takeover."
        },
        "station": {
            "slug": "empire-records-rex-manning-pa",
            "title": "Empire Records Store PA (Rex Manning Day)",
            "collection_type": "ost",
            "frequency_mhz": "Store PA",
            "genre_tags": ["1990s Alternative", "Power Pop", "Grunge"],
            "in_universe_location": "Empire Records, Delaware",
            "lore_description": "In-store CD listening stations and rooftop concert PA on April 8th."
        },
        "dj": ("lucas-empire-records", "Lucas", "rory-cochrane", "Rory Cochrane"),
        "tracks": [
            (1, "Sugarhigh", "Coyote Shivers", "Rooftop benefit concert finale with Gina singing lead"),
            (2, "Til I Hear It from You", "Gin Blossoms", "Morning opening shift at Empire Records on Rex Manning Day"),
            (3, "A Girl Like You", "Edwyn Collins", "Corey prepares for Rex Manning's in-store signing"),
            (4, "Say No More (Mon Amour)", "Rex Manning", "Rex Manning's cheesy 1980s music video plays in-store"),
            (5, "Liar", "The Cranberries", "Deb shaves her head in the store bathroom"),
            (6, "Romeo & Juliet", "Dire Straits", "A.J. confesses his love to Corey"),
            (7, "Video Killed the Radio Star", "The Buggles", "Mark dances around the store aisles"),
            (8, "Ready, Steady, Go", "The Meices", "Shoplifter Warren gets tackled by Joe"),
            (9, "Circle of Friends", "Better Than Ezra", "Afternoon rush at the register"),
            (10, "If You Want Blood (You've Got It)", "AC/DC", "Joe blasts heavy metal to clear out lingering customers"),
            (11, "Plowed", "Sponge", "GWAR TV hallucination sequence"),
            (12, "Free", "The Martinis", "Closing credits after Joe buys the store"),
        ]
    },
    {
        "franchise": ("90s-indie-music", "1990s Indie Music Classics"),
        "game": {
            "slug": "high-fidelity",
            "title": "High Fidelity",
            "release_year": 2000,
            "developer": "Stephen Frears",
            "publisher": "Touchstone Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "2000s Chicago Vinyl Shop",
            "summary": "Chicago record store owner Rob Gordon obsesses over Top 5 breakups and the art of the cassette mixtape."
        },
        "station": {
            "slug": "championship-vinyl-chicago-mixtape",
            "title": "Championship Vinyl Chicago Mixtape",
            "collection_type": "ost",
            "frequency_mhz": "Turntable / Cassette",
            "genre_tags": ["Indie Rock", "Classic Soul", "Proto-Punk"],
            "in_universe_location": "Wicker Park, Chicago",
            "lore_description": "Rob, Dick, and Barry's Top 5 Mondays turntable selections in Wicker Park."
        },
        "dj": ("rob-gordon", "Rob Gordon", "john-cusack", "John Cusack"),
        "tracks": [
            (1, "Let's Get It On", "Barry", "Jack Black's Barry and Sonic Death Monkey blow the roof off the club"),
            (2, "Walking on Sunshine", "Katrina and the Waves", "Barry bursts into Championship Vinyl singing on a Monday morning"),
            (3, "You're Gonna Miss Me", "The 13th Floor Elevators", "Opening breakup scene as Laura packs her boxes"),
            (4, "Dry the Rain", "The Beta Band", "'I will now sell five copies of The Three E.P.'s by The Beta Band'"),
            (5, "Most of the Time", "Bob Dylan", "Rob walks through the rain in Chicago reflecting on Laura"),
            (6, "I Believe (When I Fall in Love It Will Be Forever)", "Stevie Wonder", "Rob makes a new mixtape for Laura in the final scene"),
            (7, "Oh! Sweet Nuthin'", "The Velvet Underground", "Rob reorganizes his vinyl collection autobiographically"),
            (8, "Shipbuilding", "Elvis Costello & The Attractions", "Late-night turntable spin at Rob's apartment"),
            (9, "Inside Game", "Royal Trux", "Record store argument over Top 5 side-one track-ones"),
            (10, "Cool Blue Reason", "Smog", "Marie DeSalle's acoustic club set"),
            (11, "Lo Boob Oscillator", "Stereolab", "Dick recommends obscure imports at the counter"),
            (12, "Fallen for You", "Sheila Nicholls", "Closing credits"),
        ]
    },
    {
        "franchise": ("paramount-90s-comedy", "Paramount 1990s Comedy"),
        "game": {
            "slug": "waynes-world",
            "title": "Wayne's World",
            "release_year": 1992,
            "developer": "Penelope Spheeris",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Hard Rock Comedy",
            "summary": "Aurora, Illinois public-access hosts Wayne and Garth battle a sleazy TV executive to save their basement show."
        },
        "station": {
            "slug": "aurora-mirthmobile-cable-10",
            "title": "Aurora Mirthmobile & Cable 10 Rock Radio",
            "collection_type": "ost",
            "frequency_mhz": "97.9 The Loop",
            "genre_tags": ["Classic Rock", "Hard Rock", "Grunge"],
            "in_universe_location": "Aurora, Illinois",
            "lore_description": "1976 AMC Pacer Mirthmobile cassette deck and Wayne's World basement broadcast."
        },
        "dj": ("wayne-campbell", "Wayne Campbell", "mike-myers", "Mike Myers"),
        "tracks": [
            (1, "Bohemian Rhapsody", "Queen", "Wayne, Garth, and friends headbang inside the AMC Pacer Mirthmobile"),
            (2, "Ballroom Blitz", "Tia Carrere (Crucial Taunt)", "Cassandra and Crucial Taunt perform live at the Gasworks club"),
            (3, "Foxy Lady", "The Jimi Hendrix Experience", "Garth's dream dance sequence at Stan Mikita's Donuts"),
            (4, "Feed My Frankenstein", "Alice Cooper", "Backstage at Alice Cooper's Milwaukee concert ('We're not worthy!')"),
            (5, "Dream Weaver", "Gary Wright", "Wayne locks eyes with Cassandra in slow motion at the Gasworks"),
            (6, "Time Machine", "Black Sabbath", "Cruising through Aurora at night"),
            (7, "Rock Candy", "BulletBoys", "Stan Mikita's Donuts hangout"),
            (8, "Sikamikanico", "Red Hot Chili Peppers", "Mirthmobile highway cruise"),
            (9, "Cold Chills", "Kix", "Basement broadcast warm-up"),
            (10, "Loving Your Lovin'", "Eric Clapton", "Cassandra's music video shoot"),
            (11, "Loud Love", "Soundgarden", "Late-night drive"),
            (12, "Wayne's World Theme", "Mike Myers & Dana Carvey", "Party time! Excellent!"),
        ]
    },
    {
        "franchise": ("sony-spider-verse", "Spider-Verse Animated"),
        "game": {
            "slug": "spider-man-into-the-spider-verse",
            "title": "Spider-Man: Into the Spider-Verse",
            "release_year": 2018,
            "developer": "Bob Persichetti, Peter Ramsey & Rodney Rothman",
            "publisher": "Sony Pictures",
            "platforms": ["Theatrical", "Blu-ray", "4K UHD"],
            "era": "2010s Brooklyn Hip-Hop",
            "summary": "Brooklyn teenager Miles Morales becomes Spider-Man across colliding dimensions to Post Malone, Vince Staples, and Juice WRLD."
        },
        "station": {
            "slug": "brooklyn-headphones-spider-verse",
            "title": "Miles Morales's Brooklyn Headphones Mix",
            "collection_type": "ost",
            "frequency_mhz": "Hot 97 NYC",
            "genre_tags": ["Hip-Hop", "Trap", "R&B"],
            "in_universe_location": "Brooklyn, New York",
            "lore_description": "Miles Morales's over-ear headphones mix while sketching graffiti in the subway."
        },
        "dj": ("miles-morales", "Miles Morales", "shameik-moore", "Shameik Moore"),
        "tracks": [
            (1, "Sunflower", "Post Malone & Swae Lee", "Miles sings along with his headphones in his Brooklyn bedroom"),
            (2, "What's Up Danger", "Blackway & Black Caviar", "Miles takes his leap of faith off the Manhattan skyscraper in his black suit"),
            (3, "Home", "Vince Staples", "Miles discovers his powers while swinging clumsily through Brooklyn"),
            (4, "Scared of the Dark", "Lil Wayne & Ty Dolla $ign feat. XXXTENTACION", "Memorial vigil in New York City"),
            (5, "Elevate", "DJ Khalil feat. Denzel Curry, YBN Cordae & Swavay", "Closing credits animation showcase"),
            (6, "Hide", "Juice WRLD feat. Seezyn", "Dorm room sequence at Visions Academy"),
            (7, "Start a Riot", "Duckwrth & Shaboozey", "Aunt May's backyard shed reveal"),
            (8, "Familia", "Nicki Minaj & Anuel AA feat. Bantu", "Uncle Aaron and Miles spray-painting in the abandoned subway station"),
            (9, "Memories", "Thutmose", "Late-night Brooklyn rooftop contemplation"),
            (10, "Save the Day", "Ski Mask the Slump God & Jacquees", "Alchemax forest escape"),
            (11, "Let Go", "Beau Young Prince", "Subway train ride to Visions Academy"),
            (12, "Invincible", "Aminé", "Final collider showdown"),
        ]
    },
    {
        "franchise": ("edgar-wright-films", "Edgar Wright Films"),
        "game": {
            "slug": "scott-pilgrim-vs-the-world",
            "title": "Scott Pilgrim vs. the World",
            "release_year": 2010,
            "developer": "Edgar Wright",
            "publisher": "Universal Pictures",
            "platforms": ["Theatrical", "Blu-ray", "4K UHD"],
            "era": "2010s Toronto Indie Garage",
            "summary": "Toronto bass player Scott Pilgrim must defeat Ramona Flowers's seven evil exes in live battle-of-the-bands duels."
        },
        "station": {
            "slug": "toronto-sex-bob-omb-chaos-theatre",
            "title": "Toronto Sex Bob-Omb & Chaos Theatre Live",
            "collection_type": "ost",
            "frequency_mhz": "CFNY 102.1",
            "genre_tags": ["Garage Rock", "Indie Rock", "Chiptune"],
            "in_universe_location": "Toronto / Chaos Theatre",
            "lore_description": "Sex Bob-Omb's practice space and Gideon Graves's Chaos Theatre stage."
        },
        "dj": ("scott-pilgrim", "Scott Pilgrim", "michael-cera", "Michael Cera"),
        "tracks": [
            (1, "We Are Sex Bob-Omb", "Sex Bob-Omb (Beck)", "Opening practice-space countdown ('We are Sex Bob-Omb and we are here to make you think about death and get sad and stuff!')"),
            (2, "Black Sheep", "Metric", "Envy Adams and The Clash at Demonhead perform live at Lee's Palace"),
            (3, "Garbage Truck", "Sex Bob-Omb (Beck)", "Battle of the Bands round one against the Katayanagi Twins"),
            (4, "Threshold", "Sex Bob-Omb (Beck)", "Chaos Theatre final showdown against Gideon Graves"),
            (5, "O Katrina!", "Black Lips", "Julie Powers's house party"),
            (6, "I Heard Ramona Sing", "Frank Black", "Scott rollerblades through snowy Toronto streets"),
            (7, "Sleazy Bed Track", "The Bluetones", "Scott and Ramona walk through the snow"),
            (8, "Under My Thumb", "The Rolling Stones", "Gideon's VIP balcony confrontation"),
            (9, "Ramona", "Beck", "Acoustic bedroom serenade"),
            (10, "Summertime", "Sex Bob-Omb (Beck)", "Lee's Palace encore"),
            (11, "Anthems for a Seventeen Year Old Girl", "Broken Social Scene", "Knives Chau watches from the crowd"),
            (12, "It's Getting Boring by the Sea", "Blood Red Shoes", "Lucas Lee's movie set stunt battle"),
        ]
    },
    {
        "franchise": ("uk-music-biopics", "UK Music Cinema"),
        "game": {
            "slug": "24-hour-party-people",
            "title": "24 Hour Party People",
            "release_year": 2002,
            "developer": "Michael Winterbottom",
            "publisher": "United Artists",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1976–1992 Manchester Post-Punk & Rave",
            "summary": "Tony Wilson chronicles Factory Records, Joy Division, New Order, Happy Mondays, and The Haçienda."
        },
        "station": {
            "slug": "factory-records-hacienda-manchester",
            "title": "Factory Records & The Haçienda Manchester",
            "collection_type": "ost",
            "frequency_mhz": "Piccadilly 261",
            "genre_tags": ["Post-Punk", "Madchester", "Acid House"],
            "in_universe_location": "The Haçienda, Manchester",
            "lore_description": "Granada TV studio sessions and The Haçienda's legendary Manchester dancefloor."
        },
        "dj": ("tony-wilson", "Tony Wilson", "steve-coogan", "Steve Coogan"),
        "tracks": [
            (1, "Blue Monday", "New Order", "The Haçienda opening night and Factory Records' money-losing 12-inch sleeve"),
            (2, "Transmission", "Joy Division", "Ian Curtis's electric live performance on Tony Wilson's TV show"),
            (3, "Step On", "Happy Mondays", "Madchester rave peak inside The Haçienda"),
            (4, "Love Will Tear Us Apart", "Joy Division", "Martin Hannett records Joy Division in the studio"),
            (5, "24 Hour Party People", "Happy Mondays", "Shaun Ryder and Bez take over Factory Records"),
            (6, "Atmosphere", "Joy Division", "Tribute following Ian Curtis's passing"),
            (7, "Anarchy in the U.K.", "Sex Pistols", "1976 Lesser Free Trade Hall gig that started it all"),
            (8, "Ever Fallen in Love (With Someone You Shouldn't've)", "Buzzcocks", "Manchester punk scene explosion"),
            (9, "Voodoo Ray", "A Guy Called Gerald", "Acid house arrival at The Haçienda"),
            (10, "Loose Fit", "Happy Mondays", "Barbados recording studio chaos"),
            (11, "Temptation", "New Order", "Late-1980s Haçienda dancefloor"),
            (12, "No Fun", "Sex Pistols", "Opening hang-gliding crash narration"),
        ]
    },
    {
        "franchise": ("coppola-classics", "Francis Ford Coppola Classics"),
        "game": {
            "slug": "apocalypse-now",
            "title": "Apocalypse Now",
            "release_year": 1979,
            "developer": "Francis Ford Coppola",
            "publisher": "United Artists",
            "platforms": ["70mm Six-Track", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Psychedelic War",
            "summary": "Captain Willard travels up the Nung River into Cambodia during the Vietnam War scored by The Doors and Wagner."
        },
        "station": {
            "slug": "1969-nung-river-pbr-radio",
            "title": "1969 Nung River PBR Patrol Boat Radio",
            "collection_type": "ost",
            "frequency_mhz": "AFN Vietnam",
            "genre_tags": ["Psychedelic Rock", "Classic Rock", "Symphonic"],
            "in_universe_location": "Nung River, Vietnam / Cambodia",
            "lore_description": "Street-PBR patrol boat cassette deck and Colonel Kilgore's helicopter loudspeakers."
        },
        "dj": ("clean-pbr-radio", "Tyrone 'Clean' Miller", "laurence-fishburne-young", "Laurence Fishburne"),
        "tracks": [
            (1, "The End", "The Doors", "Opening slow-motion napalm jungle fire and ceiling fan dissolve in Saigon"),
            (2, "Ride of the Valkyries", "Richard Wagner", "Colonel Kilgore's Air Cavalry helicopter assault blaring from loudspeakers"),
            (3, "(I Can't Get No) Satisfaction", "The Rolling Stones", "Lance water-skis behind the PBR patrol boat up the Nung River"),
            (4, "Suzie Q", "Flash Cadillac & The Continental Kids", "USO Playboy bunny helicopter show at Hau Phat"),
            (5, "Love Me Two Times", "The Doors", "Evening river patrol tension"),
            (6, "The Delta", "Carmine Coppola", "Synthesizer drone entering Kurtz's compound"),
            (7, "Do Lung Bridge", "Carmine Coppola", "Nighttime flares and chaos at the last outpost"),
            (8, "Let the Good Times Roll", "Leonard Lee", "Clean dances on the bow of the PBR boat"),
            (9, "Orange Light", "Carmine Coppola", "Mist-shrouded river approach"),
            (10, "Chief's Death", "Carmine Coppola", "Spear ambush in the river fog"),
            (11, "Kurtz Chorale", "Carmine Coppola", "Inside the stone temple"),
            (12, "The End (Finale)", "The Doors", "Closing temple ritual and rain"),
        ]
    },
    {
        "franchise": ("warner-80s-cult", "Warner Bros. 1980s Cult"),
        "game": {
            "slug": "the-lost-boys",
            "title": "The Lost Boys",
            "release_year": 1987,
            "developer": "Joel Schumacher",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "VHS", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Santa Carla Goth",
            "summary": "Two brothers move to Santa Carla, California and discover the boardwalk's biker gang are vampires."
        },
        "station": {
            "slug": "santa-carla-boardwalk-1987-fm",
            "title": "1987 Santa Carla Boardwalk Goth & Sax FM",
            "collection_type": "ost",
            "frequency_mhz": "KPIG / Boardwalk",
            "genre_tags": ["1980s Gothic Rock", "New Wave", "Sax Rock"],
            "in_universe_location": "Santa Carla Boardwalk, California",
            "lore_description": "Santa Carla boardwalk concert stage and vampire cave turntable."
        },
        "dj": ("david-lost-boys", "David", "kiefer-sutherland", "Kiefer Sutherland"),
        "tracks": [
            (1, "Cry Little Sister", "Gerard McMann", "Vampire initiation inside the sunken hotel cave and boardwalk shadows"),
            (2, "I Still Believe", "Tim Cappello", "Muscle-bound saxophonist performs live on the Santa Carla boardwalk stage"),
            (3, "People Are Strange", "Echo & the Bunnymen", "Opening carnival carousel and 'Murder Capital of the World' billboard"),
            (4, "Good Times", "INXS & Jimmy Barnes", "Motorcycle beach bonfire race"),
            (5, "Lost in the Shadows (The Lost Boys)", "Lou Gramm", "Vampire flight over the Santa Carla cliffs"),
            (6, "Don't Let the Sun Go Down on Me", "Roger Daltrey", "Sunset over the Pacific boardwalk"),
            (7, "Laying Down the Law", "INXS & Jimmy Barnes", "Frog Brothers comic book shop training"),
            (8, "Beauty Has Her Way", "Mummy Calls", "Michael follows Star through the boardwalk crowd"),
            (9, "Crazy", "Patsy Cline", "Grandpa's taxidermy workshop"),
            (10, "To the Shock of Miss Louise", "Thomas Newman", "Hanging beneath the railroad trestle bridge"),
            (11, "Walk This Way", "Run-D.M.C.", "Sam's bedroom stereo blast"),
            (12, "Cry Little Sister (End Credits)", "Gerard McMann", "Closing credits after Grandpa crashes through the wall"),
        ]
    },
    {
        "franchise": ("george-miller-wasteland", "George Miller Wasteland"),
        "game": {
            "slug": "mad-max-fury-road",
            "title": "Mad Max: Fury Road",
            "release_year": 2015,
            "developer": "George Miller",
            "publisher": "Warner Bros.",
            "platforms": ["Theatrical", "Blu-ray", "4K UHD"],
            "era": "2010s Wasteland Industrial",
            "summary": "High-octane desert War Rig pursuit accompanied live by the flame-throwing Doof Warrior's mobile speaker truck."
        },
        "station": {
            "slug": "doof-warrior-citadel-war-rig",
            "title": "Doof Warrior Mobile PA & Citadel War Rig",
            "collection_type": "score",
            "frequency_mhz": "Citadel War Drums",
            "genre_tags": ["Industrial Metal", "War Percussion", "Orchestral Action"],
            "in_universe_location": "The Wasteland / Fury Road",
            "lore_description": "Bungee-suspended flame-throwing double-neck guitar rig mounted on an 8x8 MAN missile carrier."
        },
        "dj": ("the-doof-warrior", "Coma-Doof Warrior", "iota", "iOTA"),
        "tracks": [
            (1, "Brothers in Arms", "Junkie XL", "Canyon ambush and Doof Warrior shredding flames atop the speaker truck"),
            (2, "Blood Bag", "Junkie XL", "Max strapped to the front of Nux's V8 Interceptor"),
            (3, "Spikey Cars", "Junkie XL", "Buzzards attack the War Rig in the desert"),
            (4, "Storm Is Coming", "Junkie XL", "Driving straight into the apocalyptic sandstorm tornado"),
            (5, "Escape", "Junkie XL", "Furiosa veers off the Citadel supply route"),
            (6, "The Bog", "Junkie XL", "Nighttime winch escape through the quagmire"),
            (7, "Chapter Doof", "Junkie XL", "Full War Party convoy pursues the War Rig"),
            (8, "Many Mothers", "Junkie XL", "Meeting the Vuvalini of Many Mothers"),
            (9, "Redemption", "Junkie XL", "U-turn sprint back toward the Citadel"),
            (10, "Let Them Up", "Junkie XL", "Immortan Joe's downfall and water release"),
            (11, "Survive", "Junkie XL", "Opening two-headed lizard capture"),
            (12, "My Name Is Max", "Junkie XL", "Closing credits industrial percussion"),
        ]
    },
]


def run_wave5():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False

    for entry in WAVE5_CATALOG:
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
    logger.info("MovieRadioDB Wave 5 catalog ingestion completed.")


if __name__ == "__main__":
    run_wave5()
