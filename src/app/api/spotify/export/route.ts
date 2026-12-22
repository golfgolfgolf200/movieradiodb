import { NextRequest, NextResponse } from "next/server";
import { pool } from "@/lib/db";

export async function POST(req: NextRequest) {
  const accessToken = req.cookies.get("sp_access_token")?.value;
  if (!accessToken) {
    return NextResponse.json({ needsAuth: true }, { status: 401 });
  }

  const body = (await req.json().catch(() => ({}))) as { stationSlug?: string };
  const stationSlug = (body.stationSlug || "").trim();
  if (!/^[a-z0-9-]+$/.test(stationSlug)) {
    return NextResponse.json({ error: "Invalid station slug" }, { status: 400 });
  }

  const stRes = await pool.query(
    `SELECT ac.id, ac.title, g.title AS game_title
     FROM audio_collections ac JOIN games g ON g.id = ac.game_id
     WHERE ac.slug = $1 LIMIT 1`,
    [stationSlug]
  );
  if (stRes.rows.length === 0) {
    return NextResponse.json({ error: "Station not found" }, { status: 404 });
  }
  const station = stRes.rows[0];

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
  for (const row of tracksRes.rows) {
    if (row.spotify_track_id && /^[A-Za-z0-9]{22}$/.test(row.spotify_track_id)) {
      uris.push(`spotify:track:${row.spotify_track_id}`);
      continue;
    }

    const q = `track:${row.title}${row.artist_name ? ` artist:${row.artist_name}` : ""}`;
    try {
      const sRes = await fetch(
        `https://api.spotify.com/v1/search?${new URLSearchParams({ q, type: "track", limit: "1" })}`,
        { headers: { Authorization: `Bearer ${accessToken}` } }
      );
      if (sRes.ok) {
        const sData = (await sRes.json()) as { tracks?: { items?: Array<{ id: string; uri: string }> } };
        const hit = sData.tracks?.items?.[0];
        if (hit?.uri) {
          uris.push(hit.uri);
          if (hit.id && /^[A-Za-z0-9]{22}$/.test(hit.id)) {
            pool.query("UPDATE tracks SET spotify_track_id = $1 WHERE id = $2 AND spotify_track_id IS NULL", [
              hit.id,
              row.track_id,
            ]).catch(() => {});
          }
        }
      } else if (sRes.status === 401) {
        return NextResponse.json({ needsAuth: true }, { status: 401 });
      }
    } catch {
      // Skip individual search failures gracefully
    }
  }

  const createPayload = JSON.stringify({
    name: `${station.title} — ${station.game_title}`,
    description: `Listen in interactive radio mode with DJ liner notes & previews at https://movieradiodb.com/station/${stationSlug} (${uris.length} tracks matched)`,
    public: false,
  });

  let createRes = await fetch("https://api.spotify.com/v1/me/playlists", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
    },
    body: createPayload,
  });

  if (createRes.status === 401) {
    return NextResponse.json({ needsAuth: true }, { status: 401 });
  }

  if (!createRes.ok) {
    const errText = await createRes.text().catch(() => "");
    return NextResponse.json(
      { error: `Spotify playlist error (${createRes.status}): ${errText.slice(0, 140) || "Request rejected"}` },
      { status: 502 }
    );
  }

  const playlist = (await createRes.json()) as { id: string; external_urls: { spotify: string } };
  if (uris.length > 0) {
    let addRes = await fetch(`https://api.spotify.com/v1/playlists/${encodeURIComponent(playlist.id)}/items`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ uris }),
    });
    if (addRes.status === 404 || addRes.status === 405) {
      addRes = await fetch(`https://api.spotify.com/v1/playlists/${encodeURIComponent(playlist.id)}/tracks`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ uris }),
      });
    }
  }

  return NextResponse.json({
    playlistUrl: playlist.external_urls.spotify,
    matchedCount: uris.length,
    totalCount: tracksRes.rows.length,
  });
}
