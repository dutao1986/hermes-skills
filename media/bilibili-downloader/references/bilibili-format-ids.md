# Bilibili Format IDs (yt-dlp)

Source: tested on ep733323 (凡人风起天南重制版)

## Video Streams

| ID | Resolution | Codec | Bitrate | Size (est.) | Notes |
|---|---|---|---|---|---|
| **100050** | 1920x1080 | H.264 | 1458k | ~183MB | Best compatibility |
| **100113** | 1920x1080 | HEVC | 674k | ~85MB | Best quality/size |
| **100026** | 1920x1080 | AV1 | 485k | ~61MB | Smallest 1080p |
| 100048 | 1280x720 | H.264 | 863k | ~108MB | |
| 100111 | 1280x720 | HEVC | 322k | ~40MB | |
| 100024 | 1280x720 | AV1 | 273k | ~34MB | |
| 100047 | 852x480 | H.264 | 464k | ~58MB | |
| 100046 | 640x360 | H.264 | 259k | ~32MB | |

## Audio Streams

| ID | Codec | Bitrate | Size (est.) |
|---|---|---|---|
| **30280** | AAC | 198k | ~25MB |
| 30232 | AAC | 106k | ~13MB |
| 30216 | AAC | 47k | ~6MB |

## Best Picks by Scenario

| Scenario | Format Spec | Rationale |
|---|---|---|
| Max quality | `100050+30280` | H.264 1080p + best audio |
| Best balance | `100113+30280` | HEVC 1080p, half the size |
| Smallest 1080p | `100026+30232` | AV1, but needs modern player |
| Quick download | `100048+30232` | 720p, fast |
