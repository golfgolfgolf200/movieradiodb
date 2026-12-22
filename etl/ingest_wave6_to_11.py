import os
import sys
import urllib.parse
import psycopg2
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
load_dotenv("/opt/movieradiodb/.env")
load_dotenv()

import ingest_pipeline
from ingest_pipeline import DATABASE_URL, upsert_track_to_collection, logger

ingest_pipeline.lookup_musicbrainz = lambda title, artist: {}
AMAZON_TAG = (os.getenv("AMAZON_PARTNER_TAG") or "gameradiodb-20").strip()


class OfflineSpotifyStub:
    def resolve_track(self, title, artist, isrc=None):
        return {}


def amz_url(query: str, dept: str = "popular") -> str:
    params = {"k": query, "i": dept}
    if AMAZON_TAG:
        params["tag"] = AMAZON_TAG
    return f"https://www.amazon.com/s?{urllib.parse.urlencode(params)}"


# 60 new iconic soundtrack & score films (Waves 6-11), 12 scene-indexed tracks each = 720 cues
WAVE6_TO_11_CATALOG = [
    # --- WAVE 6: Classic Rock, 70s/80s Cult & Coming-of-Age ---
    {
        "franchise": ("cameron-crowe-films", "Cameron Crowe Music Cinema"),
        "game": {
            "slug": "singles-1992",
            "title": "Singles",
            "release_year": 1992,
            "developer": "Cameron Crowe",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "Digital"],
            "era": "1990s Seattle Grunge",
            "summary": "Seattle apartment romance defined by Pearl Jam, Alice in Chains, Soundgarden, and Paul Westerberg."
        },
        "station": {
            "slug": "1992-seattle-grunge-caffein-fm",
            "title": "1992 Seattle Grunge & Caffein FM",
            "collection_type": "ost",
            "frequency_mhz": "KCMU 90.3 FM",
            "genre_tags": ["Grunge", "Alternative Rock", "Indie Rock"],
            "in_universe_location": "Coryell Court Apartments / OK Hotel",
            "lore_description": "Early-90s Pacific Northwest club sets and apartment cassette dubs."
        },
        "dj": ("cliff-poncier", "Cliff Poncier", "matt-dillon", "Matt Dillon"),
        "tracks": [
            (1, "Would?", "Alice in Chains", "OK Hotel live club performance and closing credits"),
            (2, "Breath", "Pearl Jam", "Steve and Linda reconnect after the airport near-miss"),
            (3, "Seasons", "Chris Cornell", "Cliff Poncier's acoustic solo cassette demo"),
            (4, "Dyslexic Heart", "Paul Westerberg", "Opening Seattle coffeehouse montage"),
            (5, "Battle of Evermore", "The Lovemongers", "Acoustic Led Zeppelin cover in the club"),
            (6, "Chloe Dancer / Crown of Thorns", "Mother Love Bone", "Debbie's video dating profile montage"),
            (7, "Birth Ritual", "Soundgarden", "Live club set with Eddie Vedder cameo"),
            (8, "State of Love and Trust", "Pearl Jam", "Steve designs Seattle's Supertrain transit pitch"),
            (9, "Overblown", "Mudhoney", "Citizen Dick rehearsals in Cliff's apartment"),
            (10, "Waiting for Somebody", "Paul Westerberg", "Janet and Cliff's rocky relationship montage"),
            (11, "May This Be Love", "The Jimi Hendrix Experience", "Steve and Linda's first night together"),
            (12, "Nearly Lost You", "Screaming Trees", "Late-night Seattle rain drive"),
        ]
    },
    {
        "franchise": ("john-hughes-classics", "John Hughes Soundtracks"),
        "game": {
            "slug": "pretty-in-pink",
            "title": "Pretty in Pink",
            "release_year": 1986,
            "developer": "Howard Deutch / John Hughes",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s New Wave & Post-Punk",
            "summary": "Andie Walsh navigates high-school class divides backed by The Psychedelic Furs, OMD, New Order, and The Smiths."
        },
        "station": {
            "slug": "1986-trax-record-store-fm",
            "title": "1986 TRAX Record Store FM",
            "collection_type": "ost",
            "frequency_mhz": "WBMX 102.7",
            "genre_tags": ["New Wave", "Synth-Pop", "Post-Punk"],
            "in_universe_location": "TRAX Records / High School Prom",
            "lore_description": "Andie and Duckie's record-store counter picks and prom night synth anthems."
        },
        "dj": ("duckie-dale", "Phil 'Duckie' Dale", "jon-cryer", "Jon Cryer"),
        "tracks": [
            (1, "If You Leave", "Orchestral Manoeuvres in the Dark", "Andie and Blane reunite at the senior prom"),
            (2, "Pretty in Pink", "The Psychedelic Furs", "Opening credits as Andie gets ready for school"),
            (3, "Try a Little Tenderness", "Otis Redding", "Duckie's iconic lip-sync dance inside TRAX Records"),
            (4, "Shellshock", "New Order", "Steff's house party confrontation"),
            (5, "Please, Please, Please, Let Me Get What I Want", "The Smiths", "Duckie sulks alone in his bedroom"),
            (6, "Bring On the Dancing Horses", "Echo & the Bunnymen", "Andie sews her custom pink prom dress"),
            (7, "Left of Center", "Suzanne Vega", "Andie drives her Karmann Ghia through town"),
            (8, "Get to Know Ya", "Jesse Johnson", "Blane and Andie's first date at the club"),
            (9, "Do Wot You Do", "INXS", "Hallway locker walk before gym class"),
            (10, "Wouldn't It Be Good", "Danny Hutton Hitters", "Iona's vintage boutique makeover scene"),
            (11, "Round, Round", "Belouis Some", "Nightclub dance floor sequence"),
            (12, "Positively 4th Street", "Bryan Ferry", "Quiet reflection after prom"),
        ]
    },
    {
        "franchise": ("john-hughes-classics", "John Hughes Soundtracks"),
        "game": {
            "slug": "sixteen-candles",
            "title": "Sixteen Candles",
            "release_year": 1984,
            "developer": "John Hughes",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Teen New Wave",
            "summary": "Samantha Baker's forgotten sixteenth birthday scored by Thompson Twins, Spandau Ballet, and Billy Idol."
        },
        "station": {
            "slug": "1984-shermer-birthday-fm",
            "title": "1984 Shermer Birthday FM",
            "collection_type": "ost",
            "frequency_mhz": "94.7 WLS",
            "genre_tags": ["New Wave", "80s Pop", "Synth-Pop"],
            "in_universe_location": "Shermer High Gym / Baker Residence",
            "lore_description": "Suburban Chicago high-school dance and midnight birthday cake cues."
        },
        "dj": ("farmer-ted", "Farmer Ted (The Geek)", "anthony-michael-hall", "Anthony Michael Hall"),
        "tracks": [
            (1, "If You Were Here", "Thompson Twins", "Jake Ryan and Samantha kiss over the birthday cake"),
            (2, "True", "Spandau Ballet", "Samantha watches Jake across the high school gym"),
            (3, "Rebel Yell", "Billy Idol", "Long Duk Dong's wild house party montage"),
            (4, "Turning Japanese", "The Vapors", "Long Duk Dong's gong entrance"),
            (5, "Love of the Common People", "Paul Young", "Morning bus ride to Shermer High"),
            (6, "Gloria", "Patti Smith", "Ginny's chaotic wedding rehearsal dinner"),
            (7, "Wild Sex (In the Working Class)", "Oingo Boingo", "The Geek's freshman dance floor hustle"),
            (8, "16 Candles", "The Stray Cats", "Opening title sequence"),
            (9, "Little Bitch", "The Specials", "After-party Rolls-Royce joyride"),
            (10, "Hang Up the Phone", "Annie Golden", "Samantha tries calling Jake from the auto shop"),
            (11, "Whistle Down the Wind", "Nick Heyward", "Sunday morning church wedding walk"),
            (12, "Young Americans", "David Bowie", "Closing credits"),
        ]
    },
    {
        "franchise": ("80s-blockbuster-anthems", "1980s Blockbuster Anthems"),
        "game": {
            "slug": "footloose-1984",
            "title": "Footloose",
            "release_year": 1984,
            "developer": "Herbert Ross",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Pop Rock",
            "summary": "Ren McCormack challenges a small town's dancing ban with Kenny Loggins, Bonnie Tyler, and Deniece Williams."
        },
        "station": {
            "slug": "1984-bomont-warehouse-fm",
            "title": "1984 Bomont Warehouse FM",
            "collection_type": "ost",
            "frequency_mhz": "KOMA 1520",
            "genre_tags": ["80s Pop", "Arena Rock", "Dance-Pop"],
            "in_universe_location": "Bomont Grain Mill / Rusty's Drive-In",
            "lore_description": "Ren's VW Beetle cassette deck and the grain-mill senior prom playlist."
        },
        "dj": ("ren-mccormack", "Ren McCormack", "kevin-bacon", "Kevin Bacon"),
        "tracks": [
            (1, "Footloose", "Kenny Loggins", "Opening sneaker montage and final grain-mill prom dance"),
            (2, "Let's Hear It for the Boy", "Deniece Williams", "Ren teaches Willard how to dance in the barn"),
            (3, "Holding Out for a Hero", "Bonnie Tyler", "Tractor game of chicken showdown"),
            (4, "Almost Paradise", "Mike Reno & Ann Wilson", "Ren and Ariel's sunset overlook slow dance"),
            (5, "Dancing in the Sheets", "Shalamar", "Drive-in diner hangout with Rusty and Willard"),
            (6, "I'm Free (Heaven Helps the Man)", "Kenny Loggins", "Ren's angry solo gymnastics dance in the empty warehouse"),
            (7, "Somebody's Eyes", "Karla Bonoff", "Town council Bible-burning debate aftermath"),
            (8, "The Girl Gets Around", "Sammy Hagar", "Ariel's reckless train-track dare"),
            (9, "Never", "Moving Pictures", "Late-night frustration workout"),
            (10, "Hurts So Good", "John Mellencamp", "High school hallway arrival in Bomont"),
            (11, "Waiting for a Girl Like You", "Foreigner", "Ariel sneaks out to meet Ren"),
            (12, "Bang Your Head (Metal Health)", "Quiet Riot", "Cassette blast in Ren's yellow Volkswagen"),
        ]
    },
    {
        "franchise": ("80s-blockbuster-anthems", "1980s Blockbuster Anthems"),
        "game": {
            "slug": "dirty-dancing",
            "title": "Dirty Dancing",
            "release_year": 1987,
            "developer": "Emile Ardolino",
            "publisher": "Vestron Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Catskills & 80s Pop",
            "summary": "Summer 1963 at Kellerman's resort scored by Bill Medley & Jennifer Warnes, The Ronettes, and Eric Carmen."
        },
        "station": {
            "slug": "1963-kellermans-staff-quarters-fm",
            "title": "1963 Kellerman's Staff Quarters FM",
            "collection_type": "ost",
            "frequency_mhz": "WABC 770",
            "genre_tags": ["60s Soul", "80s Ballad", "R&B"],
            "in_universe_location": "Kellerman's Mountain House",
            "lore_description": "After-hours staff cabin mambo records and finale stage lift."
        },
        "dj": ("johnny-castle", "Johnny Castle", "patrick-swayze", "Patrick Swayze"),
        "tracks": [
            (1, "(I've Had) The Time of My Life", "Bill Medley & Jennifer Warnes", "Finale stage lift dance at Kellerman's"),
            (2, "Be My Baby", "The Ronettes", "Opening slow-motion summer arrival at Kellerman's"),
            (3, "Hungry Eyes", "Eric Carmen", "Johnny and Baby's montage rehearsals"),
            (4, "She's Like the Wind", "Patrick Swayze", "Johnny drives away after being fired"),
            (5, "Hey! Baby", "Bruce Channel", "Log-balance practice in the woods"),
            (6, "Do You Love Me", "The Contours", "First secret staff quarters dance party"),
            (7, "Love Is Strange", "Mickey & Sylvia", "Baby and Johnny lip-sync crawling across the floor"),
            (8, "Cry to Me", "Solomon Burke", "Rainy night cabin scene"),
            (9, "In the Still of the Night", "The Five Satins", "Late-night gazebo slow dance"),
            (10, "Big Girls Don't Cry", "Frankie Valli & The Four Seasons", "Car ride to the Sheldrake performance"),
            (11, "Wipe Out", "The Surfaris", "Poolside games at Kellerman's"),
            (12, "Yes", "Merry Clayton", "Final encore celebration with guests and staff"),
        ]
    },
    {
        "franchise": ("80s-blockbuster-anthems", "1980s Blockbuster Anthems"),
        "game": {
            "slug": "purple-rain",
            "title": "Purple Rain",
            "release_year": 1984,
            "developer": "Albert Magnoli",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Minneapolis Sound",
            "summary": "The Kid battles rival band The Time on stage at First Avenue in Prince's Minneapolis rock-funk masterpiece."
        },
        "station": {
            "slug": "1984-first-avenue-minneapolis-fm",
            "title": "1984 First Avenue Minneapolis FM",
            "collection_type": "ost",
            "frequency_mhz": "89.3 The Current",
            "genre_tags": ["Minneapolis Sound", "Funk Rock", "Synth-Funk"],
            "in_universe_location": "First Avenue Club / Lake Minnetonka",
            "lore_description": "Live First Avenue stage battles between The Revolution and The Time."
        },
        "dj": ("the-kid", "The Kid", "prince", "Prince"),
        "tracks": [
            (1, "Purple Rain", "Prince and The Revolution", "Climactic live performance dedicated to Wendy, Lisa, and his father"),
            (2, "Let's Go Crazy", "Prince and The Revolution", "Opening sermon and First Avenue club explosion"),
            (3, "When Doves Cry", "Prince", "Motorcycle ride and Lake Minnetonka purification scene"),
            (4, "Jungle Love", "The Time", "Morris Day and Jerome's show-stealing First Avenue set"),
            (5, "The Bird", "The Time", "Morris Day mocks The Kid from the stage"),
            (6, "Sex Shooter", "Apollonia 6", "Apollonia 6 debut performance at First Avenue"),
            (7, "I Would Die 4 U", "Prince and The Revolution", "Encore celebration with the entire club"),
            (8, "Baby I'm a Star", "Prince and The Revolution", "Closing stage triumph"),
            (9, "Darling Nikki", "Prince and The Revolution", "Provocative stage set aimed at Apollonia"),
            (10, "The Beautiful Ones", "Prince and The Revolution", "Emotional ballad directed at Apollonia in the club"),
            (11, "Computer Blue", "Prince and The Revolution", "Rehearsal room meltdown with Wendy and Lisa"),
            (12, "Take Me with U", "Prince and The Revolution", "Motorcycle ride through the Minnesota countryside"),
        ]
    },
    {
        "franchise": ("80s-blockbuster-anthems", "1980s Blockbuster Anthems"),
        "game": {
            "slug": "ghostbusters-1984",
            "title": "Ghostbusters",
            "release_year": 1984,
            "developer": "Ivan Reitman",
            "publisher": "Columbia Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s NYC Sci-Fi Comedy",
            "summary": "Ray Parker Jr., Elmer Bernstein's theremin score, and BusBoys power Manhattan's paranormal exterminators."
        },
        "station": {
            "slug": "1984-ecto-1-manhattan-dispatch",
            "title": "1984 Ecto-1 Manhattan Dispatch",
            "collection_type": "ost",
            "frequency_mhz": "WNEW 102.7",
            "genre_tags": ["80s Pop", "Film Score", "Synth-Funk"],
            "in_universe_location": "Hook & Ladder 8 / 55 Central Park West",
            "lore_description": "Firehouse siren dispatches and Gozer rooftop showdown cues."
        },
        "dj": ("peter-venkman", "Dr. Peter Venkman", "bill-murray", "Bill Murray"),
        "tracks": [
            (1, "Ghostbusters", "Ray Parker Jr.", "Commercial montage and closing Manhattan street celebration"),
            (2, "Cleanin' Up the Town", "The BusBoys", "Ecto-1's first emergency siren run across New York"),
            (3, "Savin' the Day", "Alessi Brothers", "Ghostbusters march toward 55 Central Park West"),
            (4, "Magic", "Mick Smiley", "Walter Peck shuts down the containment grid"),
            (5, "Main Title Theme (Ghostbusters)", "Elmer Bernstein", "New York Public Library basement opening"),
            (6, "Dana's Theme", "Elmer Bernstein", "Terror Dogs attack Dana Barrett's kitchen"),
            (7, "I Can Wait Forever", "Air Supply", "Dana and Peter's apartment dinner scene"),
            (8, "Hot Night", "Laura Branigan", "Late-night NYC diner scene"),
            (9, "In the Name of Love", "Thompson Twins", "Louis Tully's tax-client penthouse party"),
            (10, "Disco Inferno", "The Trammps", "Louis Tully dancing alone in his apartment"),
            (11, "Stay Puft Marshmallow Man", "Elmer Bernstein", "Ray chooses the form of the Destructor"),
            (12, "Crossing the Streams", "Elmer Bernstein", "Gozer portal destruction on the rooftop"),
        ]
    },
    {
        "franchise": ("80s-blockbuster-anthems", "1980s Blockbuster Anthems"),
        "game": {
            "slug": "beverly-hills-cop",
            "title": "Beverly Hills Cop",
            "release_year": 1984,
            "developer": "Martin Brest",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Synth-Funk Action",
            "summary": "Axel Foley brings Detroit street smarts to Rodeo Drive backed by Harold Faltermeyer's 'Axel F' and Glenn Frey."
        },
        "station": {
            "slug": "1984-rodeo-drive-synth-fm",
            "title": "1984 Rodeo Drive Synth FM",
            "collection_type": "ost",
            "frequency_mhz": "KROQ 106.7",
            "genre_tags": ["Synth-Pop", "80s Funk", "Electronic Score"],
            "in_universe_location": "Beverly Palms Hotel / Harrow Club",
            "lore_description": "Analog Roland Jupiter-8 chases and Sunset Strip club beats."
        },
        "dj": ("axel-foley", "Det. Axel Foley", "eddie-murphy", "Eddie Murphy"),
        "tracks": [
            (1, "Axel F", "Harold Faltermeyer", "Signature synth theme across Beverly Hills stakeouts"),
            (2, "The Heat Is On", "Glenn Frey", "Opening Detroit cigarette-truck highway chase"),
            (3, "Neutron Dance", "The Pointer Sisters", "Out-of-control semi-truck chase through Detroit"),
            (4, "Stir It Up", "Patti LaBelle", "Axel bluffs his way into the Beverly Palms Hotel"),
            (5, "Nasty Girl", "Vanity 6", "Strip club confrontation with Victor Maitland's thugs"),
            (6, "New Attitude", "Patti LaBelle", "Jenny Summers' art gallery walk"),
            (7, "Do You Really (Want My Love?)", "Junior", "Rodeo Drive arrival in the beat-up Chevy Nova"),
            (8, "Emergency", "Rockie Robbins", "Warehouse shootout backup arrives"),
            (9, "Gratitude", "Danny Elfman", "Late-night stakeout outside Maitland's warehouse"),
            (10, "Rock 'N Roll Me Again", "The System", "Closing credits"),
            (11, "Discovery", "Harold Faltermeyer", "Axel sneaks into the customs bond warehouse"),
            (12, "Shoot Out", "Harold Faltermeyer", "Final mansion gunfight with Taggart and Rosewood"),
        ]
    },
    {
        "franchise": ("classic-rock-cinema", "Classic Rock Cinema"),
        "game": {
            "slug": "easy-rider",
            "title": "Easy Rider",
            "release_year": 1969,
            "developer": "Dennis Hopper",
            "publisher": "Columbia Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Counterculture Rock",
            "summary": "Wyatt and Billy ride custom choppers from Los Angeles to New Orleans to Steppenwolf, The Byrds, and Jimi Hendrix."
        },
        "station": {
            "slug": "1969-route-66-chopper-radio",
            "title": "1969 Route 66 Chopper Radio",
            "collection_type": "ost",
            "frequency_mhz": "KRLA 1110",
            "genre_tags": ["Psychedelic Rock", "Classic Rock", "Folk Rock"],
            "in_universe_location": "Route 66 / New Orleans",
            "lore_description": "Open-highway counterculture anthems from LA to Mardi Gras."
        },
        "dj": ("wyatt-captain-america", "Wyatt 'Captain America'", "peter-fonda", "Peter Fonda"),
        "tracks": [
            (1, "Born to Be Wild", "Steppenwolf", "Wyatt tosses his Rolex and hits the open desert highway"),
            (2, "The Pusher", "Steppenwolf", "Opening cocaine deal near the Mexican border"),
            (3, "The Weight", "The Band", "Cruising through Monument Valley toward the commune"),
            (4, "If 6 Was 9", "The Jimi Hendrix Experience", "Riding through red-rock canyons with George Hanson"),
            (5, "Ballad of Easy Rider", "Roger McGuinn", "Closing river highway credits"),
            (6, "Wasn't Born to Follow", "The Byrds", "Swimming hole break with commune hitchhikers"),
            (7, "If You Want to Be a Bird", "The Holy Modal Rounders", "George Hanson dons his football helmet on the back of the chopper"),
            (8, "Don't Bogart Me", "Fraternity of Man", "Campfire joint pass with Jack Nicholson"),
            (9, "It's Alright, Ma (I'm Only Bleeding)", "Roger McGuinn", "Campfire conversation before the ambush"),
            (10, "Kyrie Eleison", "The Electric Prunes", "New Orleans Mardi Gras acid trip in the cemetery"),
            (11, "Let's Turkey Trot", "Little Eva", "Small-town Louisiana cafe stop"),
            (12, "Flash, Bam, Pow", "The Electric Flag", "Desert sunset riding montage"),
        ]
    },
    {
        "franchise": ("classic-rock-cinema", "Classic Rock Cinema"),
        "game": {
            "slug": "the-graduate",
            "title": "The Graduate",
            "release_year": 1967,
            "developer": "Mike Nichols",
            "publisher": "Embassy Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Folk Rock",
            "summary": "Simon & Garfunkel's 'The Sound of Silence' and 'Mrs. Robinson' define Benjamin Braddock's post-college drift."
        },
        "station": {
            "slug": "1967-taft-hotel-folk-fm",
            "title": "1967 Taft Hotel Folk FM",
            "collection_type": "ost",
            "frequency_mhz": "KPPC 106.7",
            "genre_tags": ["Folk Rock", "60s Pop", "Film Score"],
            "in_universe_location": "Beverly Hills / Berkeley",
            "lore_description": "Simon & Garfunkel acoustic themes and Dave Grusin jazz cues."
        },
        "dj": ("benjamin-braddock", "Benjamin Braddock", "dustin-hoffman", "Dustin Hoffman"),
        "tracks": [
            (1, "The Sound of Silence", "Simon & Garfunkel", "Opening airport moving walkway and final bus ride"),
            (2, "Mrs. Robinson", "Simon & Garfunkel", "Benjamin races his Alfa Romeo up the California coast"),
            (3, "Scarborough Fair / Canticle", "Simon & Garfunkel", "Benjamin follows Elaine across the UC Berkeley campus"),
            (4, "April Come She Will", "Simon & Garfunkel", "Summer pool float montage at the Taft Hotel"),
            (5, "The Big Bright Green Pleasure Machine", "Simon & Garfunkel", "Suburban graduation party chaos"),
            (6, "Sunporch Cha-Cha-Cha", "Dave Grusin", "Graduation party poolside mingling"),
            (7, "The Singleman Party Foxtrot", "Dave Grusin", "First awkward meeting at the Taft Hotel bar"),
            (8, "A Man of One Track Mind", "Dave Grusin", "Driving down the Pacific Coast Highway"),
            (9, "Punky's Dilemma", "Simon & Garfunkel", "Floating in the backyard swimming pool"),
            (10, "The Folks", "Dave Grusin", "Birthday scuba-suit demonstration"),
            (11, "Whew", "Dave Grusin", "Running out of gas on the way to Santa Barbara"),
            (12, "The Sound of Silence (Reprise)", "Simon & Garfunkel", "Final silent stare on the back bench of the bus"),
        ]
    },

    # --- WAVE 7: Tarantino, Scorsese, Coen Bros & Crime Classics ---
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Soundtracks"),
        "game": {
            "slug": "jackie-brown",
            "title": "Jackie Brown",
            "release_year": 1997,
            "developer": "Quentin Tarantino",
            "publisher": "Miramax",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Soul & Blaxploitation",
            "summary": "Bobby Womack, The Delfonics, and Brothers Johnson score Jackie Brown's half-million-dollar money-swap sting."
        },
        "station": {
            "slug": "1997-del-amo-mall-soul-fm",
            "title": "1997 Del Amo Mall Soul FM",
            "collection_type": "ost",
            "frequency_mhz": "KJLH 102.3",
            "genre_tags": ["70s Soul", "Funk", "Blaxploitation"],
            "in_universe_location": "LAX Concourse / Del Amo Fashion Center",
            "lore_description": "Max Cherry's cassette deck and Jackie's South Bay soul rotation."
        },
        "dj": ("max-cherry", "Max Cherry", "robert-forster", "Robert Forster"),
        "tracks": [
            (1, "Across 110th Street", "Bobby Womack", "Opening LAX moving walkway and closing drive"),
            (2, "Didn't I (Blow Your Mind This Time)", "The Delfonics", "Max Cherry buys Jackie's cassette tape and plays it in his car"),
            (3, "Strawberry Letter 23", "The Brothers Johnson", "Ordell Robbie drives to the parking lot ambush"),
            (4, "Street Life", "Randy Crawford", "Jackie walks through the Del Amo mall during the bag switch"),
            (5, "Natural High", "Bloodstone", "Max and Jackie talk over coffee in her apartment"),
            (6, "Long Time Woman", "Pam Grier", "Jackie walks out of the county jail"),
            (7, "Tennessee Stud", "Johnny Cash", "Ordell interrogates Beaumont in his car"),
            (8, "Inside My Love", "Minnie Riperton", "Melanie and Louis hang out at the beach house"),
            (9, "Midnight Confessions", "The Grass Roots", "Louis and Melanie lose their car in the mall parking lot"),
            (10, "Cissy Strut", "The Meters", "Ordell's Hermosa Beach apartment scene"),
            (11, "Monte Carlo Nights", "Elliot Easton's Tiki Gods", "Cockatoo Inn bar meeting"),
            (12, "La-La Means I Love You", "The Delfonics", "Max Cherry's bail bonds office late at night"),
        ]
    },
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Soundtracks"),
        "game": {
            "slug": "kill-bill-vol-2",
            "title": "Kill Bill: Vol. 2",
            "release_year": 2004,
            "developer": "Quentin Tarantino",
            "publisher": "Miramax",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "Spaghetti Western & Grindhouse",
            "summary": "Ennio Morricone, Chingon, and Johnny Cash accompany The Bride's final reckoning with Budd, Elle Driver, and Bill."
        },
        "station": {
            "slug": "2004-el-paso-chapel-radio",
            "title": "2004 El Paso Chapel Radio",
            "collection_type": "ost",
            "frequency_mhz": "KLAQ 95.5",
            "genre_tags": ["Spaghetti Western", "Latin Rock", "Film Score"],
            "in_universe_location": "Two Pines Chapel / Barstow Trailer",
            "lore_description": "Morricone desert cues and Texas border roadhouse guitars."
        },
        "dj": ("bill-snake-charmer", "Bill", "david-carradine", "David Carradine"),
        "tracks": [
            (1, "Malagueña Salerosa", "Chingon", "Closing credits after Beatrix reunites with B.B."),
            (2, "Goodnight Moon", "Shivaree", "Beatrix drives her Karmann Ghia to Bill's hacienda"),
            (3, "L'Arena", "Ennio Morricone", "Beatrix punches her way out of Paula Schultz's coffin"),
            (4, "A Silhouette of Doom", "Ennio Morricone", "Pai Mei's White Lotus mountain training"),
            (5, "Il Tramonto", "Ennio Morricone", "Black-and-white Two Pines wedding chapel massacre"),
            (6, "A Satisfied Mind", "Johnny Cash", "Budd buries The Bride alive in Lone Grave cemetery"),
            (7, "About Her", "Malcolm McLaren", "Flashback to Beatrix learning she is pregnant in the hotel"),
            (8, "Tu Mirá", "Lole y Manuel", "Elle Driver poisons Budd with the Black Mamba"),
            (9, "Urami Bushi", "Meiko Kaji", "Final end-credits ballad"),
            (10, "Summertime Killer", "Luis Bacalov", "Trailer sword duel between Beatrix and Elle Driver"),
            (11, "The Chase", "Alan Reeves, Phil Steele & Philip Brigham", "Kung-fu sparring with Pai Mei"),
            (12, "Can't Hardly Stand It", "Charlie Feathers", "Budd's desert trailer exterior"),
        ]
    },
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Soundtracks"),
        "game": {
            "slug": "once-upon-a-time-in-hollywood",
            "title": "Once Upon a Time in Hollywood",
            "release_year": 2019,
            "developer": "Quentin Tarantino",
            "publisher": "Columbia Pictures",
            "platforms": ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"],
            "era": "1969 KHJ Los Angeles Radio",
            "summary": "Real 1969 KHJ Boss Radio airchecks, Paul Revere & The Raiders, Deep Purple, and Simon & Garfunkel in 1969 LA."
        },
        "station": {
            "slug": "1969-khj-boss-radio-la",
            "title": "1969 KHJ Boss Radio 930 AM",
            "collection_type": "radio_station",
            "frequency_mhz": "930 AM KHJ",
            "genre_tags": ["60s Pop", "Psychedelic Rock", "Classic Rock"],
            "in_universe_location": "Cielo Drive / Sunset Boulevard",
            "lore_description": "Authentic 1969 KHJ DJ jingles, commercials, and Top 40 hits in Cliff Booth's Karmann Ghia."
        },
        "dj": ("the-real-don-steele", "The Real Don Steele", "don-steele", "Don Steele"),
        "tracks": [
            (1, "Treat Her Right", "Roy Head & The Traits", "Opening 1969 Hollywood Boulevard and studio drive"),
            (2, "Hush", "Deep Purple", "Sharon Tate dances in her Cielo Drive bedroom"),
            (3, "Out of Time", "The Rolling Stones", "Rick Dalton and Cliff Booth return from Rome"),
            (4, "California Dreamin'", "José Feliciano", "Sunset neon lights flicker on across Los Angeles"),
            (5, "Kentucky Woman", "Deep Purple", "Cliff Booth cruises Sunset Strip in his Karmann Ghia"),
            (6, "Mrs. Robinson", "Simon & Garfunkel", "Sharon Tate visits the Fox Bruin Theater"),
            (7, "Good Thing", "Paul Revere & The Raiders", "Playboy Mansion party arrival"),
            (8, "Hungry", "Paul Revere & The Raiders", "Cliff Booth picks up Pussycat on Sunset"),
            (9, "Brother Love's Travelling Salvation Show", "Neil Diamond", "Rick Dalton nails his Lancer saloon monologue"),
            (10, "You Keep Me Hangin' On", "Vanilla Fudge", "Cielo Drive home-invasion climax"),
            (11, "Bring a Little Lovin'", "Los Bravos", "Bounty Law stunt-double montage"),
            (12, "Miss Lily Langtry", "Maurice Jarre", "Closing gate opening onto Cielo Drive"),
        ]
    },
    {
        "franchise": ("scorsese-crime-classics", "Martin Scorsese Soundtracks"),
        "game": {
            "slug": "casino-1995",
            "title": "Casino",
            "release_year": 1995,
            "developer": "Martin Scorsese",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Las Vegas Lounge & Rock",
            "summary": "The Rolling Stones, House of the Rising Sun, and Devo score Sam Rothstein's rise and fall at the Tangiers."
        },
        "station": {
            "slug": "1973-tangiers-casino-floor-fm",
            "title": "1973 Tangiers Casino Floor FM",
            "collection_type": "ost",
            "frequency_mhz": "KLUC 98.5",
            "genre_tags": ["Classic Rock", "60s Soul", "Lounge"],
            "in_universe_location": "Tangiers Hotel & Casino, Las Vegas",
            "lore_description": "Vegas counting-room rock anthems and desert reckoning cues."
        },
        "dj": ("sam-ace-rothstein", "Sam 'Ace' Rothstein", "robert-de-niro", "Robert De Niro"),
        "tracks": [
            (1, "The House of the Rising Sun", "The Animals", "Montage of FBI arrests and Vegas executions"),
            (2, "Gimme Shelter", "The Rolling Stones", "Nicky Santoro's Las Vegas takeover montage"),
            (3, "Can't You Hear Me Knocking", "The Rolling Stones", "Nicky's jewelry store heist crew in action"),
            (4, "Satisfaction (I Can't Get No)", "Devo", "Ace hosts his late-night Tangiers TV variety show"),
            (5, "St. Matthew Passion: Wir setzen uns mit Tränen nieder", "Johann Sebastian Bach", "Opening car-bomb explosion slow motion"),
            (6, "Love Is Strange", "Mickey & Sylvia", "Ace falls for Ginger at the Tangiers chip table"),
            (7, "Walk on the Wild Side", "Jimmy Smith", "Vegas sportsbook betting floor montage"),
            (8, "Go Your Own Way", "Fleetwood Mac", "Ginger's custody fight and downward spiral"),
            (9, "Hurt", "Timi Yuro", "Ginger's final confrontation in Beverly Hills"),
            (10, "What a Diff'rence a Day Makes", "Dinah Washington", "Ace and Ginger's lavish wedding"),
            (11, "Heart of Stone", "The Rolling Stones", "Nicky and Ginger's affair begins"),
            (12, "Contempt (Thème de Camille)", "Georges Delerue", "End credits over the imploding Vegas Strip"),
        ]
    },
    {
        "franchise": ("scorsese-crime-classics", "Martin Scorsese Soundtracks"),
        "game": {
            "slug": "the-departed",
            "title": "The Departed",
            "release_year": 2006,
            "developer": "Martin Scorsese",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2000s Boston Crime Rock",
            "summary": "Dropkick Murphys, The Rolling Stones, and Roger Waters score undercover moles inside South Boston."
        },
        "station": {
            "slug": "2006-southie-harbor-rock-fm",
            "title": "2006 Southie Harbor Rock FM",
            "collection_type": "ost",
            "frequency_mhz": "WBCN 104.1",
            "genre_tags": ["Celtic Punk", "Classic Rock", "Film Score"],
            "in_universe_location": "South Boston / Massachusetts State House",
            "lore_description": "Southie pub punk anthems and Howard Shore tango-guitar tension."
        },
        "dj": ("frank-costello", "Frank Costello", "jack-nicholson", "Jack Nicholson"),
        "tracks": [
            (1, "I'm Shipping Up to Boston", "Dropkick Murphys", "Billy Costigan enters Frank Costello's crew"),
            (2, "Gimme Shelter", "The Rolling Stones", "Opening prologue introducing Costello and South Boston"),
            (3, "Comfortably Numb", "Roger Waters & Van Morrison", "Billy and Madolyn's late-night apartment scene"),
            (4, "Let It Loose", "The Rolling Stones", "Costello's Providence warehouse cocaine deal"),
            (5, "Sweet Dreams (Are Made of This)", "Roy Buchanan", "Closing credits over the golden State House dome"),
            (6, "Tweedlee Dee", "LaVern Baker", "Costello's corner bodega introduction"),
            (7, "One Way Out", "The Allman Brothers Band", "Billy beatdown in the Southie grocery store"),
            (8, "Sail On, Sailor", "The Beach Boys", "Colin Sullivan moves into his Beacon Hill apartment"),
            (9, "Well Well Well", "John Lennon", "Chinatown microprocessor drop surveillance"),
            (10, "Nobody But Me", "The Human Beinz", "Southie barroom pool-table brawl"),
            (11, "The Departed Tango", "Howard Shore", "Rooftop elevator ambush"),
            (12, "Beacon Hill", "Howard Shore", "Colin returns home to find Dignam waiting"),
        ]
    },
    {
        "franchise": ("scorsese-crime-classics", "Martin Scorsese Soundtracks"),
        "game": {
            "slug": "mean-streets",
            "title": "Mean Streets",
            "release_year": 1973,
            "developer": "Martin Scorsese",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s/70s Little Italy Rock & Soul",
            "summary": "The Ronettes, The Rolling Stones, and Cream soundtrack Charlie and Johnny Boy's Little Italy nights."
        },
        "station": {
            "slug": "1973-san-gennaro-little-italy-fm",
            "title": "1973 San Gennaro Little Italy FM",
            "collection_type": "ost",
            "frequency_mhz": "WCBS 101.1",
            "genre_tags": ["60s Girl Group", "Classic Rock", "Italian Opera"],
            "in_universe_location": "Mulberry Street / Volpe's Bar",
            "lore_description": "Red-lit Little Italy barroom jukebox and Feast of San Gennaro cues."
        },
        "dj": ("johnny-boy", "Johnny Boy Civello", "robert-de-niro", "Robert De Niro"),
        "tracks": [
            (1, "Be My Baby", "The Ronettes", "Opening home-movie montage and title sequence"),
            (2, "Jumpin' Jack Flash", "The Rolling Stones", "Johnny Boy enters Volpe's bar in slow motion"),
            (3, "Tell Me", "The Rolling Stones", "Red-lit backroom party at Volpe's"),
            (4, "Please Mr. Postman", "The Marvelettes", "Pool hall brawl with Joey Clams' crew"),
            (5, "I Looked Away", "Derek and the Dominos", "Charlie walks through the Feast of San Gennaro"),
            (6, "Mickey's Monkey", "The Miracles", "Late-night drinking at Tony's bar"),
            (7, "Steppin' Out", "Cream", "Drunken rooftop firecracker stunt"),
            (8, "Rubber Biscuit", "The Chips", "Jukebox dance inside Tony's bar"),
            (9, "Ship of Love", "The Nutmegs", "Charlie and Teresa in the hotel room"),
            (10, "Addio Sogni di Gloria", "Giuseppe Di Stefano", "Uncle Giovanni's Italian restaurant dinner"),
            (11, "Hideaway", "John Mayall & The Bluesbreakers", "Driving through Lower Manhattan"),
            (12, "Maramao Perché Sei Morto", "Trio Lescano", "Closing car crash sirens"),
        ]
    },
    {
        "franchise": ("90s-crime-cult", "1990s Crime & Cult Classics"),
        "game": {
            "slug": "boondock-saints",
            "title": "The Boondock Saints",
            "release_year": 1999,
            "developer": "Troy Duffy",
            "publisher": "Franchise Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Boston Celtic Rock",
            "summary": "The MacManus brothers wage vigilante justice in Boston backed by Jeff Danna's Celtic score and INXS."
        },
        "station": {
            "slug": "1999-mcginnys-pub-boston-fm",
            "title": "1999 McGinny's Pub Boston FM",
            "collection_type": "ost",
            "frequency_mhz": "WAAF 107.3",
            "genre_tags": ["Celtic Score", "Alternative Rock", "Folk"],
            "in_universe_location": "McGinny's Pub / Boston Courthouse",
            "lore_description": "St. Patrick's Day pub chants and Il Duce shootout strings."
        },
        "dj": ("agent-paul-smecker", "Agent Paul Smecker", "willem-dafoe", "Willem Dafoe"),
        "tracks": [
            (1, "The Blood of Cu Chulainn", "Mychael Danna & Jeff Danna", "Main title and St. Patrick's Day pub brawl"),
            (2, "Holy Fool", "The Boondock Saints Band", "Closing credits theme"),
            (3, "Never Tear Us Apart", "INXS", "Rocco's tragic betrayal confession"),
            (4, "Il Duce's Theme", "Jeff Danna", "Alleyway six-gun shootout with Il Duce"),
            (5, "Agnus Dei", "Samuel Barber / Jeff Danna", "Smecker's symphonic crime-scene reconstruction"),
            (6, "Christian Soldiers", "Jeff Danna", "Rope drop through the hotel ceiling"),
            (7, "Pipe Bomb", "Jeff Danna", "Russian mob warehouse raid"),
            (8, "Danny Boy", "Traditional Irish", "McGinny's Pub closing time singalong"),
            (9, "Bitch", "Meredith Brooks", "Rocco's diner breakdown"),
            (10, "Terminal Velocity", "Jeff Danna", "Courthouse finale"),
            (11, "Shepherds", "Jeff Danna", "Family prayer before execution"),
            (12, "Revenge", "Jeff Danna", "Smecker dons the priest disguise"),
        ]
    },
    {
        "franchise": ("90s-crime-cult", "1990s Crime & Cult Classics"),
        "game": {
            "slug": "lock-stock-and-two-smoking-barrels",
            "title": "Lock, Stock and Two Smoking Barrels",
            "release_year": 1998,
            "developer": "Guy Ritchie",
            "publisher": "PolyGram Filmed Entertainment",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1990s London Funk & Britpop",
            "summary": "Dusty Springfield, Ocean Colour Scene, and James Brown score four East End friends scrambling to pay Hatchet Harry."
        },
        "station": {
            "slug": "1998-east-end-samoan-joys-fm",
            "title": "1998 East End Samoan Joys FM",
            "collection_type": "ost",
            "frequency_mhz": "XFM 104.9",
            "genre_tags": ["Britpop", "60s Soul", "Funk"],
            "in_universe_location": "Samoan Joys Pub / Bethnal Green",
            "lore_description": "East London pub jukebox and weed-grower heist grooves."
        },
        "dj": ("bacon-east-end", "Bacon", "jason-statham", "Jason Statham"),
        "tracks": [
            (1, "Hundred Mile High City", "Ocean Colour Scene", "Opening street-hustle sprint and closing credits"),
            (2, "Spooky", "Dusty Springfield", "Eddy walks out of Hatchet Harry's rigged card game"),
            (3, "The Boss", "James Brown", "Big Chris and Little Chris collect debts across London"),
            (4, "Police & Thieves", "Junior Murvin", "Weed growers prepare for the Dog's raid"),
            (5, "Zorba the Greek", "John Murphy & David Hughes", "Final shootout inside the cannabis flat"),
            (6, "Fool's Gold", "The Stone Roses", "Planning the next-door heist through the wall"),
            (7, "I Wanna Be Your Dog", "The Stooges", "Barry the Baptist's debt-collection visit"),
            (8, "18 With a Bullet", "Pete Wingfield", "Closing bridge cliffhanger with the antique shotguns"),
            (9, "Why Did You Do It", "Stretch", "Traffic warden ambush"),
            (10, "Walk This Land", "EZ Rollers", "JD's nightclub celebration"),
            (11, "Liar Liar", "The Castaways", "Plank steals the antique shotguns"),
            (12, "Oh Girl", "Evil Superstars", "Morning after the card game loss"),
        ]
    },
    {
        "franchise": ("90s-crime-cult", "1990s Crime & Cult Classics"),
        "game": {
            "slug": "fear-and-loathing-in-las-vegas",
            "title": "Fear and Loathing in Las Vegas",
            "release_year": 1998,
            "developer": "Terry Gilliam",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Psychedelic Desert",
            "summary": "Jefferson Airplane, Brewer & Shipley, and Dead Kennedys fuel Raoul Duke's ether-soaked Mint 400 trip."
        },
        "station": {
            "slug": "1971-great-red-shark-am",
            "title": "1971 Great Red Shark AM",
            "collection_type": "ost",
            "frequency_mhz": "KENO 1460 AM",
            "genre_tags": ["Psychedelic Rock", "60s Folk", "Surf Rock"],
            "in_universe_location": "Barstow Highway / Mint Hotel",
            "lore_description": "Convertible AM radio blasting across the Mojave Desert toward Vegas."
        },
        "dj": ("raoul-duke", "Raoul Duke", "johnny-depp", "Johnny Depp"),
        "tracks": [
            (1, "White Rabbit", "Jefferson Airplane", "Dr. Gonzo demands the radio be thrown into the bathtub at the peak"),
            (2, "Combination of the Two", "Big Brother & The Holding Company", "Opening Barstow highway bat-country drive"),
            (3, "One Toke Over the Line", "Brewer & Shipley", "Picking up the terrified young hitchhiker"),
            (4, "She's a Lady", "Tom Jones", "Tripping inside the Circus Circus casino carousel"),
            (5, "Viva Las Vegas", "Dead Kennedys", "Closing highway drive out of Las Vegas"),
            (6, "Jumping Jack Flash", "The Rolling Stones", "Flying out of Vegas and turning straight back around"),
            (7, "Tammy", "Debbie Reynolds", "Ether-induced Flamingo Hotel lobby walk"),
            (8, "Magic Moments", "Perry Como", "Bazooko Circus spinning bar hallucinations"),
            (9, "A Drug Person Can Learn to Cope", "Ray Cooper", "Wave speech reflection in the hotel room"),
            (10, "Get Together", "The Youngbloods", "San Francisco flashback montage"),
            (11, "Expecting to Fly", "Buffalo Springfield", "Desert dawn outside Baker, California"),
            (12, "My Favorite Things", "Lennon Sisters", "District Attorneys narcotics convention speech"),
        ]
    },
    {
        "franchise": ("coen-brothers-cinema", "Coen Brothers Soundtracks"),
        "game": {
            "slug": "fargo-1996",
            "title": "Fargo",
            "release_year": 1996,
            "developer": "Joel & Ethan Coen",
            "publisher": "Gramercy Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Minnesota Nordic Noir",
            "summary": "Carter Burwell's haunting Scandinavian folk theme and Merle Haggard score Marge Gunderson's snowy investigation."
        },
        "station": {
            "slug": "1996-brainerd-snowplow-am",
            "title": "1996 Brainerd Snowplow AM",
            "collection_type": "ost",
            "frequency_mhz": "KLIZ 1380 AM",
            "genre_tags": ["Film Score", "Classic Country", "Nordic Folk"],
            "in_universe_location": "Brainerd / Moose Lake Cabin",
            "lore_description": "Sub-zero Minnesota cruiser radio and Carter Burwell's Hardanger fiddle."
        },
        "dj": ("marge-gunderson", "Chief Marge Gunderson", "frances-mcdormand", "Frances McDormand"),
        "tracks": [
            (1, "Fargo, North Dakota", "Carter Burwell", "Opening snowy highway tow-car arrival"),
            (2, "Big City", "Merle Haggard", "Shep Proudfoot works inside the auto body shop"),
            (3, "These Boots Are Made for Walkin'", "Boyfriends", "Carl Showalter's Minneapolis escort night"),
            (4, "Brainerd, Minnesota", "Carter Burwell", "Marge investigates the triple homicide along the highway"),
            (5, "Moose Lake", "Carter Burwell", "Snowy woodchipper discovery by the frozen lake"),
            (6, "Do You Know the Way to San Jose", "Burt Bacharach", "Radisson hotel lounge meeting with Mike Yanagita"),
            (7, "Sometimes in Winter", "Blood, Sweat & Tears", "Jerry Lundegaard scrapes ice off his windshield"),
            (8, "The Mallard", "Carter Burwell", "Norm paints his duck-stamp contest mallard"),
            (9, "Drive to Moose Lake", "Carter Burwell", "Marge spots the tan Sierra outside the cabin"),
            (10, " Bismarck, North Dakota", "Carter Burwell", "Police raid on Jerry's motel room"),
            (11, "Let's Find Each Other Tonight", "José Feliciano", "Carl watches TV inside the snowbound cabin"),
            (12, "Finale (Fargo)", "Carter Burwell", "Marge and Norm in bed celebrating the three-cent stamp"),
        ]
    },

    # --- WAVE 8: Sci-Fi, Cyberpunk & Epic Synth/Orchestral Scores ---
    {
        "franchise": ("blade-runner-universe", "Blade Runner Universe"),
        "game": {
            "slug": "blade-runner-2049",
            "title": "Blade Runner 2049",
            "release_year": 2017,
            "developer": "Denis Villeneuve",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"],
            "era": "2049 Cyberpunk Synth",
            "summary": "Hans Zimmer & Benjamin Wallfisch's colossal CS-80 brass meets Frank Sinatra and Elvis holograms in 2049 LA."
        },
        "station": {
            "slug": "2049-lapd-spinner-freq",
            "title": "2049 LAPD Spinner Frequency",
            "collection_type": "ost",
            "frequency_mhz": "99.5 LAPD",
            "genre_tags": ["Cyberpunk Synth", "Ambient", "Film Score"],
            "in_universe_location": "LAPD Tower / Las Vegas Ruins",
            "lore_description": "Sub-bass Yamaha CS-80 drones and radioactive Las Vegas casino holograms."
        },
        "dj": ("officer-k", "Officer KD6-3.7", "ryan-gosling", "Ryan Gosling"),
        "tracks": [
            (1, "2049", "Hans Zimmer & Benjamin Wallfisch", "Opening aerial flight over California protein farms"),
            (2, "Sea Wall", "Hans Zimmer & Benjamin Wallfisch", "Crashing waves seawall battle with Luv"),
            (3, "Tears in the Rain", "Hans Zimmer & Benjamin Wallfisch", "K lies on the snowy steps outside the Stelline lab"),
            (4, "Summer Wind", "Frank Sinatra", "K plays Sinatra's vinyl record on his apartment balcony"),
            (5, "Suspicious Minds", "Elvis Presley", "Glitching Las Vegas stage hologram fight"),
            (6, "Mesa", "Hans Zimmer & Benjamin Wallfisch", "Flying through the orange radiation dust of Las Vegas"),
            (7, "Joi", "Hans Zimmer & Benjamin Wallfisch", "Rain-soaked rooftop kiss with Joi"),
            (8, "Flight to LAPD", "Hans Zimmer & Benjamin Wallfisch", "Spinner flight through neon-lit Los Angeles"),
            (9, "Wallace", "Hans Zimmer & Benjamin Wallfisch", "Niander Wallace's water-walled monolith chamber"),
            (10, "Memory", "Hans Zimmer & Benjamin Wallfisch", "Dr. Ana Stelline inspects K's wooden horse memory"),
            (11, "Can't Help Falling in Love", "Elvis Presley", "Abandoned Vegas ballroom ambience"),
            (12, "All the Best Memories Are Hers", "Hans Zimmer & Benjamin Wallfisch", "Reunion of Deckard and his daughter"),
        ]
    },
    {
        "franchise": ("christopher-nolan-scores", "Christopher Nolan & Hans Zimmer"),
        "game": {
            "slug": "interstellar",
            "title": "Interstellar",
            "release_year": 2014,
            "developer": "Christopher Nolan",
            "publisher": "Paramount Pictures",
            "platforms": ["70mm IMAX", "Blu-ray", "4K UHD", "Digital"],
            "era": "2010s Pipe-Organ Sci-Fi",
            "summary": "Hans Zimmer's Temple Church pipe organ powers Cooper's relativistic voyage across Gargantua and Miller's Planet."
        },
        "station": {
            "slug": "endurance-gargantua-telemetry",
            "title": "Endurance Gargantua Telemetry",
            "collection_type": "ost",
            "frequency_mhz": "1420 MHz",
            "genre_tags": ["Pipe Organ", "Ambient Orchestral", "Sci-Fi Score"],
            "in_universe_location": "Endurance / Gargantua Tesseract",
            "lore_description": "Relativistic ticking clocks and cathedral pipe organ propulsion."
        },
        "dj": ("tars-endurance", "TARS", "bill-irwin", "Bill Irwin"),
        "tracks": [
            (1, "Cornfield Chase", "Hans Zimmer", "Chasing the rogue Indian surveillance drone through the cornfield"),
            (2, "No Time for Caution", "Hans Zimmer", "Spinning Endurance docking maneuver above Mann's Planet"),
            (3, "Mountains", "Hans Zimmer", "Ticking clock tidal wave escape on Miller's Planet"),
            (4, "Stay", "Hans Zimmer", "Cooper leaves Murph's bedroom behind for NASA"),
            (5, "Day One", "Hans Zimmer", "First countdown launch into orbit"),
            (6, "S.T.A.Y.", "Hans Zimmer", "Transmitting quantum data through Murph's wristwatch in the Tesseract"),
            (7, "Detach", "Hans Zimmer", "Cooper detaches Ranger 2 into Gargantua's event horizon"),
            (8, "First Step", "Hans Zimmer", "Quiet piano motif of Cooper and Murph"),
            (9, "Dust", "Hans Zimmer", "Dust storm coordinates appearing on Murph's floor"),
            (10, "Tick-Tock", "Hans Zimmer", "23 years of video messages lost in three hours"),
            (11, "Where We're Going", "Hans Zimmer", "Final flight out to rescue Brand on Edmunds' Planet"),
            (12, "Murph", "Hans Zimmer", "Murph solves the gravity equation at NASA"),
        ]
    },
    {
        "franchise": ("christopher-nolan-scores", "Christopher Nolan & Hans Zimmer"),
        "game": {
            "slug": "inception",
            "title": "Inception",
            "release_year": 2010,
            "developer": "Christopher Nolan",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"],
            "era": "2010s Dream-Heist Score",
            "summary": "Hans Zimmer slows Edith Piaf's 'Non, je ne regrette rien' into the iconic BRAAAM across four dream layers."
        },
        "station": {
            "slug": "pasiv-dream-kick-channel",
            "title": "PASIV Dream Kick Channel",
            "collection_type": "ost",
            "frequency_mhz": "Layer 4 Limbo",
            "genre_tags": ["Film Score", "Electronic Orchestral", "Chanson"],
            "in_universe_location": "Paris Cafe / Snow Fortress",
            "lore_description": "Synchronized Edith Piaf kick cues across multi-level dream architecture."
        },
        "dj": ("dom-cobb", "Dom Cobb", "leonardo-dicaprio", "Leonardo DiCaprio"),
        "tracks": [
            (1, "Time", "Hans Zimmer", "Waking up on the flight to LAX and spinning the top"),
            (2, "Dream Is Collapsing", "Hans Zimmer", "Paris cafe street explosion in slow motion"),
            (3, "Mombasa", "Hans Zimmer", "Foot chase through the narrow alleys of Mombasa"),
            (4, "Non, je ne regrette rien", "Édith Piaf", "The musical kick cue played through headphones"),
            (5, "Half Remembered Dream", "Hans Zimmer", "Opening washing ashore at Saito's Limbo palace"),
            (6, "528491", "Hans Zimmer", "Safe combination reveal inside the snow fortress"),
            (7, "Waiting for a Train", "Hans Zimmer", "Cobb and Mal's decades inside Limbo"),
            (8, "Mind Heist", "Zack Hemsey", "Iconic trailer brass theme"),
            (9, "We Built Our Own World", "Hans Zimmer", "Ariadne folds Paris over itself"),
            (10, "Old Souls", "Hans Zimmer", "Descending into Limbo to rescue Fischer"),
            (11, "Radical Notion", "Hans Zimmer", "Zero-gravity hotel corridor fight"),
            (12, "Paradox", "Hans Zimmer", "Penrose infinite staircase demonstration"),
        ]
    },
    {
        "franchise": ("christopher-nolan-scores", "Christopher Nolan & Hans Zimmer"),
        "game": {
            "slug": "the-dark-knight",
            "title": "The Dark Knight",
            "release_year": 2008,
            "developer": "Christopher Nolan",
            "publisher": "Warner Bros.",
            "platforms": ["70mm IMAX", "Blu-ray", "4K UHD", "Digital"],
            "era": "2000s Gotham Vigilante Score",
            "summary": "Hans Zimmer & James Newton Howard build a two-note razor cello motif for Heath Ledger's Joker."
        },
        "station": {
            "slug": "2008-gotham-central-police-band",
            "title": "2008 Gotham Central Police Band",
            "collection_type": "ost",
            "frequency_mhz": "GCPD Ch. 1",
            "genre_tags": ["Dark Orchestral", "Industrial", "Film Score"],
            "in_universe_location": "Lower Wacker Drive / Prewitt Building",
            "lore_description": "Gotham police pursuit dispatches and Joker's rising cello tension."
        },
        "dj": ("the-joker-gotham", "The Joker", "heath-ledger", "Heath Ledger"),
        "tracks": [
            (1, "Why So Serious?", "Hans Zimmer & James Newton Howard", "Opening Gotham National Bank heist and Joker reveal"),
            (2, "Like a Dog Chasing Cars", "Hans Zimmer & James Newton Howard", "Lower Wacker Drive semi-truck flip and Batpod launch"),
            (3, "A Dark Knight", "Hans Zimmer & James Newton Howard", "Final rooftop pursuit as Batman takes the fall"),
            (4, "Agent of Chaos", "Hans Zimmer & James Newton Howard", "Two-Face hospital speech and ferry standoff"),
            (5, "Introduce a Little Anarchy", "Hans Zimmer & James Newton Howard", "Joker burns the mountain of mob cash"),
            (6, "Harvey Two-Face", "Hans Zimmer & James Newton Howard", "Gordon smashes the Bat-Signal"),
            (7, "I'm Not a Hero", "Hans Zimmer & James Newton Howard", "Prewitt Building sonar takedown"),
            (8, "Aggressive Expansion", "Hans Zimmer & James Newton Howard", "Parking garage ambush against Scarecrow"),
            (9, "Watch the World Burn", "Hans Zimmer & James Newton Howard", "Alfred recounts the Burma bandit story"),
            (10, "Bank Robbery (Prologue)", "Hans Zimmer & James Newton Howard", "IMAX zip-line opening"),
            (11, "Always a Catch", "Hans Zimmer & James Newton Howard", "Interrogation room showdown at Major Crimes"),
            (12, "A Watchful Guardian", "Hans Zimmer & James Newton Howard", "End credits suite"),
        ]
    },
    {
        "franchise": ("cyberpunk-anime-cinema", "Cyberpunk & Anime Cinema"),
        "game": {
            "slug": "ghost-in-the-shell-1995",
            "title": "Ghost in the Shell",
            "release_year": 1995,
            "developer": "Mamoru Oshii",
            "publisher": "Production I.G",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Cyberpunk Choral",
            "summary": "Kenji Kawai's haunting Bulgarian-style wedding chant 'Making of Cyborg' defines New Port City."
        },
        "station": {
            "slug": "2029-section-9-neural-net",
            "title": "2029 Section 9 Neural Net",
            "collection_type": "ost",
            "frequency_mhz": "Net Dive 09",
            "genre_tags": ["Choral", "Ambient", "Cyberpunk Score"],
            "in_universe_location": "New Port City / Section 9 HQ",
            "lore_description": "Kenji Kawai's taiko percussion and ancient Yamato choral harmonies."
        },
        "dj": ("major-motoko-kusanagi", "Major Motoko Kusanagi", "atsuko-tanaka", "Atsuko Tanaka"),
        "tracks": [
            (1, "Utai I - Making of Cyborg", "Kenji Kawai", "Opening thermoptic cyborg assembly sequence"),
            (2, "Ghost City", "Kenji Kawai", "Rain-drenched boat canal montage through New Port City"),
            (3, "Utai IV - Reawakening", "Kenji Kawai", "Final panoramic overlook after merging with the Puppet Master"),
            (4, "Nightstalker", "Kenji Kawai", "Rooftop assassination and thermoptic chase"),
            (5, "Floating Museum", "Kenji Kawai", "Spider-tank battle inside the abandoned museum"),
            (6, "Puppetmaster", "Kenji Kawai", "Section 9 inspects the hacked shell"),
            (7, "Virtual Crime", "Kenji Kawai", "Garbage truck driver interrogation"),
            (8, "Utai II - Ghost City", "Kenji Kawai", "Deep-water harbor dive meditation"),
            (9, "Access", "Kenji Kawai", "Batou and Motoko's elevator conversation"),
            (10, "Utai III - Reincarnation", "Kenji Kawai", "Neural dive into Project 2501"),
            (11, "See You Everyday", "Fang Ka Wing", "Cantonese street market radio"),
            (12, "One Minute Warning", "Passengers (Brian Eno & U2)", "International release end credits"),
        ]
    },
    {
        "franchise": ("cyberpunk-anime-cinema", "Cyberpunk & Anime Cinema"),
        "game": {
            "slug": "cowboy-bebop-the-movie",
            "title": "Cowboy Bebop: The Movie",
            "release_year": 2001,
            "developer": "Shinichirō Watanabe",
            "publisher": "Sunrise / Bones",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2071 Mars Bebop Jazz",
            "summary": "Yoko Kanno & The Seatbelts fuse Moroccan desert rock, bebop jazz, and blues across Alba City on Mars."
        },
        "station": {
            "slug": "2071-alba-city-big-shot-fm",
            "title": "2071 Alba City Big Shot FM",
            "collection_type": "ost",
            "frequency_mhz": "Mars 108.4",
            "genre_tags": ["Bebop Jazz", "Blues Rock", "World Fusion"],
            "in_universe_location": "Alba City, Mars / Bebop",
            "lore_description": "Seatbelts brass blasts and Halloween parade pursuit tracks on Mars."
        },
        "dj": ("spike-spiegel", "Spike Spiegel", "steve-blum", "Steve Blum"),
        "tracks": [
            (1, "Ask DNA", "The Seatbelts", "Opening convenience-store robbery and title sequence"),
            (2, "What Planet Is This?!", "The Seatbelts", "Dogfight in the Swordfish II over Alba City"),
            (3, "Gotta Knock a Little Harder", "The Seatbelts & Mai Yamane", "Closing credits after Vincent's defeat"),
            (4, "Pushing the Sky", "The Seatbelts", "Spike infiltrates the Cherious Medical building"),
            (5, "No Money", "The Seatbelts", "Jet and Faye investigate the tanker blast"),
            (6, "Diggin'", "The Seatbelts", "Ed's desert scooter reconnaissance"),
            (7, "7 Minutes", "The Seatbelts", "Monorail hand-to-hand fight with Vincent"),
            (8, "Fingers", "The Seatbelts", "Moroccan quarter street search"),
            (9, "Cosmic Dare (Pretty with a Pistol)", "The Seatbelts & Reynada Hill", "Faye interrogates Lee Sampson"),
            (10, "Is It Real?", "The Seatbelts & Scott Matthew", "Halloween butterfly hallucination"),
            (11, "Yo Pumpkin Head", "The Seatbelts", "Halloween parade pumpkin-truck hijack"),
            (12, "3.14", "The Seatbelts & Aoi Tada", "Ed's pi song"),
        ]
    },
    {
        "franchise": ("studio-ghibli-scores", "Studio Ghibli & Joe Hisaishi"),
        "game": {
            "slug": "spirited-away",
            "title": "Spirited Away",
            "release_year": 2001,
            "developer": "Hayao Miyazaki",
            "publisher": "Studio Ghibli",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "Digital"],
            "era": "2000s Orchestral Anime",
            "summary": "Joe Hisaishi's piano and symphonic score guides Chihiro through Yubaba's spirit bathhouse."
        },
        "station": {
            "slug": "bathhouse-sea-railway-radio",
            "title": "Bathhouse & Sea Railway Radio",
            "collection_type": "ost",
            "frequency_mhz": "Stop 6 Swamp",
            "genre_tags": ["Orchestral", "Solo Piano", "Anime Score"],
            "in_universe_location": "Aburaya Bathhouse / Sea Railway",
            "lore_description": "Joe Hisaishi's luminous piano motifs and Spirit Realm bathhouse themes."
        },
        "dj": ("kamaji-boiler", "Kamaji", "bunta-sugawara", "Bunta Sugawara"),
        "tracks": [
            (1, "One Summer's Day", "Joe Hisaishi", "Opening car drive into the forest tunnel"),
            (2, "The Sixth Station", "Joe Hisaishi", "Quiet water-train ride across the flooded sea"),
            (3, "Reprise", "Joe Hisaishi", "Flying through the night sky as Chihiro remembers Haku's true name"),
            (4, "Always with Me (Itsumo Nando Demo)", "Youmi Kimura", "End credits vocal ballad"),
            (5, "The Dragon Boy", "Joe Hisaishi", "Haku guides Chihiro across the bridge at dusk"),
            (6, "The Return", "Joe Hisaishi", "Walking back through the tunnel to the human world"),
            (7, "A Road to Somewhere", "Joe Hisaishi", "Exploring the empty twilight theme park"),
            (8, "The Bottomless Pit", "Joe Hisaishi", "Descending the steep stairs to Kamaji's boiler room"),
            (9, "Procession of the Spirits", "Joe Hisaishi", "Spirits disembark from the ferry at night"),
            (10, "The Stink Spirit", "Joe Hisaishi", "Pulling the bicycle and river debris from the River Spirit"),
            (11, "Yubaba", "Joe Hisaishi", "Signing the contract in Yubaba's penthouse"),
            (12, "No-Face", "Joe Hisaishi", "No-Face offers gold nuggets inside the bathhouse"),
        ]
    },
    {
        "franchise": ("studio-ghibli-scores", "Studio Ghibli & Joe Hisaishi"),
        "game": {
            "slug": "princess-mononoke",
            "title": "Princess Mononoke",
            "release_year": 1997,
            "developer": "Hayao Miyazaki",
            "publisher": "Studio Ghibli",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "Digital"],
            "era": "1990s Symphonic Anime",
            "summary": "Joe Hisaishi's sweeping orchestral suite and Yoshikazu Mera's countertenor score Ashitaka and San's forest war."
        },
        "station": {
            "slug": "cedar-forest-irontown-winds",
            "title": "Cedar Forest & Irontown Winds",
            "collection_type": "ost",
            "frequency_mhz": "Kodama Echo",
            "genre_tags": ["Symphonic", "Anime Score", "Choral"],
            "in_universe_location": "Cedar Forest / Irontown",
            "lore_description": "Ashitaka's westward journey and the Forest Spirit's sacred pond."
        },
        "dj": ("lady-eboshi", "Lady Eboshi", "yuko-tanaka", "Yūko Tanaka"),
        "tracks": [
            (1, "The Legend of Ashitaka", "Joe Hisaishi", "Opening prologue and Ashitaka riding Yakul westward"),
            (2, "Princess Mononoke (Vocal)", "Yoshikazu Mera", "Countertenor aria over the Cedar Forest"),
            (3, "Journey to the West", "Joe Hisaishi", "Crossing mountain ridges on Yakul"),
            (4, "The Demon God", "Joe Hisaishi", "Opening boar demon attack on Emishi village"),
            (5, "Ashitaka and San", "Joe Hisaishi", "Closing piano reprise as green shoots return to the hills"),
            (6, "Kodama", "Joe Hisaishi", "Clicking forest spirits guide Ashitaka through the woods"),
            (7, "The Forest of the Deer God", "Joe Hisaishi", "Arriving at the Forest Spirit's sacred pool"),
            (8, "Tatara Women Work Song", "Joe Hisaishi", "Women pumping the ironworks bellows in Irontown"),
            (9, "San and Ashitaka in the Forest of the Deer God", "Joe Hisaishi", "The Forest Spirit heals Ashitaka's bullet wound"),
            (10, "The Battle in Front of the Ironworks", "Joe Hisaishi", "San's nighttime wolf raid on Lady Eboshi"),
            (11, "Adagio of Life and Death", "Joe Hisaishi", "Returning the Forest Spirit's head at dawn"),
            (12, "The Legend of Ashitaka (End Credits)", "Joe Hisaishi", "Full orchestral finale"),
        ]
    },
    {
        "franchise": ("sci-fi-synth-cult", "Sci-Fi & Synth Cult Cinema"),
        "game": {
            "slug": "the-terminator-1984",
            "title": "The Terminator",
            "release_year": 1984,
            "developer": "James Cameron",
            "publisher": "Orion Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Industrial Synth",
            "summary": "Brad Fiedel's 13/16 metallic heartbeat synth and Tahnee Cain's Tech Noir dance beats."
        },
        "station": {
            "slug": "1984-tech-noir-pico-blvd-fm",
            "title": "1984 Tech Noir Pico Blvd FM",
            "collection_type": "ost",
            "frequency_mhz": "KLOS 95.5",
            "genre_tags": ["Industrial Synth", "80s New Wave", "Synth-Pop"],
            "in_universe_location": "Tech Noir Club / Cyberdyne Factory",
            "lore_description": "Brad Fiedel's Prophet-10 anvil pulse and Tech Noir nightclub synth-pop."
        },
        "dj": ("kyle-reese", "Sgt. Kyle Reese", "michael-biehn", "Michael Biehn"),
        "tracks": [
            (1, "The Terminator Theme", "Brad Fiedel", "Opening 2029 skull-crushing future war and end credits"),
            (2, "Burnin' in the Third Degree", "Tahnee Cain & Tryanglz", "Live band inside Tech Noir before the first shootout"),
            (3, "Photoplay", "Tahnee Cain & Tryanglz", "Sarah Connor calls Ginger from the Tech Noir booth"),
            (4, "You Can't Do That", "Tahnee Cain & Tryanglz", "T-800 scans the Tech Noir dance floor"),
            (5, "Intimacy", "Linn Van Hek", "Ginger listens to her Walkman while making a sandwich"),
            (6, "Pictures of You", "Jay Ferguson & 16mm", "Sarah's waitress shift opening"),
            (7, "Tunnel Chase", "Brad Fiedel", "Pipe-bomb pursuit through the concrete tunnel"),
            (8, "Love Scene", "Brad Fiedel", "Kyle and Sarah in the Tiki Motel"),
            (9, "Factory Chase", "Brad Fiedel", "Endoskeleton rises from the burning tanker"),
            (10, "Police Station Massacre", "Brad Fiedel", "I'll be back"),
            (11, "Future Flashback", "Brad Fiedel", "Resistance bunker plasma-rifle ambush"),
            (12, "Sarah's Destiny", "Brad Fiedel", "Driving into the Mexican storm at the gas station"),
        ]
    },
    {
        "franchise": ("sci-fi-synth-cult", "Sci-Fi & Synth Cult Cinema"),
        "game": {
            "slug": "escape-from-new-york",
            "title": "Escape from New York",
            "release_year": 1981,
            "developer": "John Carpenter",
            "publisher": "AVCO Embassy Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Carpenter Synth",
            "summary": "John Carpenter & Alan Howarth's icy analog synth score guides Snake Plissken into Manhattan Maximum Security."
        },
        "station": {
            "slug": "1997-manhattan-island-prison-freq",
            "title": "1997 Manhattan Island Prison Freq",
            "collection_type": "ost",
            "frequency_mhz": "USPF 69.0",
            "genre_tags": ["Carpenter Synth", "Dark Electronic", "Film Score"],
            "in_universe_location": "World Trade Center Roof / 69th Street Bridge",
            "lore_description": "Prophet-5 and ARP Quadra pulse over ruined Manhattan."
        },
        "dj": ("snake-plissken", "Snake Plissken", "kurt-russell", "Kurt Russell"),
        "tracks": [
            (1, "Main Title (Escape from New York)", "John Carpenter & Alan Howarth", "Opening Liberty Island perimeter briefing and credits"),
            (2, "The Duke Arrives / Barricade", "John Carpenter & Alan Howarth", "The Duke's chandelier Cadillac rolls down Broadway"),
            (3, "69th Street Bridge", "John Carpenter & Alan Howarth", "Landmine sprint across the 69th Street Bridge"),
            (4, "Engulfed Cathedral", "John Carpenter & Alan Howarth", "Debussy synth arrangement as Snake lands the Gullfire glider"),
            (5, "Orientation", "John Carpenter & Alan Howarth", "Hauk explains the 24-hour micro-explosive countdown"),
            (6, "Over the Wall / Airforce One", "John Carpenter & Alan Howarth", "Searching the crashed Air Force One fuselage"),
            (7, "Romero and the President", "John Carpenter & Alan Howarth", "First encounter inside the ruined basement"),
            (8, "The Crazies Come Out", "John Carpenter & Alan Howarth", "Mutants erupt through the floorboards"),
            (9, "Arrival at the Library", "John Carpenter & Alan Howarth", "Meeting Brain and Maggie at the New York Public Library"),
            (10, "Back to the Pod", "John Carpenter & Alan Howarth", "Gladiator ring bat-fight against Slag"),
            (11, "President's Speech", "John Carpenter & Alan Howarth", "Snake swaps the cassette tape for 'Bandstand Boogie'"),
            (12, "Bandstand Boogie", "Les Elgart", "Broadcast live to the Hartford Summit"),
        ]
    },

    # --- WAVE 9: Horror, Slasher, Gothic & Thriller Soundtracks ---
    {
        "franchise": ("john-carpenter-horror", "John Carpenter Horror Scores"),
        "game": {
            "slug": "halloween-1978",
            "title": "Halloween",
            "release_year": 1978,
            "developer": "John Carpenter",
            "publisher": "Compass International Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Slasher Synth",
            "summary": "John Carpenter's 5/4 piano ostinato stalks Haddonfield on Halloween night."
        },
        "station": {
            "slug": "1978-haddonfield-october-31-fm",
            "title": "1978 Haddonfield October 31 FM",
            "collection_type": "ost",
            "frequency_mhz": "WHAD 103.1",
            "genre_tags": ["Horror Synth", "Minimalist Piano", "Film Score"],
            "in_universe_location": "45 Lampkin Lane, Haddonfield",
            "lore_description": "5/4 time-signature piano dread and Blue Öyster Cult car radio."
        },
        "dj": ("dr-sam-loomis", "Dr. Sam Loomis", "donald-pleasence", "Donald Pleasence"),
        "tracks": [
            (1, "Halloween Theme (Main Title)", "John Carpenter", "Opening jack-o'-lantern zoom and closing breathing"),
            (2, "(Don't Fear) The Reaper", "Blue Öyster Cult", "Laurie and Annie drive through Haddonfield smoking"),
            (3, "Laurie's Theme", "John Carpenter", "Laurie walks past the Myers house"),
            (4, "The Shape Lurks", "John Carpenter", "Michael watches from behind the hedge"),
            (5, "The Shape Stalks", "John Carpenter", "Closet door ambush across the street"),
            (6, "Myers' House", "John Carpenter", "Dr. Loomis inspects the abandoned Lampkin Lane house"),
            (7, "The Boogeyman Is Coming", "John Carpenter", "Tommy Doyle looks out the window"),
            (8, "A Cut Above the Rest", "John Carpenter", "Annie locked inside the laundry room"),
            (9, "The Haunted House", "John Carpenter", "Laurie discovers her friends upstairs"),
            (10, "The Shape Enters", "John Carpenter", "Loomis shoots Michael off the balcony"),
            (11, "1963", "John Carpenter", "Young Michael Myers opening POV"),
            (12, "Halloween Theme (Reprise)", "John Carpenter", "Empty street shots as Michael vanishes"),
        ]
    },
    {
        "franchise": ("john-carpenter-horror", "John Carpenter Horror Scores"),
        "game": {
            "slug": "the-thing-1982",
            "title": "The Thing",
            "release_year": 1982,
            "developer": "John Carpenter",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Antarctic Horror",
            "summary": "Ennio Morricone's minimalist heartbeat bassline and Stevie Wonder's 'Superstition' at Outpost 31."
        },
        "station": {
            "slug": "1982-outpost-31-antarctic-comms",
            "title": "1982 Outpost 31 Antarctic Comms",
            "collection_type": "ost",
            "frequency_mhz": "U.S. Outpost 31",
            "genre_tags": ["Dark Synth", "Minimalist Score", "70s Funk"],
            "in_universe_location": "U.S. Outpost 31, Antarctica",
            "lore_description": "Sub-zero Morricone synth pulses and Nauls' roller-skate boombox."
        },
        "dj": ("rj-macready", "R.J. MacReady", "kurt-russell", "Kurt Russell"),
        "tracks": [
            (1, "Humanity (Part 2)", "Ennio Morricone", "Opening helicopter pursuit across the Antarctic ice"),
            (2, "Superstition", "Stevie Wonder", "Nauls roller-skates through the kitchen with his boombox"),
            (3, "Humanity (Part 1)", "Ennio Morricone", "MacReady and Childs share a bottle of J&B in the snow"),
            (4, "Despair", "Ennio Morricone", "Burning the Norwegian camp remains"),
            (5, "Bestiality", "Ennio Morricone", "Dog kennel transformation sequence"),
            (6, "Eternity", "Ennio Morricone", "Blood test petri-dish tension"),
            (7, "Shape", "Ennio Morricone", "Defibrillator chest-chomper shock"),
            (8, "Sterilization", "Ennio Morricone", "Torching the generator room"),
            (9, "Contamination", "Ennio Morricone", "Blair calculates 27,000 hours until world infection"),
            (10, "One More", "Ennio Morricone", "Final dynamite standoff beneath the base"),
            (11, "Solitude", "Ennio Morricone", "Radio communications dead due to the storm"),
            (12, "Wait", "Ennio Morricone", "End credits over the burning outpost"),
        ]
    },
    {
        "franchise": ("80s-horror-cult", "1980s Horror & Gothic Cult"),
        "game": {
            "slug": "the-shining-1980",
            "title": "The Shining",
            "release_year": 1980,
            "developer": "Stanley Kubrick",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1920s Ballroom & Avant-Garde",
            "summary": "Wendy Carlos's 'Dies Irae', Penderecki's strings, and Al Bowlly's 1930s Gold Room ballroom records."
        },
        "station": {
            "slug": "1921-gold-room-overlook-radio",
            "title": "1921 Gold Room Overlook Radio",
            "collection_type": "ost",
            "frequency_mhz": "Overlook AM",
            "genre_tags": ["Avant-Garde", "1930s Ballroom", "Horror Score"],
            "in_universe_location": "The Overlook Hotel, Colorado",
            "lore_description": "July 4th 1921 Gold Room big-band ghosts and Rocky Mountain synthesizer dread."
        },
        "dj": ("lloyd-bartender", "Lloyd the Bartender", "joe-turkel", "Joe Turkel"),
        "tracks": [
            (1, "Main Title (The Shining)", "Wendy Carlos & Rachel Elkind", "Aerial drive up Going-to-the-Sun Road to the Overlook"),
            (2, "Midnight, the Stars and You", "Ray Noble & Al Bowlly", "Final zoom onto the July 4, 1921 Gold Room photograph"),
            (3, "Music for Strings, Percussion and Celesta", "Béla Bartók", "Danny rides his Big Wheel over the geometric carpets"),
            (4, "The Awakening of Jacob", "Krzysztof Penderecki", "Jack stares out the window over the hedge maze"),
            (5, "De Natura Sonoris No. 2", "Krzysztof Penderecki", "Wendy discovers 'All work and no play makes Jack a dull boy'"),
            (6, "Home", "Henry Hall & The Gleneagles Hotel Band", "Jack orders bourbon from Lloyd in the empty Gold Room"),
            (7, "It's All Forgotten Now", "Ray Noble & Al Bowlly", "1920s Gold Room ballroom party"),
            (8, "Utrenja (Ewangelia)", "Krzysztof Penderecki", "Room 237 bathtub encounter"),
            (9, "Rocky Mountains", "Wendy Carlos & Rachel Elkind", "Snowbound winter arrival"),
            (10, "Lontano", "György Ligeti", "Grady twins appear in the hallway"),
            (11, "Polymorphia", "Krzysztof Penderecki", "Axe attack on the bathroom door"),
            (12, "Masquerade", "Jack Hylton", "Closing credits ballroom echo"),
        ]
    },
    {
        "franchise": ("80s-horror-cult", "1980s Horror & Gothic Cult"),
        "game": {
            "slug": "the-exorcist-1973",
            "title": "The Exorcist",
            "release_year": 1973,
            "developer": "William Friedkin",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Supernatural Horror",
            "summary": "Mike Oldfield's 'Tubular Bells' and Penderecki's avant-garde strings haunt Georgetown."
        },
        "station": {
            "slug": "1973-georgetown-prospect-st-fm",
            "title": "1973 Georgetown Prospect St FM",
            "collection_type": "ost",
            "frequency_mhz": "WGTB 90.1",
            "genre_tags": ["Progressive Rock", "Avant-Garde", "Horror Score"],
            "in_universe_location": "3600 Prospect St, Georgetown",
            "lore_description": "Mike Oldfield's hypnotic 7/8 chimes on autumn Georgetown streets."
        },
        "dj": ("father-karras", "Father Damien Karras", "jason-miller", "Jason Miller"),
        "tracks": [
            (1, "Tubular Bells (Part One)", "Mike Oldfield", "Chris MacNeil walks home through autumn Georgetown leaves"),
            (2, "Kanon for Orchestra and Tape", "Krzysztof Penderecki", "Father Merrin arrives in front of the glowing bedroom window"),
            (3, "Polymorphia", "Krzysztof Penderecki", "Regan's medical arteriogram examination"),
            (4, "String Quartet (1960)", "Krzysztof Penderecki", "Subway station dream of Karras's mother"),
            (5, "Fantasias for Strings", "Hans Werner Henze", "Ouija board Captain Howdy session"),
            (6, "Iraq", "Jack Nitzsche", "Opening archaeological dig in Hatra, Iraq"),
            (7, "Ramblin' Man", "The Allman Brothers Band", "Georgetown bar jukebox"),
            (8, "Study No. 1", "Anton Webern", "Burke Dennings dinner party"),
            (9, "The Devils (Excerpt)", "Krzysztof Penderecki", "Bedroom exorcism rite"),
            (10, "Cello Concerto", "Krzysztof Penderecki", "Karras dives out the bedroom window down the steps"),
            (11, "Windharp", "Harry Bee", "Attic scratching sounds"),
            (12, "Tubular Bells (End Credits)", "Mike Oldfield", "Closing credits"),
        ]
    },
    {
        "franchise": ("80s-horror-cult", "1980s Horror & Gothic Cult"),
        "game": {
            "slug": "suspiria-1977",
            "title": "Suspiria",
            "release_year": 1977,
            "developer": "Dario Argento",
            "publisher": "20th Century Fox",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Italian Prog Horror",
            "summary": "Goblin's celesta, bouzouki, and Moog bass turn a Freiburg ballet academy into a Technicolor nightmare."
        },
        "station": {
            "slug": "1977-tanz-akademie-freiburg-fm",
            "title": "1977 Tanz Akademie Freiburg FM",
            "collection_type": "ost",
            "frequency_mhz": "SWF3 98.4",
            "genre_tags": ["Italian Prog Rock", "Horror Synth", "Avant-Garde"],
            "in_universe_location": "Tanz Akademie, Freiburg",
            "lore_description": "Goblin's whispering 'Witch!' chants and hypnotic celesta lullabies."
        },
        "dj": ("suzy-bannion", "Suzy Bannion", "jessica-harper", "Jessica Harper"),
        "tracks": [
            (1, "Suspiria (Main Theme)", "Goblin", "Suzy's torrential midnight taxi ride into Freiburg"),
            (2, "Witch", "Goblin", "Stained-glass ceiling murder sequence"),
            (3, "Opening to the Sighs", "Goblin", "Suzy discovers the secret iris door behind the wall"),
            (4, "Sighs", "Goblin", "Maggots falling from the dormitory ceiling"),
            (5, "Markos", "Goblin", "Confrontation with Helena Mater Suspiriorum"),
            (6, "Black Forest", "Goblin", "Daniel's guide dog turns on him in Königsplatz"),
            (7, "Blind Concert", "Goblin", "Barbed-wire room trap"),
            (8, "Death Valzer", "Goblin", "Ballet piano rehearsal"),
            (9, "Suspiria (Celesta Reprise)", "Goblin", "Suzy walks out smiling into the rain as the academy burns"),
            (10, "Red", "Goblin", "Crimson hallway investigation"),
            (11, "3/4", "Goblin", "Counting footsteps down the corridor"),
            (12, "Suspiria (End Credits)", "Goblin", "Full progressive rock reprise"),
        ]
    },
    {
        "franchise": ("80s-horror-cult", "1980s Horror & Gothic Cult"),
        "game": {
            "slug": "a-nightmare-on-elm-street-1984",
            "title": "A Nightmare on Elm Street",
            "release_year": 1984,
            "developer": "Wes Craven",
            "publisher": "New Line Cinema",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1980s Dream-Slasher Synth",
            "summary": "Charles Bernstein's eerie electronic pulse and jump-rope nursery rhyme haunt Springwood."
        },
        "station": {
            "slug": "1984-1428-elm-street-late-night",
            "title": "1984 1428 Elm Street Late Night",
            "collection_type": "ost",
            "frequency_mhz": "KRGR 101.9",
            "genre_tags": ["Horror Synth", "80s Electronic", "Film Score"],
            "in_universe_location": "1428 Elm Street / Boiler Room",
            "lore_description": "Late-night coffee-fueled insomnia synth and jump-rope rhymes."
        },
        "dj": ("nancy-thompson", "Nancy Thompson", "heather-langenkamp", "Heather Langenkamp"),
        "tracks": [
            (1, "Prologue / Main Title", "Charles Bernstein", "Freddy forging his razor glove in the boiler room"),
            (2, "Laying the Traps", "Charles Bernstein", "Nancy rigs Home-Alone style booby traps down the stairs"),
            (3, "Sleep Clinic", "Charles Bernstein", "Nancy pulls Freddy's fedora out of her dream"),
            (4, "Boiler Room", "Charles Bernstein", "Tina's opening nightmare chase"),
            (5, "School Hallway", "Charles Bernstein", "Bloody body-bag vision outside class"),
            (6, "Bathtub", "Charles Bernstein", "Glove rises between Nancy's knees in the tub"),
            (7, "Rod Is Hanged", "Charles Bernstein", "Jail cell bedsheet nightmare"),
            (8, "Glen's Death", "Charles Bernstein", "Bed volcano eruption"),
            (9, "Encounter with Freddy", "Charles Bernstein", "Setting Freddy on fire in the basement"),
            (10, "I'm Your Boyfriend Now", "Charles Bernstein", "Tongue emerging from the wall telephone"),
            (11, "One, Two, Freddy's Coming for You", "Charles Bernstein", "Jump-rope girls in white dresses"),
            (12, "Epilogue (Convertible)", "Charles Bernstein", "Striped convertible roof slams shut"),
        ]
    },
    {
        "franchise": ("90s-gothic-thrillers", "1990s Gothic & Psychological Thrillers"),
        "game": {
            "slug": "se7en-1995",
            "title": "Se7en",
            "release_year": 1995,
            "developer": "David Fincher",
            "publisher": "New Line Cinema",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Industrial Noir",
            "summary": "Nine Inch Nails' 'Closer (Precursor)', Bach's 'Air on the G String', and Howard Shore's rain-soaked score."
        },
        "station": {
            "slug": "1995-rainy-precinct-noir-fm",
            "title": "1995 Rainy Precinct Noir FM",
            "collection_type": "ost",
            "frequency_mhz": "WNOI 93.7",
            "genre_tags": ["Industrial Rock", "Classical", "Dark Orchestral"],
            "in_universe_location": "Public Library / Desert Power Lines",
            "lore_description": "Kyle Cooper's scratch-film Nine Inch Nails opening and Bach library research."
        },
        "dj": ("det-william-somerset", "Det. William Somerset", "morgan-freeman", "Morgan Freeman"),
        "tracks": [
            (1, "Closer (Precursor)", "Nine Inch Nails", "Scratch-film opening credits razor-blade montage"),
            (2, "Orchestral Suite No. 3: Air on the G String", "Johann Sebastian Bach", "Somerset researches Dante and Chaucer in the library"),
            (3, "The Hearts Filthy Lesson", "David Bowie", "Closing credits scrolling upward"),
            (4, "Portrait of John Doe", "Howard Shore", "Discovering John Doe's red-lit darkroom apartment"),
            (5, "Gluttony", "Howard Shore", "First rain-drenched crime scene"),
            (6, "Sloth", "Howard Shore", "SWAT raid on the emaciated victim's room"),
            (7, "Envy and Wrath", "Howard Shore", "Desert delivery van arrival under the power lines"),
            (8, "Guilt", "Howard Shore", " Somerset clicks his metronome to fall asleep"),
            (9, "Greed", "Howard Shore", "Pound of flesh office crime scene"),
            (10, "Pride", "Howard Shore", "Model's bedroom mirror scene"),
            (11, "Trouble Man", "Marvin Gaye", "Diner conversation between Mills and Tracy"),
            (12, "What's in the Box?", "Howard Shore", "Climax in the Mojave desert"),
        ]
    },
    {
        "franchise": ("90s-gothic-thrillers", "1990s Gothic & Psychological Thrillers"),
        "game": {
            "slug": "fight-club-1999",
            "title": "Fight Club",
            "release_year": 1999,
            "developer": "David Fincher",
            "publisher": "20th Century Fox",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Big Beat & Alt-Rock",
            "summary": "The Dust Brothers' breakbeat electronics and Pixies' 'Where Is My Mind?' score Project Mayhem."
        },
        "station": {
            "slug": "1999-paper-street-soap-fm",
            "title": "1999 Paper Street Soap FM",
            "collection_type": "ost",
            "frequency_mhz": "KPPR 104.5",
            "genre_tags": ["Big Beat", "Alternative Rock", "Trip-Hop"],
            "in_universe_location": "537 Paper Street / Lou's Tavern",
            "lore_description": "Dust Brothers loop beats and collapsing skyscrapers at midnight."
        },
        "dj": ("tyler-durden", "Tyler Durden", "brad-pitt", "Brad Pitt"),
        "tracks": [
            (1, "Where Is My Mind?", "Pixies", "Holding hands as the credit card towers implode"),
            (2, "Stealing Fat", "The Dust Brothers", "Opening brain-neuron zoom and liposuction clinic raid"),
            (3, "What Is Fight Club?", "The Dust Brothers", "Lou's Tavern basement rules speech"),
            (4, "This Is Your Life", "The Dust Brothers", "Chemical lye burn on the Narrator's hand"),
            (5, "Corporate World", "The Dust Brothers", "IKEA catalog apartment furniture montage"),
            (6, "Psycho Boy Jack", "The Dust Brothers", "Narrator beats himself up in his boss's office"),
            (7, "Single Serving Jack", "The Dust Brothers", "Airplane seatmate introduction to Tyler Durden"),
            (8, "Marla", "The Dust Brothers", "Support group penguin power-animal meditation"),
            (9, "Homework", "The Dust Brothers", "Convenience store clerk Raymond K. Hessel assignment"),
            (10, "Finding the Bomb", "The Dust Brothers", "Disarming the nitroglycerin vans in the parking garage"),
            (11, "Goin' Out West", "Tom Waits", "Lou's Tavern beatdown"),
            (12, "Commissioner Castration", "The Dust Brothers", "Bathroom ambush on Police Commissioner Jacobs"),
        ]
    },
    {
        "franchise": ("90s-gothic-thrillers", "1990s Gothic & Psychological Thrillers"),
        "game": {
            "slug": "natural-born-killers",
            "title": "Natural Born Killers",
            "release_year": 1994,
            "developer": "Oliver Stone",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Industrial & Alt-Rock",
            "summary": "Produced by Trent Reznor: Leonard Cohen, Nine Inch Nails, L7, and Cowboy Junkies collide."
        },
        "station": {
            "slug": "1994-route-666-american-maniacs",
            "title": "1994 Route 666 American Maniacs",
            "collection_type": "ost",
            "frequency_mhz": "K666 AM",
            "genre_tags": ["Industrial Rock", "Alternative Rock", "Dark Folk"],
            "in_universe_location": "Route 666 / Batonga Prison",
            "lore_description": "Trent Reznor's channel-surfing sonic collage across Route 666."
        },
        "dj": ("wayne-gale", "Wayne Gale", "robert-downey-jr", "Robert Downey Jr."),
        "tracks": [
            (1, "Waiting for the Miracle", "Leonard Cohen", "Opening desert diner massacre and title sequence"),
            (2, "Burn", "Nine Inch Nails", "Mallory's gas-station dance and prison riot breakout"),
            (3, "Sweet Jane", "Cowboy Junkies", "Mickey and Mallory's bridge wedding ceremony"),
            (4, "The Future", "Leonard Cohen", "Closing RV family highway drive"),
            (5, "Shitlist", "L7", "Diner jukebox fight sequence"),
            (6, "Something I Can Never Have", "Nine Inch Nails", "Drugstore rattlesnake bite hallucination"),
            (7, "A Warm Place", "Nine Inch Nails", "Quiet desert sunset reflection"),
            (8, "If You Were the Woman and I Was the Man", "Cowboy Junkies", "Motel balcony embrace"),
            (9, "Bombtrack", "Rage Against the Machine", "Batonga Maximum Security prison riot"),
            (10, "Back in Baby's Arms", "Patsy Cline", "Sitcom parody 'I Love Mallory'"),
            (11, "Taboo", "Peter Gabriel & Nusrat Fateh Ali Khan", "Navajo shaman rattlesnake vision"),
            (12, "Born Bad", "Juliette Lewis", "Mallory's jail cell monologue"),
        ]
    },
    {
        "franchise": ("90s-gothic-thrillers", "1990s Gothic & Psychological Thrillers"),
        "game": {
            "slug": "the-silence-of-the-lambs",
            "title": "The Silence of the Lambs",
            "release_year": 1991,
            "developer": "Jonathan Demme",
            "publisher": "Orion Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Psychological Thriller",
            "summary": "Q Lazzarus's 'Goodbye Horses', Bach's Goldberg Variations, and Howard Shore's brooding score."
        },
        "station": {
            "slug": "1991-belvedere-basement-fm",
            "title": "1991 Belvedere Basement FM",
            "collection_type": "ost",
            "frequency_mhz": "WPGH 104.7",
            "genre_tags": ["Dark Synth-Pop", "Classical Piano", "Film Score"],
            "in_universe_location": "Baltimore State Hospital / Belvedere",
            "lore_description": "Hannibal Lecter's classical cassette player and Buffalo Bill's basement stereo."
        },
        "dj": ("dr-hannibal-lecter", "Dr. Hannibal Lecter", "anthony-hopkins", "Anthony Hopkins"),
        "tracks": [
            (1, "Goodbye Horses", "Q Lazzarus", "Jame Gumb's mirror dance inside his basement workshop"),
            (2, "Goldberg Variations: Aria", "Johann Sebastian Bach (Glenn Gould)", "Hannibal Lecter listens in his Memphis penthouse cell"),
            (3, "Main Title (The Silence of the Lambs)", "Howard Shore", "Clarice Starling runs the Quantico obstacle course"),
            (4, "American Girl", "Tom Petty and the Heartbreakers", "Catherine Martin sings along in her car before the abduction"),
            (5, "The Cellar", "Howard Shore", "Night-vision basement pursuit in the dark"),
            (6, "First Interview", "Howard Shore", "Clarice walks down the basement corridor to Cell 9"),
            (7, "Quid Pro Quo", "Howard Shore", "Lecter trades clues for Clarice's childhood memories"),
            (8, "Lecter Escapes", "Howard Shore", "Aftermath of the Memphis cage escape"),
            (9, "The Abduction", "Howard Shore", "Starling investigates Fredrica Bimmel's bedroom"),
            (10, "Death's-Head Hawkmoth", "Howard Shore", "Smithsonian entomology lab discovery"),
            (11, "Alone", "Colin Newman", "Buffalo Bill's sewing room radio"),
            (12, "Finale (Silence of the Lambs)", "Howard Shore", "Lecter calls Clarice from Bimini"),
        ]
    },

    # --- WAVE 10: Hip-Hop, R&B, Soul & Dance Cinema ---
    {
        "franchise": ("90s-hip-hop-cinema", "1990s Hip-Hop & Urban Cinema"),
        "game": {
            "slug": "boyz-n-the-hood",
            "title": "Boyz n the Hood",
            "release_year": 1991,
            "developer": "John Singleton",
            "publisher": "Columbia Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s South Central Hip-Hop",
            "summary": "Ice Cube, Too $hort, Tevin Campbell, and Stanley Clarke score Crenshaw Boulevard in 1991."
        },
        "station": {
            "slug": "1991-crenshaw-lowrider-fm",
            "title": "1991 Crenshaw Lowrider FM",
            "collection_type": "ost",
            "frequency_mhz": "92.3 The Beat",
            "genre_tags": ["West Coast Hip-Hop", "New Jack Swing", "Jazz Fusion"],
            "in_universe_location": "Crenshaw Boulevard, South Central LA",
            "lore_description": "Sunday night Crenshaw Boulevard hydraulic cruise and Stanley Clarke basslines."
        },
        "dj": ("doughboy-baker", "Darrin 'Doughboy' Baker", "ice-cube", "Ice Cube"),
        "tracks": [
            (1, "How to Survive in South Central", "Ice Cube", "Closing credits and Crenshaw street reality"),
            (2, "Just Ask Me To", "Tevin Campbell", "Tre and Brandi's quiet romance"),
            (3, "Spirit (Does Anyone Care?)", "Force One Network", "Doughboy's welcome-home backyard barbecue"),
            (4, "Work It Out", "Monie Love", "Sunday night Crenshaw Boulevard cruising"),
            (5, "Every Single Weekend", "Kam", "Lowrider bounce down Crenshaw"),
            (6, "Too Young", "Hi-Five", "High school hallway walk"),
            (7, "Hangin' Out", "2 Live Crew", "Car stereo bass bump"),
            (8, "Mama Don't Take No Mess", "Yo-Yo", "Block party confrontation"),
            (9, "Growin' Up in the Hood", "Compton's Most Wanted", "Late-night neighborhood patrol"),
            (10, "Just a Friendly Game of Baseball", "Main Source", "Opening childhood walk past the crime tape"),
            (11, "Black on Black Crime", "Stanley Clarke", "Furious Styles lectures on gentrification"),
            (12, "Setembro (Brazilian Wedding Song)", "Quincy Jones", "Beach pier sunset conversation"),
        ]
    },
    {
        "franchise": ("90s-hip-hop-cinema", "1990s Hip-Hop & Urban Cinema"),
        "game": {
            "slug": "friday-1995",
            "title": "Friday",
            "release_year": 1995,
            "developer": "F. Gary Gray",
            "publisher": "New Line Cinema",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1990s G-Funk & West Coast Rap",
            "summary": "Dr. Dre's 'Keep Their Heads Ringin'', Ice Cube, Cypress Hill, and Rick James soundtrack Craig and Smokey's porch."
        },
        "station": {
            "slug": "1995-south-central-porch-fm",
            "title": "1995 South Central Porch FM",
            "collection_type": "ost",
            "frequency_mhz": "KPWR 105.9",
            "genre_tags": ["G-Funk", "West Coast Hip-Hop", "70s Funk"],
            "in_universe_location": "Craig's Front Porch, Los Angeles",
            "lore_description": "G-Funk lowrider subwoofers rolling past Craig and Smokey on Friday afternoon."
        },
        "dj": ("smokey-friday", "Smokey", "chris-tucker", "Chris Tucker"),
        "tracks": [
            (1, "Keep Their Heads Ringin'", "Dr. Dre", "Opening neighborhood drive and Big Worm's Impala"),
            (2, "Friday", "Ice Cube", "Closing credits after Craig knocks Deebo out"),
            (3, "Mary Jane", "Rick James", "Smokey explains the effects of weed on the porch"),
            (4, "Roll It Up, Light It Up, Smoke It Up", "Cypress Hill", "Smokey's backyard session"),
            (5, "Take a Hit", "Mack 10", "Cruising down the block in Smokey's Hyundai"),
            (6, "Hood Took Me Under", "Compton's Most Wanted", "Deebo rides up on his beach cruiser"),
            (7, "I Heard It Through the Grapevine", "Roger Troutman", "Ezal sneaks across the yard"),
            (8, "Let's Get High", "Tha Dogg Pound", "Afternoon porch hangout"),
            (9, "Low Rider", "War", "Hydraulics bouncing down the street"),
            (10, "Hoochie Coochie", "2 Live Crew", "Rita's car arrival"),
            (11, "You Got Me Wide Open", "Bootsy Collins", "Mrs. Parker waters her lawn"),
            (12, "Tryin' to See Another Day", "Isley Brothers", "Quiet evening wind-down after the fight"),
        ]
    },
    {
        "franchise": ("90s-hip-hop-cinema", "1990s Hip-Hop & Urban Cinema"),
        "game": {
            "slug": "juice-1992",
            "title": "Juice",
            "release_year": 1992,
            "developer": "Ernest R. Dickerson",
            "publisher": "Paramount Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Golden Age East Coast Rap",
            "summary": "Eric B. & Rakim's 'Know the Ledge', Naughty by Nature, and Big Daddy Kane score Q's Harlem DJ battle."
        },
        "station": {
            "slug": "1992-harlem-dj-battle-wbls",
            "title": "1992 Harlem DJ Battle WBLS",
            "collection_type": "ost",
            "frequency_mhz": "WBLS 107.5",
            "genre_tags": ["Golden Age Hip-Hop", "East Coast Rap", "Boom Bap"],
            "in_universe_location": "Harlem / Club DJ Battle",
            "lore_description": "Technics SL-1200 scratch routines and Harlem rooftop chases."
        },
        "dj": ("quincy-q-powell", "Quincy 'Q' Powell", "omar-epps", "Omar Epps"),
        "tracks": [
            (1, "Juice (Know the Ledge)", "Eric B. & Rakim", "Bishop confronts Q in the school hallway and closing credits"),
            (2, "Uptown Anthem", "Naughty by Nature", "Truancy sprint across Harlem rooftops and subway tracks"),
            (3, "Nuff' Respect", "Big Daddy Kane", "Q practices his turntable scratch routine in his bedroom"),
            (4, "Don't Be Afraid", "Aaron Hall", "Q and Yolanda's romance"),
            (5, "He's Gamin' on Ya'", "Salt-N-Pepa", "House party dance floor"),
            (6, "Shoot 'Em Up", "Cypress Hill", "Corner bodega robbery"),
            (7, "So You Want to Be a Gangster", "Too $hort", "Bishop watches Scarface on TV"),
            (8, "It's Going Down", "EPMD", "DJ battle semifinal round"),
            (9, "People Get Ready", "Brand New Heavies & N'Dea Davenport", "Morning walk through Harlem"),
            (10, "Sex, Money & Murder", "MC Pooh", "Alleyway confrontation with Radames"),
            (11, "Flipside", "Juvenile Committee", "Record store crate digging"),
            (12, "How I Could Just Kill a Man", "Cypress Hill", "Final rooftop ledge standoff"),
        ]
    },
    {
        "franchise": ("90s-hip-hop-cinema", "1990s Hip-Hop & Urban Cinema"),
        "game": {
            "slug": "8-mile",
            "title": "8 Mile",
            "release_year": 2002,
            "developer": "Curtis Hanson",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2000s Detroit Hip-Hop",
            "summary": "Eminem's 'Lose Yourself', Mobb Deep's 'Shook Ones Pt. II', and Nas power The Shelter rap battles in Detroit."
        },
        "station": {
            "slug": "2002-the-shelter-detroit-fm",
            "title": "2002 The Shelter Detroit FM",
            "collection_type": "ost",
            "frequency_mhz": "WJLB 97.9",
            "genre_tags": ["Midwest Hip-Hop", "East Coast Rap", "Battle Rap"],
            "in_universe_location": "The Shelter / 8 Mile Road, Detroit",
            "lore_description": "Saint Andrew's Hall basement battle beats and bus-ride notebook rhymes."
        },
        "dj": ("future-8-mile", "Future", "mekhi-phifer", "Mekhi Phifer"),
        "tracks": [
            (1, "Lose Yourself", "Eminem", "B-Rabbit writes lyrics on the Detroit city bus and closing credits"),
            (2, "Shook Ones (Part II)", "Mobb Deep", "Final Shelter championship battle beat against Papa Doc"),
            (3, "8 Mile", "Eminem", "Late-night shift at the stamping press"),
            (4, "Rabbit Run", "Eminem", "Walking alone along 8 Mile Road"),
            (5, "Wanksta", "50 Cent", "Cruising Detroit in the beat-up Oldsmobile"),
            (6, "Rap Game", "D12", "Lunch-truck cypher outside the stamping plant"),
            (7, "Love Me", "Eminem, Obie Trice & 50 Cent", "Late-night studio recording session"),
            (8, "Places to Go", "50 Cent", "Driving past burned-out houses on 8 Mile"),
            (9, "U Wanna Be Me", "Nas", "Pre-battle warmup in The Shelter"),
            (10, "Time of My Life", "Macy Gray", "Alex and Jimmy at the abandoned factory"),
            (11, "Onyx - Last Dayz", "Onyx", "Free World gang brawl"),
            (12, "Junior M.A.F.I.A. - Player's Anthem", "Junior M.A.F.I.A.", "House party freestyle"),
        ]
    },
    {
        "franchise": ("90s-hip-hop-cinema", "1990s Hip-Hop & Urban Cinema"),
        "game": {
            "slug": "purple-hearts-soul-men",
            "title": "Super Fly",
            "release_year": 1972,
            "developer": "Gordon Parks Jr.",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1970s Harlem Funk & Soul",
            "summary": "Curtis Mayfield's landmark wah-wah guitar and falsetto score outgrossed the film itself in 1972 Harlem."
        },
        "station": {
            "slug": "1972-harlem-eldorado-fm",
            "title": "1972 Harlem Eldorado FM",
            "collection_type": "ost",
            "frequency_mhz": "WWRL 1600",
            "genre_tags": ["70s Funk", "Chicago Soul", "Blaxploitation"],
            "in_universe_location": "Harlem, New York City",
            "lore_description": "Curtis Mayfield's congas, wah-wah rhythm, and custom Cadillac cruise."
        },
        "dj": ("youngblood-priest", "Youngblood Priest", "ron-oneal", "Ron O'Neal"),
        "tracks": [
            (1, "Superfly", "Curtis Mayfield", "Closing credits as Priest walks away free"),
            (2, "Pusherman", "Curtis Mayfield", "Club performance montage and Harlem street hustle"),
            (3, "Freddie's Dead", "Curtis Mayfield", "Police chase ending in Freddie's tragic crash"),
            (4, "Little Child Runnin' Wild", "Curtis Mayfield", "Opening Harlem alleyway mugging chase"),
            (5, "Give Me Your Love (Love Song)", "Curtis Mayfield", "Priest and Georgia's romantic bathtub scene"),
            (6, "Eddie You Should Know Better", "Curtis Mayfield", "Priest warns his partner Eddie to get out of the game"),
            (7, "No Thing on Me (Cocaine Song)", "Curtis Mayfield", "Counting the $1 million stash"),
            (8, "Junkie Chase", "Curtis Mayfield", "Foot chase through Harlem tenements"),
            (9, "Think (Instrumental)", "Curtis Mayfield", "Custom Cadillac Eldorado cruise down 125th Street"),
            (10, "So in Love", "Curtis Mayfield", "Late-night penthouse reflection"),
            (11, "Billy Jack", "Curtis Mayfield", "Negotiating the final kilo deal"),
            (12, "Right On for the Darkness", "Curtis Mayfield", "Morning sunrise over the Hudson"),
        ]
    },
    {
        "franchise": ("90s-hip-hop-cinema", "1990s Hip-Hop & Urban Cinema"),
        "game": {
            "slug": "shaft-1971",
            "title": "Shaft",
            "release_year": 1971,
            "developer": "Gordon Parks",
            "publisher": "Metro-Goldwyn-Mayer",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1970s Soul & Orchestral Funk",
            "summary": "Isaac Hayes's Oscar-winning hi-hat and wah-wah theme accompanies John Shaft from Times Square to Harlem."
        },
        "station": {
            "slug": "1971-times-square-detective-fm",
            "title": "1971 Times Square Detective FM",
            "collection_type": "ost",
            "frequency_mhz": "WLIB 1190",
            "genre_tags": ["70s Soul", "Orchestral Funk", "Blaxploitation"],
            "in_universe_location": "Times Square / Harlem",
            "lore_description": "Isaac Hayes's Stax Records brass and sixteenth-note hi-hat strut."
        },
        "dj": ("john-shaft", "John Shaft", "richard-roundtree", "Richard Roundtree"),
        "tracks": [
            (1, "Theme from Shaft", "Isaac Hayes", "Opening emergence from the Times Square subway and strut across 42nd Street"),
            (2, "Soulsville", "Isaac Hayes", "Walking through Harlem past storefront windows"),
            (3, "Cafe Regio's", "Isaac Hayes", "Greenwich Village coffeehouse stakeout"),
            (4, "Walk from Regio's", "Isaac Hayes", "Evening stroll down MacDougal Street"),
            (5, "Ellie's Love Theme", "Isaac Hayes", "Quiet apartment evening"),
            (6, "Bumpy's Lament", "Isaac Hayes", "Meeting crime boss Bumpy Jonas"),
            (7, "Bumpy's Blues", "Isaac Hayes", "Negotiating Marcy's ransom"),
            (8, "Shaft Strikes Again", "Isaac Hayes", "Hotel window rope-swing rescue raid"),
            (9, "No Name Bar", "Isaac Hayes", "Harlem barroom shootout"),
            (10, "Early Sunday Morning", "Isaac Hayes", "Dawn surveillance outside the hotel"),
            (11, "Be Yourself", "Isaac Hayes", "Interrogating informants"),
            (12, "The End Theme", "Isaac Hayes", "Closing phone call to Lt. Androzzi"),
        ]
    },
    {
        "franchise": ("club-rave-cinema", "Club, Rave & Electronic Cinema"),
        "game": {
            "slug": "human-traffic-1999",
            "title": "Human Traffic",
            "release_year": 1999,
            "developer": "Justin Kerrigan",
            "publisher": "Irish Screen / Fruit Salad",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1990s UK Club & Drum and Bass",
            "summary": "Carl Cox, Underworld, Fatboy Slim, and Orbital capture 48 hours of Cardiff weekend rave culture."
        },
        "station": {
            "slug": "1999-cardiff-asylum-club-fm",
            "title": "1999 Cardiff Asylum Club FM",
            "collection_type": "ost",
            "frequency_mhz": "Radio 1 Essential",
            "genre_tags": ["UK House", "Drum and Bass", "Big Beat"],
            "in_universe_location": "Asylum Club, Cardiff",
            "lore_description": "Friday night pre-club warmups, record shop vinyl drops, and Sunday comedown."
        },
        "dj": ("pablo-hassan", "Pablo Hassan", "carl-cox", "Carl Cox"),
        "tracks": [
            (1, "Itchy + Scratchy", "Carl Cox", "Asylum nightclub peak-hour DJ set"),
            (2, "King of Snake", "Underworld", "Late-night club strobe dance floor"),
            (3, "Belfast", "Orbital", "Sunday morning comedown on the sofa"),
            (4, "Build It Up - Tear It Down", "Fatboy Slim", "Friday 5 PM clock-out celebration"),
            (5, "Stalker", "Aphrodite", "Jip's infamous record-store 'Jungle is massive' vinyl test"),
            (6, "The Stalker", "Human Traffic Cast", "Koop and Nina's pre-club warmup"),
            (7, "Flowerz", "Armand Van Helden", "Getting dressed for Friday night"),
            (8, "Café del Mar", "Energy 52", "After-party sunrise chillout"),
            (9, "Scarface", "Dillinja", "Drum and bass basement room"),
            (10, "Out of the Blue", "System F", "Euphoric hands-in-the-air anthem"),
            (11, "Watermelon Man", "Herbie Hancock", "Monday morning return to reality"),
            (12, "Come Together", "Primal Scream", "Closing credits"),
        ]
    },
    {
        "franchise": ("club-rave-cinema", "Club, Rave & Electronic Cinema"),
        "game": {
            "slug": "go-1999",
            "title": "Go",
            "release_year": 1999,
            "developer": "Doug Liman",
            "publisher": "Columbia Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1990s LA Rave & Big Beat",
            "summary": "Fatboy Slim, Massive Attack, No Doubt, and Len connect three intersecting Christmas Eve rave stories in LA."
        },
        "station": {
            "slug": "1999-la-warehouse-rave-fm",
            "title": "1999 LA Warehouse Rave FM",
            "collection_type": "ost",
            "frequency_mhz": "Groove Radio 103.1",
            "genre_tags": ["Big Beat", "Trip-Hop", "90s Alt-Pop"],
            "in_universe_location": "LA Warehouse / Las Vegas Strip",
            "lore_description": "Christmas Eve underground warehouse rave and stolen Miata Vegas run."
        },
        "dj": ("ronna-martin", "Ronna Martin", "sarah-polley", "Sarah Polley"),
        "tracks": [
            (1, "Magic Carpet Ride", "Fatboy Slim", "Opening supermarket shift and warehouse rave lights"),
            (2, "Steal My Sunshine", "Len", "Christmas morning aftermath and closing credits"),
            (3, "New", "No Doubt", "Ronna arrives at the downtown LA warehouse rave"),
            (4, "Gangster Trippin", "Fatboy Slim", "Simon and Marcus race down I-15 to Las Vegas"),
            (5, "Teardrop", "Massive Attack", "Ronna wakes up in the ditch after the hit-and-run"),
            (6, "Song for Lindy", "Fatboy Slim", "Vegas strip club VIP room"),
            (7, "Believer", "BT", "Neon glowstick warehouse dance floor"),
            (8, "Cha Cha Cha", "Jimmy Luxury", "Burke's weird pyramid-scheme Christmas dinner"),
            (9, "Troubled by the Way We Came Together", "Natalie Imbruglia", "Morning drive back from Vegas"),
            (10, "Talisman", "Air", "Late-night supermarket aisle conversation"),
            (11, "Shooting Star", "Esthero", "Claire waits outside Todd Gaines's apartment"),
            (12, "To Get Down", "Timo Maas", "High-speed Vegas parking garage escape"),
        ]
    },
    {
        "franchise": ("club-rave-cinema", "Club, Rave & Electronic Cinema"),
        "game": {
            "slug": "run-lola-run",
            "title": "Run Lola Run",
            "release_year": 1998,
            "developer": "Tom Tykwer",
            "publisher": "Sony Pictures Classics",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Berlin Techno",
            "summary": "Tom Tykwer, Johnny Klimek & Reinhold Heil's 140 BPM Berlin trance-techno propels Lola's 20-minute sprint."
        },
        "station": {
            "slug": "1998-berlin-oberbaum-140bpm",
            "title": "1998 Berlin Oberbaum 140 BPM",
            "collection_type": "ost",
            "frequency_mhz": "Fritz 102.6",
            "genre_tags": ["Berlin Techno", "Trance", "Electronic"],
            "in_universe_location": "Oberbaum Bridge, Berlin",
            "lore_description": "Relentless 140 BPM kick drums ticking down 20 minutes to save Manni."
        },
        "dj": ("lola-berlin", "Lola", "franka-potente", "Franka Potente"),
        "tracks": [
            (1, "Running One", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "First 20-minute sprint across Berlin"),
            (2, "Running Two", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Second timeline sprint after Manni is hit by the ambulance"),
            (3, "Running Three", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Third timeline sprint ending at the casino roulette table"),
            (4, "Believe", "Franka Potente & Thomas D", "End credits vocal techno anthem"),
            (5, "Introduction", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Opening pendulum clock and stadium crowd chant"),
            (6, "Casino", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Lola's glass-shattering scream on number 20 black"),
            (7, "Supermarket", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Armed grocery store holdup"),
            (8, "Wish (Komm zu mir)", "Franka Potente & Thomas D", "Red-lit pillow talk flashback"),
            (9, "Rock Me", "Pillbox", "Bump with the bicycle thief"),
            (10, "Running One (Blind)", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Passing the blind woman at the phone booth"),
            (11, "Bank", "Tom Tykwer, Johnny Klimek & Reinhold Heil", "Confronting Lola's father at the Deutsche Transfer Bank"),
            (12, "What a Diff'rence a Day Makes", "Dinah Washington", "Slow-motion bullet impact"),
        ]
    },
    {
        "franchise": ("club-rave-cinema", "Club, Rave & Electronic Cinema"),
        "game": {
            "slug": "blade-1998",
            "title": "Blade",
            "release_year": 1998,
            "developer": "Stephen Norrington",
            "publisher": "New Line Cinema",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Vampire Rave Techno",
            "summary": "New Order's 'Confusion (Pump Panel Reconstruction)' powers the iconic vampire blood-bath rave."
        },
        "station": {
            "slug": "1998-vampire-blood-rave-fm",
            "title": "1998 Vampire Blood Rave FM",
            "collection_type": "ost",
            "frequency_mhz": "House of Erebus",
            "genre_tags": ["Acid Techno", "Industrial", "90s Hip-Hop"],
            "in_universe_location": "Meatpacking Blood Club",
            "lore_description": "Acid-techno strobe beats under crimson fire sprinklers."
        },
        "dj": ("blade-daywalker", "Blade", "wesley-snipes", "Wesley Snipes"),
        "tracks": [
            (1, "Confusion (Pump Panel Reconstruction Mix)", "New Order", "Opening meatpacking vampire blood-bath rave slaughter"),
            (2, "Badman", "Junkie XL", "Blade storms Deacon Frost's penthouse club"),
            (3, "Dealing with the Roster", "Junkie XL", "High-speed Charger pursuit through downtown"),
            (4, "1/2 & 1/2", "Gang Starr & M.O.P.", "Whistler's warehouse weapons forge"),
            (5, "Blade 4 Glory", "Majesty & Bizzy Bone", "End credits"),
            (6, "Dig This Vibe", "DJ Krush", "Pearl the obese vampire archive interrogation"),
            (7, "Wrek Tha Discotek", "Roger Sanchez & Soulson", "Club strobes before the sprinklers turn red"),
            (8, "Strictly Business", "Mantronik vs. EPMD", "Subway platform katana duel"),
            (9, "Reservations", "Mark Isham", "Temple of Eternal Night blood-god ritual"),
            (10, "The Edge of the Blade", "Mystikal", "Rooftop daylight UV-bomb ambush"),
            (11, "Fightin' a War", "Down 2 Earth & Rome", "Training montage"),
            (12, "Daywalker", "Mark Isham", "Closing Moscow street sword draw"),
        ]
    },

    # --- WAVE 11: Iconic Westerns, Action, Biopics & Modern Favorites ---
    {
        "franchise": ("ennio-morricone-westerns", "Ennio Morricone Westerns"),
        "game": {
            "slug": "the-good-the-bad-and-the-ugly",
            "title": "The Good, the Bad and the Ugly",
            "release_year": 1966,
            "developer": "Sergio Leone",
            "publisher": "United Artists",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1960s Spaghetti Western",
            "summary": "Ennio Morricone's coyote-howl main theme and 'The Ecstasy of Gold' define Sad Hill Cemetery."
        },
        "station": {
            "slug": "1862-sad-hill-frontier-telegraph",
            "title": "1862 Sad Hill Frontier Telegraph",
            "collection_type": "ost",
            "frequency_mhz": "Sad Hill Arch",
            "genre_tags": ["Spaghetti Western", "Orchestral", "Film Score"],
            "in_universe_location": "Sad Hill Cemetery / Langstone Bridge",
            "lore_description": "Ocarina, electric guitar, and Edda Dell'Orso's soaring soprano across the Civil War frontier."
        },
        "dj": ("tuco-ramirez", "Tuco Ramirez", "eli-wallach", "Eli Wallach"),
        "tracks": [
            (1, "The Ecstasy of Gold", "Ennio Morricone", "Tuco sprints frantically among the circular graves of Sad Hill"),
            (2, "The Good, the Bad and the Ugly (Main Title)", "Ennio Morricone", "Opening freeze-frame portraits of Blondie, Angel Eyes, and Tuco"),
            (3, "The Trio", "Ennio Morricone", "Three-way Mexican standoff in the center of Sad Hill Cemetery"),
            (4, "The Sundown", "Ennio Morricone", "Blondie and Tuco ride across the New Mexico desert"),
            (5, "The Strong", "Ennio Morricone", "Union and Confederate armies battle over Langstone Bridge"),
            (6, "The Desert", "Ennio Morricone", "Tuco marches Blondie through the scorching wasteland without water"),
            (7, "The Carriage of the Spirits", "Ennio Morricone", "Discovering the dying Confederate soldier Bill Carson"),
            (8, "Marcia", "Ennio Morricone", "Prisoner-of-war camp band playing to mask Tuco's torture"),
            (9, "The Story of a Soldier", "Ennio Morricone", "Choral lament inside Betterville POW camp"),
            (10, "Padre Ramirez", "Ennio Morricone", "Tuco visits his brother at San Antonio Mission"),
            (11, "Death of a Soldier", "Ennio Morricone", "Blondie gives his cigar to the dying young soldier"),
            (12, "Finale (Sad Hill)", "Ennio Morricone", "Blondie shoots the hangman's rope from a mile away"),
        ]
    },
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Soundtracks"),
        "game": {
            "slug": "django-unchained",
            "title": "Django Unchained",
            "release_year": 2012,
            "developer": "Quentin Tarantino",
            "publisher": "The Weinstein Company",
            "platforms": ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"],
            "era": "1858 Western & Hip-Hop Mashup",
            "summary": "Luis Bacalov, Ennio Morricone, Jim Croce, and Rick Ross collide on the road to Candyland."
        },
        "station": {
            "slug": "1858-candyland-frontier-radio",
            "title": "1858 Candyland Frontier Radio",
            "collection_type": "ost",
            "frequency_mhz": "Greenville 1858",
            "genre_tags": ["Spaghetti Western", "Southern Hip-Hop", "Folk"],
            "in_universe_location": "Daughtrey, Texas / Candyland",
            "lore_description": "Anachronistic Rick Ross trap beats and classic Italian western themes."
        },
        "dj": ("dr-king-schultz", "Dr. King Schultz", "christoph-waltz", "Christoph Waltz"),
        "tracks": [
            (1, "Django", "Luis Bacalov & Rocky Roberts", "Opening chain-gang march and title sequence"),
            (2, "100 Black Coffins", "Rick Ross", "Riding alongside Calvin Candie's posse toward Candyland"),
            (3, "Freedom", "Anthony Hamilton & Elayna Boynton", "Django rescues Broomhilda and rides through winter snow"),
            (4, "I Got a Name", "Jim Croce", "Winter bounty-hunting montage across the snowy mountains"),
            (5, "Ancora Qui", "Ennio Morricone & Elisa", "Candlelit dinner table tension at Candyland"),
            (6, "Unchained (The Payback / Untouchable)", "James Brown & 2Pac", "Candyland mansion hallway shootout"),
            (7, "Trinity (Titoli)", "Annibale E I Cantori Moderni", "Closing horse dance as Candyland explodes"),
            (8, "His Name Was King", "Luis Bacalov", "Django chooses his blue velvet valet outfit"),
            (9, "Sister Sara's Theme", "Ennio Morricone", "Arriving in Greenville"),
            (10, "La Corsa (2nd Version)", "Luis Bacalov", "Brittle brothers plantation raid"),
            (11, "Ode to Django (The D Is Silent)", "RZA", "Dynamite ambush on the LeQuint Dickey Mining crew"),
            (12, "Nicaragua", "Jerry Goldsmith & Pat Metheny", "Stephen uncovers Django and Broomhilda's connection"),
        ]
    },
    {
        "franchise": ("tarantino-universe", "Quentin Tarantino Soundtracks"),
        "game": {
            "slug": "inglourious-basterds",
            "title": "Inglourious Basterds",
            "release_year": 2009,
            "developer": "Quentin Tarantino",
            "publisher": "The Weinstein Company",
            "platforms": ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"],
            "era": "1944 Occupied Paris & Western",
            "summary": "David Bowie's 'Cat People', Ennio Morricone, and Lilian Harvey score Shosanna's cinema inferno."
        },
        "station": {
            "slug": "1944-le-gamaar-cinema-booth",
            "title": "1944 Le Gamaar Cinema Booth",
            "collection_type": "ost",
            "frequency_mhz": "Paris Free Radio",
            "genre_tags": ["Spaghetti Western", "80s Rock", "1940s Chanson"],
            "in_universe_location": "Le Gamaar Cinema, Paris",
            "lore_description": "Nitrate-film projection booth cues and Morricone revenge suites."
        },
        "dj": ("lt-aldo-raine", "Lt. Aldo Raine", "brad-pitt", "Brad Pitt"),
        "tracks": [
            (1, "Cat People (Putting Out Fire)", "David Bowie", "Shosanna applies red warpaint before the premiere"),
            (2, "The Green Leaves of Summer", "Nick Perito", "Opening 1941 French dairy farm prologue"),
            (3, "Rabbia e Tarantella", "Ennio Morricone", "Closing credits after Aldo carves Landa's forehead"),
            (4, "Un Amico", "Ennio Morricone", "Shosanna splices her revenge message into the film reel"),
            (5, "The Verdict (Dopo la Condanna)", "Ennio Morricone", "Bear Jew emerges from the tunnel with his baseball bat"),
            (6, "Slaughter", "Billy Preston", "Hugo Stiglitz flashback montage"),
            (7, "Davon geht die Welt nicht unter", "Zarah Leander", "La Louisiane basement tavern card game"),
            (8, "L'Incontro con la Figlia", "Ennio Morricone", "Hans Landa orders strudel with cream across from Shosanna"),
            (9, "White Lightning", "Charles Bernstein", "Basterds ambush the German patrol in the woods"),
            (10, "Ich wollt' ich wär ein Huhn", "Lilian Harvey & Willy Fritsch", "Tavern guessing-game tension"),
            (11, "Algiers November 1, 1954", "Ennio Morricone", "Theater doors barred as nitrate film ignites"),
            (12, "Mystic and Severe", "Ennio Morricone", "Aldo and Utivich surrender in the forest"),
        ]
    },
    {
        "franchise": ("90s-action-blockbusters", "1990s Action & Sci-Fi Blockbusters"),
        "game": {
            "slug": "jurassic-park-1993",
            "title": "Jurassic Park",
            "release_year": 1993,
            "developer": "Steven Spielberg",
            "publisher": "Universal Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Symphonic Adventure",
            "summary": "John Williams's soaring French-horn fanfare introduces Isla Nublar's Brachiosaurus valley."
        },
        "station": {
            "slug": "1993-isla-nublar-tour-explorer",
            "title": "1993 Isla Nublar Tour Explorer",
            "collection_type": "ost",
            "frequency_mhz": "InGen Tour CD",
            "genre_tags": ["Symphonic", "Adventure Score", "Film Score"],
            "in_universe_location": "Isla Nublar Visitor Center",
            "lore_description": "Automated Ford Explorer CD-ROM tour narration and John Williams's Isla Nublar fanfare."
        },
        "dj": ("dr-ian-malcolm", "Dr. Ian Malcolm", "jeff-goldblum", "Jeff Goldblum"),
        "tracks": [
            (1, "Theme from Jurassic Park", "John Williams", "First sighting of the Brachiosaurus herd on Isla Nublar"),
            (2, "Journey to the Island", "John Williams", "Helicopter descent past the Isla Nublar waterfall"),
            (3, "Welcome to Jurassic Park", "John Williams", "Closing helicopter flight alongside pelicans over the ocean"),
            (4, "Incident at Isla Nublar", "John Williams", "Opening Velociraptor crate transfer ambush"),
            (5, "The Raptor Attack", "John Williams", "Muldoon's 'Clever girl' jungle ambush"),
            (6, "T-Rex Rescue & Finale", "John Williams", "T-Rex crashes through the Visitor Center banner"),
            (7, "Eye to Eye", "John Williams", "Main Road T-Rex breakout in the pouring rain"),
            (8, "Dennis Steals the Embryo", "John Williams", "Nedry shuts down the park security grid"),
            (9, "High-Wire Stunts", "John Williams", "Climbing the 10,000-volt perimeter fence"),
            (10, "Hungry Raptor", "John Williams", "Kitchen stainless-steel hide-and-seek"),
            (11, "Hatching Baby Raptor", "John Williams", "Visitor Center genetics lab discovery"),
            (12, "End Credits (Jurassic Park)", "John Williams", "Full orchestral reprise"),
        ]
    },
    {
        "franchise": ("90s-action-blockbusters", "1990s Action & Sci-Fi Blockbusters"),
        "game": {
            "slug": "terminator-2-judgment-day",
            "title": "Terminator 2: Judgment Day",
            "release_year": 1991,
            "developer": "James Cameron",
            "publisher": "TriStar Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Action Rock & Synth",
            "summary": "Guns N' Roses' 'You Could Be Mine', George Thorogood's 'Bad to the Bone', and Brad Fiedel's steel-mill score."
        },
        "station": {
            "slug": "1995-la-flood-control-canal-fm",
            "title": "1995 LA Flood Control Canal FM",
            "collection_type": "ost",
            "frequency_mhz": "KROQ 106.7",
            "genre_tags": ["Hard Rock", "Blues Rock", "Industrial Synth"],
            "in_universe_location": "Corral Bar / Cyberdyne Systems",
            "lore_description": "John Connor's dirt-bike boombox and Brad Fiedel's metallic percussion."
        },
        "dj": ("john-connor-t2", "John Connor", "edward-furlong", "Edward Furlong"),
        "tracks": [
            (1, "You Could Be Mine", "Guns N' Roses", "John Connor rides his dirt bike through LA listening to his boombox"),
            (2, "Bad to the Bone", "George Thorogood & The Destroyers", "T-800 steps out of the Corral biker bar in sunglasses"),
            (3, "Main Title (Terminator 2 Theme)", "Brad Fiedel", "Opening playground fire-storm dream and credits"),
            (4, "Desert Suite", "Brad Fiedel", "Driving to Enrique's desert weapons cache"),
            (5, "Trust Me", "Brad Fiedel", "Pescadero State Hospital elevator rescue"),
            (6, "Escape from the Hospital (And T-1000)", "Brad Fiedel", "T-1000 liquid metal reform after the shotgun blast"),
            (7, "Helicopter Chase", "Brad Fiedel", "T-1000 flies a helicopter under the freeway overpass"),
            (8, "Tanker Chase", "Brad Fiedel", "Liquid nitrogen semi-truck crash at the steel mill"),
            (9, "Hasta La Vista, Baby", "Brad Fiedel", "Shattering the frozen T-1000"),
            (10, "It's Over (Good-bye)", "Brad Fiedel", "T-800 thumbs-up descent into the molten steel"),
            (11, "Guitars, Cadillacs", "Dwight Yoakam", "Inside the Corral biker bar"),
            (12, "SWAT Team Attack", "Brad Fiedel", "Cyberdyne Systems laboratory siege"),
        ]
    },
    {
        "franchise": ("90s-action-blockbusters", "1990s Action & Sci-Fi Blockbusters"),
        "game": {
            "slug": "the-fifth-element",
            "title": "The Fifth Element",
            "release_year": 1997,
            "developer": "Luc Besson",
            "publisher": "Columbia Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "2263 Sci-Fi Opera & Electronic",
            "summary": "Éric Serra's futuristic electronic score and Diva Plavalaguna's 'Il dolce suono' aboard Fhloston Paradise."
        },
        "station": {
            "slug": "2263-fhloston-paradise-cruise-fm",
            "title": "2263 Fhloston Paradise Cruise FM",
            "collection_type": "ost",
            "frequency_mhz": "Ruby Rhod Live",
            "genre_tags": ["Sci-Fi Opera", "Electronic", "World Fusion"],
            "in_universe_location": "Fhloston Paradise / Korben's Cab",
            "lore_description": "Ruby Rhod's super-green broadcast and Diva Plavalaguna's coloratura aria."
        },
        "dj": ("ruby-rhod", "Ruby Rhod", "chris-tucker", "Chris Tucker"),
        "tracks": [
            (1, "Il dolce suono / The Diva Dance", "Inva Mula & Éric Serra", "Diva Plavalaguna's operatic aria intercut with Leeloo's corridor fight"),
            (2, "Little Light of Love", "Éric Serra", "End credits ballad"),
            (3, "Alech Taadi", "Khaled", "High-speed flying taxi chase through vertical New York"),
            (4, "Mondoshawan", "Éric Serra", "Opening 1914 Egyptian temple arrival"),
            (5, "Timecrash", "Éric Serra", "Leeloo leaps off the skyscraper ledge into Korben's cab"),
            (6, "Korben Dallas", "Éric Serra", "Morning apartment routine in 2263 Brooklyn"),
            (7, "A Bomb in the Hotel", "Éric Serra", "Mangalore shootout inside the Fhloston concert hall"),
            (8, "mina Hinoo", "Éric Serra", "Hyperspace jump to Fhloston Paradise"),
            (9, "Protect Life", "Éric Serra", "Reconstructing Leeloo in the molecular chamber"),
            (10, "Aknot! Wot?", "Éric Serra", "Zorg's ZF-1 multi-weapon demonstration"),
            (11, "Badaboom", "Éric Serra", "Police blockade evasion"),
            (12, "The Fifth Element", "Éric Serra", "Activating the four elemental stones in Egypt"),
        ]
    },
    {
        "franchise": ("90s-action-blockbusters", "1990s Action & Sci-Fi Blockbusters"),
        "game": {
            "slug": "heat-1995",
            "title": "Heat",
            "release_year": 1995,
            "developer": "Michael Mann",
            "publisher": "Warner Bros.",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "1990s Ambient Crime Noir",
            "summary": "Moby's 'New Dawn Fades' and 'God Moving Over the Face of the Waters' score Neil McCauley and Vincent Hanna."
        },
        "station": {
            "slug": "1995-lax-runway-ambient-fm",
            "title": "1995 LAX Runway Ambient FM",
            "collection_type": "ost",
            "frequency_mhz": "KCRW 89.9",
            "genre_tags": ["Ambient Electronic", "Post-Rock", "Film Score"],
            "in_universe_location": "Downtown LA / LAX Runway",
            "lore_description": "Michael Mann's nocturnal Los Angeles freeways and Moby's cathedral synth."
        },
        "dj": ("neil-mccauley", "Neil McCauley", "robert-de-niro", "Robert De Niro"),
        "tracks": [
            (1, "God Moving Over the Face of the Waters", "Moby", "Final LAX runway chase and handshake under landing lights"),
            (2, "New Dawn Fades", "Moby", "Neil abandons Eady and heads back for Waingro at the airport hotel"),
            (3, "Force Marker", "Brian Eno", "Opening armored car heist under the I-10 overpass"),
            (4, "Late", "Brian Eno", "Neil looks out at the blue Pacific waves from his empty beach house"),
            (5, "Ultramarine", "Michael Brook", "Hanna tracks Neil down the 105 Freeway to Kate's diner"),
            (6, "Armenia", "Einstürzende Neubauten", "Chris and Charlene's balcony goodbye"),
            (7, "La Bas", "Lisa Gerrard", "Drive-in surveillance ambush"),
            (8, "Heat", "Elliot Goldenthal", "Main title train arrival"),
            (9, "Of Heliotrope", "Elliot Goldenthal", "Nighttime LA freeway reconnaissance"),
            (10, "Steel Cello Lament", "Elliot Goldenthal", "Aftermath of the downtown bank shootout"),
            (11, "Gloradin", "Lisa Gerrard", "Hanna finds Lauren in the hotel bathtub"),
            (12, "Always Forever Now", "Passengers (Brian Eno & U2)", "Nocturnal city surveillance"),
        ]
    },
    {
        "franchise": ("music-biopics-dramas", "Music Biopics & Band Dramas"),
        "game": {
            "slug": "amadeus-1984",
            "title": "Amadeus",
            "release_year": 1984,
            "developer": "Miloš Forman",
            "publisher": "Orion Pictures",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray", "4K UHD"],
            "era": "18th Century Vienna Classical",
            "summary": "Sir Neville Marriner conducts Mozart's Requiem, Don Giovanni, and Symphony No. 25 across 1780s Vienna."
        },
        "station": {
            "slug": "1784-vienna-imperial-opera-fm",
            "title": "1784 Vienna Imperial Opera FM",
            "collection_type": "ost",
            "frequency_mhz": "Wien 1784",
            "genre_tags": ["Classical", "Opera", "Symphonic"],
            "in_universe_location": "Burgtheater, Vienna",
            "lore_description": "Salieri's midnight Requiem dictation and Mozart's Vienna opera premieres."
        },
        "dj": ("antonio-salieri", "Antonio Salieri", "f-murray-abraham", "F. Murray Abraham"),
        "tracks": [
            (1, "Symphony No. 25 in G Minor, K. 183: I. Allegro con brio", "Wolfgang Amadeus Mozart", "Opening snow-swept Vienna streets as Salieri slits his throat"),
            (2, "Requiem in D Minor, K. 626: Confutatis", "Wolfgang Amadeus Mozart", "Dying Mozart dictates the Requiem to Salieri at his bedside"),
            (3, "Requiem in D Minor, K. 626: Lacrimosa", "Wolfgang Amadeus Mozart", "Mozart's pauper's burial in the pouring rain"),
            (4, "The Magic Flute, K. 620: Der Hölle Rache (Queen of the Night)", "Wolfgang Amadeus Mozart", "Frau Weber's tirade inspires the Queen of the Night aria"),
            (5, "Don Giovanni, K. 527: Commendatore Scene", "Wolfgang Amadeus Mozart", "The stone statue summons Don Giovanni to hell"),
            (6, "Serenade No. 10 in B-Flat Major, K. 361 'Gran Partita': III. Adagio", "Wolfgang Amadeus Mozart", "Salieri reads Mozart's original spotless manuscripts"),
            (7, "Piano Concerto No. 20 in D Minor, K. 466: II. Romanze", "Wolfgang Amadeus Mozart", "End credits"),
            (8, "The Marriage of Figaro, K. 492: Act IV Finale", "Wolfgang Amadeus Mozart", "Emperor Joseph II yawns during the premiere"),
            (9, "Eine kleine Nachtmusik, K. 525: I. Allegro", "Wolfgang Amadeus Mozart", "Salieri's asylum confession"),
            (10, "Mass in C Minor, K. 427: Kyrie", "Wolfgang Amadeus Mozart", "Constanze delivers the portfolio to Salieri"),
            (11, "Piano Concerto No. 22 in E-Flat Major, K. 482: III. Allegro", "Wolfgang Amadeus Mozart", "Mozart conducts from the fortepiano"),
            (12, "Requiem in D Minor, K. 626: Rex Tremendae", "Wolfgang Amadeus Mozart", "Masked stranger commissions the Requiem"),
        ]
    },
    {
        "franchise": ("music-biopics-dramas", "Music Biopics & Band Dramas"),
        "game": {
            "slug": "whiplash-2014",
            "title": "Whiplash",
            "release_year": 2014,
            "developer": "Damien Chazelle",
            "publisher": "Sony Pictures Classics",
            "platforms": ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"],
            "era": "2010s Conservatory Big Band Jazz",
            "summary": "Justin Hurwitz & Hank Levy's 'Whiplash' and 'Caravan' drive Andrew Neiman's bloodied drum solo."
        },
        "station": {
            "slug": "2014-shaffer-conservatory-studio-b",
            "title": "2014 Shaffer Conservatory Studio B",
            "collection_type": "ost",
            "frequency_mhz": "WKCR 89.9",
            "genre_tags": ["Big Band Jazz", "Hard Bop", "Film Score"],
            "in_universe_location": "Shaffer Conservatory / Carnegie Hall",
            "lore_description": "Rushing or dragging? Studio Band rehearsals and the Carnegie Hall 'Caravan' finale."
        },
        "dj": ("terence-fletcher", "Terence Fletcher", "jk-simmons", "J.K. Simmons"),
        "tracks": [
            (1, "Caravan", "John Wasson (after Juan Tizol & Duke Ellington)", "Nine-minute Carnegie Hall finale drum solo"),
            (2, "Whiplash", "Hank Levy", "Studio Band rehearsal where Fletcher hurls a chair at Andrew"),
            (3, "Overture", "Justin Hurwitz", "Opening practice room snare roll"),
            (4, "Too Hip to Retire", "Tim Simonec", "Overbrook Jazz Competition performance"),
            (5, "Intoit", "Stan Getz", "Andrew and Nicole's pizza-parlor first date"),
            (6, "No Two Words", "Nicholas Britell & Justin Hurwitz", "Late-night icy water-bucket hand soaking"),
            (7, "Upswingin'", "Tim Simonec", "Five-hour endurance drum-off between Andrew, Connolly, and Tanner"),
            (8, "First Nassau Band Rehearsal", "Justin Hurwitz", "Fletcher recruits Andrew into Studio Band"),
            (9, "Accident", "Justin Hurwitz", "T-bone car crash on the way to the Dunellen competition"),
            (10, "Dismissed", "Justin Hurwitz", "Andrew tackles Fletcher on stage after the crash"),
            (11, "Fletcher's Song in Club", "Justin Hurwitz", "Fletcher plays piano at the Greenwich Village jazz club"),
            (12, "Good Job", "Justin Hurwitz", "Closing cymbal crash and cut to black"),
        ]
    },
    {
        "franchise": ("music-biopics-dramas", "Music Biopics & Band Dramas"),
        "game": {
            "slug": "the-commitments-1991",
            "title": "The Commitments",
            "release_year": 1991,
            "developer": "Alan Parker",
            "publisher": "20th Century Fox",
            "platforms": ["35mm Theatrical", "DVD", "Blu-ray"],
            "era": "1990s Dublin Soul",
            "summary": "Wilson Pickett, Otis Redding, and Aretha Franklin classics reborn by working-class Dubliners."
        },
        "station": {
            "slug": "1991-northside-dublin-soul-fm",
            "title": "1991 Northside Dublin Soul FM",
            "collection_type": "ost",
            "frequency_mhz": "98FM Dublin",
            "genre_tags": ["60s Soul", "R&B", "Irish Soul"],
            "in_universe_location": "Barrytown Community Centre, Dublin",
            "lore_description": "The saviors of soul rehearsing above a Dublin snooker hall."
        },
        "dj": ("jimmy-rabbitte", "Jimmy Rabbitte", "robert-arkins", "Robert Arkins"),
        "tracks": [
            (1, "Mustang Sally", "The Commitments (Andrew Strong)", "First packed gig at the Dublin community centre"),
            (2, "Try a Little Tenderness", "The Commitments (Andrew Strong)", "Final night show before the band implodes"),
            (3, "In the Midnight Hour", "The Commitments", "Rehearsals above the snooker hall"),
            (4, "Chain of Fools", "The Commitments", "Commitmentettes backup vocal showcase"),
            (5, "Take Me to the River", "The Commitments", "Church organ rehearsal session"),
            (6, "Destination Anywhere", "The Commitments", "Gallagher's pub gig"),
            (7, "I Can't Stand the Rain", "The Commitments", "Rainy Dublin street montage"),
            (8, "Dark End of the Street", "The Commitments", "Deco and Imelda's backstage tension"),
            (9, "Treat Her Right", "The Commitments", "High-energy horn section encore"),
            (10, "Mr. Pitiful", "The Commitments", "Audition montage at Jimmy's front door"),
            (11, "Show Me", "The Commitments", "Opening band warmup"),
            (12, "Land of a Thousand Dances", "The Commitments", "Closing celebration"),
        ]
    },
]


def run_ingestion_and_releases():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False

    # 1. Ingest Waves 6-11 (60 movies, 720 tracks)
    for idx_m, entry in enumerate(WAVE6_TO_11_CATALOG, start=1):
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
        logger.info("[%d/60] Ingesting %s (%s)", idx_m, g["title"], s["title"])
        for order, title, artist, context in entry["tracks"]:
            try:
                upsert_track_to_collection(conn, OfflineSpotifyStub(), collection_id, order, title, artist, in_game_context=context)
            except Exception as exc:
                conn.rollback()
                logger.warning("Skipped %s - %s: %s", artist, title, exc)

    # 2. Populate physical_releases with Amazon affiliate tag=gameradiodb-20 for ALL movies
    with conn.cursor() as cur:
        cur.execute("""
            SELECT g.id, g.slug, g.title, g.release_year, ac.id AS collection_id, ac.title AS col_title
            FROM games g
            LEFT JOIN audio_collections ac ON ac.game_id = g.id
            ORDER BY g.id;
        """)
        all_movies = cur.fetchall()

        inserted_rel = 0
        for g_id, g_slug, g_title, rel_year, col_id, col_title in all_movies:
            releases_for_movie = [
                (
                    "Vinyl LP",
                    "Official Soundtrack Vinyl Edition",
                    f"MRDB-{g_id:03d}-LP",
                    rel_year,
                    amz_url(f"{g_title} {rel_year or ''} Official Motion Picture Soundtrack Vinyl LP", "popular"),
                ),
                (
                    "CD Box Set",
                    "Original Motion Picture Soundtrack CD",
                    f"MRDB-{g_id:03d}-CD",
                    rel_year,
                    amz_url(f"{g_title} {rel_year or ''} Original Motion Picture Soundtrack CD", "popular"),
                ),
            ]
            for fmt, label, cat_no, yr, url in releases_for_movie:
                cur.execute(
                    """
                    INSERT INTO physical_releases (game_id, collection_id, format, label, catalog_number, release_year, affiliate_url)
                    SELECT %s, %s, %s, %s, %s, %s, %s
                    WHERE NOT EXISTS (
                        SELECT 1 FROM physical_releases WHERE game_id = %s AND format = %s
                    );
                    """,
                    (g_id, col_id, fmt, label, cat_no, yr, url, g_id, fmt),
                )
                inserted_rel += cur.rowcount

    conn.commit()
    conn.close()
    logger.info("Completed 60-movie ingestion + %d Amazon affiliate physical_releases (tag=%s).", inserted_rel, AMAZON_TAG)


if __name__ == "__main__":
    run_ingestion_and_releases()
