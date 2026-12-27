/**
 * Instagram output limits enforced at EXPORT and before PUBLISHING (deterministic QC).
 * Contract v1.0.0 (2026-12-16). Source: Meta's official content-publishing and IG User Media
 * reference, read 2026-12-16. Meta changes these: keep them in ONE place and re-check before P1.
 */
export const INSTAGRAM_LIMITS = {
  /** Planning number for API-published posts in a rolling 24 h window (Meta's docs show 50 and 100; use 50). */
  postsPer24h: 50,
  containersPer24h: 400,
  containerTtlHours: 24,
  captionMaxChars: 2200,
  hashtagsMax: 30,
  carousel: { minItems: 2, maxItems: 20 },
  feedImage: { contentTypes: ['image/jpeg'], maxBytes: 8 * 1024 * 1024, minWidth: 320, maxWidth: 1440, minAspect: 4 / 5, maxAspect: 1.91 },
  storyImage: { contentTypes: ['image/jpeg'], maxBytes: 8 * 1024 * 1024, recommendedAspect: 9 / 16 },
  reel: {
    containers: ['video/mp4', 'video/quicktime'],
    videoCodecs: ['h264', 'hevc'],
    audio: { codec: 'aac', maxSampleRateHz: 48000, maxBitrateKbps: 128 },
    fps: { min: 23, max: 60 },
    maxWidth: 1920,
    maxVideoBitrateMbps: 25,
    durationMs: { min: 3_000, max: 15 * 60_000 },
    maxBytes: 300 * 1024 * 1024,
    recommendedAspect: 9 / 16,
    /** moov atom at the front (faststart), progressive, closed GOP, 4:2:0, no edit lists. */
    faststart: true,
  },
  storyVideo: { durationMs: { min: 3_000, max: 60_000 }, maxBytes: 100 * 1024 * 1024 },
  reelCover: { contentTypes: ['image/jpeg'], maxBytes: 8 * 1024 * 1024 },
  /** Not available through the API: stickers (link, poll, location...), music, filters, collaborators on stories. */
  unsupportedViaApi: ['story_stickers', 'music', 'filters', 'story_collaborators'],
} as const;
