# Migration 2026-11-10

The repository moved from `$HOME/Project/Research/binary-q-fano-plane/` to `$HOME/Project/Research/Topic/binary-q-fano-plane/` on 2026-11-10, when `$HOME/Project/Research/` was split into category directories. The full mapping is `$HOME/Project/Research/.archive/migration/migration.yaml`.

119 files in this unit still record the old path: 109 JSON, 9 log and 1 Python, under `work/`. They are pinned by hashes in other records, or carry hashes of their own that may cover the recorded paths, so they keep their original bytes.

Read `$HOME/Project/Research/binary-q-fano-plane/` in them as `$HOME/Project/Research/Topic/binary-q-fano-plane/`.

A check that opens the recorded paths runs after temporarily linking the old location; remove the link afterwards:

```sh
ln -s "$HOME/Project/Research/Topic/binary-q-fano-plane" "$HOME/Project/Research/binary-q-fano-plane"
# run the check
rm "$HOME/Project/Research/binary-q-fano-plane"
```
