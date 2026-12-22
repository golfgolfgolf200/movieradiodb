import { NextRequest, NextResponse } from "next/server";
import { pool } from "@/lib/db";

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function POST(req: NextRequest) {
  const authHeader = req.headers.get("authorization") || "";
  const bearerToken = authHeader.startsWith("Bearer ") ? authHeader.slice(7).trim() : "";
  const accessToken = bearerToken || req.cookies.get("sp_access_token")?.value;
  if (!accessToken) {
    return NextResponse.json({ needsAuth: true, loginUrl: "/api/spotify/login?returnTo=/" }, { status: 401 });
  }

  const body = (await req.json().catch(() => ({}))) as {
    limit?: number;
    stationSlug?: string;
    uploadCover?: boolean;
    skipSearch?: boolean;
  };
  const limit = Math.min(Math.max(Number(body.limit) || 10, 1), 25);
  const uploadCover = body.uploadCover !== false;
  const skipSearch = body.skipSearch === true;

  const query: { text: string; values: (string | number | boolean)[] } = body.stationSlug
    ? {
        text: `SELECT ac.id, ac.slug, ac.title, ac.collection_type, g.title AS game_title
               FROM audio_collections ac JOIN games g ON g.id = ac.game_id
               WHERE ac.slug = $1 LIMIT 1`,
        values: [body.stationSlug.trim()],
      }
    : {
        text: `SELECT ac.id, ac.slug, ac.title, ac.collection_type, g.title AS game_title,
                      COUNT(ct.track_id) AS track_count
               FROM audio_collections ac
               JOIN games g ON g.id = ac.game_id
               JOIN collection_tracks ct ON ct.collection_id = ac.id
               JOIN tracks t ON t.id = ct.track_id
               WHERE ac.official_spotify_playlist_id IS NULL
               GROUP BY ac.id, ac.slug, ac.title, ac.collection_type, g.title
               HAVING COUNT(ct.track_id) FILTER (WHERE NOT $2 OR t.spotify_track_id IS NOT NULL) >= 3
               ORDER BY COUNT(ct.track_id) DESC
               LIMIT $1`,
        values: [limit, skipSearch],
      };

  const colsRes = await pool.query(query.text, query.values);
  const results: Array<{
    slug: string;
    title: string;
    playlistUrl?: string;
    matched?: number;
    total?: number;
    coverUploaded?: boolean;
    error?: string;
  }> = [];

  for (const station of colsRes.rows) {
    const tracksRes = await pool.query(
      `SELECT t.id AS track_id, t.title, t.spotify_track_id, e.name AS artist_name
       FROM collection_tracks ct
       JOIN tracks t ON t.id = ct.track_id
       LEFT JOIN entities e ON e.id = t.primary_artist_id
       WHERE ct.collection_id = $1
       ORDER BY ct.track_order ASC, t.id ASC
       LIMIT 100`,
      [station.id]
    );

    const uris: string[] = [];
    let rateLimited = false;

    for (const row of tracksRes.rows) {
      if (row.spotify_track_id && /^[A-Za-z0-9]{22}$/.test(row.spotify_track_id)) {
        uris.push(`spotify:track:${row.spotify_track_id}`);
        continue;
      }
      if (skipSearch) continue;
      const q = `track:${row.title}${row.artist_name ? ` artist:${row.artist_name}` : ""}`;
      try {
        const sRes = await fetch(
          `https://api.spotify.com/v1/search?${new URLSearchParams({ q, type: "track", limit: "1" })}`,
          { headers: { Authorization: `Bearer ${accessToken}` }, signal: AbortSignal.timeout(8000) }
        );
        if (sRes.ok) {
          const sData = (await sRes.json()) as { tracks?: { items?: Array<{ id: string; uri: string }> } };
          const hit = sData.tracks?.items?.[0];
          if (hit?.uri) {
            uris.push(hit.uri);
            if (hit.id && /^[A-Za-z0-9]{22}$/.test(hit.id)) {
              await pool
                .query("UPDATE tracks SET spotify_track_id = $1 WHERE id = $2 AND spotify_track_id IS NULL", [hit.id, row.track_id])
                .catch(() => {});
            }
          }
        } else if (sRes.status === 401) {
          return NextResponse.json({ needsAuth: true, error: "Spotify token expired (401)" }, { status: 401 });
        } else if (sRes.status === 429) {
          const retryAfter = Number(sRes.headers.get("Retry-After") || "5");
          if (retryAfter > 5) { rateLimited = true; break; }
          await sleep(retryAfter * 1000);
        }
        await sleep(250);
      } catch {}
    }

    if (rateLimited) {
      results.push({ slug: station.slug, title: station.title, error: "Spotify API 429 rate-limited search; stopping batch cleanly" });
      break;
    }
    if (uris.length < 3) {
      results.push({ slug: station.slug, title: station.title, error: `Only ${uris.length}/${tracksRes.rows.length} tracks matched on Spotify; skipped` });
      continue;
    }

    const suffix = station.collection_type === "radio_station" ? "Complete Original Radio Tracklist" : "Complete Original Soundtrack";
    const baseTitle = station.title.toLowerCase().includes(station.game_title.toLowerCase()) ? station.title : `${station.title} — ${station.game_title}`;
    const fullTitle = `${baseTitle} (${suffix})`;
    const playlistName = fullTitle.length <= 100 ? fullTitle : baseTitle.slice(0, 100);
    const description = `Listen in radio mode with scene notes & previews: https://movieradiodb.com/station/${station.slug} • 24/7 synthwave radio at HartAvenue.tech`.slice(0, 300);

    const createRes = await fetch("https://api.spotify.com/v1/me/playlists", {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
      body: JSON.stringify({ name: playlistName, description, public: true }),
      signal: AbortSignal.timeout(10000),
    });

    if (!createRes.ok) {
      const errText = await createRes.text().catch(() => "");
      results.push({ slug: station.slug, title: playlistName, error: `Create failed (${createRes.status}): ${errText.slice(0, 120)}` });
      if (createRes.status === 401 || createRes.status === 429) break;
      continue;
    }

    const playlist = (await createRes.json()) as { id: string; external_urls: { spotify: string } };
    let addRes = await fetch(`https://api.spotify.com/v1/playlists/${encodeURIComponent(playlist.id)}/items`, {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
      body: JSON.stringify({ uris }),
      signal: AbortSignal.timeout(10000),
    });
    if (addRes.status === 404 || addRes.status === 405) {
      addRes = await fetch(`https://api.spotify.com/v1/playlists/${encodeURIComponent(playlist.id)}/tracks`, {
        method: "POST",
        headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
        body: JSON.stringify({ uris }),
        signal: AbortSignal.timeout(10000),
      });
    }

    let coverUploaded = false;
    if (uploadCover) {
      try {
        const covRes = await fetch(`http://127.0.0.1:3015/api/spotify/cover/${encodeURIComponent(station.slug)}`, { signal: AbortSignal.timeout(10000) });
        if (covRes.ok) {
          const jpgBuf = Buffer.from(await covRes.arrayBuffer());
          if (jpgBuf.length < 250_000) {
            const upRes = await fetch(`https://api.spotify.com/v1/playlists/${encodeURIComponent(playlist.id)}/images`, {
              method: "PUT",
              headers: { Authorization: `Bearer ${accessToken}`, "Content-Type": "image/jpeg" },
              body: jpgBuf.toString("base64"),
              signal: AbortSignal.timeout(10000),
            });
            coverUploaded = upRes.ok;
          }
        }
      } catch {}
    }

    await pool.query("UPDATE audio_collections SET official_spotify_playlist_id = $1 WHERE id = $2", [playlist.id, station.id]);
    results.push({ slug: station.slug, title: playlistName, playlistUrl: playlist.external_urls.spotify, matched: uris.length, total: tracksRes.rows.length, coverUploaded });
    await sleep(1000);
  }

  return NextResponse.json({ publishedCount: results.filter((r) => r.playlistUrl).length, results });
}
