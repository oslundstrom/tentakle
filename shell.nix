{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = with pkgs; [ mpv v4l-utils deskflow python3 micropython ];
}
