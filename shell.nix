{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = with pkgs; [ mpv v4l-utils deskflow socat openssl python3 micropython ];
}
