# ClashNFarm creator website

Home, Videos, About and Contact are static HTML pages. The custom 404 page is excluded from the sitemap. No packages, API keys or runtime services are required.

## Add videos

Manage the catalog in data/videos.json. Verify each watch page belongs to ClashNFarm and is public before adding it. Use the actual video ID, title, category and original publish timestamp with timezone. Descriptions are optional. YouTube supplies each thumbnail. Mark selected videos featured to include them on Home. Latest videos displays the three newest dated entries in the catalog. Empty categories are automatically hidden.

Manage playlists in the playlists array with each public playlist's exact ID and title. Add playlistId to a video only after confirming membership in the public playlist. Otherwise omit it for a direct video link. This is an editorial snapshot. Review visibility, titles, dates and membership again when refreshing it.

## Branding and verification

The local channel-logo.jpg and channel-banner.jpg assets come from the public ClashNFarm YouTube channel. data/site.json configures the header logo, favicon, banner and social preview. Set searchConsoleToken to the meta verification value supplied by Search Console and rebuild.

## Build and preview

Run node templates/build.mjs after editing JSON or templates. Run python templates/check.py to check internal links, page titles, descriptions, JSON-LD and sitemap entries. Run python -m http.server 8000 --bind 127.0.0.1 and visit http://127.0.0.1:8000/ for a local preview. Static HTML includes the navigation and all supplied video cards even with JavaScript disabled.

## GitHub Pages

The target is https://clashnfarm.github.io/. After approval, publish the project contents, including .nojekyll and generated HTML, at the root of the clashnfarm.github.io repository. Select main and / (root) under Settings → Pages → Deploy from a branch. Verify the URL-prefix property in Search Console and submit sitemap.xml after publication.
