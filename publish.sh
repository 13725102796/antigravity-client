#!/bin/bash
set -e

echo "📦 Preparing to publish 'antigravity-client' to PyPI..."

# 1. Install build tools if missing
echo "🔧 Installing build dependencies..."
pip install --upgrade setuptools wheel twine build

# 2. Clean old builds
echo "🧹 Cleaning up old builds..."
rm -rf dist/ build/ *.egg-info

# 3. Build the package
echo "🏗️  Building package..."
python3 -m build

echo "✅ Build complete. Artifacts in dist/:"
ls -l dist/

# 4. Prompt for upload
echo ""
echo "❓ Do you want to upload to TestPyPI first? (Recommended for testing)"
read -p "Upload to TestPyPI? (y/n): " test_pypi

if [[ "$test_pypi" == "y" ]]; then
    echo "🚀 Uploading to TestPyPI..."
    echo "NOTE: You will need a TestPyPI account (https://test.pypi.org/)."
    echo "Enter your username as '__token__' and your API token as the password."
    python3 -m twine upload --repository testpypi dist/*
    echo "✅ Uploaded to TestPyPI. Install with:"
    echo "pip install --index-url https://test.pypi.org/simple/ --no-deps antigravity-client"
else
    echo "⏭️  Skipping TestPyPI."
fi

echo ""
echo "❓ Ready to upload to REAL PyPI? (This makes it public globally)"
read -p "Upload to Production PyPI? (y/n): " prod_pypi

if [[ "$prod_pypi" == "y" ]]; then
    echo "🚀 Uploading to PyPI..."
    echo "NOTE: Enter your PyPI username as '__token__' and your API token as the password."
    python3 -m twine upload dist/*
    echo "✅ DONE! Application is live at https://pypi.org/project/antigravity-client/"
    echo "Install with: pip install antigravity-client"
else
    echo "👋 Aborted production upload."
fi
