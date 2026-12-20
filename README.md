# TwitterNewsBot
Pull data from Twitter and parse it via LLM

Fake host(s), Real news

## Collecting a day of posts

In the local `main/keys/key.yaml`, set `blipbird_api_key` to opt into paid
timeline reads. It takes precedence over `twitter_api_io_key`, which only
targets the discontinued TwitterAPI.io service. Keep both keys out of Git.

The default is one page per account. Set `blipbird_max_pages` to a positive
integer to allow more. Each page is billed before filtering by date. If
the budget runs out while another page is available, collection stops with
an incomplete-day error so ranking does not use a partial day. Re-running
starts at the first page and can incur the same charges again.
