set -euo pipefail

release="$DEPLOY_DIR/releases/$VERSION"
new="$DEPLOY_DIR/releases/.new"
rm -rf "$new"
mkdir -p "$new"

cd warehouse
STAYS_DB="$new/stays.duckdb" dbt build --target prod
cd ..

python scripts/smoke_test.py "$new/stays.duckdb"
mkdir -p "$release"
mv "$new/stays.duckdb" "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
