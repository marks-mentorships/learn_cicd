set -euo pipefail

release="$DEPLOY_DIR/releases/$VERSION"
rm -rf "$release"
mkdir -p "$release"

cd warehouse
STAYS_DB="$release/stays.duckdb" dbt build --target prod
cd ..

python scripts/smoke_test.py "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
