export interface CuratedHub {
  slug: string;
  eyebrow: string;
  title: string;
  subtitle: string;
  seoDescription: string;
  genreTags: string[];
  platforms?: string[];
  yearMin?: number;
  yearMax?: number;
}

export const CURATED_HUBS: CuratedHub[] = [
  {
    slug: "80s-synth-film-scores",
    eyebrow: "ERA & MOOD HUB • ANALOG NEON CINEMA",
    title: "80s Synth, New Wave & Neon Film Scores",
    subtitle: "Analog arpeggios, gated-reverb drums, and iconic 1980s new wave needle-drops from midnight cult classics and sci-fi thrillers.",
    seoDescription: "Explore 80s synth film scores, new wave movie soundtracks, and retro electronic cinema radio stations with full tracklists.",
    genreTags: ["Electronic", "80s Pop", "New Wave", "Pop"],
    platforms: ["4K UHD", "Blu-ray", "VHS", "35mm Theatrical"],
    yearMin: 1980,
    yearMax: 1989,
  },
  {
    slug: "late-night-noir-jazz",
    eyebrow: "ERA & MOOD HUB • RAINY MIDNIGHT SCREENINGS",
    title: "Late-Night Neo-Noir, Ambient & Midnight Jazz Scores",
    subtitle: "Smoky brass motifs, minimalist piano, and rain-soaked ambient film scores ideal for late-night focus and winding down.",
    seoDescription: "Browse late-night neo-noir, ambient, jazz, and minimalist movie scores and fictional cinema radio stations.",
    genreTags: ["Ambient", "Jazz", "Minimalism", "Avant-Garde"],
    platforms: ["4K UHD", "Blu-ray", "35mm Theatrical"],
  },
  {
    slug: "90s-needle-drop-cinema",
    eyebrow: "ERA & MOOD HUB • 1990s SOUNDTRACK GOLDEN AGE",
    title: "90s Indie, Classic Rock & Cult Needle-Drop Soundtracks",
    subtitle: "Unforgettable 1990s cinema radio stations, alternative rock needle-drops, and hip-hop soundtrack compilations.",
    seoDescription: "Complete archive of 90s movie soundtracks, indie and classic rock needle-drops, and in-universe film radio dials.",
    genreTags: ["Classic Rock", "Alternative Rock", "Hip-Hop", "Funk"],
    platforms: ["4K UHD", "Blu-ray", "DVD", "35mm Theatrical"],
    yearMin: 1990,
    yearMax: 1999,
  },
  {
    slug: "70s-soul-funk-cinema",
    eyebrow: "ERA & MOOD HUB • ANALOG GROOVE & GRINDHOUSE",
    title: "70s Soul, Funk & Classic Rock Cinema Radio",
    subtitle: "Crate-digger soul cuts, heavy funk horn sections, and 1970s FM radio broadcasts straight off 35mm film reels.",
    seoDescription: "Discover 70s soul, funk, and classic rock film soundtracks and fictional movie radio stations.",
    genreTags: ["Soul", "Funk", "Classic Rock", "Jazz"],
    platforms: ["35mm Theatrical", "Blu-ray", "4K UHD"],
    yearMin: 1970,
    yearMax: 1979,
  },
  {
    slug: "epic-symphonic-scores",
    eyebrow: "ERA & MOOD HUB • GRAND ORCHESTRAL CINEMA",
    title: "Epic Symphonic & Choral Motion Picture Scores",
    subtitle: "Towering orchestral themes, classical compositions, and choral film scores mastered for 70mm and IMAX theaters.",
    seoDescription: "Browse epic orchestral, choral, and classical motion picture scores with composer credits and vinyl releases.",
    genreTags: ["Film Score", "Orchestral", "Choral", "Classical"],
    platforms: ["4K UHD", "Blu-ray", "70mm IMAX"],
  },
  {
    slug: "industrial-cyber-thrillers",
    eyebrow: "ERA & MOOD HUB • DARK SCI-FI & TECHNO-THRILLERS",
    title: "Industrial, Electronic & Dark Sci-Fi Thriller Scores",
    subtitle: "Metallic percussion, sub-bass drones, and avant-garde electronic film scores from dystopian sci-fi and cyber-thrillers.",
    seoDescription: "Explore industrial, electronic, and avant-garde sci-fi thriller movie scores and soundtracks.",
    genreTags: ["Industrial", "Electronic", "Avant-Garde", "Minimalism"],
    platforms: ["4K UHD", "Blu-ray", "Digital"],
  },
];

export function getHubBySlug(slug: string): CuratedHub | undefined {
  return CURATED_HUBS.find((h) => h.slug === slug);
}
