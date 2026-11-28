# tentakle
KVM for laptops

See [docs/PLAN.md](docs/PLAN.md).

```sh
nix-shell --run scripts/video.sh
```

```sh
nix-shell --run scripts/server.sh  # input, see the hotkeys in the script
scripts/deploy.sh                  # copy firmware to a mounted CIRCUITPY
```
