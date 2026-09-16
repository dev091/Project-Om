# Reproduction

Use frozen PR69 head `3b29017f475cc5531263e025146d1ddb6a457c31`, exact PR68 candidate `693e8b3f78d883ea1cbe92113e61886bc2b2c29d`, exact PR67 publication `e93419fb95e077f5936a30074afac3e284ffba99`, and operations authority commit `d025cbb3446ba040730a8aa26c537d7ecf0ba78b`.

Run the commands in `commands.log` twice. Expected supplied counts per run are 12 v7, 12 retained v6.1, 12 integration, 47 root, 40 workbench, 3 startup, and 358 full tests. Direct verification returns 15 payloads, 3 operations Git commands, and 24 candidate Git commands. Compileall emits no output.

The two normalized negative-matrix JSON files are the retained defensive case records. Compare `name`, `expected`, `observed`, `code`, and `git_repository_callbacks`; they have zero semantic drift. The blocking case is deliberately described only at the repository-metadata/identity-traversal level.
