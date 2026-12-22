import os
import re
import time
import unicodedata
import urllib.parse
import requests
import psycopg2
from dotenv import load_dotenv

load_dotenv("/opt/movieradiodb/.env")
load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
AMAZON_TAG = (os.getenv("AMAZON_PARTNER_TAG") or "gameradiodb-20").strip()


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    return re.sub(r"[\s_-]+", "-", text).strip("-") or "untitled"


def amz_url(query: str, dept: str = "popular") -> str:
    params = {"k": query, "i": dept}
    if AMAZON_TAG:
        params["tag"] = AMAZON_TAG
    return f"https://www.amazon.com/s?{urllib.parse.urlencode(params)}"


def fetch_itunes_album_tracks(term: str, max_tracks: int = 12):
    try:
        r = requests.get(
            "https://itunes.apple.com/search",
            params={"term": term, "media": "music", "entity": "album", "limit": 3},
            timeout=10,
        )
        if not r.ok:
            return []
        albums = r.json().get("results", [])
        if not albums:
            return []
        col_id = albums[0].get("collectionId")
        if not col_id:
            return []
        r2 = requests.get(
            "https://itunes.apple.com/lookup",
            params={"id": col_id, "entity": "song", "limit": max_tracks + 5},
            timeout=10,
        )
        if not r2.ok:
            return []
        items = [x for x in r2.json().get("results", []) if x.get("wrapperType") == "track"]
        return items[:max_tracks]
    except Exception:
        return []


