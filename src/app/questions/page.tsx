import type { Metadata } from "next";
import Link from "next/link";
import { EditorialQuestionDesk } from "@/components/EditorialQuestionDesk";

export const metadata: Metadata = {
  title: "Movie Radio & Soundtrack FAQ",
  description: "Answers to common questions about how fictional movie radio stations are curated, why theatrical needle-drops sometimes differ from official soundtrack albums, how diegetic broadcasts differ from original film scores, and how to submit archive corrections.",
  robots: { index: true, follow: true },
  alternates: { canonical: "https://movieradiodb.com/questions" },
  openGraph: {
    title: "Movie Radio & Soundtrack FAQ | MovieRadioDB",
    description: "Answers to common questions about how fictional movie radio stations are curated, why theatrical needle-drops sometimes differ from official soundtrack albums, how diegetic broadcasts differ from original film scores, and how to submit archive corrections.",
    url: "https://movieradiodb.com/questions",
    type: "website",
  },
};

const FAQ_ITEMS = [
  {
    q: 'How do fictional movie radio stations shape cinema storytelling?',
    a: "Diegetic radio broadcasts anchor a film's era, geography, and tone from inside the scene. Classic examples include K-Billy's Super Sounds of the Seventies in Quentin Tarantino's Reservoir Dogs (1992), Wolfman Jack's late-night broadcast in George Lucas's American Graffiti (1973), Mister Señor Love Daddy on We Love Radio in Spike Lee's Do the Right Thing (1989), and the desert broadcast of KOW in Vanishing Point (1971).",
  },
  {
    q: 'Why do soundtrack albums sometimes omit songs heard in the theatrical cut of a movie?',
    a: "Securing synchronization rights to play a song inside a film is negotiated separately from mechanical and master rights to sell that recording on a commercial soundtrack LP or streaming album. When an artist's label or publisher declines soundtrack inclusion—or licensing fees exceed the album budget—needle-drop cues appear in the film and end credits without appearing on the official OST.",
  },
  {
    q: 'What is the difference between a Diegetic Movie Radio Station, a Needle-Drop Soundtrack, and an Original Score?',
    a: "A Diegetic Movie Radio Station is an on-screen or in-world broadcast heard by the characters themselves, complete with DJ patter, station jingles, and period songs. A Needle-Drop Soundtrack curates pre-existing commercial recordings to underscore key scenes, while an Original Motion Picture Score is composed specifically for the film's dramatic cues.",
  },
  {
    q: 'Does MovieRadioDB stream or host downloadable MP3 or movie-rip audio files?',
    a: 'No. Under our Zero-Audio Metadata Policy, MovieRadioDB never hosts, streams, or distributes copyrighted audio files or extracted film audio. Every page provides factual discographical metadata, scene context, and direct links to licensed streaming platforms (Spotify, Apple Music) and physical vinyl/CD releases.',
  },
  {
    q: "How are movie scene cues ('Heard It In-Film') verified?",
    a: "Our Scene Finder maps individual songs and DJ segments to the exact sequence, needle-drop transition, or end-title crawl where they occur—such as Stealers Wheel's 'Stuck in the Middle with You' on K-Billy in Reservoir Dogs or Dick Dale's 'Misirlou' opening Pulp Fiction. Each entry is cross-checked against theatrical credits and cue sheets.",
  },
  {
    q: 'How can I export a movie radio station or soundtrack to Spotify or Apple Music?',
    a: 'Open any station or soundtrack page on MovieRadioDB and use the export controls above the tracklist to launch or save matched tracks directly on Spotify or Apple Music without sharing account credentials.',
  }
];

export default function QuestionsPage() {
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "FAQPage",
        "@id": "https://movieradiodb.com/questions#faq",
        url: "https://movieradiodb.com/questions",
        mainEntity: FAQ_ITEMS.map((item) => ({
          "@type": "Question",
          name: item.q,
          acceptedAnswer: {
            "@type": "Answer",
            text: item.a,
          },
        })),
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Archive", item: "https://movieradiodb.com/" },
          { "@type": "ListItem", position: 2, name: "FAQ & Editorial Desk", item: "https://movieradiodb.com/questions" },
        ],
      },
    ],
  };

  return (
    <main className="mx-auto max-w-4xl px-4 sm:px-6 lg:px-8 py-12 text-zinc-200 space-y-12">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }}
      />
      <div className="space-y-3">
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; Home
        </Link>
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          Movie Radio & Soundtrack FAQ
        </h1>
        <p className="text-zinc-400 max-w-2xl leading-relaxed">
          Answers to common questions about how fictional movie radio stations are curated, why theatrical needle-drops sometimes differ from official soundtrack albums, how diegetic broadcasts differ from original film scores, and how to submit archive corrections.
        </p>
      </div>

      <section className="space-y-4">
        {FAQ_ITEMS.map((item, idx) => (
          <article
            key={idx}
            className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-2"
          >
            <h2 className="text-lg font-semibold text-zinc-100">{item.q}</h2>
            <p className="text-sm text-zinc-400 leading-relaxed">{item.a}</p>
          </article>
        ))}
      </section>

      <EditorialQuestionDesk />
    </main>
  );
}
