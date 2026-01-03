# To learn more about how to use Nix to configure your environment
# see: https://developers.google.com/idx/guides/customize-idx-env
{ pkgs, ... }: {
  # Which nixpkgs channel to use.
  channel = "stable-24.05"; # or "unstable"
  # Use https://search.nixos.org/packages to find packages
  packages = [
    pkgs.python3
    pkgs.python3Packages.pip
    pkgs.python3Packages.virtualenv
    pkgs.nodejs_20
    pkgs.tesseract
    pkgs.stdenv.cc.cc.lib
    pkgs.zlib
  ];
  # Sets environment variables in the workspace
  env = {
    LD_LIBRARY_PATH = "${pkgs.stdenv.cc.cc.lib}/lib:${pkgs.zlib}/lib";
  };
  idx = {
    # Search for the extensions you want on https://open-vsx.org/ and use "publisher.id"
    extensions = [
      "ms-python.python"
      "dbaeumer.vscode-eslint"
      "esbenp.prettier-vscode"
    ];
    # Enable previews
    previews = {
      enable = true;
      previews = {
        web = {
          command = ["npm" "run" "dev" "--prefix" "frontend" "--" "--port" "$PORT" "--host" "0.0.0.0"];
          manager = "web";
        };
      };
    };
    # Workspace lifecycle hooks
    workspace = {
      # Runs when a workspace is first created
      onCreate = {
        setup-backend = "python3 -m venv backend/venv && source backend/venv/bin/activate && pip install -r backend/requirements.txt";
        setup-frontend = "npm install --prefix frontend";
      };
      # Runs when the workspace is (re)started
      onStart = {
        run-backend = "LD_LIBRARY_PATH=${pkgs.stdenv.cc.cc.lib}/lib:${pkgs.zlib}/lib backend/venv/bin/python backend/app.py";
      };
    };
  };
}
