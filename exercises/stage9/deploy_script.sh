# Exercise: Write a deploy that can fail safely
#
# Goal: deploy a new warehouse file without ever showing readers a broken one.
#
# The script gets two variables: VERSION, and DEPLOY_DIR, the production folder
# (a full path). Readers always open $DEPLOY_DIR/current/stays.duckdb.
#
# The build step is written for you. After it:
#   1. run the smoke test on the new file:
#        python scripts/smoke_test.py <path to stays.duckdb>
#   2. only if it passes, point the link $DEPLOY_DIR/current at the new release
#   3. deploying the same version twice must work
#
# If the build or the smoke test fails, the script must end with an error, and
# `current` must still point to the old release.
#
# Try it:
#     uv run cicd-lab deploy_script
#     cd playground/deploy_script && DEPLOY_DIR=$PWD/site VERSION=1.3.0 bash scripts/deploy.sh; ls -l site
# Check it: press v in cicd-learn.

release="$DEPLOY_DIR/releases/$VERSION"
rm -rf "$release"
mkdir -p "$release"
ln -sfn "$release" "$DEPLOY_DIR/current"

cd warehouse
STAYS_DB="$release/stays.duckdb" dbt build --target prod
cd ..

echo "deployed $VERSION"
