# Bilibili Bangumi Format IDs (yt-dlp)

Source: tested session on ep733323 (凡人风起天南重制版)

## Format ID Map

### Video Streams

| ID | Resolution | Codec | Bitrate | Size (est.) | Notes |
|---|---|---|---|---|---|
| **100050** | 1920x1080 | H.264 (avc1.640032) | 1458k | ~183MB | **Best compatibility** |
| **100113** | 1920x1080 | HEVC (hev1.1.6.L150) | 674k | ~85MB | Best quality/size |
| **100026** | 1920x1080 | AV1 (av01.0.08M.08) | 485k | ~61MB | Smallest 1080p |
| 100048 | 1280x720 | H.264 (avc1.640028) | 863k | ~108MB | |
| 100111 | 1280x720 | HEVC | 322k | ~40MB | |
| 100024 | 1280x720 | AV1 | 273k | ~34MB | |
| 100047 | 852x480 | H.264 | 464k | ~58MB | |
| 100110 | 852x480 | HEVC | 206k | ~26MB | |
| 100023 | 852x480 | AV1 | 238k | ~30MB | |
| 100046 | 640x360 | H.264 | 259k | ~32MB | |
| 100109 | 640x360 | HEVC | 143k | ~18MB | |
| 100022 | 640x360 | AV1 | 182k | ~23MB | |

### Audio Streams

| ID | Codec | Bitrate | Size (est.) |
|---|---|---|---|
| **30280** | m4a (AAC) | 198k | ~25MB |
| 30232 | m4a (AAC) | 106k | ~13MB |
| 30216 | m4a (AAC) | 47k | ~6MB |

## PreDownload Check

Before downloading, verify user's auth level with `-F`:

- **No cookies**: Only 360p/480p available
- **Login cookies** (non-premium): Unlocks 720p + 1080p (but NOT 4K or 高码率)
- **Premium cookies**: Unlocks 4K超高清 + 1080P高码率 + HDR

## Output

All downloads go to: `C:\Users\86158\Downloads\%(title)s.%(ext)s`
Merged into single mp4 via `--merge-output-format mp4`.
