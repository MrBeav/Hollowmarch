#!/bin/sh
# Squeeze exported models (about a third of the size, same triangles). Usage: tools/pack-models.sh game/assets/foe/*.glb
for f in "$@"; do npx gltfpack@1.3 -i "$f" -o "$f.tmp.glb" -cc -vpf -vtf -vnf -kv -ke -kn -km -ce ext && mv "$f.tmp.glb" "$f"; done
