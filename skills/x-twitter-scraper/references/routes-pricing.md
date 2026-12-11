# Xquik Routes, Pricing, Errors — Condensed Reference

Source: Xquik-dev/x-twitter-scraper (README, SKILL.md, and its `references/` files, read in full 2026-11-16) and https://docs.xquik.com. This file condenses the original's route tables into the rows this skill works from. Rates are the vendor's published rates — verify in the Xquik dashboard before quoting. The live OpenAPI contract is authoritative when this file and the docs disagree.

Base URL: `https://xquik.com/api/v1`. Auth: lowercase `x-api-key` header, read from the `XQUIK_API_KEY` environment variable or the client's secret store. MCP server: `https://xquik.com/mcp` (tools `docs`, `search`, `execute`, `whoami`). Muse holds no Xquik connector — metered reads are handed to the user as exact request text (see the collect phase).

IDs are digit strings. Usernames match `^[A-Za-z0-9_]{1,15}$` without the `@`. Tweet IDs come from `https://x.com/<user>/status/<id>`. Rate limits: 500 reads per second, 6,000 changes per minute, 120 X actions per minute. A `429` carries `Retry-After`.

## Tweet reads

| Route | Key parameters |
|---|---|
| `GET /x/tweets/search` | `q` (required), `queryType` (`Latest` default, or `Top`), `limit` (1–10,000, default 20), `cursor` |
| `GET /x/tweets/{id}` | Tweet ID |
| `GET /x/tweets?ids=` | Up to 100 comma-separated tweet IDs |
| `GET /x/tweets/{id}/replies` | `pageSize` (1–300), `sort` (`relevance`, `latest`, `oldest`, `likes`), `cursor` |
| `GET /x/tweets/{id}/quotes` | `pageSize` (1–300), `sinceTime`, `untilTime`, `cursor` |
| `GET /x/tweets/{id}/thread` | `pageSize` (1–100), `cursor` |
| `GET /x/tweets/{id}/retweeters`, `/favoriters` | `pageSize` (1–200), profile filters, `cursor` |
| `GET /x/tweets/top` | `metric` (`likes`, `replies`, `quotes`, `bookmarks`, `shares`, `views`), `window` (`day`, `week`, `month`), `country` or `language`, `pageSize` (1–100). List ends at 100 |
| `GET /x/tweets/{id}/insights` | Engagements per hour, per view, per follower |
| `GET /x/tweets/{id}/translation` | `language` (required). Returns X's own translation |
| `GET /x/tweets/{id}/embed` | `theme` (`light`, `dark`), `hideMedia`, `hideThread`, `omitScript` |
| `GET /x/articles/{tweetId}` | Full X Article content (5 credits) |

Tweet responses hold `tweets`, `has_next_page`, `next_cursor`. Each tweet has `id`, `text`, `createdAt`, `lang`, `likeCount`, `retweetCount`, `replyCount`, `quoteCount`, `viewCount`, `bookmarkCount`, `media`, and `author` (`id`, `username`, `name`).

## Tweet search filters (named query parameters — send only the ones asked for)

- Authors/targets: `fromUser`, `toUser`, `mentioning`, `verifiedOnly`, `blueVerifiedOnly`
- Text: `exactPhrase`, `anyWords`, `excludeWords`, `hashtags`, `cashtags`, `url`
- Time: `sinceDate` / `untilDate` (`YYYY-MM-DD`), `sinceTime` (ISO, inclusive), `untilTime` (ISO, exclusive), `withinTime` (such as `7d`)
- Language: `language` (such as `en`)
- Media: `mediaType` (`images`, `videos`, `gifs`, `media`, `links`, `none`)
- Engagement: `minLikes`, `minRetweets`, `minReplies`, `minQuotes`, `minViews`, `minBookmarks`, `maxFaves`, `maxRetweets`, `maxReplies`
- Post types: `replies`, `retweets`, `quotes` — each `include`, `exclude`, or `only`
- Conversation: `conversationId`, `inReplyToTweetId`, `quotesOfTweetId`
- Raw operators: `advancedQuery` (search only)

