export interface CommerceLinks {
  amazonUrl: string;
  amazonGameUrl: string;
  ebayUrl: string;
  discogsUrl: string;
  appleMusicUrl: string;
  hasAmazonTag: boolean;
  hasEbayTag: boolean;
  hasAppleTag: boolean;
}

const DEFAULT_AMAZON_TAG = "movieradiodb-20";

export function getAmazonPartnerTag(): string {
  return (
    process.env.AMAZON_PARTNER_TAG ||
    process.env.NEXT_PUBLIC_AMAZON_PARTNER_TAG ||
    DEFAULT_AMAZON_TAG
  ).trim();
}

export function buildCommerceLinks(query: string, department: string = "popular"): CommerceLinks {
  const cleanQuery = query.trim();
  const amazonTag = getAmazonPartnerTag();
  const ebayCampId = (process.env.EBAY_CAMPAIGN_ID || "").trim();
  const appleToken = (process.env.APPLE_AFFILIATE_TOKEN || "").trim();
  const discogsWrapper = (process.env.DISCOGS_AFFILIATE_WRAPPER || "").trim();

  const amazonParams = new URLSearchParams({ k: cleanQuery });
  if (department) amazonParams.set("i", department);
  if (amazonTag) amazonParams.set("tag", amazonTag);

  const gameParams = new URLSearchParams({
    k: cleanQuery.replace(/\b(soundtrack|vinyl|ost)\b/gi, "").trim() || cleanQuery,
    i: "movies-tv",
  });
  if (amazonTag) gameParams.set("tag", amazonTag);

  const ebayParams = new URLSearchParams({
    _nkw: cleanQuery,
    _sacat: "176985",
  });
  if (ebayCampId) {
    ebayParams.set("mkcid", "1");
    ebayParams.set("mkrid", "711-53200-19255-0");
    ebayParams.set("siteid", "0");
    ebayParams.set("campid", ebayCampId);
    ebayParams.set("toolid", "10001");
  }

  const discogsParams = new URLSearchParams({
    q: cleanQuery,
    type: "release",
  });
  const rawDiscogsUrl = `https://www.discogs.com/search/?${discogsParams.toString()}`;
  const discogsUrl = discogsWrapper
    ? `${discogsWrapper}${encodeURIComponent(rawDiscogsUrl)}`
    : rawDiscogsUrl;

  const appleParams = new URLSearchParams({ term: cleanQuery });
  if (appleToken) appleParams.set("at", appleToken);

  return {
    amazonUrl: `https://www.amazon.com/s?${amazonParams.toString()}`,
    amazonGameUrl: `https://www.amazon.com/s?${gameParams.toString()}`,
    ebayUrl: `https://www.ebay.com/sch/i.html?${ebayParams.toString()}`,
    discogsUrl,
    appleMusicUrl: `https://music.apple.com/us/search?${appleParams.toString()}`,
    hasAmazonTag: Boolean(amazonTag),
    hasEbayTag: Boolean(ebayCampId),
    hasAppleTag: Boolean(appleToken),
  };
}

export function buildDiscogsReleaseUrl(discogsReleaseId?: number | null, fallbackQuery?: string): string {
  const discogsWrapper = (process.env.DISCOGS_AFFILIATE_WRAPPER || "").trim();
  const rawUrl = discogsReleaseId
    ? `https://www.discogs.com/release/${discogsReleaseId}`
    : `https://www.discogs.com/search/?${new URLSearchParams({
        q: (fallbackQuery || "").trim(),
        type: "release",
      }).toString()}`;

  return discogsWrapper ? `${discogsWrapper}${encodeURIComponent(rawUrl)}` : rawUrl;
}

export function tagExistingAffiliateUrl(rawUrl: string, fallbackQuery: string): string {
  const amazonTag = getAmazonPartnerTag();
  const ebayCampId = (process.env.EBAY_CAMPAIGN_ID || "").trim();
  const discogsWrapper = (process.env.DISCOGS_AFFILIATE_WRAPPER || "").trim();

  try {
    const parsed = new URL(rawUrl);
    if (parsed.hostname.includes("amazon.com")) {
      if (amazonTag) parsed.searchParams.set("tag", amazonTag);
      return parsed.toString();
    }
    if (parsed.hostname.includes("ebay.com")) {
      if (ebayCampId) {
        parsed.searchParams.set("mkcid", "1");
        parsed.searchParams.set("mkrid", "711-53200-19255-0");
        parsed.searchParams.set("siteid", "0");
        parsed.searchParams.set("campid", ebayCampId);
        parsed.searchParams.set("toolid", "10001");
      }
      return parsed.toString();
    }
    if (parsed.hostname.includes("discogs.com")) {
      return discogsWrapper
        ? `${discogsWrapper}${encodeURIComponent(parsed.toString())}`
        : parsed.toString();
    }
    return rawUrl;
  } catch {
    return buildCommerceLinks(fallbackQuery).amazonUrl;
  }
}
