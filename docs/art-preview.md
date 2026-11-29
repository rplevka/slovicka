# Artwork preview

A tiny nginx container serves the generated artwork directly from the workspace, without rebuilding the game image.

- URL: <http://nas.lan:8090/> (or <http://192.168.1.211:8090/>)
- Host directory: `/mnt/nas/appdata/opencode/workspace/slovicka/.art-preview`
- Container: `slovicka-art-preview`
- Compose file: `compose.art-preview.yaml`

The page shows the current modern set next to the previous vintage set, with download links for both. Only `.art-preview/` is mounted into the container; the rest of the workspace, including `.env` files, is not exposed.

To refresh the page after generating new images, rebuild the modern/vintage WebP copies in `.art-preview/` and reload the browser. The game itself is separate at <http://nas.lan:8082/>.
