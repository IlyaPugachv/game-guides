# Game guides

Public reading material for supported games. Only published text belongs here. Never include account details, credentials, drafts or app sources.

The scheduled workflow reads the public guide feed every ten minutes. A manual run is available in [Actions](https://github.com/IlyaPugachv/game-guides/actions/workflows/sync.yml). GitHub can delay scheduled runs.

## Emergency edit

1. Open [Daily Punchline](public/jokers-punchline.json) on GitHub and choose Edit.
2. Set `useReserve` to `true`. Only edit the text in `content`. Keep the name, identifier, URL and version unchanged.
3. Commit to main. The push publishes the JSON to Pages independently of the primary site. Verify the green deployment and [public JSON](https://ilyapugachv.github.io/game-guides/jokers-punchline.json) before reopening the guide in the app.
4. To resume, publish the final copy in the editor, set `useReserve` back to `false` and run Sync game guides under Actions. This replaces the temporary text with the published edition.

Refreshes preserve manual editions while `useReserve` is true. Re-enable the scheduled workflow under Actions if GitHub pauses it for inactivity.