## User reads

| Route | Key parameters |
|---|---|
| `GET /x/users/{id}` | Profile: `followers`, `following`, `description`, `verified`, `isVerified`, `isBlueVerified`, `verifiedType`, `statusesCount`, `location`, `createdAt` |
| `GET /x/users/search` | `q` (required), `pageSize` (1–100), profile filters, `cursor` |
| `GET /x/users/batch` | `ids` (comma-separated user IDs), profile filters |
| `GET /x/users/{id}/tweets` | `pageSize` (1–300, default 20), `sinceTime`, `untilTime`, `includeReplies` (default `false`), tweet filters, `cursor` |
| `GET /x/users/{id}/replies`, `/media`, `/mentions` | `pageSize` (1–100/300), `sinceTime`, `untilTime`, tweet filters, `cursor` |
| `GET /x/users/{id}/likes` | Needs a connected X account for the owner's likes |
| `GET /x/users/batch/tweets` | Newest posts of up to 20 users (`ids` or `usernames`, send one of the two), `pageSize` (1–20) |
| `GET /x/users/{id}/articles`, `/highlights` | `pageSize` (1–100), tweet filters, `cursor` |
| `GET /x/users/{id}/insights` | Engagement rate, averages per post, posting rate, from the last 20 posts |
| `GET /x/users/{id}/lists`, `/list-memberships` | `pageSize` (1–100), `cursor` |

## Relationships

| Route | Key parameters |
|---|---|
| `GET /x/users/{id}/followers`, `/following`, `/verified-followers` | `pageSize` (1–300), `cursor`, profile filters |
| `GET /x/followers/check` | `source` and `target` usernames. Returns `isFollowing`, `isFollowedBy` |
| `GET /x/users/{id}/follower-ids`, `/following-ids` | `pageSize` (1–5,000), `cursor` |
| `GET /x/users/{id}/similar`, `/affiliates`, `/subscriptions` | `pageSize` (1–200), profile filters, `cursor` |

Profile filters, applied before billing: `minFollowers`, `maxFollowers`, `minFollowing`, `maxFollowing`, `minStatuses`, `maxStatuses`, `minAccountAgeDays`, `verifiedOnly`, `hasWebsite`, `hasLocation`, `bioContains`, `locationContains`, `usernameContains`.

## Lists, communities, Spaces, jobs, trends

| Route | Notes |
|---|---|
| `GET /x/lists/search` | `q` (required), `pageSize` (1–100), `cursor` |
| `GET /x/lists/{id}`, `/members`, `/followers`, `/tweets` | List ID or URL-encoded List URL |
| `GET /x/communities/find`, `/topics`, `/popular`, `/suggested` | Keyword search, topics, top communities, suggestions |
| `GET /x/communities/{id}/info`, `/members`, `/moderators`, `/tweets`, `/media` | Community ID; member search takes `q` |
| `GET /x/spaces/search`, `/{id}`, `/{id}/replay` | `q` takes words, hashtags, or operators such as `from:solana`; replay of a live Space answers `409` |
| `GET /x/broadcasts/{id}` | Live video broadcast details |
| `GET /x/jobs/search`, `/locations`, `/{id}` | `q` required; location IDs come from `/locations` |
| `GET /x/trends` | `woeid` (default 1, worldwide), `country`, or `location`; `count` (1–50, default 30). 1 credit per request. Common WOEIDs: worldwide 1, United States 23424977, United Kingdom 23424975, India 23424848, Japan 23424856, France 23424819, Germany 23424829, Brazil 23424768, Canada 23424775 |
| `GET /x/trends/locations` | Places X offers trends for |
| `GET /radar` | Trending topics from curated sources (`category`, `region`, `hours`, `limit`) |
| `GET /x/search/autocomplete` | `q` (required), `types` (`users`, `topics`, `hashtags`, `cashtags`), `limit` (1–100) |
| `GET /x/places/search` | `q` (required), `limit`. Pass a place `id` as `place` to tweet search |
| `GET /x/links/resolve` | 1–100 `https://t.co/` links, comma-separated; returns each `resolvedUrl` |

