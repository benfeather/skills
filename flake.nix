{
  description = "skills: the dev shells holding every program the gate and the evals' fixtures run";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
      ];
      forEachSystem = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forEachSystem (
        pkgs:
        let
          inherit (pkgs) lib stdenv;
          # What the gate runs without the self-tests: Bun its scripts (scripts/dev-shell-check.sh
          # holds it to package.json's packageManager), uv skill-lint's skills-ref, and ruff and
          # basedpyright the lint and types of the evals' Python, ast-grep audit-comments' script, and
          # ImageMagick the image skill's test
          gate = with pkgs; [
            ast-grep
            basedpyright
            bun
            git
            imagemagick
            jq
            nodejs
            python3
            ruff
            uv
          ];
          # The parser ast-grep lacks, for the same script
          TREE_SITTER_GDSCRIPT = "${pkgs.tree-sitter-grammars.tree-sitter-gdscript}/parser";
          # What the fixtures' self-tests run as well, most through the godot-cli their repos install
          everywhere = with pkgs; [
            ffmpeg
            fontconfig
            gdtoolkit_4
            git-lfs
            imagemagick
            shellcheck
          ];
          # Godot runs the testbed's game. On macOS it is the official build, as nixpkgs' crashes drawing
          # with Metal: its shader compiler calls MoltenVK's copy of SPIRV-Cross, of another version
          godot =
            if stdenv.hostPlatform.isDarwin then
              pkgs.stdenvNoCC.mkDerivation {
                pname = "godot-official";
                inherit (pkgs.godot_4_7) version;
                src = pkgs.fetchurl {
                  url = "https://github.com/godotengine/godot/releases/download/${pkgs.godot_4_7.version}/Godot_v${pkgs.godot_4_7.version}_macos.universal.zip";
                  hash = "sha256-xYok4x1yC+nWL2DLVifE5pX7cvIbDP4bycyqmjs7pj4=";
                };
                nativeBuildInputs = [ pkgs.unzip ];
                sourceRoot = ".";
                installPhase = ''
                  mkdir -p "$out/Applications" "$out/bin"
                  cp -R Godot.app "$out/Applications/"
                  ln -s "$out/Applications/Godot.app/Contents/MacOS/Godot" "$out/bin/godot"
                '';
                # Stripping the program would break its signature
                dontFixup = true;
              }
            else
              pkgs.godot_4_7;
          # unshare and ip give each engine run a network of its own, Xvfb a display to record and
          # sway a Wayland one. bubblewrap seals an eval run's agent, which sees no program from
          # outside this shell, so curl, jq, ps, ripgrep and which are here for it
          linuxOnly = with pkgs; [
            bubblewrap
            curl
            iproute2
            procps
            ripgrep
            sway-unwrapped
            util-linux
            which
            xvfb
          ];
        in
        {
          # CI's gate, which starts in seconds without Godot and Mesa
          gate = pkgs.mkShellNoCC {
            packages = map lib.getBin gate;
            inherit TREE_SITTER_GDSCRIPT;
          };
          default = pkgs.mkShellNoCC (
            {
              # Each program's bin output alone, so entering the shell skips their headers
              packages = map lib.getBin (
                gate
                ++ everywhere
                ++ [ godot ]
                ++ lib.optionals stdenv.hostPlatform.isLinux linuxOnly
              );
              inherit TREE_SITTER_GDSCRIPT;
              # A sheet's caption font, the same on every machine
              CONTACT_SHEET_FONT = "${pkgs.dejavu_fonts}/share/fonts/truetype/DejaVuSansMono.ttf";
            }
            // lib.optionalAttrs stdenv.hostPlatform.isLinux {
              # Software runs draw with lavapipe (Mesa's Vulkan on the CPU), which a machine with
              # no /run/opengl-driver (CI's runner) lacks
              GODOT_CLI_VULKAN_SOFTWARE = "${pkgs.mesa}/share/vulkan/icd.d/lvp_icd.${stdenv.hostPlatform.parsed.cpu.name}.json";
            }
          );
        }
      );
    };
}
