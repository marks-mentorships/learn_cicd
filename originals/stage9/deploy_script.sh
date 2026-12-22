# Exercise: Write a deploy that can fail safely
#
# Goal: deploy a new warehouse file without ever showing readers a broken one.
#
# The script gets two variables: VERSION, and DEPLOY_DIR, the production folder
# (a full path). Readers always open $DEPLOY_DIR/current/stays.duckdb.
#
# The build step is written for you. It builds into $new, a side folder.
# The `ln` line above the build is a mistake: it moves the link too early.
# Take it out. After the build:
#   1. run the smoke test on the new file:
#        python scripts/smoke_test.py <path to stays.duckdb>
#   2. only if it passes, move the file into the folder $release, then point
#      the link $DEPLOY_DIR/current at $release
#   3. deploying the same version twice must work
#
# If the build or the smoke test fails, the script must end with an error, and
# the file that readers open must not change, even when you deploy the live
# version again.
#
# Try it:
#     source .venv/bin/activate
#     uv run cicd-lab deploy_script
#     cd playground/deploy_script && DEPLOY_DIR=$PWD/site VERSION=1.3.0 bash scripts/deploy.sh; ls -l site
# Check it: press v in cicd-learn.

release="$DEPLOY_DIR/releases/$VERSION"
new="$DEPLOY_DIR/releases/.new"
rm -rf "$new"
mkdir -p "$new"
ln -sfn "$release" "$DEPLOY_DIR/current"

cd warehouse
STAYS_DB="$new/stays.duckdb" dbt build --target prod
cd ..

echo "deployed $VERSION"