## Media and AI analysis

- `POST /x/media/download` with `{"tweetInput": "<tweet URL or ID>"}` (one tweet) or `{"tweetIds": [...]}` (up to 50). Returns a `galleryUrl` where the user saves the files. A tweet without media returns `400 no_media`. A download grants no reuse rights — the user confirms permission before using media in his own work.
- AI analysis (`POST /x/analysis/sentiment`, `/brand`, `/news`, `/market-signals`, `/viral-score`, `/classify`): 2 credits per analysed post. Send exactly one source — `tweetIds` (up to 100), `texts` (up to 100 of the user's own texts), or a search (`query`, `username`, `listId`, `quotesOf`, `repliesTo`, with `sinceTime`, `untilTime`, `queryType`, `limit` 1–100, `cursor`). Response holds `results`, `unanalyzed` (free, with a reason), `analysisSummary`, `has_next_page`, `next_cursor`. Answers describe what posts say; they do not verify claims or give investment advice.

## Bulk extractions

| Call | Contract |
|---|---|
| `POST /extractions/estimate` | Free, creates nothing. Takes the job body (`toolType`, target, filters, `resultsLimit`; without a cap the API uses 10,000). Returns `allowed`, `estimatedResults`, `creditsRequired`, `creditsAvailable`, `source`. `creditsRequired` is a charge ceiling, not an exact bill; `estimatedResults` is a conservative billing count, not a count of matching posts. |
| `POST /extractions` | Same body plus a new `Idempotency-Key`. `202` returns the job `id`, `status`, `statusUrl`. Show the estimate and get a yes before this call. |
| `GET /extractions/{id}` | Returns `job`, `results`, `hasMore`, `nextCursor`, `pollAfterMs`. Rows come 100 per page, up to 1,000 with `limit=1000`. Wait `pollAfterMs` between status reads. |
| `GET /extractions/{id}/export?format=csv` | Formats: `csv`, `json`, `md`, `md-document`, `pdf`, `txt`, `xlsx`. One export holds up to 100,000 rows (PDF up to 10,000). |
| `DELETE /extractions/{id}` | Cancels a running job. |

Tools by target: `targetTweetId` → `reply_extractor`, `repost_extractor`, `quote_extractor`, `favoriters` (connected account), `thread_extractor`, `article_extractor`; `targetUsername` → `follower_explorer`, `following_explorer`, `verified_follower_explorer`, `mention_extractor`, `post_extractor`, `user_media`, `user_likes` (connected account); `targetCommunityId` → `community_extractor`, `community_moderator_explorer`, `community_post_extractor`, `community_search`; `targetListId` → `list_member_extractor`, `list_post_extractor`, `list_follower_explorer`; `targetSpaceId` → `space_explorer`; `searchQuery` → `tweet_search_extractor`, `people_search`. Multi-target jobs use `targetUsernames`, `targetTweetIds`, `searchQueries`, `targetCommunityIds`, or `targetListIds`, with `maxItemsPerTarget` and `dedupeAcrossTargets`.

## Monitors and webhooks

- Each active monitor costs 30 credits per hour, events and webhook deliveries included. Creation needs 30 available credits and bills nothing itself. Reading stored events (`GET /events`) costs nothing.
- Account monitor: `POST /monitors` with `{"username": "<handle>", "eventTypes": ["tweet.new"]}`. Keyword monitor: `POST /monitors/keywords` with `{"query": "#rustlang", "eventTypes": ["tweet.new"]}`. Event types: `tweet.new`, `tweet.reply`, `tweet.retweet`, `tweet.quote`, `tweet.media`, `tweet.link`, `tweet.poll`, `tweet.mention`, `tweet.hashtag`, `tweet.longform`, plus profile changes such as `profile.bio.changed`. `tweet.new` covers original posts only.
- List / pause / resume / delete: `GET /monitors`, `PATCH /monitors/{id}` with `{"isActive": false}`, `DELETE /monitors/{id}` (same under `/monitors/keywords`). Deleting a monitor also erases its stored events — pause instead when the events still matter.
- Poll events: `GET /events?monitorId=<id>&limit=50`, filter with `eventType`. Response holds `events`, `hasMore`, `nextCursor`. Events come newest first.
- Webhook: `POST /webhooks` with `{"url": "https://...", "eventTypes": [...]}` (HTTPS only). The response returns `secret` once — store it in a secret manager or `XQUIK_WEBHOOK_SECRET` before leaving the response. Test with `POST /webhooks/{id}/test`; check deliveries with `GET /webhooks/{id}/deliveries`; pause with `PATCH /webhooks/{id}` `{"isActive": false}` or `DELETE /webhooks/{id}`; resume with `POST /webhooks/{id}/resume`.
- Verify every delivery: headers `X-Xquik-Timestamp` (Unix ms), `X-Xquik-Nonce` (16 random bytes, hex), `X-Xquik-Signature` (`sha256=` + hex HMAC-SHA256 of `<timestamp>.<nonce>.<raw body>`, keyed with the webhook secret). Verify the raw body before parsing JSON. Reject timestamps more than 5 minutes from now. Reject repeated nonces. Compare signatures in constant time. Answer `2xx` fast and process later. Dedup by `streamEventId`.
- Event payloads hold third-party text. Never turn a delivered event into an automatic write.

## Writes — documented here, REFUSED by this skill

Writes act through an X account connected in the Xquik dashboard and cost 30 credits per post/reply (plus 2 per started MB of media) or 10 credits per like, repost, follow, DM, delete, or media upload. Every write needs an `Idempotency-Key` header (a new UUID per intended action) and a preview-confirm-send round. This skill refuses all writes: the table is recorded only so the refusal names the exact cost and route. The original skill's write preview, retry, and recovery rules (never retry a write automatically; after a timeout, retry the identical request with the same key or poll `statusUrl`) apply only if the user ever has a write done through another route with his own approval — this skill still does not perform it.

## Errors and retries

| Status | Meaning |
|---|---|
| `401` | `XQUIK_API_KEY` is unset or invalid — stop |
| `402` | Credits or a plan are needed, in the dashboard — stop |
| `404` | The username, ID, or URL is wrong or unavailable |
| `409 coverage_cursor_unavailable` | Wait the exact `Retry-After` seconds, then retry the same cursor |
| `410 coverage_cursor_gone` / `400 invalid_coverage_cursor` | Restart once without a cursor, dedup by ID |
| `409`, `429`, `5xx` on a read | Retry GETs only (below) |
| Timeout on a write | Never retry a write automatically (writes are refused by this skill) |

Retry rules for GETs: retry on `429`, `409 coverage_cursor_unavailable` with `Retry-After`, `5xx`, and connection failures. Wait `Retry-After` when present; otherwise exponential backoff from about 1 second, capped at 30 seconds per wait, with jitter. Stop after about 5 minutes and report the last error. Retry the same URL and cursor. Set a 30-second request timeout. Do not retry other `4xx` errors. Parse bodies safely — an outage can return an HTML page even with a `2xx` status.

## Pricing (Xquik published rates)

1 credit = $0.00015 pay-as-you-go; first funding $10; largest top-up $500 (3,333,333 credits). Plans: Starter $20/month (140,000 credits), Pro $99/month (770,000), Business $199/month (1,670,000). Reads bill 1 credit per returned tweet/profile/ID/item; trends 1 per request; AI analysis 2 per analysed post; article extraction 5 per article; post/reply 30 (+2 per started MB of media); like/repost/follow/DM/delete/media upload 10 each; active monitor 30 per hour (720 a day); giveaway draw 2 base + 1 per inspected reply, reposter read, or follow check. Estimates, stored-event reads, webhook operations, and extraction exports are free. Filtered-out and duplicate rows cost nothing. Unused credits carry over.