# 96 Iconic Soundtrack & Score Movies (each gets 2 collections: Radio/Needle-Drop + Original Score)
MOVIES = [
    ("tarantino-cinema", "Quentin Tarantino Soundtracks", "reservoir-dogs", "Reservoir Dogs", 1992, "Quentin Tarantino", "Miramax", "1990s Crime & 70s Radio", "K-Billy's Super Sounds of the Seventies", "K-Billy 97.1 FM", ["70s Pop", "Classic Rock", "Soul"], "Warehouse Heist Hideout", "Steven Wright", "Stealers Wheel, George Baker Selection, and 70s AM radio classics.", "Reservoir Dogs Original Motion Picture Soundtrack", "Reservoir Dogs Score & Dialogue Cuts"),
    ("tarantino-cinema", "Quentin Tarantino Soundtracks", "pulp-fiction", "Pulp Fiction", 1994, "Quentin Tarantino", "Miramax", "1990s Neo-Noir & Surf Rock", "1994 Jack Rabbit Slim's Jukebox FM", "KRLA 1110 AM", ["Surf Rock", "Soul", "Funk"], "Jack Rabbit Slim's / Hawthorne Grill", "Mia Wallace", "Dick Dale, Urge Overkill, Dusty Springfield, and Kool & the Gang.", "Pulp Fiction Music From The Motion Picture", "Pulp Fiction Collector's Edition Soundtrack"),
    ("tarantino-cinema", "Quentin Tarantino Soundtracks", "jackie-brown", "Jackie Brown", 1997, "Quentin Tarantino", "Miramax", "1970s Blaxploitation & Soul", "1997 Del Amo Mall Soul Radio", "KJLH 102.3 FM", ["Soul", "Funk", "R&B"], "Cockatoo Inn / Del Amo Fashion Center", "Ordell Robbie", "Bobby Womack, The Delfonics, Brothers Johnson, and Randy Crawford.", "Jackie Brown Music From The Motion Picture", "Jackie Brown Soul & Funk Cues"),
    ("tarantino-cinema", "Quentin Tarantino Soundtracks", "kill-bill-vol-1", "Kill Bill: Vol. 1", 2003, "Quentin Tarantino", "Miramax", "2000s Martial Arts & Spaghetti Western", "House of Blue Leaves Broadcast", "J-WAVE 81.3 FM", ["Surf Rock", "Enka", "Funk"], "Tokyo House of Blue Leaves", "The 5.6.7.8's", "Nancy Sinatra, Tomoyasu Hotei, RZA, and Meiko Kaji.", "Kill Bill Vol. 1 Original Soundtrack", "Kill Bill Vol. 2 Original Soundtrack"),
    ("scorsese-cinema", "Martin Scorsese Soundtracks", "goodfellas", "Goodfellas", 1990, "Martin Scorsese", "Warner Bros.", "1950s-1970s Mob Classics", "1970 Copacabana Lounge & Rock FM", "WABC 770 AM", ["Classic Rock", "Doo-Wop", "Jazz"], "The Copacabana Club / Bamboo Lounge", "Henry Hill", "Derek and the Dominos, The Ronettes, Cream, and Tony Bennett.", "Goodfellas Music From The Motion Picture", "Goodfellas Classic Rock & Doo-Wop"),
    ("scorsese-cinema", "Martin Scorsese Soundtracks", "casino-1995", "Casino", 1995, "Martin Scorsese", "Universal Pictures", "1970s Las Vegas Strip", "1973 Tangiers Casino Lounge FM", "KLAS 1230 AM", ["Lounge", "Classic Rock", "Soul"], "Tangiers Resort & Casino", "Sam 'Ace' Rothstein", "Dean Martin, The Rolling Stones, Muddy Waters, and Devo.", "Casino Music From The Motion Picture", "Casino Vintage Strip Recordings"),
    ("scorsese-cinema", "Martin Scorsese Soundtracks", "the-departed", "The Departed", 2006, "Martin Scorsese", "Warner Bros.", "2000s Boston Crime", "2006 South Boston Punk & Rock FM", "WBCN 104.1 FM", ["Celtic Punk", "Classic Rock", "Blues"], "South Boston Docks / State House", "Frank Costello", "Dropkick Murphys, The Rolling Stones, Pink Floyd, and Patsy Cline.", "The Departed Music From The Motion Picture", "The Departed Original Score Howard Shore"),
    ("scorsese-cinema", "Martin Scorsese Soundtracks", "the-wolf-of-wall-street", "The Wolf of Wall Street", 2013, "Martin Scorsese", "Paramount Pictures", "1990s Excess & Blues Rock", "1993 Stratton Oakmont Trading Floor FM", "WNEW 102.7 FM", ["Blues Rock", "Classic Rock", "Boogaloo"], "Long Island Trading Floor", "Jordan Belfort", "Bo Diddley, Elmore James, Howlin' Wolf, and Billy Joel.", "The Wolf of Wall Street Music From The Motion Picture", "The Wolf of Wall Street Blues & Jazz"),
    ("lucas-coppola-70s", "1970s New Hollywood", "american-graffiti", "American Graffiti", 1973, "George Lucas", "Universal Pictures", "1962 Cruising Rock & Roll", "XERB 1090 AM Wolfman Jack", "XERB 1090 AM", ["50s Rock & Roll", "Doo-Wop", "Rhythm & Blues"], "Mel's Drive-In / Modesto Strip", "Wolfman Jack", "The Beach Boys, Chuck Berry, Buddy Holly, and Booker T. & the M.G.'s.", "American Graffiti 41 Original Hits", "More American Graffiti"),
    ("lucas-coppola-70s", "1970s New Hollywood", "apocalypse-now", "Apocalypse Now", 1979, "Francis Ford Coppola", "United Artists", "1969 Vietnam River Radio", "AFVN Saigon Radio 99.9 FM", "AFVN 99.9 FM", ["Psychedelic Rock", "Classical", "Experimental"], "Nung River Patrol Boat", "Adrian Cronauer", "The Doors, Wagner, The Rolling Stones, and Carmine Coppola.", "Apocalypse Now Original Motion Picture Soundtrack", "Apocalypse Now Redux Soundtrack"),
    ("lucas-coppola-70s", "1970s New Hollywood", "the-godfather", "The Godfather", 1972, "Francis Ford Coppola", "Paramount Pictures", "1940s Sicilian & New York", "1945 Corleone Wedding Band FM", "WOV 1280 AM", ["Film Score", "Italian Folk", "Big Band"], "Corleone Compound Long Island", "Nino Rota", "Nino Rota's iconic waltz and Carmine Coppola's wedding cues.", "The Godfather Original Motion Picture Soundtrack", "The Godfather Part II Original Soundtrack"),
    ("spike-lee-joints", "Spike Lee Soundtracks", "do-the-right-thing", "Do the Right Thing", 1989, "Spike Lee", "Universal Pictures", "1989 Brooklyn Summer Heat", "WE LOVE RADIO 108 FM", "WE LOVE 108 FM", ["Hip-Hop", "Funk", "Jazz"], "Bedford-Stuyvesant Storefront", "Mister Senor Love Daddy", "Public Enemy, Steel Pulse, Take 6, and Branford Marsalis.", "Do The Right Thing Original Motion Picture Soundtrack", "Do The Right Thing Original Score Bill Lee"),
    ("spike-lee-joints", "Spike Lee Soundtracks", "mo-better-blues", "Mo' Better Blues", 1990, "Spike Lee", "Universal Pictures", "1990 Brooklyn Jazz Club", "Beneath the Underdog Jazz FM", "WBGO 88.3 FM", ["Jazz", "Hard Bop", "Hip-Hop"], "Beneath the Underdog Club", "Bleek Gilliam", "Branford Marsalis Quartet, Terence Blanchard, and Gang Starr.", "Mo' Better Blues Music From The Motion Picture", "Mo' Better Blues Jazz Sessions"),
    ("spike-lee-joints", "Spike Lee Soundtracks", "he-got-game", "He Got Game", 1998, "Spike Lee", "Touchstone Pictures", "1998 Coney Island Courts", "Coney Island Courtroom Radio", "HOT 97 FM", ["Hip-Hop", "Orchestral", "Soul"], "Abraham Lincoln High / Coney Island", "Chuck D", "Public Enemy original soundtrack paired with Aaron Copland.", "He Got Game Music From The Motion Picture", "He Got Game Public Enemy Sessions"),
    ("nolan-zimmer", "Christopher Nolan & Hans Zimmer", "inception", "Inception", 2010, "Christopher Nolan", "Warner Bros.", "2010 Dream Architecture", "PASIV Dream Kick Broadcast", "88.5 DREAM", ["Film Score", "Electronic", "Chanson"], "Fortress Level 3 / Van Chase", "Hans Zimmer", "Hans Zimmer's brass motifs and Edith Piaf's Non, je ne regrette rien.", "Inception Music From The Motion Picture", "Inception Clear Dream Bonus Tracks"),
    ("nolan-zimmer", "Christopher Nolan & Hans Zimmer", "interstellar", "Interstellar", 2014, "Christopher Nolan", "Paramount Pictures", "2014 Cosmic Pipe Organ", "Endurance Deep Space Telemetry", "NASA 1420 MHz", ["Film Score", "Ambient", "Minimalism"], "Gargantua Orbit / Miller's Planet", "TARS", "Hans Zimmer's Temple Church pipe organ score.", "Interstellar Original Motion Picture Soundtrack", "Interstellar Illuminated Star Projection Edition"),
    ("nolan-zimmer", "Christopher Nolan & Hans Zimmer", "the-dark-knight", "The Dark Knight", 2008, "Christopher Nolan", "Warner Bros.", "2008 Gotham City Emergency", "Gotham City Police Scanner FM", "GPD 101.5 FM", ["Film Score", "Industrial", "Orchestral"], "Gotham Narrows / Wayne Tower", "Hans Zimmer & James Newton Howard", "Tense string ostinatos and Joker's single-note razor motif.", "The Dark Knight Original Motion Picture Soundtrack", "The Dark Knight Rises Original Soundtrack"),
    ("nolan-zimmer", "Christopher Nolan & Hans Zimmer", "oppenheimer", "Oppenheimer", 2023, "Christopher Nolan", "Universal Pictures", "1945 Los Alamos Quantum Score", "Los Alamos Trinity Countdown Radio", "KRSN 1490 AM", ["Film Score", "Chamber", "Electronic"], "Los Alamos Laboratory / Trinity Site", "Ludwig Goransson", "Ludwig Goransson's solo violin and Geiger-counter rhythms.", "Oppenheimer Original Motion Picture Soundtrack", "Oppenheimer Orchestral Suite"),
    ("nolan-zimmer", "Christopher Nolan & Hans Zimmer", "tenet", "Tenet", 2020, "Christopher Nolan", "Warner Bros.", "2020 Temporal Pincer Synth", "Stalsk-12 Inverted Frequency", "TENET 99.0", ["Electronic", "Industrial", "Film Score"], "Tallinn Freeport / Stalsk-12", "Ludwig Goransson", "Inverted analog synthesizers and Travis Scott's The Plan.", "Tenet Original Motion Picture Soundtrack", "Tenet Inverted Audio Sessions"),
    ("villeneuve-sci-fi", "Denis Villeneuve Sci-Fi", "dune-2021", "Dune", 2021, "Denis Villeneuve", "Warner Bros.", "2021 Arrakis Desert Soundscape", "Arrakeen Spice Harvester Comms", "ARRAKIS 104.2", ["Film Score", "World", "Ambient"], "Arrakeen Palace / Deep Desert", "Hans Zimmer", "Hans Zimmer's hybrid woodwinds, throat singing, and desert percussion.", "Dune Original Motion Picture Soundtrack", "The Dune Sketchbook"),
    ("villeneuve-sci-fi", "Denis Villeneuve Sci-Fi", "dune-part-two", "Dune: Part Two", 2024, "Denis Villeneuve", "Warner Bros.", "2024 Sietch Tabr Battle Score", "Sietch Tabr Fedaykin Channel", "SIETCH 96.8", ["Film Score", "Electronic", "Orchestral"], "Sietch Tabr / Geidi Prime Arena", "Hans Zimmer", "Sandworm riding anthems and A Time of Quiet Between the Storms.", "Dune Part Two Original Motion Picture Soundtrack", "Dune Part Two Extended Cues"),
    ("villeneuve-sci-fi", "Denis Villeneuve Sci-Fi", "arrival-2016", "Arrival", 2016, "Denis Villeneuve", "Paramount Pictures", "2016 Heptapod Acoustic Score", "Montana Shell Site Field Radio", "USAF 118.4", ["Film Score", "Avant-Garde", "Minimalism"], "Montana Heptapod Shell", "Johann Johannsson", "Johann Johannsson's vocal loops and Max Richter's On the Nature of Daylight.", "Arrival Original Motion Picture Soundtrack", "Arrival Chamber & Vocal Works"),
    ("villeneuve-sci-fi", "Denis Villeneuve Sci-Fi", "sicario-2015", "Sicario", 2015, "Denis Villeneuve", "Lionsgate", "2015 Border Tension Score", "Juarez Task Force Tactical Net", "TF-01 154.8", ["Film Score", "Dark Ambient", "Industrial"], "Bridge of the Americas / Sonora Tunnel", "Johann Johannsson", "Sub-bass pulses and relentless percussion.", "Sicario Original Motion Picture Soundtrack", "Sicario Day of the Soldado Soundtrack"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "drive-2011", "Drive", 2011, "Nicolas Winding Refn", "FilmDistrict", "2011 Los Angeles Synthwave", "1985 Nightcall LA Freeway FM", "KROQ 106.7 FM", ["Synthwave", "Electro-Pop", "Film Score"], "LA River Concrete Channel / Mulholland", "The Driver", "Kavinsky's Nightcall, College & Electric Youth's A Real Hero, and Cliff Martinez.", "Drive Original Motion Picture Soundtrack", "Drive Cliff Martinez Score"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "tron-legacy", "Tron: Legacy", 2010, "Joseph Kosinski", "Walt Disney Records", "2010 Daft Punk Grid Symphony", "End of Line Club Grid FM", "GRID 101.0", ["Electronic", "Orchestral", "Synth"], "End of Line Club / Sea of Simulation", "Castor / Zuse", "Daft Punk's 85-piece orchestra fused with modular analog synthesizers.", "Tron Legacy Original Motion Picture Soundtrack", "Tron Legacy Complete Edition"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "oblivion-2013", "Oblivion", 2013, "Joseph Kosinski", "Universal Pictures", "2013 Post-Earth Electronic", "Sky Tower 49 Orbital Relay", "TET 49.0", ["Electronic", "Ambient", "Film Score"], "Sky Tower 49 / Ravine Hideout", "M83", "M83 and Susanne Sundfor's soaring analog sci-fi score.", "Oblivion Original Motion Picture Soundtrack", "Oblivion Deluxe Edition"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "ex-machina", "Ex Machina", 2014, "Alex Garland", "A24", "2014 Isolated AI Chamber", "Blue Book Research Facility Broadcast", "AVA 90.1", ["Electronic", "Ambient", "Disco"], "Nathan's Alaskan Glass Compound", "Kyoko", "Ben Salisbury & Geoff Barrow's cold synth score plus Oliver Cheatham's Get Down Saturday Night.", "Ex Machina Original Motion Picture Soundtrack", "Ex Machina Unreleased Cues"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "annihilation-2018", "Annihilation", 2018, "Alex Garland", "Paramount Pictures", "2018 Area X Shimmer Acoustic", "Southern Reach Shimmer Beacon", "AREA-X 88.9", ["Ambient", "Folk", "Electronic"], "Area X Lighthouse / Shimmer Swamp", "Ben Salisbury & Geoff Barrow", "Crosby, Stills & Nash's Helplessly Hoping and alien brass modulations.", "Annihilation Original Motion Picture Soundtrack", "Annihilation Lighthouse Cues"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "uncut-gems", "Uncut Gems", 2019, "Safdie Brothers", "A24", "2019 Diamond District Synth", "47th Street Diamond District FM", "WNYE 91.5 FM", ["Electronic", "Synth", "Hip-Hop"], "KMH Gems & Jewelry Showroom", "Howard Ratner", "Oneohtrix Point Never's manic MIDI arpeggios and The Weeknd.", "Uncut Gems Original Motion Picture Soundtrack", "Good Time Original Motion Picture Soundtrack"),
    ("drive-synthwave", "Neon Synth & Night Drive Cinema", "social-network", "The Social Network", 2010, "David Fincher", "Columbia Pictures", "2010 Harvard Electronic Score", "Kirkland House Dormitory Stream", "WHRB 95.3 FM", ["Electronic", "Ambient", "Industrial"], "Kirkland House / Palo Alto", "Trent Reznor & Atticus Ross", "Oscar-winning dark ambient score by Trent Reznor and Atticus Ross.", "The Social Network Soundtrack", "The Girl with the Dragon Tattoo Soundtrack"),
    ("james-gunn-mixtapes", "James Gunn Awesome Mixes", "guardians-of-the-galaxy", "Guardians of the Galaxy", 2014, "James Gunn", "Marvel Studios", "1970s Space Walkman Mix", "Awesome Mix Vol. 1 (Sony TPS-L2)", "KNOWHERE 74.0", ["70s Pop", "Classic Rock", "Soul"], "The Milano Cockpit / Knowhere", "Peter Quill (Star-Lord)", "Blue Swede, Redbone, David Bowie, and Marvin Gaye.", "Guardians of the Galaxy Awesome Mix Vol. 1", "Guardians of the Galaxy Original Score Tyler Bates"),
    ("james-gunn-mixtapes", "James Gunn Awesome Mixes", "guardians-of-the-galaxy-vol-2", "Guardians of the Galaxy Vol. 2", 2017, "James Gunn", "Marvel Studios", "1970s Galaxy Sequel Mix", "Awesome Mix Vol. 2", "EGO 77.2", ["Classic Rock", "Soft Rock", "Pop"], "Ego's Planet / Ravager Ship", "Yondu Udonta", "ELO's Mr. Blue Sky, Fleetwood Mac's The Chain, and Cat Stevens.", "Guardians of the Galaxy Awesome Mix Vol. 2", "Guardians of the Galaxy Vol. 2 Original Score"),
    ("james-gunn-mixtapes", "James Gunn Awesome Mixes", "guardians-of-the-galaxy-vol-3", "Guardians of the Galaxy Vol. 3", 2023, "James Gunn", "Marvel Studios", "1990s-2000s Zune Mix", "Star-Lord's Microsoft Zune 30GB", "COUNTER-EARTH 99.5", ["Alternative Rock", "Indie Rock", "Classic Rock"], "Knowhere / Counter-Earth", "Rocket Raccoon", "Radiohead's Creep, Beastie Boys, Florence + the Machine, and Spacehog.", "Guardians of the Galaxy Vol. 3 Awesome Mix Vol. 3", "Guardians of the Galaxy Vol. 3 Original Score"),
    ("marvel-dc-scores", "Superhero Cinema & Multiverse", "black-panther-2018", "Black Panther", 2018, "Ryan Coogler", "Marvel Studios", "2018 Wakanda & Oakland", "Radio Birnin Zana 105.5 FM", "WBZ 105.5 FM", ["Hip-Hop", "Afrobeats", "Film Score"], "Birnin Zana / Warrior Falls", "Kendrick Lamar & Ludwig Goransson", "Kendrick Lamar's curated album paired with Ludwig Goransson's talking-drum score.", "Black Panther The Album Music From And Inspired By", "Black Panther Original Score Ludwig Goransson"),
    ("marvel-dc-scores", "Superhero Cinema & Multiverse", "spider-man-across-the-spider-verse", "Spider-Man: Across the Spider-Verse", 2023, "Joaquim Dos Santos", "Sony Pictures", "2023 Multiverse Hip-Hop & Score", "Earth-1610 Brooklyn Spider-Radio", "WBLS 107.5 FM", ["Hip-Hop", "Electronic", "Film Score"], "Nueva York Earth-928 / Brooklyn", "Metro Boomin & Daniel Pemberton", "Metro Boomin's spider-verse tracks and Daniel Pemberton's turntable score.", "Metro Boomin Presents Spider-Man Across the Spider-Verse", "Spider-Man Across the Spider-Verse Original Score"),
    ("marvel-dc-scores", "Superhero Cinema & Multiverse", "the-batman-2022", "The Batman", 2022, "Matt Reeves", "Warner Bros.", "2022 Rain-Soaked Gotham Noir", "Gotham Underground Radio 91.3", "WGTN 91.3 FM", ["Film Score", "Grunge", "Classical"], "Iceberg Lounge / Gotham City Hall", "Michael Giacchino", "Michael Giacchino's four-note Batman march and Nirvana's Something in the Way.", "The Batman Original Motion Picture Soundtrack", "The Batman Vinyl Collector's Score"),
    ("marvel-dc-scores", "Superhero Cinema & Multiverse", "joker-2019", "Joker", 2019, "Todd Phillips", "Warner Bros.", "1981 Gotham Subway & Cello", "Live With Murray Franklin Studio FM", "WNYG 1010 AM", ["Film Score", "70s Pop", "Jazz"], "Murray Franklin Show / Bronx Steps", "Murray Franklin", "Hildur Gudnadottir's Oscar-winning solo cello score and Frank Sinatra.", "Joker Original Motion Picture Soundtrack", "Joker Folie a Deux Soundtrack"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "the-breakfast-club", "The Breakfast Club", 1985, "John Hughes", "Universal Pictures", "1985 Saturday Detention", "1985 Shermer High Library FM", "WXRT 93.1 FM", ["New Wave", "80s Pop", "Rock"], "Shermer High School Library", "John Bender", "Simple Minds' Don't You (Forget About Me) and Wang Chung.", "The Breakfast Club Original Motion Picture Soundtrack", "The Breakfast Club 30th Anniversary Soundtrack"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "ferris-buellers-day-off", "Ferris Bueller's Day Off", 1986, "John Hughes", "Paramount Pictures", "1986 Downtown Chicago Parade", "Von Steuben Day Parade Broadcast", "WGN 720 AM", ["New Wave", "Classic Rock", "Electronic"], "Art Institute of Chicago / Parade Float", "Ferris Bueller", "The Beatles' Twist and Shout, Yello's Oh Yeah, and The Smiths.", "Ferris Bueller's Day Off Soundtrack", "John Hughes Mixtape Classics"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "top-gun-1986", "Top Gun", 1986, "Tony Scott", "Paramount Pictures", "1986 Miramar Fighter Jet", "Miramar Officers' Club Jukebox FM", "KGB 101.5 FM", ["80s Rock", "Synth-Pop", "Pop"], "NAS Miramar / Hard Deck Bar", "Maverick & Goose", "Kenny Loggins' Danger Zone, Berlin's Take My Breath Away, and Harold Faltermeyer.", "Top Gun Original Motion Picture Soundtrack", "Top Gun Maverick Music From The Motion Picture"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "dirty-dancing", "Dirty Dancing", 1987, "Emile Ardolino", "Vestron Pictures", "1963 Catskills Resort", "Kellerman's Mountain House Radio", "WKEL 98.5 FM", ["60s Pop", "Soul", "R&B"], "Kellerman's Catskills Resort", "Johnny Castle", "(I've Had) The Time of My Life, Hungry Eyes, and The Ronettes.", "Dirty Dancing Original Motion Picture Soundtrack", "More Dirty Dancing"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "purple-rain", "Purple Rain", 1984, "Albert Magnoli", "Warner Bros.", "1984 Minneapolis Sound", "First Avenue Club Live Broadcast", "KMOJ 89.9 FM", ["Funk", "Pop Rock", "Synth"], "First Avenue Nightclub Minneapolis", "The Kid", "Prince and The Revolution's complete Minneapolis live sound.", "Purple Rain Music From The Motion Picture", "Purple Rain Deluxe Expanded Edition"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "back-to-the-future", "Back to the Future", 1985, "Robert Zemeckis", "Universal Pictures", "1955-1985 Time Travel", "Hill Valley Enchantment Under the Sea", "KHYT 1360 AM", ["Film Score", "80s Pop", "50s Rock & Roll"], "Hill Valley Clock Tower / High School Gym", "Marvin Berry", "Alan Silvestri's orchestral overture, Huey Lewis, and Johnny B. Goode.", "Back to the Future Music From The Motion Picture", "Back to the Future Original Score Alan Silvestri"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "ghostbusters-1984", "Ghostbusters", 1984, "Ivan Reitman", "Columbia Pictures", "1984 Manhattan Paranormal", "Hook & Ladder 8 Dispatch FM", "WPLJ 95.5 FM", ["80s Pop", "Film Score", "Synth"], "Hook & Ladder 8 Firehouse / Dana's Building", "Ray Parker Jr.", "Ray Parker Jr.'s Ghostbusters theme and Elmer Bernstein's ondes Martenot score.", "Ghostbusters Original Soundtrack Album", "Ghostbusters Original Score Elmer Bernstein"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "the-lost-boys", "The Lost Boys", 1987, "Joel Schumacher", "Warner Bros.", "1987 Santa Carla Boardwalk", "Santa Carla Boardwalk Vampire FM", "KSCB 104.9 FM", ["Gothic Rock", "80s Rock", "New Wave"], "Santa Carla Boardwalk / Vampire Cave", "Tim Cappello", "Echo & the Bunnymen, Gerard McMann's Cry Little Sister, and Tim Cappello.", "The Lost Boys Original Motion Picture Soundtrack", "The Lost Boys Collector's Vinyl Edition"),
    ("80s-cult-soundtracks", "1980s Cult & Teen Classics", "the-crow-1994", "The Crow", 1994, "Alex Proyas", "Miramax", "1994 Devil's Night Industrial", "Devil's Night Detroit Rock FM", "WRIF 101.1 FM", ["Industrial Rock", "Alternative Rock", "Gothic"], "Detroit Rooftops / My Life with the Thrill Kill Kult Club", "Eric Draven", "The Cure, Nine Inch Nails, Stone Temple Pilots, and Rage Against the Machine.", "The Crow Original Motion Picture Soundtrack", "The Crow Original Motion Picture Score Graeme Revell"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "trainspotting", "Trainspotting", 1996, "Danny Boyle", "PolyGram", "1996 Edinburgh Britpop & Rave", "Leith Walk Pirate Rave FM", "FORTH 97.3 FM", ["Britpop", "Techno", "Punk"], "Edinburgh / London Nightclub", "Mark Renton", "Underworld's Born Slippy, Iggy Pop's Lust for Life, Pulp, and Blur.", "Trainspotting Music From The Motion Picture", "Trainspotting #2 Music From The Motion Picture"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "forrest-gump", "Forrest Gump", 1994, "Robert Zemeckis", "Paramount Pictures", "1950s-1980s American Jukebox", "Greenbow & Vietnam Era Radio", "WAPI 1070 AM", ["Classic Rock", "Folk Rock", "Soul"], "Savannah Bus Bench / Vietnam Mekong", "Forrest Gump", "Elvis Presley, Creedence Clearwater Revival, Fleetwood Mac, and Alan Silvestri.", "Forrest Gump The Soundtrack", "Forrest Gump Original Motion Picture Score"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "romeo-juliet-1996", "Romeo + Juliet", 1996, "Baz Luhrmann", "20th Century Fox", "1996 Verona Beach Alt-Rock", "Verona Beach Sycamore Grove FM", "KVRN 98.7 FM", ["Alternative Rock", "Trip-Hop", "Pop"], "Verona Beach / Capulet Mansion", "Mercutio", "Radiohead's Talk Show Host, The Cardigans, Garbage, and Des'ree.", "William Shakespeare's Romeo + Juliet Music From The Motion Picture", "Romeo + Juliet Volume 2"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "the-matrix", "The Matrix", 1999, "The Wachowskis", "Warner Bros.", "1999 Cyber-Industrial & Breakbeat", "Nebuchadnezzar Zion Broadcast", "ZION 101.9", ["Industrial", "Big Beat", "Metal"], "Lobby Shootout / Cyber Club", "Trinity", "Rage Against the Machine, Propellerheads, Rob Dougan, and Don Davis.", "The Matrix Music From The Motion Picture", "The Matrix Original Motion Picture Score Don Davis"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "fight-club", "Fight Club", 1999, "David Fincher", "20th Century Fox", "1999 Paper Street Breakbeat", "Paper Street Underground Radio", "KFCW 99.9 FM", ["Big Beat", "Alternative Rock", "Electronic"], "Paper Street House / Lou's Tavern", "The Dust Brothers", "The Dust Brothers' gritty breakbeat score and Pixies' Where Is My Mind?.", "Fight Club Original Motion Picture Score", "Fight Club Vinyl Collector's Edition"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "dazed-and-confused", "Dazed and Confused", 1993, "Richard Linklater", "Gramercy Pictures", "1976 Last Day of School", "1976 Austin Emporium & Moon Tower FM", "KLBJ 93.7 FM", ["70s Classic Rock", "Hard Rock", "Boogie"], "Top Notch Drive-In / The Moon Tower", "Randall 'Pink' Floyd", "Aerosmith, Foghat, Alice Cooper, Kiss, and Lynyrd Skynyrd.", "Dazed and Confused Music From The Motion Picture", "Even More Dazed and Confused"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "almost-famous", "Almost Famous", 2000, "Cameron Crowe", "DreamWorks Pictures", "1973 Touring Bus Classic Rock", "Stillwater Tour Bus FM", "KMET 94.7 FM", ["Classic Rock", "70s Rock", "Folk Rock"], "Doris Miller Tour Bus / Hyatt House", "Penny Lane", "Elton John's Tiny Dancer, Led Zeppelin, Yes, and Stillwater's Fever Dog.", "Almost Famous Music From The Motion Picture", "Almost Famous 20th Anniversary Super Deluxe"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "high-fidelity", "High Fidelity", 2000, "Stephen Frears", "Touchstone Pictures", "2000 Championship Vinyl Chicago", "Championship Vinyl Top 5 FM", "WXRT 93.1 FM", ["Indie Rock", "Soul", "Post-Punk"], "Championship Vinyl Record Store", "Rob Gordon", "The Beta Band, Belle and Sebastian, Stevie Wonder, and Bob Dylan.", "High Fidelity Original Soundtrack", "High Fidelity Championship Vinyl Picks"),
    ("90s-soundtrack-gold", "1990s Soundtrack Goldmine", "rushmore", "Rushmore", 1998, "Wes Anderson", "Touchstone Pictures", "1998 British Invasion Prep School", "Rushmore Academy Yankee Racer FM", "KPFT 90.1 FM", ["British Invasion", "60s Rock", "Film Score"], "Rushmore Academy Auditorium", "Max Fischer", "The Kinks, The Who, Faces, Cat Stevens, and Mark Mothersbaugh.", "Rushmore Original Motion Picture Soundtrack", "The Royal Tenenbaums Original Motion Picture Soundtrack"),
    ("wes-anderson", "Wes Anderson Soundtracks", "the-grand-budapest-hotel", "The Grand Budapest Hotel", 2014, "Wes Anderson", "Fox Searchlight", "1932 Zubrowka Balalaika Score", "Zubrowka Alpine Telegraph Radio", "ZUB 1932", ["Film Score", "Folk", "Classical"], "Grand Budapest Hotel / Checkpoint 19", "Alexandre Desplat", "Alexandre Desplat's Oscar-winning balalaika, zither, and alpine horn score.", "The Grand Budapest Hotel Original Soundtrack", "The French Dispatch Original Soundtrack"),
    ("wes-anderson", "Wes Anderson Soundtracks", "the-life-aquatic", "The Life Aquatic with Steve Zissou", 2004, "Wes Anderson", "Touchstone Pictures", "2004 Belafonte Acoustic Bowie", "R/V Belafonte Shortwave Broadcast", "BELAFONTE 88.1", ["Acoustic", "Art Rock", "Film Score"], "R/V Belafonte Research Vessel", "Pele dos Santos (Seu Jorge)", "Seu Jorge's Portuguese acoustic David Bowie covers and Mark Mothersbaugh.", "The Life Aquatic with Steve Zissou Original Soundtrack", "The Life Aquatic Studio Sessions Seu Jorge"),
    ("wes-anderson", "Wes Anderson Soundtracks", "moonrise-kingdom", "Moonrise Kingdom", 2012, "Wes Anderson", "Focus Features", "1965 New Penzance Island", "New Penzance Scout Camp Radio", "WNPZ 92.5 FM", ["Classical", "French Pop", "Folk"], "Camp Ivanhoe / Cove 3.25", "Alexandre Desplat", "Benjamin Britten's Young Person's Guide, Francoise Hardy, and Hank Williams.", "Moonrise Kingdom Original Soundtrack", "Asteroid City Original Soundtrack"),
    ("pta-soundtracks", "Paul Thomas Anderson Soundtracks", "boogie-nights", "Boogie Nights", 1997, "Paul Thomas Anderson", "New Line Cinema", "1977-1983 San Fernando Disco", "1979 Hot Traxx Studio & Pool Party FM", "KROQ 106.7 FM", ["Disco", "Funk", "70s Pop"], "Jack Horner's Encino Pool / Hot Traxx", "Dirk Diggler", "Electric Light Orchestra, The Emotions, Marvin Gaye, and Night Ranger.", "Boogie Nights Music From The Original Motion Picture", "Boogie Nights #2 More Music From The Motion Picture"),
    ("pta-soundtracks", "Paul Thomas Anderson Soundtracks", "magnolia-1999", "Magnolia", 1999, "Paul Thomas Anderson", "New Line Cinema", "1999 San Fernando Valley Rain", "Valley Weather & Aimee Mann FM", "KCRW 89.9 FM", ["Indie Pop", "Singer-Songwriter", "Film Score"], "San Fernando Valley / What Do Kids Know?", "Aimee Mann", "Aimee Mann's Save Me and Wise Up alongside Jon Brion's orchestral score.", "Magnolia Music From The Motion Picture", "Magnolia Original Score Jon Brion"),
    ("pta-soundtracks", "Paul Thomas Anderson Soundtracks", "there-will-be-blood", "There Will Be Blood", 2007, "Paul Thomas Anderson", "Paramount Vantage", "1911 California Oil Boom Strings", "Little Boston Derrick Field Radio", "KBAK 1911", ["Film Score", "Contemporary Classical", "Orchestral"], "Little Boston Oil Derrick", "Jonny Greenwood", "Jonny Greenwood's microtonal string score and Brahms Violin Concerto.", "There Will Be Blood Original Motion Picture Soundtrack", "Phantom Thread Original Motion Picture Soundtrack"),
    ("coen-brothers", "Coen Brothers Soundtracks", "o-brother-where-art-thou", "O Brother, Where Art Thou?", 2000, "Coen Brothers", "Touchstone Pictures", "1937 Mississippi Delta Roots", "WEZY Radio Station Broadcast", "WEZY 1120 AM", ["Bluegrass", "Americana", "Gospel"], "WEZY Radio Studio / Tishomingo", "The Soggy Bottom Boys", "Man of Constant Sorrow, Alison Krauss, Gillian Welch, and Ralph Stanley.", "O Brother Where Art Thou Music From The Motion Picture", "O Brother Where Art Thou 10th Anniversary Deluxe"),
    ("coen-brothers", "Coen Brothers Soundtracks", "the-big-lebowski", "The Big Lebowski", 1998, "Coen Brothers", "Gramercy Pictures", "1991 Venice Beach Bowling Alley", "1991 Hollywood Star Lanes Jukebox", "KLSX 97.1 FM", ["Classic Rock", "Psychedelic", "Exotica"], "Hollywood Star Lanes / Jackie Treehorn's", "The Dude", "Kenny Rogers, Creedence Clearwater Revival, Bob Dylan, and Gipsy Kings.", "The Big Lebowski Original Motion Picture Soundtrack", "Inside Llewyn Davis Original Soundtrack"),
    ("classic-scores", "Legendary Film Composers", "star-wars-a-new-hope", "Star Wars: Episode IV - A New Hope", 1977, "George Lucas", "20th Century Fox", "1977 Symphonic Space Opera", "Mos Eisley Cantina Band Live", "TATOOINE 101.1", ["Film Score", "Symphonic", "Jizz Jazz"], "Chalmun's Spaceport Cantina / Death Star", "Figrin D'an and the Modal Nodes", "John Williams' London Symphony Orchestra score and Cantina Band.", "Star Wars A New Hope Original Motion Picture Soundtrack", "The Empire Strikes Back Original Motion Picture Soundtrack"),
    ("classic-scores", "Legendary Film Composers", "jurassic-park", "Jurassic Park", 1993, "Steven Spielberg", "Universal Pictures", "1993 Isla Nublar Adventure", "Isla Nublar Visitor Center Telemetry", "INGEN 95.0", ["Film Score", "Orchestral", "Adventure"], "Isla Nublar Brachiosaurus Meadow", "John Williams", "John Williams' soaring theme for Isla Nublar.", "Jurassic Park Original Motion Picture Soundtrack", "Indiana Jones Raiders of the Lost Ark Soundtrack"),
    ("classic-scores", "Legendary Film Composers", "the-lord-of-the-rings-fellowship", "The Lord of the Rings: The Fellowship of the Ring", 2001, "Peter Jackson", "New Line Cinema", "2001 Middle-earth Leitmotifs", "The Prancing Pony Bree Tavern", "SHIRE 88.0", ["Film Score", "Celtic", "Choral"], "Hobbiton / Mines of Moria", "Howard Shore", "Howard Shore's Shire, Ring, and Fellowship themes plus Enya.", "The Lord of the Rings The Fellowship of the Ring Original Soundtrack", "The Lord of the Rings The Return of the King Soundtrack"),
    ("classic-scores", "Legendary Film Composers", "gladiator-2000", "Gladiator", 2000, "Ridley Scott", "DreamWorks Pictures", "2000 Roman Colosseum Score", "Flavian Amphitheatre Herald", "SPQR 100.0", ["Film Score", "World", "Orchestral"], "The Colosseum Rome / Elysium", "Hans Zimmer & Lisa Gerrard", "Hans Zimmer and Lisa Gerrard's Now We Are Free.", "Gladiator Music From The Motion Picture", "More Music From Gladiator"),
    ("classic-scores", "Legendary Film Composers", "pirates-of-the-caribbean", "Pirates of the Caribbean: The Curse of the Black Pearl", 2003, "Gore Verbinski", "Walt Disney Pictures", "2003 High Seas Swashbuckler", "Tortuga Harbor Tavern Shanties", "PORT-ROYAL 94.0", ["Film Score", "Orchestral", "Adventure"], "Port Royal / Isla de Muerta", "Klaus Badelt & Hans Zimmer", "He's a Pirate and swashbuckling orchestral themes.", "Pirates of the Caribbean The Curse of the Black Pearl Soundtrack", "Pirates of the Caribbean Dead Man's Chest Soundtrack"),
    ("classic-scores", "Legendary Film Composers", "the-good-the-bad-and-the-ugly", "The Good, the Bad and the Ugly", 1966, "Sergio Leone", "United Artists", "1966 Spaghetti Western", "Sad Hill Cemetery Frontier Wind", "SERGIO 1862", ["Spaghetti Western", "Film Score", "Experimental"], "Sad Hill Cemetery / Desert Frontier", "Ennio Morricone", "Ennio Morricone's coyote-howl theme and The Ecstasy of Gold.", "The Good The Bad And The Ugly Original Motion Picture Soundtrack", "Once Upon a Time in the West Original Soundtrack"),
    ("classic-scores", "Legendary Film Composers", "blade-runner-1982", "Blade Runner", 1982, "Ridley Scott", "Warner Bros.", "1982 Neon Cyberpunk Vangelis", "2019 Tyrell Corporation Off-World FM", "LAPD 99.1", ["Electronic", "Ambient", "Jazz"], "Tyrell Pyramid / Bradbury Building", "Vangelis", "Vangelis's Yamaha CS-80 synthesizer masterpiece and Tears in Rain.", "Blade Runner Music From The Original Soundtrack Vangelis", "Blade Runner Esper Edition"),
    ("classic-scores", "Legendary Film Composers", "akira-1988", "Akira", 1988, "Katsuhiro Otomo", "Toho", "1988 Neo-Tokyo Gamelan & Taiko", "Neo-Tokyo Capsule Gang Pirate Radio", "NEO-TOKYO 89.5", ["Avant-Garde", "Electronic", "Percussion"], "Neo-Tokyo Highway / Olympic Stadium", "Geinoh Yamashirogumi", "Geinoh Yamashirogumi's fusion of Indonesian gamelan, taiko drums, and Noh chanting.", "Akira Symphonic Suite Geinoh Yamashirogumi", "Ghost in the Shell 1995 Original Soundtrack Kenji Kawai"),
    ("anime-soundtracks", "Anime Cinema Masterpieces", "spirited-away", "Spirited Away", 2001, "Hayao Miyazaki", "Studio Ghibli", "2001 Bathhouse Piano & Orchestra", "Aburaya Bathhouse Spirit Train FM", "GHIBLI 90.2", ["Film Score", "Classical", "Piano"], "Aburaya Bathhouse / Sea Railway", "Joe Hisaishi", "Joe Hisaishi's One Summer's Day and The Sixth Station.", "Spirited Away Soundtrack Joe Hisaishi", "Princess Mononoke Soundtrack Joe Hisaishi"),
    ("anime-soundtracks", "Anime Cinema Masterpieces", "your-name-2016", "Your Name (Kimi no Na wa)", 2016, "Makoto Shinkai", "Toho", "2016 Comet J-Rock & Orchestral", "Itomori Town Emergency PA Broadcast", "ITOMORI 76.5", ["J-Rock", "Film Score", "Pop Rock"], "Itomori Crater Lake / Tokyo Shinjuku", "RADWIMPS", "RADWIMPS' Zenzenzense, Sparkle, and Nandemonaiya.", "Your Name RADWIMPS", "Weathering With You RADWIMPS"),
    ("anime-soundtracks", "Anime Cinema Masterpieces", "cowboy-bebop-the-movie", "Cowboy Bebop: The Movie", 2001, "Shinichiro Watanabe", "Sunrise", "2001 Mars Bebop Jazz", "Alba City Big Shot Bounty Broadcast", "MARS 103.5", ["Bebop Jazz", "Blues", "Electronic"], "Alba City Mars / Bebop Hangar", "Yoko Kanno & Seatbelts", "Yoko Kanno and The Seatbelts' Ask DNA, Gotta Knock a Little Harder, and Tank!.", "Cowboy Bebop Future Blues", "Cowboy Bebop Original Soundtrack"),
    ("music-biopics", "Music Biopics & Concert Films", "bohemian-rhapsody", "Bohemian Rhapsody", 2018, "Bryan Singer", "20th Century Fox", "1985 Live Aid Wembley", "Wembley Stadium Live Aid Global Feed", "BBC RADIO 1", ["Classic Rock", "Arena Rock", "Glam Rock"], "Wembley Stadium / Rockfield Studio", "Freddie Mercury", "Queen's Live Aid setlist and studio classics.", "Bohemian Rhapsody The Original Soundtrack", "Queen Greatest Hits"),
    ("music-biopics", "Music Biopics & Concert Films", "rocketman-2019", "Rocketman", 2019, "Dexter Fletcher", "Paramount Pictures", "1975 Dodger Stadium", "Troubadour West Hollywood Broadcast", "KLOS 95.5 FM", ["Glam Rock", "Pop Rock", "Piano Rock"], "The Troubadour / Dodger Stadium", "Elton John", "Taron Egerton's theatrical interpretations of Elton John and Bernie Taupin songs.", "Rocketman Music From The Motion Picture", "Elton John Diamonds"),
    ("music-biopics", "Music Biopics & Concert Films", "straight-outta-compton", "Straight Outta Compton", 2015, "F. Gary Gray", "Universal Pictures", "1988 Compton West Coast Hip-Hop", "KDAY 1580 AM Greg Mack Show", "KDAY 1580 AM", ["West Coast Hip-Hop", "Gangsta Rap", "Funk"], "Compton / Torrance Skateland", "Dr. Dre & Ice Cube", "N.W.A, Ice Cube, Dr. Dre, and Snoop Dogg.", "Straight Outta Compton Music From The Motion Picture", "The Chronic Dr. Dre"),
    ("music-biopics", "Music Biopics & Concert Films", "8-mile", "8 Mile", 2002, "Curtis Hanson", "Universal Pictures", "1995 Detroit Hip-Hop Battles", "The Shelter Friday Night Battle Feed", "WJLB 97.9 FM", ["Hip-Hop", "Midwest Rap", "Boom Bap"], "The Shelter / St. Andrew's Hall Detroit", "B-Rabbit", "Eminem's Lose Yourself, 8 Mile, and 90s Detroit battle classics.", "Music From And Inspired By The Motion Picture 8 Mile", "More Music From 8 Mile"),
    ("music-biopics", "Music Biopics & Concert Films", "walk-the-line", "Walk the Line", 2005, "James Mangold", "20th Century Fox", "1968 Folsom Prison", "Sun Studio Memphis Broadcast", "WDIA 1070 AM", ["Country", "Rockabilly", "Outlaw Country"], "Sun Studio / Folsom State Prison", "Johnny Cash", "Joaquin Phoenix and Reese Witherspoon performing Johnny Cash and June Carter.", "Walk The Line Original Motion Picture Soundtrack", "At Folsom Prison Johnny Cash"),
    ("music-biopics", "Music Biopics & Concert Films", "amadeus-1984", "Amadeus", 1984, "Milos Forman", "Orion Pictures", "1780s Vienna Opera & Requiem", "Imperial Court Opera Vienna", "VIENNA 1785", ["Classical", "Opera", "Symphonic"], "Burgtheater Vienna / Salieri's Study", "Wolfgang Amadeus Mozart", "Academy of St Martin in the Fields performing Mozart's Requiem and symphonies.", "Amadeus Original Soundtrack Recording", "More Music From Amadeus"),
    ("horror-thriller-scores", "Horror & Thriller Scores", "halloween-1978", "Halloween", 1978, "John Carpenter", "Compass International", "1978 Haddonfield 5/4 Synth", "Haddonfield Halloween Night Radio", "WHAD 93.5 FM", ["Horror Synth", "Film Score", "Minimalism"], "Haddonfield Illinois", "John Carpenter", "John Carpenter's iconic 5/4 piano and synthesizer score.", "Halloween Original Motion Picture Soundtrack John Carpenter", "Halloween 2018 Original Motion Picture Soundtrack"),
    ("horror-thriller-scores", "Horror & Thriller Scores", "suspiria-1977", "Suspiria", 1977, "Dario Argento", "Produzioni Atlas", "1977 Freiburg Witch Coven Prog", "Tanz Akademie Freiburg Night Radio", "SWF 91.1 FM", ["Prog Rock", "Horror Synth", "Experimental"], "Freiburg Dance Academy", "Goblin", "Goblin's haunting celesta, bouzouki, and prog-rock score.", "Suspiria Original Motion Picture Soundtrack Goblin", "Suspiria 2018 Thom Yorke Soundtrack"),
    ("horror-thriller-scores", "Horror & Thriller Scores", "it-follows", "It Follows", 2014, "David Robert Mitchell", "RADiUS-TWC", "2014 Detroit Retro Horror Synth", "Detroit Suburbs Night Watch FM", "WDET 101.9 FM", ["Horror Synth", "Electronic", "Ambient"], "8 Mile Detroit / Abandoned Pool", "Disasterpeace", "Disasterpeace's pulse-pounding analog and chiptune-inspired horror score.", "It Follows Original Motion Picture Soundtrack Disasterpeace", "Under the Silver Lake Original Motion Picture Soundtrack"),
    ("horror-thriller-scores", "Horror & Thriller Scores", "hereditary-2018", "Hereditary", 2018, "Ari Aster", "A24", "2018 Paimon Brass & Dread", "Graham Family Treehouse Broadcast", "KUTX 98.9 FM", ["Film Score", "Avant-Garde", "Horror"], "Graham Residence / Treehouse", "Colin Stetson", "Colin Stetson's bass saxophone and sub-harmonic dread.", "Hereditary Original Motion Picture Soundtrack Colin Stetson", "Midsommar Original Motion Picture Soundtrack Bobby Krlic"),
    ("horror-thriller-scores", "Horror & Thriller Scores", "us-2019", "Us", 2019, "Jordan Peele", "Universal Pictures", "2019 Santa Cruz Tethered Choir", "Santa Cruz Beach Boardwalk Radio", "KPIG 107.5 FM", ["Film Score", "Hip-Hop", "Choral"], "Santa Cruz Boardwalk / Underground Tunnels", "Michael Abels", "Michael Abels' Anthem and Luniz's I Got 5 on It (Tethered Mix).", "Us Original Motion Picture Soundtrack Michael Abels", "Get Out Original Motion Picture Soundtrack Michael Abels"),
    ("horror-thriller-scores", "Horror & Thriller Scores", "sinners-2025", "Sinners", 2025, "Ryan Coogler", "Warner Bros.", "1932 Mississippi Delta Juke Joint", "Clarksdale Juke Joint Blues Radio", "WROX 1450 AM", ["Delta Blues", "Film Score", "Gospel"], "Clarksdale Mississippi Juke Joint", "Ludwig Goransson", "Ludwig Goransson's Delta blues guitar, dobro, and supernatural score.", "Sinners Original Motion Picture Soundtrack", "Sinners Original Score Ludwig Goransson"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "barbie-2023", "Barbie", 2023, "Greta Gerwig", "Warner Bros.", "2023 Barbieland Disco & Pop", "Barbieland Beach Dance Party FM", "KBAR 100.1 FM", ["Pop", "Disco", "Film Score"], "Barbieland Dreamhouse / Venice Beach", "Barbie", "Billie Eilish, Dua Lipa, Ryan Gosling's I'm Just Ken, and Mark Ronson.", "Barbie The Album", "Barbie Original Motion Picture Score Mark Ronson"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "la-la-land", "La La Land", 2016, "Damien Chazelle", "Lionsgate", "2016 Los Angeles Modern Musical", "101 Freeway Traffic & Lighthouse Jazz", "KJZZ 88.1 FM", ["Jazz", "Musical", "Film Score"], "101 Freeway / The Lighthouse Cafe", "Sebastian Wilder", "Justin Hurwitz's City of Stars, Another Day of Sun, and Epilogue.", "La La Land Original Motion Picture Soundtrack", "La La Land Original Motion Picture Score"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "a-star-is-born-2018", "A Star Is Born", 2018, "Bradley Cooper", "Warner Bros.", "2018 Arena Country & Pop", "Greek Theatre Live Broadcast", "KCSN 88.5 FM", ["Pop", "Country Rock", "Acoustic"], "Greek Theatre Los Angeles", "Jackson Maine & Ally", "Lady Gaga and Bradley Cooper's Shallow, Always Remember Us This Way.", "A Star Is Born Soundtrack", "A Star Is Born Without Dialogue"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "challengers-2024", "Challengers", 2024, "Luca Guadagnino", "Amazon MGM Studios", "2024 High-BPM Tennis Techno", "New Rochelle Challenger Court PA", "WVIP 93.5 FM", ["Techno", "Electronic", "Rave"], "New Rochelle Tennis Club", "Trent Reznor & Atticus Ross", "Trent Reznor & Atticus Ross's relentless 90s Berlin rave and tennis score.", "Challengers Original Score Trent Reznor Atticus Ross", "Challengers Mixed by Boys Noize"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "saltburn-2023", "Saltburn", 2023, "Emerald Fennell", "Amazon MGM Studios", "2006 Oxford & Estate Indie Sleaze", "Saltburn Estate Midnight Dance FM", "BBC 6 MUSIC", ["Indie Sleaze", "Pop", "Electronic"], "Saltburn Estate Oxfordshire", "Oliver Quick", "Sophie Ellis-Bextor's Murder on the Dancefloor, MGMT, and Bloc Party.", "Saltburn Music From The Motion Picture", "Saltburn Original Score Anthony Willis"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "into-the-wild", "Into the Wild", 2007, "Sean Penn", "Paramount Vantage", "2007 Alaska Stampede Trail Folk", "Magic Bus 142 Shortwave Radio", "KUAC 89.9 FM", ["Folk Rock", "Acoustic", "Americana"], "Fairbanks Bus 142 / Slab City", "Eddie Vedder", "Eddie Vedder's acoustic folk soundtrack featuring Society and Guaranteed.", "Into the Wild Music For The Motion Picture Eddie Vedder", "Into the Wild Original Score Michael Brook"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "amelie-2001", "Amelie", 2001, "Jean-Pierre Jeunet", "UGC", "2001 Montmartre Accordion & Piano", "Cafe des 2 Moulins Paris Radio", "FIP 105.1 FM", ["Film Score", "French Waltz", "Minimalism"], "Montmartre / Canal Saint-Martin", "Yann Tiersen", "Yann Tiersen's Comptine d'un autre ete and La Valse d'Amelie.", "Amelie Original Soundtrack Yann Tiersen", "Good Bye Lenin Soundtrack Yann Tiersen"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "requiem-for-a-dream", "Requiem for a Dream", 2000, "Darren Aronofsky", "Artisan Entertainment", "2000 Coney Island String Quartet", "Tappy Tibbons Juice Infomercial TV", "WPIX 11", ["Film Score", "Minimalism", "Electronic"], "Brighton Beach / Coney Island", "Clint Mansell & Kronos Quartet", "Clint Mansell and the Kronos Quartet's Lux Aeterna.", "Requiem for a Dream Original Soundtrack Clint Mansell", "The Fountain Original Soundtrack Clint Mansell"),
    ("modern-pop-soundtracks", "Modern Cultural Phenomenon Soundtracks", "donnie-darko", "Donnie Darko", 2001, "Richard Kelly", "Newmarket Films", "1988 Middlesex Post-Punk", "1988 Middlesex Sparkle Motion FM", "WHFS 99.1 FM", ["Post-Punk", "New Wave", "Film Score"], "Middlesex Virginia / Cellar Door", "Frank the Rabbit", "Tears for Fears, Echo & the Bunnymen, Joy Division, and Gary Jules' Mad World.", "Donnie Darko Original Motion Picture Soundtrack", "Donnie Darko Original Score Michael Andrews"),
]


