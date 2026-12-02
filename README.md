# botIQ release files

The firmware and filesystem images of botIQ's newest releases, served by GitHub Pages at
`https://jetpax.github.io/botiq-releases/files/<sha256>`.

Boards and Scripto Studio ask ScriptoHub for a release, check its signature, and are sent here for its
large files, each checked against the sha256 in the signed release. An hourly workflow keeps this site to
the files ScriptoHub names. Nothing here is edited by hand.

The bundles Scripto Studio loads its Apps from, CalmPilot among them, are here too, at `bundles/<sha256>.js`.
