import { STUDIO_MEDIA_CAPS_DEV, type StudioConfig } from '@studio-kit/contracts';

/** Development values. Everything marked [PENDIENTE] in the master spec is decided by MCE in Business. */
export const harnessConfig: StudioConfig = {
  enabled: true,
  caps: { ...STUDIO_MEDIA_CAPS_DEV },
  engine: {
    defaultMaxSeconds: {
      probe: 120,
      thumbnail: 120,
      extract_audio: 300,
      transcribe: 900,
      transcribe_local: 1800,
      rough_cut: 300,
      render_reel: 900,
    },
    maxAttempts: 3,
    queueAllowanceSeconds: 600,
    deadlineGraceSeconds: 120,
    startTimeoutSeconds: 120,
    heartbeatTimeoutSeconds: 60,
    cancelTimeoutSeconds: 120,
  },
  publishing: { approvalTtlHours: 72, allowSelfApproval: true },
  pollIntervalMs: 3000,
  signedUrlTtlSeconds: 300,
  features: { aiDrafts: false, reels: false, publishing: false, zipDownload: false, versions: false },
};