def run():
    conn = psycopg2.connect(DATABASE_URL)
    total_movies_added = 0
    total_cols_added = 0
    total_tracks_linked = 0

    for idx, item in enumerate(MOVIES, 1):
        (
            f_slug, f_name, g_slug, g_title, rel_year, director, studio, era,
            col1_title, freq, genres, location, dj_name, lore,
            itunes_term1, itunes_term2
        ) = item

        with conn.cursor() as cur:
            # 1. Franchise
            cur.execute("SELECT id FROM franchises WHERE slug = %s LIMIT 1;", (f_slug,))
            r = cur.fetchone()
            if r:
                f_id = r[0]
            else:
                cur.execute("INSERT INTO franchises (slug, name) VALUES (%s, %s) RETURNING id;", (f_slug, f_name))
                f_id = cur.fetchone()[0]

            # 2. Movie (games table)
            cur.execute("SELECT id FROM games WHERE slug = %s LIMIT 1;", (g_slug,))
            r = cur.fetchone()
            if r:
                g_id = r[0]
            else:
                cur.execute(
                    """
                    INSERT INTO games (franchise_id, slug, title, release_year, developer, publisher, platforms, era, summary)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;
                    """,
                    (f_id, g_slug, g_title, rel_year, director, studio, ["35mm Theatrical", "Blu-ray", "4K UHD", "Digital"], era, lore),
                )
                g_id = cur.fetchone()[0]
                total_movies_added += 1

            # 3. Two Collections per movie (Radio/Needle-Drop + Original Score)
            col_specs = [
                (f"{g_slug}-radio-ost", col1_title, "radio_station", freq, lore, itunes_term1),
                (f"{g_slug}-original-score", f"{g_title} — Original Motion Picture Score", "ost", "OST ARCHIVE", f"Complete soundtrack and score cues from {g_title} ({rel_year}).", itunes_term2),
            ]

            for col_idx, (c_slug, c_title, c_type, c_freq, c_lore, search_term) in enumerate(col_specs):
                cur.execute("SELECT id FROM audio_collections WHERE slug = %s LIMIT 1;", (c_slug,))
                r = cur.fetchone()
                if r:
                    c_id = r[0]
                else:
                    cur.execute(
                        """
                        INSERT INTO audio_collections (game_id, slug, title, collection_type, frequency_mhz, genre_tags, in_universe_location, lore_description)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;
                        """,
                        (g_id, c_slug, c_title, c_type, c_freq, genres, location, c_lore),
                    )
                    c_id = cur.fetchone()[0]
                    total_cols_added += 1

                if col_idx == 0 and dj_name:
                    dj_slug = slugify(dj_name)
                    cur.execute("SELECT id FROM entities WHERE slug = %s LIMIT 1;", (dj_slug,))
                    dr = cur.fetchone()
                    if dr:
                        dj_id = dr[0]
                    else:
                        cur.execute("INSERT INTO entities (slug, name, entity_type) VALUES (%s, %s, 'fictional_dj') RETURNING id;", (dj_slug, dj_name))
                        dj_id = cur.fetchone()[0]
                    cur.execute(
                        """
                        INSERT INTO collection_hosts (collection_id, dj_entity_id, role_notes)
                        SELECT %s, %s, 'Featured Curator / Composer'
                        WHERE NOT EXISTS (SELECT 1 FROM collection_hosts WHERE collection_id = %s AND dj_entity_id = %s);
                        """,
                        (c_id, dj_id, c_id, dj_id),
                    )

                # Skip API fetch if collection already has tracks
                cur.execute("SELECT COUNT(*) FROM collection_tracks WHERE collection_id = %s;", (c_id,))
                if cur.fetchone()[0] > 0:
                    continue

                api_tracks = fetch_itunes_album_tracks(search_term, max_tracks=12)
                for order_num, tr in enumerate(api_tracks, 1):
                    t_title = (tr.get("trackName") or "").strip()
                    a_name = (tr.get("artistName") or dj_name or "Various Artists").strip()
                    if not t_title:
                        continue
                    apple_id = str(tr["trackId"]) if tr.get("trackId") else None
                    dur_ms = int(tr["trackTimeMillis"]) if tr.get("trackTimeMillis") else None
                    tr_year = int(tr["releaseDate"][:4]) if tr.get("releaseDate") else rel_year

                    a_slug = slugify(a_name)
                    cur.execute("SELECT id FROM entities WHERE slug = %s LIMIT 1;", (a_slug,))
                    ar = cur.fetchone()
                    if ar:
                        a_id = ar[0]
                    else:
                        cur.execute("INSERT INTO entities (slug, name, entity_type) VALUES (%s, %s, 'artist') RETURNING id;", (a_slug, a_name))
                        a_id = cur.fetchone()[0]

                    t_slug = slugify(f"{t_title}-{a_name}")[:180]
                    cur.execute("SELECT id FROM tracks WHERE slug = %s LIMIT 1;", (t_slug,))
                    tr_row = cur.fetchone()
                    if tr_row:
                        t_id = tr_row[0]
                    else:
                        cur.execute(
                            """
                            INSERT INTO tracks (slug, title, primary_artist_id, release_year, duration_ms, apple_music_track_id)
                            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id;
                            """,
                            (t_slug, t_title[:240], a_id, tr_year, dur_ms, apple_id),
                        )
                        t_id = cur.fetchone()[0]

                    cur.execute(
                        """
                        INSERT INTO collection_tracks (collection_id, track_id, track_order, in_game_context)
                        SELECT %s, %s, %s, %s
                        WHERE NOT EXISTS (SELECT 1 FROM collection_tracks WHERE collection_id = %s AND track_id = %s);
                        """,
                        (c_id, t_id, order_num, f"Featured in {g_title} ({rel_year}) — {location}", c_id, t_id),
                    )
                    total_tracks_linked += cur.rowcount

                time.sleep(0.25)

        conn.commit()
        if idx % 10 == 0 or idx == len(MOVIES):
            print(f"[{idx}/{len(MOVIES)}] movies_added={total_movies_added} cols_added={total_cols_added} tracks_linked={total_tracks_linked}", flush=True)

    # 4. Populate physical_releases with Amazon affiliate tag for ALL movies
    inserted_rel = 0
    with conn.cursor() as cur:
        cur.execute("""
            SELECT g.id, g.title, g.release_year, MIN(ac.id) AS collection_id
            FROM games g
            JOIN audio_collections ac ON ac.game_id = g.id
            GROUP BY g.id, g.title, g.release_year
            ORDER BY g.id;
        """)
        for g_id, g_title, rel_year, col_id in cur.fetchall():
            for fmt, label, suffix in [
                ("Vinyl LP", "Official Soundtrack Vinyl Edition", "LP"),
                ("CD Box Set", "Original Motion Picture Soundtrack CD", "CD"),
            ]:
                url = amz_url(f"{g_title} {rel_year or ''} Official Motion Picture Soundtrack {fmt}", "popular")
                cur.execute(
                    """
                    INSERT INTO physical_releases (game_id, collection_id, format, label, catalog_number, release_year, affiliate_url)
                    SELECT %s, %s, %s, %s, %s, %s, %s
                    WHERE NOT EXISTS (SELECT 1 FROM physical_releases WHERE game_id = %s AND format = %s);
                    """,
                    (g_id, col_id, fmt, label, f"MRDB-{g_id:03d}-{suffix}", rel_year, url, g_id, fmt),
                )
                inserted_rel += cur.rowcount

    conn.commit()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT
              (SELECT COUNT(*) FROM games) AS movies,
              (SELECT COUNT(*) FROM audio_collections) AS collections,
              (SELECT COUNT(*) FROM tracks) AS tracks,
              (SELECT COUNT(*) FROM entities) AS entities,
              (SELECT COUNT(*) FROM physical_releases) AS physical_releases;
        """)
        print("FINAL MOVIERADIODB COUNTS:", cur.fetchone(), f"(new physical_releases={inserted_rel}, tag={AMAZON_TAG})")
    conn.close()


if __name__ == "__main__":
    run()
